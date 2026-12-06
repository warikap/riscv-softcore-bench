# VexiiRiscv design-space exploration

Exploration of the VexiiRiscv SocGen options on the Arty A7-35 SoC of
[vexiiriscv-arty-linux](https://github.com/warikap/vexiiriscv-arty-linux) that led to its final core configuration. Starting
point: configuration A (1-way 4 KiB L1 caches, no branch prediction, a
synchronous register file), VexiiRiscv
`235753e24f2d960e49a0852205bae1400bf22c19` with the PLIC edge gateway
patch of vexiiriscv-arty-linux. The chosen configuration **E2** (now the final
configuration, [gen.args](gen.args)) reaches **1.437 DMIPS/MHz and 2.854
CoreMark/MHz** in simulation (about 2.06x A for Dhrystone, 1.68x for
CoreMark, 3-4% above biRISC-V per MHz) for +808 slice LUTs, +5 BRAM tiles
and an out-of-context WNS of +1.131 ns at 81.25 MHz. On the board it gives
1.437 DMIPS/MHz and 2.862 CoreMark/MHz, see
[../../RESULTS.md](../../RESULTS.md).

The option sets are in [configs/](configs/) (gen.args of A with the
options of each configuration appended) and the numbers in
[../../data/vexiiriscv-design-space.csv](../../data/vexiiriscv-design-space.csv).

## 1. Method

| Item | Description |
|---|---|
| Generation | SocGen with the full `gen.args` of A plus the options of the configuration. scopt reads the options in order, so a later value wins. Configuration A reproduces the netlist of the starting point byte for byte. |
| Out of context | Synthesis and implementation of the `vexii_axi` wrapper alone on `xc7a35ticsg324-1L`, clock 12.308 ns (81.25 MHz), Default directives; parsed `Slice LUTs`, LUT cells, FF, BRAM, DSP, WNS. A gives the same result as the timing gate of the SoC build (WNS +2.792 ns, 4515 LUT cells). |
| Simulation | Verilator with the SoC testbench of vexiiriscv-arty-linux (`hw/sim/tb/tb_soc.cpp`, unchanged): a stub ROM jumps to 0x8000_0000, the image is preloaded into the DDR model, DDR latency 20 cycles (`+mem_lat=20`), fast UART (`+tx_cycles=1`). The benchmark images are those of `bench/`, built with `DHRY_RUNS=20000` and `CM_ITERATIONS=10` and the same flags as on the board. The results are for relative comparisons only (CoreMark runs < 10 s, so it is not "valid"). |
| Bus counters | A copy of the testbench with AR/AW counters per mBus ID: ID 0 = I$ refill, ID 3 = D$ refill, ID 2 = D$ write-back. Two run lengths (20000 and 10000); their difference removes initialisation and printing. |

Calibration of A against the board: the simulation needs 16 281 131
cycles for 20 000 Dhrystone runs; minus 1 131 cycles of overhead this is
**814.0 cycles per run, 0.699 DMIPS/MHz**. A board build of A gives 828.8 cycles per
run, 0.687 DMIPS/MHz (-1.8%). CoreMark: 1.702 in simulation, 1.701 on the
board. The model with a latency of 20 cycles therefore reproduces the
board within about 2%. The real MIG has a slightly higher latency (about
24 cycles, refresh), and A makes 4 DDR transactions per Dhrystone run.

## 2. Configurations and results

Options are appended to `gen.args`. "4w" means `--fetch-l1-ways=4
--lsu-l1-ways=4` (16 KiB I$ and 16 KiB D$), "2w" the same with 2 ways
(8 KiB + 8 KiB). "pred" = `--with-btb --with-gshare --with-ras`.

| Conf. | Options (added) | Slice LUT | LUT cells | FF | BRAM tiles | DSP | WNS @81.25 [ns] | Fmax OOC [MHz] | Dhry cycles (20k) | DMIPS/MHz | CM cycles (10 it.) | CM/MHz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **A** (start) | - | 4 026 | 4 515 | 3 923 | 4 | 4 | +2.792 | 105.1 | 16 281 131 | 0.699 | 5 874 405 | 1.702 |
| R | `--regfile-async` | 4 004 | 4 508 | 3 822 | 4 | 4 | +3.289 | 110.9 | 15 041 123 | 0.757 | 5 407 559 | 1.849 |
| P | pred | 4 247 | 4 724 | 4 261 | 6 | 4 | +1.873 | 95.8 | 10 701 653 | 1.064 | 3 987 533 | 2.508 |
| B | 4w | 4 498 | 4 974 | 4 246 | 13 | 4 | +1.621 | 93.6 | 14 440 791 | 0.788 | 5 838 589 | 1.713 |
| C | 4w + pred | 4 701 | 5 165 | 4 584 | 15 | 4 | +0.859 | 87.3 | 8 861 235 | 1.285 | 3 949 743 | 2.532 |
| Cr | C + `--relaxed-btb` | 4 678 | 5 141 | 4 587 | 15 | 4 | +2.718 | 104.3 | 9 321 193 | 1.221 | 4 261 065 | 2.347 |
| D | C + `--regfile-async --with-lsu-bypass --div-ipc` | 4 669 | 5 145 | 4 536 | 15 | 4 | +0.809 | 87.0 | 8 621 170 | 1.320 | 3 906 549 | 2.560 |
| E | D + `--with-late-alu` | 5 139 | 5 659 | 4 824 | 15 | 4 | +1.014 | 88.5 | 7 921 183 | 1.437 | 3 504 111 | 2.854 |
| **E2** | E with 2w (without `--div-ipc`) | **4 834** | 5 408 | 4 616 | **9** | 4 | **+1.131** | 89.5 | 7 921 394 | **1.437** | 3 504 221 | **2.854** |
| Er | E + `--relaxed-btb` | 5 111 | 5 655 | 4 827 | 15 | 4 | +0.915 | 87.8 | 9 081 102 | 1.253 | 3 877 082 | 2.579 |
| Er2 | Er with 2w | 4 791 | 5 307 | 4 619 | 9 | 4 | +1.272 | 90.6 | 9 081 285 | 1.253 | 3 877 114 | 2.579 |
| G | E + `--div-radix=4 --lsu-l1-refill-count=2 --lsu-l1-writeback-count=2 --lsu-l1-store-buffer-slots=2 --lsu-l1-store-buffer-ops=32 --fetch-l1-refill-count=2 --fetch-l1-hardware-prefetch=nl` | 5 493 | 6 286 | 5 215 | 18.5 | 4 | +1.021 | 88.6 | 7 840 963 | 1.452 (1) | 3 502 849 | 2.855 (1) |
| Gr | G + `--relaxed-btb` | 5 425 | 6 171 | 5 218 | 18.5 | 4 | +1.077 | 89.0 | 9 000 882 | 1.265 (1) | 3 875 788 | 2.580 (1) |
| F | E + `--dual-issue` | 7 823 | 8 352 | 6 432 | 15 | 4 | **-0.146** | 80.3 | 6 161 267 | 1.848 | 2 806 873 | 3.563 |
| F2 | E2 + `--dual-issue` | ~7 500 (2) | - | - | ~9 | 4 | < 0 (2) | - | 6 161 528 | 1.847 | 2 807 024 | 3.562 |

(1) The testbench flags a violation of its rule "mBus IDs use only bits
[1:0]" (ID 0x6). The benchmark results are correct, see section 6.
(2) F2 was not implemented out of context. Estimate: F - (E - E2) =
7 823 - 305 slice LUTs. The critical path of F (`decode_ctrls_1 ...
INSTRUCTION` -> `integer_RS2_lane1`, 11 levels) does not depend on the
caches, so the WNS stays negative.

Critical paths (out of context, prefix `u_core/vexiis_0_logic_core/`
omitted):

| Conf. | Worst path |
|---|---|
| A | `execute_ctrl4 LsuL1 WAYS_HITS` -> `MulPlugin mul_VALUES` (load bypass -> DSP), 7 levels |
| B | `WAYS_HITS[2]` -> `RegFile asMem_ram_reg_2/DIBDI` (4 ways: larger hit multiplexer) |
| C, D | `BtbPlugin_logic_mem_reg` (BRAM) -> address of `FetchL1Plugin banks` (prediction in the same cycle as the I$ read) |
| Cr | `Fetch_WORD_PC` -> `FetchL1 WAYS_HIT` (BTB path removed) |
| E, Er, E2, Er2, G | `late0 SrcPlugin SRC1/SRC2` or `SrcStageables_REVERT` -> register file write / GShare address / fetch TLB (late ALU, 14-16 levels) |
| F | `decode_ctrls_1 Decode_INSTRUCTION` -> `integer_RS2_lane1` (dual issue hazards) |

## 3. Effect of each option (simulation, latency 20)

The change is in DMIPS/MHz / CoreMark/MHz relative to the base
configuration given in parentheses.

| Option | Dhrystone | CoreMark | Cost slice LUT / BRAM | Effect on WNS | Recommendation |
|---|---|---|---|---|---|
| **BTB + gshare + RAS** (`--with-btb --with-gshare --with-ras`) | +52% (A->P), +63% (B->C) | +47% (A->P), +48% (B->C) | +221 / +2 (P), +203 / +2 (C) | -0.9 to -0.8 ns (BTB -> I$ address) | **Yes**, the main factor. Without a BTB every taken branch, call and return costs 7-8 cycles. |
| `--relaxed-btb` | -5% (C->Cr), -13% (E->Er) | -7% (C->Cr), -10% (E->Er) | about 0 | +1.86 ns in C; no effect with the late ALU (Er +0.915 vs E +1.014) | No together with the late ALU; only a fallback without it. |
| **2-way L1** (`--fetch-l1-ways=2 --lsu-l1-ways=2`) | +12.7% (A->B for 4 ways; E2 = E and Er2 = Er, so 2 ways give the same as 4) | +0.6% | 4w: +472 / +9; 2w: about +165 / +3 (E2 vs E: -305 LUT, -6 BRAM) | 4w -1.2 ns (A->B); 2w better than 4w (E2 +1.13 vs E +1.01) | **Yes, 2 ways.** 4 ways add nothing in the benchmarks. A larger cache may help Linux (not measured here). |
| `--regfile-async` | +8.3% (A->R) | +8.6% (A->R) | -22 / 0 (register file in LUTRAM, one stage less) | +0.5 ns (A->R) | **Yes** (one stage less: smaller branch and load-use penalties). |
| `--with-lsu-bypass` (+ `--regfile-async` in C->D) | +2.7% together (C->D) | +1.1% together | about 0 | about 0 (-0.05 ns) | Yes (cheap). |
| `--div-ipc` | 0 | 0 | 0 | 0 | **No effect**: with the default `divImpl` (VexiiRiscv `DivRadix`) its `area` parameter is ignored (`Param.scala`, `DivPlugin`). |
| **`--with-late-alu`** (forces `allow-bypass-from=0` and `store-rs2-late`) | +8.9% (D->E) | +11.5% (D->E) | +470 / 0 | about +0.2 ns (the critical path moves from the BTB to the late ALU, 14-16 levels, WNS about +1.0-1.1) | Yes, but it is the main timing risk of the set. |
| `--dual-issue` (`--decoders 2 --lanes 2`) | +28.6% (E->F) | +24.8% | +2 684 / 0 | **WNS -0.146 ns** (Fmax 80.3 MHz) | No at 81.25 MHz on -1L; would need separate timing work. |
| Refill/write-back x2, store buffer 2x32, I$ prefetch `nl`, `--fetch-l1-refill-count=2`, `--div-radix=4` | +1.0% (E->G) | 0.0% | +354 / +3.5 | about 0 | **No** (no gain, new mBus IDs, more BRAM). |
| `--lsu-l1-mem-data-width-min` / `--fetch-l1-mem-data-width-min` = 64 | not measured | | | | No: the mBus is forced to 32 bits (`toAxi4.up.forceDataWidth(litedramWidth)`, `Soc.scala`), so a wider L1 only adds a 64->32 adapter. The MIG AXI port is 32 bits. |
| Memory latency (`mem_lat` 20 -> 2) | A: +4.7%, C: 0% | A: +0.3%, C: 0% | - | - | The core is **not** limited by DDR latency or bandwidth. |
| RVC (`--with-rvc`) | not measured (benchmarks and Linux are rv32im/rv32ima) | | | | Out of scope (ISA change of the whole software). |

## 4. Why inlining did not help on configuration A

On the board build of A, `dhrystone_inline` ran in exactly the same
number of cycles as `dhrystone` (2 486 401 263 vs 2 486 401 283-319),
although the code differs, while biRISC-V gains 15%. mBus counters per
Dhrystone run:

| Image | Conf. | Cycles/run | D$ refills | D$ write-backs | I$ refills |
|---|---|---|---|---|---|
| rebuilt `dhrystone` | A | 814.0 | 2.0 | 2.0 | 0 |
| rebuilt `dhrystone_inline` | A | 708.0 | 2.0 | 2.0 | 0 |
| **board image** `dhrystone.bin` (run count patched to 20k/10k) | A | 814.0 | 2.0 | 2.0 | 0 |
| **board image** `dhrystone_inline.bin` (same) | A | **800.0** | **4.0** | **4.0** | 0 |
| rebuilt `dhrystone` / `_inline` | B, C | - | 0 | 0 | 0 |
| rebuilt `dhrystone` / `_inline` | E2 | 396.0 / 341.0 (-14%, biRISC-V -15%) | 0 | 0 | 0 |

The board images were changed in two words only (`lui`/`addi` of the
`DHRY_RUNS` constant), so their data layout is the one of the board.

- The 4 KiB direct-mapped D$ with 64 B lines has conflicts between the
  Dhrystone globals (`Ptr_Glob`, `Next_Ptr_Glob`, `Arr_*_Glob`) and the
  stack. Their number depends on the data layout. In the board inline
  image the addresses are shifted by 0x18 B and the conflicts double (4
  refills + 4 write-backs per run instead of 2 + 2). These stalls eat the
  gain of the shorter code (814 -> 800 cycles at latency 20). With the
  slightly higher latency of the real MIG (about +4 cycles per transaction
  x 4 more transactions) the result is 828.8 cycles per run, the same as
  without inlining. The equality on the board is a coincidence, fully
  explained.
- The cause is the **D$ associativity** (conflicts), not the refill width,
  number of slots, store buffer or bus width. Two ways already remove
  every miss in the Dhrystone and CoreMark loops (B, C, E2: 0 refills and
  write-backs per run); the memory options of G give <= 1%.
- At latency 20 the two conflicts (refill + write-back) cost about 92 of
  814 cycles (11%). The rest of the biRISC-V advantage (408 cycles per run)
  comes from branch prediction and the shorter pipeline.

## 5. Comparison with biRISC-V and the A35 budget

| | biRISC-V (board) | Vexii A (sim) | **Vexii E2 (sim)** | Vexii E (sim) | Vexii F (sim) |
|---|---|---|---|---|---|
| DMIPS/MHz | 1.396 | 0.699 | **1.437** | 1.437 | 1.848 |
| CoreMark/MHz | 2.741 | 1.702 | **2.854** | 2.854 | 3.563 |
| CPU clock | 40.625 MHz | 81.25 MHz | 81.25 | 81.25 | (no timing closure) |
| DMIPS | 56.7 | 56.8 | **116.8** | 116.8 | - |
| CoreMark | 111.3 | 138.3 | **231.9** | 231.9 | - |
| Core LUT | 9 951 (in context) | 4 026 (OOC) | **4 834** | 5 139 | 7 823 |
| I$ / D$ | 16 KiB 2w / 16 KiB 2w, 32 B lines | 4 KiB 1w / 4 KiB 1w, 64 B lines | 8 KiB 2w / 8 KiB 2w | 16 KiB 4w x2 | 16 KiB 4w x2 |
| Branch prediction | BTB 32, BHT 512 (bimodal), RAS 8 | none (static not-taken) | BTB 512 sets, gshare 4 KiB, RAS 4 | same | same |
| Multiply / divide | 2 stages / serial 32 cycles | DSP, result in write-back / radix 2 (about 32 cycles) | same | | |

The per-MHz advantage of biRISC-V over A came from (1) branch prediction
(BTB/BHT/RAS), disabled in A; (2) 2-way 16 KiB caches (no D$ conflicts);
(3) a DDR latency in CPU cycles that is half as large, because the
biRISC-V core runs at `ui_clk / 2`. With (1) and (2) enabled and a
shorter pipeline (asynchronous register file, late ALU) E2 is at the
biRISC-V level per MHz (+3% / +4%) at twice the clock and half the LUTs.

Whole design budget (design with A: 11 589 LUT, 17 BRAM tiles;
difference = core slice LUTs relative to A):

| Conf. | Delta LUT | Design LUT (est.) | % of 20 800 | BRAM (est.) / 50 | LUT headroom |
|---|---|---|---|---|---|
| A | 0 | 11 589 | 55.7% | 17 | 44% |
| **E2** | +808 | **12 397** | **59.6%** | **22** | 40% |
| Er2 | +765 | 12 354 | 59.4% | 22 | 41% |
| Cr | +652 | 12 241 | 58.9% | 28 | 41% |
| E | +1 113 | 12 702 | 61.1% | 28 | 39% |
| G | +1 467 | 13 056 | 62.8% | 31.5 | 37% |
| F | +3 797 | 15 386 | 74.0% | 28 | 26% (but WNS < 0) |

The final design with E2 has 12 400 LUT and 21 BRAM tiles: the estimate
holds (one BRAM tile less, because the register file is in LUTRAM, see
section 7).

## 6. Recommendation

**E2** (adopted as the final configuration), i.e. in `gen.args` (instead of `--fetch-l1-ways=1
--lsu-l1-ways=1`):

```
--fetch-l1-ways=2
--lsu-l1-ways=2
--with-btb
--with-gshare
--with-ras
--regfile-async
--with-lsu-bypass
--with-late-alu
```

(`--allow-bypass-from=0` and `--relaxed-branch` stay; `--with-late-alu`
forces bypass 0 anyway.)

- Simulation: 1.437 DMIPS/MHz (x2.06), 2.854 CoreMark/MHz (x1.68).
- Core: 4 834 slice LUT (+808), 4 616 FF, 9 BRAM tiles (+5), 4 DSP.
- Timing: out-of-context WNS +1.131 ns (Fmax 89.5 MHz). The critical path
  is late ALU -> register file / GShare, 14-16 levels.
- mBus IDs in simulation: only 0/2/3 as before, so the wrapper (4-bit ID)
  and the testbench rule are unchanged.

**Alternative with more timing margin: Cr with 2 ways**
(`--fetch-l1-ways=2 --lsu-l1-ways=2 --with-btb --with-gshare --with-ras
--relaxed-btb`, optionally + `--regfile-async --with-lsu-bypass`).
Measured Cr (4 ways): WNS +2.718 ns, 1.221 DMIPS/MHz (x1.75), 2.347
CoreMark/MHz (x1.38), +652 LUT.

**Not recommended:** dual issue (WNS < 0 at 81.25 MHz), `--relaxed-btb`
with the late ALU (-10 to -13% without a timing gain), the refill /
write-back / store buffer / prefetch / radix-4 options (<= 1%, and new mBus
ID 0x6 breaks the "ID only [1:0]" assumption of the wrapper and the
testbench), `--div-ipc` (no effect), a wider L1 memory port (the mBus is
32 bits anyway).

## 7. Implementation on the board

- The first build of E2 as generated did not boot: the boot ROM looped
  printing `misa=`. Vivado mapped the asynchronous-read register file
  (`--regfile-async`, blackbox `Ram_1w_1ra`) to a RAMB18 and absorbed the
  read address register into it (Synth 8-6430). On a read/write collision
  of the same register in one cycle the BRAM returns stale data, while the
  RTL returns the new value; the Verilator simulation of the RTL passed.
  The out-of-context numbers of E2 in section 2 contain this mapping (2
  RAMB18 for the register file, confirmed in its synthesis log); the other
  configurations with `--regfile-async` (R, D, E, Er, Er2, G, Gr, F) most
  likely do too.
- Fix: `(* ram_style = "distributed" *)` on `Ram_1w_1ra` keeps the
  register file in LUTRAM, and the build of vexiiriscv-arty-linux stops on Synth 8-6430
  or a `Ram_1w_1ra` in block RAM. Final design: 12 400 LUT, 21 BRAM
  tiles; core in context 4 777 LUT (286 LUTRAM), 6 RAMB36 + 4 RAMB18;
  worst CPU path +0.903 ns (late ALU -> fetch, 16 levels).
- Board results of E2 match the simulation: Dhrystone identical (1.437),
  CoreMark +0.3% (2.862 vs 2.854); `dhrystone_inline` is 13.9% faster in
  cycles than `dhrystone`, as predicted.

## 8. Limitations

- The IPC gains come from short runs in Verilator (20k Dhrystone runs, 10
  CoreMark iterations) with a fixed-latency DDR model; calibrated against
  the board within 2% for A and E2. Linux workloads (boot, network) were
  measured separately in vexiiriscv-arty-linux (with E2 instead of A: boot 36%
  faster, network +30-36%).
- The WNS values in section 2 are out of context; the full design adds the
  MIG, the interconnect and the peripherals (see section 7 for the final design).
