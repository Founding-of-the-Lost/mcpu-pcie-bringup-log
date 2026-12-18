# v30: REGCLKB connected: enumerated

**Date:** 2026, Nov 15-16. **Original location:** project folder `pcie-c11-gen1-x1-v30` and WSL build folder `/opt/mcpu-pcie-c11-v30` (source archive).

## Goal
Fix the buffer RAM clock.

## What changed
REGCLKB = CLKBWRCLK on the 8 RAMs.

## Outcome
**Enumerated** as PCI\VEN_10EE&DEV_7021, Gen1 x1. BAR words arrive byte-reversed (handled by the host). Primary replay 1597/1597 identical; counter 1161/1281 and context 149/1089 differed only in evaluation counters. Gate-level sim of the same netlist matched all 1281, so the cause was physical timing on the engine path.

## Key evidence
[evidence/06-v30-enumerated-first-replays.md](../../evidence/06-v30-enumerated-first-replays.md).

## Lesson
Use gate-level simulation to split logic bugs from timing bugs.

## Files here
`files/` holds 28 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CLOCK-DOMAINS.json` | 1 |
| `ORIGINAL-README.md` | 1 |
| `PREPARATION.json` | 1 |
| `asm/` | 1 |
| `assemble30.sh` | 1 |
| `audit30.sh` | 1 |
| `b30x.json` | 1 |
| `board.xdc` | 1 |
| `clknode.py` | 1 |
| `clocks.py` | 1 |
| `control-a-preliminary/` | 4 |
| `decode-v29.py` | 1 |
| `gate-level-sim/` | 2 |
| `hardware-pcie/` | 6 |
| `impl30.sh` | 1 |
| `patch30.py` | 1 |
| `prepare_mcpu30.py` | 1 |
| `program-v30.tcl` | 1 |
| `routes/` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
