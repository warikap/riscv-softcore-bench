# Methodology

## Setup

- **Bare metal.** Each benchmark is a standalone image linked for
  0x80000000 (cached DDR), loaded by the boot ROM of the SoC over the UART
  and entered in M-mode with interrupts disabled. No operating system, no
  timer interrupts, no other bus masters during the run. The console is
  polled and is used only outside the measured region.
- **Same binary code on every core** of a board: the cores differ in their
  platform file (UART driver, cycle CSR, clock); with the same platform
  code the benchmark code is identical. The images of the two Arty A7-35
  platforms differ only in the HAL and the constants (clock, run count).
  The VexiiRiscv images of the Arty A7-35 and the Atum A3 Nano have the
  same code and size and differ only in the platform constants (clock,
  UART base address, run counts).
- **Whole SoC.** The cores are measured inside their Linux-capable SoCs
  (MMU present, caches, DDR3 through the Xilinx MIG on the Arty A7-35,
  SDR SDRAM through the SDR SDRAM controller `sdr_ctrl` of vexiiriscv-atum-linux on
  the Atum A3 Nano), not as bare cores with ideal memory. Memory latency and bus structure are part of the
  result.
- **Final configurations.** Every core is measured in the final SoC
  configuration of its repository. biRISC-V was measured on the final
  bitstream of biriscv-arty-linux. VexiiRiscv was measured on the final
  SoC configuration of vexiiriscv-arty-linux: the benchmark bitstream contains the
  same core netlist (`VexiiArty.v`, sha256 `1ab74768...`) as the final
  design, whose only later change, a soft SoC reset in the top level, is
  outside the core. On the Atum A3 Nano, VexiiRiscv was measured on the
  bitstream of vexiiriscv-atum-linux whose resources and timing are reported
  (core netlist `VexiiAtum.v`, sha256 `887cae40...`).

## Compiler and flags

