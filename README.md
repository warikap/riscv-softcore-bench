# riscv-softcore-bench

Performance and resource comparison of RISC-V soft cores in complete,
Linux-capable SoCs on FPGA boards, measured on the hardware with
bare-metal Dhrystone 2.1 and CoreMark.

Today: two boards (Digilent Arty A7-35, Terasic Atum A3 Nano) and two
cores:

| Board | Core | Configuration | CPU clock | DMIPS/MHz | CoreMark/MHz | DMIPS | CoreMark | Core LUT (in context) | SoC repository |
|---|---|---|---|---|---|---|---|---|---|
| Arty A7-35 | VexiiRiscv | single issue, 2-way 8 KiB L1, BTB + gshare + RAS, late ALU | 81.25 MHz | **1.437** | **2.862** | **116.8** | **232.5** | 4 777 | [vexiiriscv-arty-linux](https://github.com/warikap/vexiiriscv-arty-linux) |
| Arty A7-35 | biRISC-V | single issue, 2-way 16 KiB L1, BTB + BHT + RAS | 40.625 MHz | 1.396 | 2.741 | 56.7 | 111.3 | 9 951 | [biriscv-arty-linux](https://github.com/warikap/biriscv-arty-linux) |
| Atum A3 Nano | VexiiRiscv | same core options as on the Arty A7-35 | 133.33 MHz | **1.437** | **2.862** | **191.6** | **381.7** | 6 794 ALUT / 5 822 ALM (Agilex 3) | [vexiiriscv-atum-linux](https://github.com/warikap/vexiiriscv-atum-linux) |

Each core is measured in the final state of its SoC repository (see
[CONFIGURATIONS.md](CONFIGURATIONS.md)). The same VexiiRiscv configuration
gives the same cycle counts on both boards; it runs at a 1.64x higher
clock on the Agilex 3. Core sizes: Vivado LUTs on the Artix-7, Quartus
ALUTs and ALMs on the Agilex 3, which are different units (see
[RESULTS.md](RESULTS.md)).

GCC 13.2, `-O2 -march=rv32im_zicsr -mabi=ilp32` (Dhrystone with
`-fno-inline`), three runs each with a cycle spread below 0.06%, checked
against a host stopwatch. Details and caveats in
[METHODOLOGY.md](METHODOLOGY.md), all numbers in [RESULTS.md](RESULTS.md)
and [data/](data/).

## Contents

| Path | Contents |
|---|---|
| [METHODOLOGY.md](METHODOLOGY.md) | compiler and flags, cycle measurement, validity rules, clocks, simulation calibration, how to add a board or core |
| [CONFIGURATIONS.md](CONFIGURATIONS.md) | the measured cores side by side |
| [RESULTS.md](RESULTS.md) | board results, summary of the VexiiRiscv design-space exploration, conclusions |
| [bench/](bench/) | Dhrystone 2.1 and CoreMark ports, HAL, Makefile; the benchmark sources are fetched at build time |
| [boards/](boards/) | board descriptions and per-core platform files (`boards/<board>/<core>/`) |
| [cores/](cores/) | core configurations and source SHAs: VexiiRiscv SocGen options (final configuration, design-space exploration), biRISC-V parameters |
| [data/](data/) | raw and summarised data (CSV, JSON): runs, cycles, scores, resources and timing (Vivado and Quartus), simulation data of the exploration |
| [tools/](tools/) | `uart_load.py` (boot ROM loader), `bench_run.py` (board runs with checks, Arty A7-35), `util_report.tcl` (Vivado reports) |

## Quick start

```
make -C bench both        # needs riscv64-unknown-elf-gcc, git, curl, python3
# board with the SoC bitstream, boot ROM waiting on the UART:
python3 tools/bench_run.py --platform vexii --port /dev/ttyUSB1 --extra
```

`bench_run.py` loads every image, checks the output and prints PASS/FAIL
per check; `--json` saves the parsed runs.

## Related repositories

- [vexiiriscv-arty-linux](https://github.com/warikap/vexiiriscv-arty-linux): VexiiRiscv SoC with Linux on the Arty A7-35
  (hardware, boot ROM, OpenSBI, Yocto). Source of the VexiiRiscv
  bitstream.
- [biriscv-arty-linux](https://github.com/warikap/biriscv-arty-linux): biRISC-V SoC with Linux on the Arty A7-35.
  Source of the biRISC-V bitstream.
- [vexiiriscv-atum-linux](https://github.com/warikap/vexiiriscv-atum-linux): VexiiRiscv SoC with Linux on the Terasic
  Atum A3 Nano (Agilex 3, Quartus Prime Pro, Platform Designer, SDR
  SDRAM with its own controller `sdr_ctrl`). Source of the Atum A3 Nano
  bitstream and of the board runner used there (`tools/bench_run.py`
  under `sw/bench`).

## Licence

BSD 3-Clause License, see [LICENSE](LICENSE), except for the files below,
which say so in an `SPDX-License-Identifier` line (the patch excepted).
The licence texts are in [LICENSES/](LICENSES) (REUSE layout).

| Files | Origin | Licence |
|---|---|---|
| `bench/coremark/core_portme.c`, `bench/coremark/core_portme.h` | port derived from the EEMBC CoreMark `barebones/core_portme.*`; the EEMBC copyright header is kept and a notice at the top marks the file as modified (Apache-2.0 section 4(b)) | Apache-2.0 |
| `bench/patches/coremark/0001-*.patch` | change to the EEMBC file `barebones/ee_printf.c` | Apache-2.0, as CoreMark |
| `cores/vexiiriscv/configs/*.args` | design-space exploration: generated from `gen.args` of its starting configuration A with the options of each configuration appended (no header) | BSD-3-Clause |

Not included and fetched at build time into `bench/upstream/`: CoreMark
(EEMBC, Apache-2.0 plus the CoreMark acceptable use agreement in its
`LICENSE.md`, which also covers the use of the CoreMark name) and
Dhrystone 2.1 (R. P. Weicker, netlib distribution without an explicit
licence). The CoreMark scores here are not certified EEMBC results; see
[METHODOLOGY.md](METHODOLOGY.md) for the deviations from the CoreMark run
rules.
