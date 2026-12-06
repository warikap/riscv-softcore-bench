/*
 * Benchmark HAL platform: biRISC-V SoC on the Digilent Arty A7-35
 * (repository biriscv-arty-linux). CPU at ui_clk / 2, 40.625 MHz.
 */
#ifndef BENCH_PLATFORM_H
#define BENCH_PLATFORM_H

#define PLATFORM_NAME       "brisv"

/* AXI UART-Lite, fixed baud rate (500000 bd nominal) */
#define HAL_UART_LITE       0x92000000u

/* biRISC-V: 0xC00 = low half of the cycle counter, 0xC81 = upper half of
 * the same counter (incremented when the low half wraps); mcycle (0xB00)
 * reads 0 on this core */
#define HAL_CYCLE_CSR_LO    "0xc00"
#define HAL_CYCLE_CSR_HI    "0xc81"

#endif /* BENCH_PLATFORM_H */
