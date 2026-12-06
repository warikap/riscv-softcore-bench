# Results

Boards: Digilent Arty A7-35 (Artix-7, Vivado) and Terasic Atum A3 Nano
(Agilex 3, Quartus Prime Pro). Method: [METHODOLOGY.md](METHODOLOGY.md).
Cores: [CONFIGURATIONS.md](CONFIGURATIONS.md), each in the final state of
its SoC repository. Raw data: [data/board_runs.csv](data/board_runs.csv)
(every run), [data/summary.csv](data/summary.csv),
[data/resources.csv](data/resources.csv) (Vivado),
[data/resources_quartus.csv](data/resources_quartus.csv) (Quartus).

## Board results

Standard variants: Dhrystone 2.1 `-O2 -fno-inline`, CoreMark `-O2`, both
`-march=rv32im_zicsr -mabi=ilp32`, GCC 13.2; 3 runs each (median shown;
the runs differ by at most 0.052%). The same binary code runs on both
VexiiRiscv platforms (only the platform constants differ, see
METHODOLOGY.md).

| | **VexiiRiscv**, Arty A7-35 | biRISC-V, Arty A7-35 | **VexiiRiscv**, Atum A3 Nano |
|---|---|---|---|
| SoC repository | [vexiiriscv-arty-linux](https://github.com/warikap/vexiiriscv-arty-linux) | [biriscv-arty-linux](https://github.com/warikap/biriscv-arty-linux) | [vexiiriscv-atum-linux](https://github.com/warikap/vexiiriscv-atum-linux) |
| FPGA | Artix-7 `xc7a35ticsg324-1L` | Artix-7 `xc7a35ticsg324-1L` | Agilex 3 `A3CZ135BB18AE7S` |
| Memory | DDR3L, MIG, AXI4 | DDR3L, MIG, AXI4 | SDR SDRAM, own controller `sdr_ctrl` |
| CPU clock | 81.25 MHz | 40.625 MHz | 133.33 MHz |
| Dhrystone runs, cycles per run | 3 000 000, 396.0 | 1 500 000, 407.8 | 5 000 000, 396.0 |
| **DMIPS** | **116.78** | 56.70 | **191.63** |
| **DMIPS/MHz** | **1.437** | 1.396 | **1.437** |
| CoreMark iterations | 3000 | 1500 | 5000 |
| **CoreMark** | **232.53** | 111.33 | **381.66** |
| **CoreMark/MHz** | **2.862** | 2.741 | **2.862** |
| CoreMark crcfinal | 0xcc42 | 0x25b5 (1500 it.) | 0xbd59 (5000 it.) |
| Host stopwatch vs board (Dhrystone / CoreMark) (1) | 0.00% / -0.02 to +0.04% | -0.02 to -0.01% / -0.01% | -0.02% / -0.03% |
| Core in context (2) | 4 777 LUT, 8 BRAM tiles | 9 951 LUT, 9 BRAM tiles | 6 794 ALUT, 5 822 ALM, 26 M20K |
| **DMIPS per 1000 core LUT** (Atum: per 1000 ALUT, not comparable) | **24.4** | 5.7 | 28.2 |
| **CoreMark per 1000 core LUT** (Atum: per 1000 ALUT, not comparable) | **48.7** | 11.2 | 56.2 |
| Design LUT / FF / BRAM tiles / DSP (Atum: ALUT, ALM / FF / M20K / DSP) | 12 400 / 11 690 / 21 / 4 | 17 701 / 13 778 / 18 / 4 | 10 192, 8 139 / 13 579 / 45 / 2 |
| Design WNS / WHS | +0.327 / +0.026 ns | +0.525 / +0.036 ns | +0.134 / +0.019 ns (worst CPU path +0.307 ns) |

(1) From the receive times of the marker lines. The Arty A7-35 values
were recomputed from the original console logs; the earlier release of
this repository showed values biased by about -0.4% (late start marker,
see METHODOLOGY.md). Cycle counts and scores are unchanged.

(2) Vivado LUTs (6-input) and Quartus ALUTs/ALMs are different units, see
"Resources on two FPGA families" below; compare LUT with LUT and ALUT with
ALUT only.

Informative variants (one run each):

| Variant | VexiiRiscv, Arty A7-35 | biRISC-V, Arty A7-35 | VexiiRiscv, Atum A3 Nano |
|---|---|---|---|
| `dhrystone_inline` (`-O2`, not rule compliant), DMIPS/MHz | 1.669 (+16.1%) | 1.635 (+17%) | 1.669 (+16.1%) |
| `dhrystone_o3` (`-O3 -fno-inline`), DMIPS/MHz | 1.441 | 1.445 | 1.441 |
| `coremark_o3` (`-O3`), CoreMark/MHz | 3.011 | 2.924 | 3.012 |

All runs: `valid=1 time_ok=1`, Dhrystone final values correct, CoreMark
validated with the expected CRCs, no traps. CoreMark `crcfinal` depends
on the iteration count; the seed, list, matrix and state CRCs are the
same on every platform.

The SoCs differ in their peripherals (the Arty VexiiRiscv design has
Ethernet, QSPI and GPIO; the biRISC-V design QSPI and GPIO; the Atum
design GPIO and the SDM mailbox for the configuration flash, no
Ethernet), so the design totals are for context only; compare the core
rows.

## Same core on two boards: Arty A7-35 and Atum A3 Nano

The Atum A3 Nano SoC uses the VexiiRiscv configuration of the Arty A7-35
(`E2`, same SocGen options except the memory map and the PLIC gateway
type, see [CONFIGURATIONS.md](CONFIGURATIONS.md)) with a completely
different memory system: 32-bit SDR SDRAM behind its own SDR SDRAM
controller `sdr_ctrl` of vexiiriscv-atum-linux (AXI4 32-bit from the core, Platform
Designer interconnect (Avalon) to the controller), which runs at the CPU
clock, instead of DDR3L behind the MIG.

| Cycles | Arty A7-35, 81.25 MHz | Atum A3 Nano, 133.33 MHz |
|---|---|---|
| Dhrystone per run: `-O2 -fno-inline` / inline / `-O3 -fno-inline` | 396.0 / 341.0 / 395.0 | 396.0 / 341.0 / 395.0 |
| CoreMark per iteration: `-O2` / `-O3` | 349 412.6 / 332 162.1 | 349 353.8 / 332 008.1 |
| Spread of the 3 runs: Dhrystone / CoreMark | 1.6e-5% / 0.052% | 4.0e-7% / 1.5e-6% |

- **Per MHz the results are equal.** Dhrystone needs the same number of
  cycles per run to better than 0.001 cycles (below 1e-6 relative) in
  all three variants; CoreMark differs by 0.017% (`-O3`: 0.046%). The
  benchmark loops run from the L1 caches without misses, so the memory
  system does not
  enter the result; the small CoreMark difference and the 0.052% spread
  on the Arty are a few rare memory accesses per iteration (about 60 of
  349 000 cycles), which are cheaper and deterministic with the SDR
  SDRAM at the CPU clock.
- **Absolute results scale with the clock:** 133.33 / 81.25 = 1.641, and
  DMIPS (191.63 / 116.78) and CoreMark (381.66 / 232.53) grow by 1.641.

### Resources on two FPGA families

Vivado reports 6-input LUTs of the Artix-7; Quartus reports ALMs and
ALUTs of the Agilex 3. An ALM holds two adaptive LUTs (one function of up
to 6 inputs, or two smaller ones sharing inputs, up to 8 inputs in
total) and four registers, so roughly 1 ALM ~ 2 ALUT, and an ALUT is not
a 6-input LUT either (different fracturing and packing). The ALUT count
is the closest quantity to a LUT count; it is given together with the
ALM count (the "logic utilization" of Quartus), and per-LUT ratios are
not compared across the families. Memory blocks differ as well: an
Artix-7 BRAM tile has 36 Kb, an Agilex M20K 20 Kb; the asynchronous-read
register file is in LUTRAM on the Artix-7 and in MLABs on the Agilex 3.

| VexiiRiscv E2 (`data/resources*.csv`) | Arty A7-35, Vivado 2024.2 | Atum A3 Nano, Quartus Prime Pro 26.3 |
|---|---|---|
| SocGen netlist in context (core + CLINT + PLIC + bridges) | 4 777 LUT, 4 574 FF, 8 BRAM tiles, 4 DSP | 6 794 ALUT (5 822 ALM), 9 530 FF, 26 M20K, 2 DSP |
| VexiiRiscv entity only, in context | - | 5 928 ALUT (5 128 ALM), 7 816 FF |
| SocGen netlist out of context | 5 408 LUT (4 834 slice LUT), 4 616 FF | 7 147 ALUT (6 060 ALM), 9 652 FF |
| Worst path from or to the core, in context | +0.903 ns at 12.308 ns | +0.307 ns at 7.5 ns (139 MHz) |
| Out-of-context WNS | +1.131 ns at 12.308 ns | +0.809 ns at 7.5 ns (149 MHz) |
| Whole design | 12 400 LUT, WNS +0.327 ns | 10 192 ALUT (8 139 ALM, 18% of the device), WNS +0.134 ns |

The worst path of the Atum design is an SDRAM input path (I/O timing
of the read data against the SDRAM clock pin, +0.134 ns), not a CPU
path. The worst path from or to the core has +0.307 ns at 7.5 ns, so the
core itself would close at about 139 MHz in this design; the 133.33 MHz
system clock of that SoC is set by the SDRAM interface, which shares the
clock.

## VexiiRiscv design-space exploration

The VexiiRiscv configuration was chosen by an exploration of the SocGen
options in simulation (Verilator, DDR latency 20 cycles, calibrated
against the board within 2%) and out-of-context implementation, starting
from a minimal configuration A (1-way 4 KiB L1 caches, no branch
prediction). Details, every configuration and the option files:
[cores/vexiiriscv/design-space.md](cores/vexiiriscv/design-space.md),
[data/vexiiriscv-design-space.csv](data/vexiiriscv-design-space.csv).
Effect of each option, relative to the configuration in parentheses:

| Option | Dhrystone | CoreMark | Core slice LUT / BRAM tiles | Out-of-context WNS | In the final configuration |
|---|---|---|---|---|---|
| BTB + gshare + RAS | +52% (A->P) | +47% | +221 / +2 | -0.9 ns | yes |
| 2-way L1 instead of 1-way | +12.7% (A->B, 4 ways) | +0.6% | about +165 / +3 (2 ways) | 2 ways better than 4 | yes (2 ways) |
| asynchronous register file | +8.3% (A->R) | +8.6% | -22 / 0 | +0.5 ns | yes |
| LSU bypass (with the register file option) | +2.7% (C->D) | +1.1% | about 0 | about 0 | yes |
| late ALU | +8.9% (D->E) | +11.5% | +470 / 0 | about +0.2 ns, but 14-16 logic levels | yes |
| relaxed BTB | -5% (C->Cr), -13% (E->Er) | -7%, -10% | about 0 | +1.86 ns without the late ALU, none with it | no |
| dual issue | +28.6% (E->F) | +24.8% | +2 684 / 0 | -0.146 ns: fails at 81.25 MHz | no |
| refill/write-back x2, store buffer, prefetch, radix-4 divider | +1.0% (E->G) | 0% | +354 / +3.5 | about 0 | no |
| `--div-ipc` | 0 | 0 | 0 | 0 | no (no effect with the default divider) |

The final configuration is `E2` of the exploration: 1.437 DMIPS/MHz and
2.854 CoreMark/MHz in simulation, 4 834 slice LUT and an out-of-context
WNS of +1.131 ns.

## Conclusions

- **Per MHz, VexiiRiscv and biRISC-V are on par** (+3% Dhrystone, +4%
  CoreMark for VexiiRiscv), but VexiiRiscv closes timing at twice the
  clock in the same SoC structure, so it delivers 2.06x the DMIPS and 2.09x
  the CoreMark of biRISC-V with half the core LUTs: about 4x the
  performance per LUT.
- **The same VexiiRiscv core gives the same result per MHz on two
  boards** with different FPGA families and memory systems (Atum A3 Nano:
  1.437 DMIPS/MHz, 2.862 CoreMark/MHz, as on the Arty A7-35); the Agilex 3
  design runs it at 133.33 MHz, which gives 1.641x the absolute DMIPS and
  CoreMark of the Arty A7-35 (191.6 DMIPS, 381.7 CoreMark).
- **Both cores have no cache misses in the benchmark loops**: 2-way L1
  caches remove the conflict misses that a direct-mapped data cache has
  between the Dhrystone globals and the stack (seen in the exploration),
  so `dhrystone_inline` gains the expected 16-17% on both cores.
- **Branch prediction is the largest single factor** for VexiiRiscv
  (+52% Dhrystone in the exploration): without a BTB every taken branch,
  call and return costs 7-8 cycles.
- **Dual issue does not fit the clock.** It would add 25-29% IPC to
  VexiiRiscv (1.848 DMIPS/MHz, 3.563 CoreMark/MHz in simulation) but
  misses timing by 0.146 ns at 81.25 MHz out of context, before the rest
  of the SoC is added; the worst CPU path of the final design has +0.903 ns
  of margin (-1L speed grade). Running the core at a lower clock than the
  DDR interface would also double the cost of every cache miss in CPU
  cycles (see the clock section of METHODOLOGY.md).
- **Memory is not the limit** once the conflicts are gone: lowering the
  simulated DDR latency from 20 to 2 cycles changes nothing for a 4-way
  configuration with branch prediction, and the memory system options
  (more refill slots, store buffer, prefetch) give at most 1%.
- **Simulation is a good predictor** here: a fixed-latency DDR model
  matched the board within 0.3% for the final VexiiRiscv configuration
  (within 2% for configuration A).
- A register file option that passed RTL simulation failed on the board:
  Vivado implemented the asynchronous-read register file as a block RAM
  with an absorbed address register (Synth 8-6430), returning stale data
  on a same-cycle read/write. It must be kept in distributed RAM; see
  section 7 of the exploration.

Linux workloads (boot time, network throughput) of the VexiiRiscv SoC are
in RESULTS.md of [vexiiriscv-arty-linux](https://github.com/warikap/vexiiriscv-arty-linux); they are not compared here, because
the SoCs differ in peripherals and software images.
