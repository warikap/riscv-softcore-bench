# Benchmark platform: biRISC-V on the Arty A7-35 (included by bench/Makefile)
PLATFORM_NAME  := brisv
CPU_HZ         := 40625000
# Run lengths: >= 10 s up to about 2.0 DMIPS/MHz and 3.5 CoreMark/MHz
DHRY_RUNS      ?= 1500000
CM_ITERATIONS  ?= 1500
# The biRISC-V boot ROM has no segment support: load as a single frame
LOAD_FLAGS     := --single
