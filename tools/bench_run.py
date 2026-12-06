#!/usr/bin/env python3
"""Run the Dhrystone / CoreMark images on a board and check the results.

  python3 tools/bench_run.py --platform vexii|brisv [--port PORT] [--reps 3]
                             [--extra] [--log bench.log] [--json out.json]
  rc 0 = all checks passed

The bitstream must already be configured and the boot ROM must wait for an
image on the UART (on the Arty A7-35: sw[0] = 0). For every run:
  1. open the console at 500000 bd (DTR -> board reset), sync with the ROM
     prompt, load bench/build/<platform>/<image>.elf with tools/uart_load.py
     (module imported, send_frames(); a single frame for brisv);
  2. read the program output with host timestamps until the BENCH line;
  3. checks: 'Jumping to 0x80000000', BENCH valid=1 time_ok=1, no TRAP,
     Dhrystone 'Final values : OK', CoreMark 'Correct operation validated'
     and the seed/list/matrix/state CRCs, silence after BENCH (wfi);
  4. host stopwatch of the timed region (Dhrystone 'Execution starts' ->
     'Execution ends', CoreMark banner -> 'CoreMark Size') vs secs= (+-2 %);
     each marker takes the receive time of its line (the time in the log),
     also when the line was read by uart_load during the load.
Standard images (dhrystone, coremark) run --reps times; the spread of the
cycle counts must stay below 1 %. --extra adds dhrystone_inline,
dhrystone_o3 and coremark_o3 once each (informative).

Port: --port, else $ARTY_UART, else /dev/ttyUSB1. Requires pyserial.
"""
import argparse
import bisect
import importlib.util
import json
import os
import re
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
LOADER = os.path.join(HERE, "uart_load.py")
DEFAULT_PORT = os.environ.get("ARTY_UART", "/dev/ttyUSB1")
HZ = {"vexii": 81250000, "brisv": 40625000}
SINGLE_FRAME = {"brisv"}            # boot ROM without segment support
CM_CRC = {"seedcrc": "0xe9f5", "[0]crclist": "0xe714",
          "[0]crcmatrix": "0x1fd7", "[0]crcstate": "0x8e3a"}
STD = ["dhrystone", "coremark"]
EXTRA = ["dhrystone_inline", "dhrystone_o3", "coremark_o3"]
RUN_TIMEOUT = 90.0
SILENCE = 2.0


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Tap:
    """Wraps the serial port: every byte read is stored and logged with the
    host time, whoever reads it (uart_load.Link or this script). The
    receive time of every chunk is kept, so a marker gets the time at
    which its line arrived, not the time at which it was searched for."""

    def __init__(self, ser, logf):
        self.ser = ser
        self.logf = logf
        self.t0 = time.monotonic()
        self.rx = bytearray()
        self.lock = threading.Lock()
        self.line = bytearray()
        self.rx_end = []        # end offset in rx of every chunk read
        self.rx_time = []       # host time of that chunk

    # --- serial interface used by uart_load.Link ---
    @property
    def in_waiting(self):
        return self.ser.in_waiting

    def read(self, n=1):
        d = self.ser.read(n)
        if d:
            self._feed(d)
        return d

    def write(self, data):
        if len(data) <= 256:
            self.log("send %d B: %r" % (len(data), bytes(data)[:200]))
        return self.ser.write(data)

    def flush(self):
        self.ser.flush()

    def reset_input_buffer(self):
        n = self.ser.in_waiting
        if n:
            self.log("WARNING reset_input_buffer discards %d B unread" % n)
        self.ser.reset_input_buffer()

    # --- logging ---
    def now(self):
        return time.monotonic() - self.t0

    def log(self, s):
        self.logf.write("[%9.3f] >>> %s\n" % (self.now(), s))
        self.logf.flush()

    def note(self, s):
        self.logf.write("# %s\n" % s)
        self.logf.flush()

    @staticmethod
    def render(b):
        out = []
        for c in b:
            if 0x20 <= c < 0x7F or c == 0x09:
                out.append(chr(c))
            elif c != 0x0D:
                out.append("\\x%02x" % c)
        return "".join(out)

    def _feed(self, data):
        t = self.now()
        with self.lock:
            self.rx += data
            self.rx_end.append(len(self.rx))
            self.rx_time.append(t)
        for c in data:
            if c == 0x0A:
                self.logf.write("[%9.3f] %s\n" % (t, self.render(self.line)))
                self.line.clear()
            else:
                self.line.append(c)
        self.logf.flush()

    def flush_partial(self):
        if self.line:
            self.logf.write("[%9.3f] %s  <partial>\n" % (self.now(), self.render(self.line)))
            self.line.clear()
            self.logf.flush()

    def size(self):
        with self.lock:
            return len(self.rx)

    def text(self, start=0):
        with self.lock:
            return self.rx[start:].decode("ascii", "replace")

    def time_at(self, off):
        """Host receive time of byte 'off' of rx (None if not received)."""
        with self.lock:
            i = bisect.bisect_right(self.rx_end, off)
            return self.rx_time[i] if i < len(self.rx_time) else None

    def line_time(self, off):
        """Receive time of the line holding byte 'off' of rx: the time of
        its terminating LF, as printed in the log (None while the line is
        incomplete)."""
        with self.lock:
            nl = self.rx.find(b"\n", off)
        return self.time_at(nl) if nl >= 0 else None


