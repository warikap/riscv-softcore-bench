# biRISC-V

[biRISC-V](https://github.com/ultraembedded/biriscv) (Ultra-Embedded,
Apache-2.0), a superscalar-capable in-order RV32IM core, used in a Linux
SoC on the Arty A7-35: [biriscv-arty-linux](https://github.com/warikap/biriscv-arty-linux).

| Item | Value |
|---|---|
| Upstream | `https://github.com/ultraembedded/biriscv` at `6af9c4be5a0807d368eaad5e49af52322e31d073` (v0.8.1) |
| Local patch | `0001-timer-compare-ge.patch` (timer interrupt when the counter reaches or passes `mtimecmp`); no effect on the benchmarks |
| ISA | RV32IM + Zicsr, S and U modes, MMU; no A, C, F, D |
| Clock on the Arty A7-35 | 40.625 MHz (MIG `ui_addn_clk_0` = `ui_clk` / 2, synchronous to `ui_clk`) |
| Bitstream measured | the final bitstream of biriscv-arty-linux |

## Configuration

Parameters of the `biriscv_axi` IP wrapper as set in the block design;
the rest are the upstream defaults.

| Parameter | Value | Meaning |
|---|---|---|
| `SUPPORT_SUPER` | 1 | supervisor mode |
| `SUPPORT_MMU` | 1 | MMU |
| `SUPPORT_MULDIV` | 1 | M extension: 2-stage multiplier, serial divider (32 cycles) |
| `SUPPORT_DUAL_ISSUE` | **0** | single issue (dual issue does not fit the timing / LUT budget of this SoC) |
| `SUPPORT_BRANCH_PREDICTION` | 1 | BTB 32 entries, BHT 512 entries (bimodal, `GSHARE_ENABLE=0`), RAS 8 entries |
| `SUPPORT_LOAD_BYPASS` | 1 | load result bypass |
| `SUPPORT_MUL_BYPASS` | 1 | multiplier result bypass |
| `SUPPORT_REGFILE_XILINX` | 1 | register file in Xilinx distributed RAM primitives |
| `EXTRA_DECODE_STAGE` | 0 | |
| `MEM_CACHE_ADDR_MIN/MAX` | 0x8000_0000 / 0x8FFF_FFFF | cached region (DDR) |
| `RESET_VECTOR` | 0x0000_0000 | boot ROM |
| I$ | 16 KiB, 2-way, 256 lines x 32 B per way | `icache.v` |
| D$ | 16 KiB, 2-way, 256 lines x 32 B per way, write-back | `dcache_core.v` |
| Cycle counter | CSR 0xC00 (low), 0xC81 (high); `mcycle` reads 0 | see `boards/arty-a7-35/biriscv/platform.h` |

Resources and timing of the final routed design: 17 701 LUT, 13 778 FF,
18 BRAM tiles (16 RAMB36 + 4 RAMB18), 4 DSP, WNS +0.525 ns, WHS
+0.036 ns; core in context in
[../../data/resources.csv](../../data/resources.csv).
