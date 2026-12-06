# Data

Final results of the cores in [../RESULTS.md](../RESULTS.md):

| File | Contents |
|---|---|
| `board_runs.csv`, `board_runs.json` | every board run: board, core, configuration, design (SoC repository), date, benchmark, variant, run number, cycles, iterations, clock (Hz), seconds, result (Dhrystones/s or CoreMark), DMIPS, DMIPS/MHz, CoreMark/MHz, validity flags, host stopwatch (s) and its deviation from the board time (%), compiler flags |
| `summary.csv` | one row per board and core: standard and informative results |
| `resources.csv` | Vivado utilization and timing (Arty A7-35): whole design, CPU in context, CPU out of context (LUT, LUTRAM, FF, RAMB36, RAMB18, BRAM tiles, DSP, WNS, WHS) |
| `resources_quartus.csv` | Quartus utilization and timing (Atum A3 Nano): whole design, SocGen netlist and VexiiRiscv entity in context and out of context, main peripherals (ALM, ALUT, FF, I/O FF, MLAB bits, ALMs used as MLAB, M20K, block memory bits, DSP, WNS, WHS, Fmax) |
| `sim_calibration.csv` | simulation versus board for two VexiiRiscv configurations (method check, see METHODOLOGY.md) |

VexiiRiscv design-space exploration
([../cores/vexiiriscv/design-space.md](../cores/vexiiriscv/design-space.md)),
which led to the final configuration (`E2` there):

| File | Contents |
|---|---|
| `vexiiriscv-design-space.csv` | out-of-context resources and timing, simulated cycles and scores per configuration |
| `vexiiriscv-design-space-bus-counters.csv` | simulated cache refills and write-backs per Dhrystone run (configurations A, B, C, E2) |

The `design` column names the SoC repository whose final state the row
describes. VexiiRiscv: the benchmark runs were made on a bitstream with
the same core netlist as the final design of vexiiriscv-arty-linux;
`resources.csv` gives the final routed design and the CPU cell in it
(hierarchical utilization report of that design). The out-of-context row
of VexiiRiscv comes from the design-space exploration (same core
options, register file mapped to block RAM in that run, see section 7 of
the exploration).

Atum A3 Nano: the benchmark runs and `resources_quartus.csv` come from
the same bitstream of vexiiriscv-atum-linux. Quartus units are kept in a file of
their own because they are not 6-input LUTs: `alm` is the ALM count
needed (the "logic utilization" of Quartus), `alut` the combinational
ALUTs, `mlab_alm` the ALMs used as memory, `m20k` the 20 Kb block RAMs;
see "Resources on two FPGA families" in RESULTS.md. Scopes:
`core-in-context` is the SocGen netlist (core, CLINT, PLIC, bus
bridges), as `core-in-context` of the Arty A7-35 rows in `resources.csv`;
`core-entity-in-context` the VexiiRiscv entity alone. `cpu_hz` is the
clock of the timing constraint (7.5 ns), `board_runs.csv` gives the
`CPU_HZ` of the platform (rounded to a multiple of 8, see
METHODOLOGY.md).

Host stopwatch (`host_secs`, `host_dev_pct` in `board_runs.csv`): all
rows use the receive times of the marker lines. The Arty A7-35 rows were
recomputed with this method from the original console logs; in the
earlier release of this repository they were biased by about -0.33 to
-0.41% (late start marker, see METHODOLOGY.md). Cycle counts and scores
are unchanged.

Empty fields: not measured. LUT counts in `resources.csv` are total LUTs
(logic + memory) from `report_utilization`, except where the note says
slice LUTs. Simulation cycles are for 20 000 Dhrystone runs and 10
CoreMark iterations, including start-up and printing (see the
exploration for the per-run values).