| Item | Value |
|---|---|
| Compiler | GCC 13.2.0 `riscv64-unknown-elf-gcc` (Ubuntu package `gcc-riscv64-unknown-elf` 13.2.0-11ubuntu1+12), newlib not used |
| Code generation | `-march=rv32im_zicsr -mabi=ilp32`: the common subset of the cores (biRISC-V has no A); no C, F, D, A (checked by `make check-isa`) |
| Dhrystone (standard) | `-O2 -fno-inline`, `dhry_1.c` and `dhry_2.c` compiled separately, no LTO (Weicker's ground rules: no procedure merging) |
| CoreMark (standard) | `-O2` (core files unmodified, `TOTAL_DATA_SIZE=2000`, `SEED_VOLATILE`, `MEM_STACK`) |
| Informative variants | `dhrystone_inline` (`-O2`, inlining inside each file, not rule compliant), `dhrystone_o3` (`-O3 -fno-inline`), `coremark_o3` (`-O3`) |
| HAL and mini libc | always `-O2 -ffreestanding -fno-builtin`; `strcpy`/`strcmp` (byte loops) run inside the measured Dhrystone loop and are the same code on every core |

DMIPS uses the VAX 11/780 reference of 1757 Dhrystones/s.

## Cycle measurement

- Every core provides a 64-bit cycle counter as two 32-bit CSRs; the HAL
  reads high, low, high and retries on a carry (`hal_cycles()`).
  VexiiRiscv: `mcycle`/`mcycleh`; biRISC-V: 0xC00/0xC81 (its `mcycle`
  reads 0).
- Dhrystone: the exact counter values at the first two `times()` calls of
  the unmodified `dhry_1.c`, i.e. the start and the end of the measured
  loop. CoreMark: `start_time()` / `stop_time()` of the port around the
  timed iterations. The benchmark-internal time bases get `cycles / 8`
  (`HZ` = `EE_TICKS_PER_SEC` = CPU_HZ / 8), the reported results use the
  full cycle count.
- Results: `DMIPS/MHz = runs * 1e6 / (cycles * 1757)`, `CoreMark/MHz =
  iterations * 1e6 / cycles`; absolute values multiply by the clock:
  `DMIPS = runs * hz / (cycles * 1757)`, `CoreMark = iterations * hz /
  cycles`.
- The clock in Hz is a build constant of the platform (`CPU_HZ`), equal to
  the designed clock of the SoC. It was confirmed by the host stopwatch
  (below) and, for VexiiRiscv on the Arty A7-35, by the Linux timer
  against the host clock (-22 ppm). `CPU_HZ` must be a multiple of 8 (the
  benchmark tick is `cycles / 8`): the Atum A3 Nano clock of 50 MHz * 8 /
  3 = 133 333 333.3 Hz is given as 133 333 336 Hz (+2e-8, far below the
  tolerance of the board oscillator); the scores use this value.

## Runs, spread and host stopwatch

- Standard images: 3 runs each, every run after a board reset and a
  fresh load. Informative variants: 1 run. Reset: on the Arty A7-35
  opening the serial port toggles DTR, which resets the board. On the
  Atum A3 Nano opening the port does not reset the board; the runner
  sends the boot ROM command `r` (soft reset of the whole SoC: CPU,
  caches, SDRAM controller, UART) before every run, and when the previous
  benchmark has halted in `wfi` (the ROM no longer answers) it first
  configures the FPGA again over JTAG.
- Run length: at least 10 s on the board (3 000 000 Dhrystone runs / 3000
  CoreMark iterations at 81.25 MHz, half of that at 40.625 MHz, 5 000 000
  / 5000 at 133.33 MHz).
- Spread of the cycle counts over the 3 runs ((max - min) / min): < 1%
  required. Measured, Dhrystone / CoreMark: VexiiRiscv on the Arty A7-35
  1.6e-5 % / 0.052%, biRISC-V on the Arty A7-35 1.5e-6 % / 1.8e-6 %,
  VexiiRiscv on the Atum A3 Nano 4.0e-7 % / 1.5e-6 %. The 0.052% of
  VexiiRiscv CoreMark on the Arty A7-35 was not investigated (the score
  varies in the fourth digit); the same core with the SDR SDRAM of the
  Atum A3 Nano does not show it.
- Host stopwatch: `tools/bench_run.py` timestamps the console lines on the
  host and compares the interval between two markers around the timed
  region (Dhrystone `Execution starts` -> `Execution ends`, CoreMark banner
  -> `CoreMark Size`) with the `secs=` reported by the board: +-2%
  required. Each marker takes the receive time of its line (the time at
  which its line feed arrived on the host), also when the line was read
  by the loader during the load. Measured: -0.07% ... +0.06% on all
  platforms.
- The Arty A7-35 runs were made with an earlier version of
  `tools/bench_run.py` that timestamped a marker when the script found
  it after the load, not when the line arrived (about 50 ms late when
  the start line had already been read during the load). Their host
  stopwatch values in `data/` were recomputed with the corrected method
  from the receive times in the original console logs; the values of the
  earlier release of this repository (-0.41% ... 0.00%) were biased by
  about -0.33 ... -0.41% in those runs. The cycle counts and the scores do
  not depend on the stopwatch and are unchanged. The Atum A3 Nano runs
  were made with the corrected tool.
- Further checks per run: `Jumping to 0x80000000`, `valid=1 time_ok=1`, no
  trap, Dhrystone `Final values : OK` (all global variables as expected),
  CoreMark `Correct operation validated` and the seed/list/matrix/state
  CRCs (0xe9f5, 0xe714, 0x1fd7, 0x8e3a), and silence after the result line
  (the program halts in `wfi`).

## CoreMark run rules and deviations

The CoreMark run rules (EEMBC) require at least 10 s of run time, a
validated run with the performance parameters (`TOTAL_DATA_SIZE=2000`,
seeds 0,0,0x66), the unmodified core files, and the report of compiler,
flags and memory location. Met here: run time >= 10 s, validation and
CRCs, unmodified core files (`coremark.md5` checked at fetch), compiler and
flags in every result line, data on the stack (`MEM_STACK`).

Deviations:
- **Not certified.** The scores were not submitted to or reviewed by
  EEMBC; they are "CoreMark 1.0" results in the sense of the run rules
  only as far as listed above.
- `HAS_FLOAT 0`: `core_main.c` does not print the score itself; the port
  prints it from the exact cycle count in the format of `core_main.c`.
- `barebones/ee_printf.c` is patched to let the port provide
  `uart_send_char()` (a porting file, not a core file).
- The iteration count is fixed at build time (`ITERATIONS`), not
  auto-calibrated.
- One run per reported value for the informative `-O3` variants.

Dhrystone: the result follows the usual DMIPS convention (`-fno-inline`,
separate compilation). The `dhrystone_inline` variant is shown only to
explain cache effects and is not a valid Dhrystone result.

## Different clocks

The cores run at different clocks on the same board: VexiiRiscv at the MIG
`ui_clk` (81.25 MHz), biRISC-V at the MIG `ui_addn_clk_0` = `ui_clk / 2`
(40.625 MHz, synchronous to `ui_clk`), each the
fastest clock that closes timing in its SoC. On the Atum A3 Nano the
whole SoC, VexiiRiscv and the SDR SDRAM controller included, runs on one
IOPLL clock of 133.33 MHz. Results are therefore given
both per MHz (architecture and memory system at that clock) and absolute
(what the SoC delivers).

Per MHz values are not independent of the clock: the DDR controller runs at
`ui_clk` in both Arty A7-35 SoCs, so a cache miss costs biRISC-V about half as many
CPU cycles as VexiiRiscv. Cores with cache conflicts in the benchmark loop
lose more per MHz at the higher clock; without misses in the loop (both
measured cores) the effect is negligible (simulation of VexiiRiscv in the
design-space exploration: DDR latency 20 -> 2 cycles gives +4.7%
Dhrystone for configuration A with a direct-mapped data cache, 0% for a
configuration with 4-way caches). The board pair Arty A7-35 / Atum A3
Nano confirms this for the final VexiiRiscv configuration: the same
cycle counts with DDR3 behind the MIG and with SDR SDRAM at the CPU
clock (see RESULTS.md).

## Simulation and its calibration

The VexiiRiscv design-space exploration
(`cores/vexiiriscv/design-space.md`) used
Verilator with the SoC testbench of the VexiiRiscv repository: the core
netlist with C++ models of the peripherals and a DDR model with a fixed
latency of 20 cycles, images preloaded, 20 000 Dhrystone runs and 10
CoreMark iterations. It was calibrated against board runs of two
configurations: the starting point of the exploration (A: 1-way caches,
no branch prediction) and the final configuration (E2):

| Configuration | Benchmark | Simulation | Board | Difference |
|---|---|---|---|---|
| A | Dhrystone DMIPS/MHz | 0.699 | 0.687 | -1.8% |
| A | CoreMark/MHz | 1.702 | 1.701 | -0.1% |
| E2 | Dhrystone DMIPS/MHz | 1.437 | 1.437 | 0.0% |
| E2 | CoreMark/MHz | 2.854 | 2.862 | +0.3% |

The remaining difference of A comes from the real MIG latency (about 24
cycles with refresh) and the 4 DDR transactions per Dhrystone run of A;
E2 has none in the loop. Simulation results are used for relative
comparisons of configurations only; reported scores are board results.

## Resources and timing

Utilization and timing come from the routed design checkpoint of the
final design of each SoC repository (`tools/util_report.tcl` or an
equivalent report): whole design, and the CPU cell in context
(hierarchical report). For VexiiRiscv this is the final design described
above, with the same core netlist as the measured bitstream. Out-of-context numbers of
the core alone (same part, same clock constraint, Default directives) are
given separately and are not directly comparable to in-context numbers
(cross-boundary optimisation, different packing). Vivado 2024.2,
`xc7a35ticsg324-1L`.

Atum A3 Nano: Quartus Prime Pro 26.3, `A3CZ135BB18AE7S`, default
compiler settings; fitter utilization per hierarchy and the stored
Timing Analyzer report (all corners) of the measured design, in
`data/resources_quartus.csv`. Quartus counts ALMs and ALUTs, not 6-input
LUTs; the units are explained in RESULTS.md ("Resources on two FPGA
families") and are not compared with Vivado LUTs. The `core-in-context`
scope is the whole SocGen netlist (core, CLINT, PLIC, bus bridges) as on
the Arty A7-35; `core-entity-in-context` is the VexiiRiscv entity alone.
WNS of the core: worst setup path starting or ending in the core, Fmax
`1/(T - WNS)`. The out-of-context run compiles the SocGen netlist alone
with virtual pins and the same 7.5 ns clock.

## Adding a board or a core

1. Bring up a SoC with a boot ROM that loads an image into cached RAM at
   0x80000000 and starts it in M-mode (the frame format of
   `tools/uart_load.py` is the simplest; any loader that preserves the
   image works).
2. Add `boards/<board>/README.md` (FPGA, memory, clocks) and
   `boards/<board>/<core>/{platform.h,platform.mk}` (see
   [boards/README.md](boards/README.md)): UART, cycle CSRs, exact CPU
   clock, run lengths for >= 10 s.
3. `make -C bench PLATFORM=<board>/<core>`; `make check-isa` must pass
   (use only the common ISA subset, or add a platform flag for a larger
   one and say so in the results).
4. Measure with `tools/bench_run.py` (add the platform name and clock to
   `HZ` there) or an equivalent procedure with the same checks (the Atum
   A3 Nano uses an adapted copy with its own reset, see
   [boards/atum-a3-nano](boards/atum-a3-nano/README.md)): 3 runs of
   the standard images, cycle spread < 1%, host stopwatch within +-2%.
5. Record the core configuration and source SHA in `cores/<core>/`, the
   runs in `data/board_runs.csv`, resources and timing of the routed
   design in `data/resources.csv` (Vivado) or a file with the units of the
   vendor tool (`data/resources_quartus.csv`), and update `CONFIGURATIONS.md` and
   `RESULTS.md`.