res = []


def chk(logf, name, cond, det=""):
    res.append((bool(cond), name, det))
    s = "%s: %s%s" % ("PASS" if cond else "FAIL", name, (" -- " + str(det)) if det != "" else "")
    print(s, flush=True)
    logf.write("## " + s + "\n")
    logf.flush()


def frames_from_elf(ul, path, single):
    data = open(path, "rb").read()
    segs, entry = ul.parse_elf(data, False)
    segs = ul.merge_segments(segs, (1 << 32) if single else ul.GAP_DEFAULT)
    frames = ul.make_frames(segs, entry)
    ul.check_frames(frames)
    return frames, entry


def run_one(ul, serial, port, logf, plat, image, tag):
    """Loads one image, returns a dict with the parsed results."""
    path = os.path.join(REPO, "bench/build", plat, image + ".elf")
    frames, entry = frames_from_elf(ul, path, plat in SINGLE_FRAME)
    r = {"tag": tag, "image": image, "platform": plat}
    logf.write("\n# ==== %s: %s (%s), %d frame(s), entry 0x%08x, %s\n"
               % (tag, os.path.relpath(path, REPO), plat, len(frames), entry,
                  time.strftime("%Y-%m-%d %H:%M:%S")))
    ser = serial.Serial(port, ul.DEFAULT_BAUD, timeout=0.05)
    tap = Tap(ser, logf)
    try:
        tap.note("port opened (DTR reset)")
        try:
            ul.send_frames(ul.Link(tap), frames, quiet=True)
            load_ok = True
        except ul.LoadError as e:
            tap.note("load error: %s" % e)
            load_ok = False
        chk(logf, "%s: load (CRC OK)" % tag, load_ok)
        if not load_ok:
            return r
        marks = {}
        pats = {"jump": r"Jumping to 0x([0-9a-fA-F]+)",
                "start": r"Execution starts" if image.startswith("dhry") else r"CoreMark on ",
                "end": r"Execution ends" if image.startswith("dhry") else r"CoreMark Size",
                "bench": r"BENCH: [^\n]*\n",
                "trap": r"TRAP"}
        t_end = time.monotonic() + RUN_TIMEOUT
        while time.monotonic() < t_end and "bench" not in marks:
            tap.read(tap.ser.in_waiting or 1)
            txt = tap.text()
            for k, p in pats.items():
                if k not in marks:
                    m = re.search(p, txt)
                    t = tap.line_time(m.start()) if m else None
                    if t is not None:
                        # receive time of the line, not of the detection
                        # (the start line may already have been read by
                        # uart_load.Link during send_frames)
                        marks[k] = t
        # silence after the BENCH line (the program waits in wfi)
        n0 = tap.size()
        t_s = time.monotonic() + SILENCE
        while time.monotonic() < t_s:
            tap.read(tap.ser.in_waiting or 1)
        extra = tap.size() - n0
        tap.flush_partial()
        txt = tap.text().replace("\r", "")
    finally:
        ser.close()
    mj = re.search(r"Jumping to 0x([0-9a-fA-F]+)", txt)
    chk(logf, "%s: Jumping to 0x80000000" % tag, mj and int(mj.group(1), 16) == 0x80000000,
        mj.group(0) if mj else "")
    mb = re.search(r"BENCH: (.*)", txt)
    chk(logf, "%s: BENCH line" % tag, mb is not None, mb.group(0)[:200] if mb else "timeout")
    chk(logf, "%s: no TRAP" % tag, "TRAP" not in txt)
    chk(logf, "%s: silence %.1f s after BENCH (wfi)" % (tag, SILENCE), extra == 0, "%d B" % extra)
    if not mb:
        return r
    f = dict(re.findall(r'(\w+)=("[^"]*"|\S+)', mb.group(1)))
    r["bench"] = mb.group(0)
    r["fields"] = f
    chk(logf, "%s: valid=1 time_ok=1" % tag, f.get("valid") == "1" and f.get("time_ok") == "1",
        "valid=%s time_ok=%s" % (f.get("valid"), f.get("time_ok")))
    chk(logf, "%s: platform=%s hz=%d" % (tag, plat, HZ[plat]),
        f.get("platform") == plat and f.get("hz") == str(HZ[plat]))
    if image.startswith("dhry"):
        chk(logf, "%s: Final values OK" % tag, re.search(r"Final values\s*: OK", txt) is not None)
    else:
        chk(logf, "%s: Correct operation validated" % tag, "Correct operation validated" in txt)
        for k, v in CM_CRC.items():
            m = re.search(re.escape(k) + r"\s*: (0x[0-9a-f]+)", txt)
            chk(logf, "%s: %s = %s" % (tag, k, v), m and m.group(1) == v, m.group(1) if m else "missing")
        m = re.search(r"\[0\]crcfinal\s*: (0x[0-9a-f]+)", txt)
        r["crcfinal"] = m.group(1) if m else None
        m = re.search(r"CoreMark 1\.0 : [^\n]*", txt)
        r["cm_line"] = m.group(0) if m else None
    if "start" in marks and "end" in marks:
        host = marks["end"] - marks["start"]
        secs = float(f["secs"])
        dev = (host - secs) / secs * 100.0
        r["host_secs"] = host
        r["dev_pct"] = dev
        chk(logf, "%s: host stopwatch %.3f s vs secs=%.3f (+-2%%)" % (tag, host, secs),
            abs(dev) <= 2.0, "%+.2f %%" % dev)
    else:
        chk(logf, "%s: stopwatch markers" % tag, False, str(sorted(marks)))
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--platform", choices=sorted(HZ), required=True)
    ap.add_argument("--port", default=DEFAULT_PORT)
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--extra", action="store_true")
    ap.add_argument("--only", nargs="*", help="run only these images")
    ap.add_argument("--log", default="bench-board.log")
    ap.add_argument("--json")
    a = ap.parse_args()
    if not os.path.exists(a.port):
        sys.exit("console %s not present (use --port or $ARTY_UART)" % a.port)
    ul = load_module("uart_load", LOADER)
    import serial
    plat = a.platform
    logf = open(a.log, "a")
    logf.write("\n# ######## board run, platform %s, %s\n"
               % (plat, time.strftime("%Y-%m-%d %H:%M:%S")))
    plan = []
    for img in STD:
        plan += [(img, "%s/%s#%d" % (plat, img, i + 1)) for i in range(a.reps)]
    if a.extra:
        plan += [(img, "%s/%s#1" % (plat, img)) for img in EXTRA]
    if a.only:
        plan = [p for p in plan if p[0] in a.only]
    runs = []
    for img, tag in plan:
        runs.append(run_one(ul, serial, a.port, logf, plat, img, tag))
        time.sleep(0.5)
    for img in STD:
        cyc = [int(r["fields"]["cycles"]) for r in runs if r["image"] == img and "fields" in r]
        if len(cyc) >= 2:
            spread = (max(cyc) - min(cyc)) / min(cyc) * 100.0
            chk(logf, "%s/%s: cycle spread over %d runs < 1%%" % (plat, img, len(cyc)),
                spread < 1.0, "%.4f %% (%s)" % (spread, ", ".join(map(str, cyc))))
    nf = sum(1 for ok, _n, _d in res if not ok)
    summary = "%s: %d checks, %d FAIL -> %s" % (plat, len(res), nf, "PASS" if nf == 0 else "FAIL")
    print(summary)
    logf.write("## " + summary + "\n")
    logf.close()
    if a.json:
        with open(a.json, "w") as jf:
            json.dump({"runs": runs, "checks": res}, jf, indent=1)
    return 0 if nf == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
