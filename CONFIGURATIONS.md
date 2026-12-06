# Configurations

All measured cores side by side, each in the final state of its SoC
repository. Boards: Digilent Arty A7-35 (`xc7a35ticsg324-1L`, see
[boards/arty-a7-35](boards/arty-a7-35/README.md)) and Terasic Atum A3
Nano (Agilex 3 `A3CZ135BB18AE7S`, see
[boards/atum-a3-nano](boards/atum-a3-nano/README.md)).

| | VexiiRiscv, Arty A7-35 | biRISC-V, Arty A7-35 | VexiiRiscv, Atum A3 Nano |
|---|---|---|---|
| SoC repository | [vexiiriscv-arty-linux](https://github.com/warikap/vexiiriscv-arty-linux) | [biriscv-arty-linux](https://github.com/warikap/biriscv-arty-linux) | [vexiiriscv-atum-linux](https://github.com/warikap/vexiiriscv-atum-linux) |
| Source | VexiiRiscv `235753e2` + PLIC edge patch | biRISC-V `6af9c4be` (v0.8.1) + timer patch | VexiiRiscv `235753e2`, unpatched |
| Options | [cores/vexiiriscv/gen.args](cores/vexiiriscv/gen.args) | [cores/biriscv](cores/biriscv/README.md) | [cores/vexiiriscv/gen-atum.args](cores/vexiiriscv/gen-atum.args): the Arty options without `--plic-edge-sources=3`, 64 MiB memory region |
| ISA | RV32IMA Zicsr Zifencei Zicntr, S/U, Sv32 | RV32IM Zicsr, S/U, MMU | RV32IMA Zicsr Zifencei Zicntr, S/U, Sv32 |
| Issue width | 1 | 1 (dual issue disabled) | 1 |
| Register file | asynchronous read, LUTRAM | Xilinx distributed RAM (`SUPPORT_REGFILE_XILINX=1`) | asynchronous read, MLAB |
| Late ALU / bypass | late ALU, LSU bypass, bypass from stage 0 | load and multiplier bypass | as on the Arty A7-35 |
| I$ | 8 KiB, 2-way, 64 B lines | 16 KiB, 2-way, 32 B lines | 8 KiB, 2-way, 64 B lines |
| D$ | 8 KiB, 2-way, 64 B lines, write-back | 16 KiB, 2-way, 32 B lines, write-back | 8 KiB, 2-way, 64 B lines, write-back |
| Branch prediction | BTB (512 sets), gshare (4 KiB), RAS (4) | BTB 32, BHT 512 bimodal, RAS 8 | BTB (512 sets), gshare (4 KiB), RAS (4) |
| Multiplier | DSP, result in write-back | 2 stages | DSP, result in write-back |
| Divider | radix 2, about 32 cycles | serial, 32 cycles | radix 2, about 32 cycles |
| CPU clock | 81.25 MHz (= MIG `ui_clk`) | 40.625 MHz (MIG `ui_addn_clk_0` = `ui_clk` / 2, synchronous) | 133.33 MHz (IOPLL, one clock for CPU, SDRAM controller and peripherals) |
| Memory path | AXI4 32-bit directly to the MIG | I and D AXI4, crossbar, clock converter 1:2, MIG | AXI4 32-bit, Platform Designer interconnect (Avalon), SDR SDRAM controller `sdr_ctrl`, same clock |
| Interrupt controller | CLINT + PLIC in the core IP | timer in the core, one external interrupt input | CLINT + PLIC in the core IP (level gateways only) |
| Console (benchmarks) | AXI UART16550 | AXI UART-Lite | `altera_16550_uart` |
| Core LUT / FF (in context) | 4 777 / 4 574 | 9 951 / 6 301 | 6 794 ALUT (5 822 ALM) / 9 530 (Quartus units) |
| Core BRAM tiles / DSP (in context) | 8 / 4 | 9 / 4 | 26 M20K / 2 DSP blocks |
| Core slice LUT (out of context) | 4 834 | 10 047 (LUT) | 7 147 ALUT (6 060 ALM) |
| Design LUT / FF / BRAM / DSP | 12 400 / 11 690 / 21 / 4 | 17 701 / 13 778 / 18 / 4 | 10 192 ALUT (8 139 ALM) / 13 579 / 45 M20K / 2 |
| Design WNS / WHS | +0.327 / +0.026 ns (worst CPU path +0.903 ns) | +0.525 / +0.036 ns | +0.134 / +0.019 ns (worst path SDRAM input; worst CPU path +0.307 ns) |

The SoCs also differ in their peripherals (the Arty VexiiRiscv design has
Ethernet, QSPI and GPIO; the biRISC-V design QSPI and GPIO; the Atum
design GPIO and the SDM mailbox for the configuration flash), so the
design totals are given for context only; compare the core rows. The
Atum A3 Nano column is in Quartus units (ALUT, ALM, M20K), which are not
comparable with Vivado LUTs and BRAM tiles (see RESULTS.md).

The VexiiRiscv configuration is the result of a design-space exploration
of the SocGen options (configurations A, R, P, B, C, Cr, D, E, E2, Er,
Er2, G, Gr, F, F2; the final one is E2):
[cores/vexiiriscv/design-space.md](cores/vexiiriscv/design-space.md),
option files in [cores/vexiiriscv/configs/](cores/vexiiriscv/configs/).
