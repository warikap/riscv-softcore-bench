# VexiiRiscv

[VexiiRiscv](https://github.com/SpinalHDL/VexiiRiscv) (SpinalHDL, MIT),
generated to Verilog with `vexiiriscv.soc.litex.SocGen` (CLINT and PLIC
inside, AXI4 memory bus, AXI4-Lite peripheral bus) and packaged as a
Vivado IP core in [vexiiriscv-arty-linux](https://github.com/warikap/vexiiriscv-arty-linux) (`hw/ip/vexii/`) and as a
Platform Designer component in [vexiiriscv-atum-linux](https://github.com/warikap/vexiiriscv-atum-linux) (`hw/ip/vexii/`).

| Item | Value |
|---|---|
| Upstream | `https://github.com/SpinalHDL/VexiiRiscv.git` at `235753e24f2d960e49a0852205bae1400bf22c19` |
| Local patch | `0001-plic-edge-sources.patch` of vexiiriscv-arty-linux (rising edge PLIC gateway for source 3, `--plic-edge-sources=3`); no effect on the CPU pipeline |
| Generator | JDK 21, sbt, `runMain vexiiriscv.soc.litex.SocGen <gen.args> --netlist-name=VexiiArty` |
| ISA | RV32IMA + Zicsr + Zifencei + Zicntr, S and U modes, MMU Sv32; no C, F, D |
| Clock on the Arty A7-35 | 81.25 MHz (MIG `ui_clk`, the whole SoC in one domain) |

Netlists of the measured SoCs:

| Board | Netlist | sha256 | Options | Patch | Clock |
|---|---|---|---|---|---|
| Arty A7-35 | `VexiiArty.v` | `1ab74768...` | [gen.args](gen.args) | PLIC edge sources | 81.25 MHz |
| Atum A3 Nano | `VexiiAtum.v` | `887cae4004832ed9769db4afceb770a4557c13fd935e6490dbf628f766320e06` | [gen-atum.args](gen-atum.args) | none (level gateways only) | 133.33 MHz (IOPLL, the whole SoC in one domain) |

Both use VexiiRiscv `235753e2` and the same core options (configuration
`E2`); `gen-atum.args` differs only in the PLIC option and the size of
the cacheable memory region (64 MiB SDR SDRAM). The asynchronous-read
register file is in MLABs on the Agilex 3 (`hw/ip/vexii/src/vexii_rams.v`
of vexiiriscv-atum-linux).

## Files

- [gen.args](gen.args): the final configuration, used in the final design
  of vexiiriscv-arty-linux and in the benchmarks: 2-way 8 KiB L1 caches with 64 B
  lines, BTB + gshare + RAS, asynchronous register file, LSU bypass, late
  ALU (configuration `E2` of the design-space exploration).
- [gen-atum.args](gen-atum.args): the options of the Atum A3 Nano SoC
  (same configuration, see above).
- [design-space.md](design-space.md): the design-space exploration that
  led to the final configuration (method, resources, timing, simulated
  DMIPS/MHz and CoreMark/MHz per configuration, effect of each option,
  cache conflicts of a direct-mapped data cache, implementation notes).
- [configs/](configs/): every configuration of the exploration (A, R, P,
  B, C, Cr, D, E, E2, Er, Er2, G, Gr, F, F2) as a complete options file:
  the gen.args of the starting configuration A (1-way 4 KiB caches, no
  branch prediction) with the options of the configuration appended
  (SocGen takes the last value of an option). `configs/E2.args` is
  functionally the same as `gen.args`.

To build another configuration, copy its file to `hw/ip/vexii/gen.args` of
vexiiriscv-arty-linux and run `make -C hw/ip/vexii fetch gen ip`, then the Vivado
build. Configurations with `--regfile-async` need the register file in
distributed RAM (handled by `hw/ip/vexii/src/vexii_rams.v` there, see
section 7 of the exploration).
