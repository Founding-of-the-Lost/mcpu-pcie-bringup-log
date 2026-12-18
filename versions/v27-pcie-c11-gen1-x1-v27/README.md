# v27, v27g: Full C11 rebuilt with the whole recipe

**Date:** 2026, Nov 13. **Original location:** project folder `pcie-c11-gen1-x1-v27` and WSL build folder `/opt/mcpu-pcie-c11-v27` (source archive).

## Goal
A clean build of the full C11 design with every known fix.

## What changed
`prepare_mcpu.py` (start-up flops on 50 MHz, integer MMCM, GTREFCLK1 + selector 010, JTAG observers transplanted) then `assemble27.sh` (selector FASM, IBUFDS normalize, input delays, fast boot). `constcheck.py`: all 294 GTX and 773 PCIE_2_1 constant inputs match the netlist. v27g ties TRNTCFGGNT to 1.

## Outcome
L0 after flash, and again after a restart, but Windows showed no device (both v27 and v27g).

## Key evidence
[files/ORIGINAL-README.md](files/ORIGINAL-README.md), [files/recorder/](files/recorder/).

## Lesson
L0 is not enumeration. The fault had moved up a layer.

## Files here
`files/` holds 34 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CLOCK-DOMAINS.json` | 1 |
| `ORIGINAL-README.md` | 1 |
| `PREPARATION.json` | 1 |
| `asm/` | 1 |
| `board.xdc` | 1 |
| `build27g.sh` | 1 |
| `clocks.py` | 1 |
| `delaygap.py` | 1 |
| `findpin.py` | 1 |
| `pcieinputs.py` | 1 |
| `program-v27g.tcl` | 1 |
| `recorder/` | 3 |
| `replay-sim/` | 6 |
| `routes/` | 1 |
| `tools/` | 9 |
| `v27_CLOCK-DOMAINS.json` | 1 |
| `v27_IBUF-NORMALIZE.json` | 1 |
| `v27_PREPARATION.json` | 1 |
| `v27_timing.json` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
