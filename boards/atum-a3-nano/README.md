# Terasic Atum A3 Nano

| Item | Value |
|---|---|
| FPGA | Altera Agilex 3 `A3CZ135BB18AE7S`: 45 800 ALM; Quartus Prime Pro 26.3 |
| Memory | 64 MB SDR SDRAM ISSI IS42VM32160G-6, 32-bit, 1.8 V, own SDR SDRAM controller `sdr_ctrl` of vexiiriscv-atum-linux (Avalon-MM slave behind the Platform Designer interconnect, pin registers in the I/O cells), CAS latency 3 |
| Clocking | 50 MHz board clock `CLOCK0_50` -> IOPLL: 50 * 8 / 3 = 133.33 MHz for the CPU, the buses, the SDRAM controller and the peripherals (one clock domain); a second IOPLL output of the same frequency, phase shifted, drives the SDRAM clock pin |
| Configuration flash | QSPI flash of the SDM, read by the SoC through the SDM mailbox (not used by the benchmarks) |
| Console | USB-Blaster III (FT2232H) channel B (`/dev/ttyUSB1` or `/dev/serial/by-id/...-if01-port0`), 921600 bd (divisor 9: 925926 bd actual) |

## SoCs and platforms

| Platform | Core | CPU clock | Memory path | Console | Repository |
|---|---|---|---|---|---|
| `atum` ([vexiiriscv/](vexiiriscv/)) | VexiiRiscv | 133.33 MHz = SDRAM controller clock | AXI4 32-bit from the core, Platform Designer interconnect (Avalon) to the SDRAM controller `sdr_ctrl`, same clock | `altera_16550_uart` @ 0x9200_0000 (registers from +0, 4 bytes apart) | [vexiiriscv-atum-linux](https://github.com/warikap/vexiiriscv-atum-linux) |

The SoC has an on-chip boot ROM at 0x0 that loads images over the UART
(frame format of `tools/uart_load.py`) and SDRAM at 0x8000_0000 (cached).
After a reset the ROM tests 1 MiB of SDRAM at 0x8000_0000 and then waits
for an image. The benchmarks are loaded with SW[0] = 0 (no boot from the
flash).

Differences from the Arty A7-35 relevant for the measurement:
- **Clock.** The IOPLL gives 133 333 333.3 Hz; the HAL needs `CPU_HZ` to
  be a multiple of 8 (benchmark tick = cycles / 8), so the platform uses
  133 333 336 Hz (+2e-8, far below the tolerance of the board
  oscillator). The scores use this value.
- **Reset.** Opening the serial port does not reset this board. Before
  every run the boot ROM gets the command `r` (soft reset of the SoC:
  CPU, caches, SDRAM controller, UART), so every run starts from the same
  reset with a fresh load. A benchmark that has finished waits in `wfi`
  and no longer answers on the UART; the FPGA is then configured again
  over JTAG before the `r`.
- **Memory.** SDR SDRAM at the CPU clock instead of DDR3 behind the MIG;
  the benchmark loops do not miss in the L1 caches, so this does not
  change the cycle counts (see [../../RESULTS.md](../../RESULTS.md)).

The board runs used an adapted copy of `tools/bench_run.py` (in
`sw/bench` of vexiiriscv-atum-linux) with this reset sequence and console and the
same checks.

Each platform directory holds the HAL description used by `bench/`:
- `platform.h`: name printed in the results, UART type and base address,
  cycle counter CSRs;
- `platform.mk`: CPU clock in Hz, default run lengths, loader options.
