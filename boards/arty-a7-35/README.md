# Digilent Arty A7-35

| Item | Value |
|---|---|
| FPGA | Xilinx Artix-7 `xc7a35ticsg324-1L` (speed grade -1L): 20 800 LUT, 41 600 FF, 50 BRAM tiles (36 Kb), 90 DSP |
| Memory | 256 MB DDR3L (MT41K128M16JT-125), 16-bit, MIG 7-series, AXI4 32-bit user interface |
| MIG clocking | 100 MHz board clock -> clocking wizard -> 200 MHz MIG system clock; DDR3 at 325 MHz (650 MT/s), 4:1 PHY ratio, `ui_clk` = 81.25 MHz |
| Configuration flash | 16 MB Spansion S25FL128S (QSPI) |
| Console | FT2232 interface 1 (`/dev/ttyUSB1` or `/dev/serial/by-id/...-if01-port0`), 500000 bd |
| Ethernet | 10/100 TI DP83848J PHY (MII) |

## SoCs and platforms

| Platform | Core | CPU clock | Memory path | Console | Repository |
|---|---|---|---|---|---|
| `vexii` ([vexiiriscv/](vexiiriscv/)) | VexiiRiscv | 81.25 MHz = `ui_clk` | AXI4 directly to the MIG, same clock | AXI UART16550 @ 0x9200_1000 | [vexiiriscv-arty-linux](https://github.com/warikap/vexiiriscv-arty-linux) |
| `brisv` ([biriscv/](biriscv/)) | biRISC-V | 40.625 MHz = MIG `ui_addn_clk_0` (`ui_clk` / 2, synchronous) | I and D AXI4 ports, crossbar, AXI clock converter (synchronous 1:2) to the MIG | AXI UART-Lite @ 0x9200_0000 | [biriscv-arty-linux](https://github.com/warikap/biriscv-arty-linux) |

Both SoCs have a BRAM boot ROM at 0x0 that loads images over the UART
(same frame format, `tools/uart_load.py`) and DDR at 0x8000_0000 (cached).
The benchmarks are loaded with sw[0] = 0 (no QSPI boot).

Because the DDR runs at the same `ui_clk` in both designs, a DDR access
costs the biRISC-V core about half as many CPU cycles as the VexiiRiscv
core; see [../../METHODOLOGY.md](../../METHODOLOGY.md).

Each platform directory holds the HAL description used by `bench/`:
- `platform.h`: name printed in the results, UART type and base address,
  cycle counter CSRs;
- `platform.mk`: CPU clock in Hz, default run lengths, loader options.
