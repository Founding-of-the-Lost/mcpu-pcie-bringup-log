# v33: MCPU at 40 MHz, PHY clocks kept at 50

**Date:** 2026, Nov 16-23. **Original location:** project folder `pcie-c11-gen1-x1-v33` and WSL build folder `/opt/mcpu-pcie-c11-v33` (source archive).

## Goal
Same idea as v32, done right.

## What changed
Dedicated MMCM for the MCPU domain at 40 MHz; OOB clock, lock-detect clock, start-up flops and observers stay on 50 MHz.

## Outcome
L0 on the first receiver detect. Replays byte-identical (e.g. primary 1599 commands, 0 mismatched, 2 UART-only skipped).

## Key evidence
[files/ORIGINAL-README.md](files/ORIGINAL-README.md).

## Lesson
The first fully correct C11-over-PCIe build.

## Files here
`files/` holds 16 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CLOCK-DOMAINS.json` | 1 |
| `ORIGINAL-README.md` | 1 |
| `PREPARATION.json` | 1 |
| `asm/` | 1 |
| `assemble33.sh` | 1 |
| `audit33.sh` | 1 |
| `b33f.json` | 1 |
| `b33r.json` | 1 |
| `board.xdc` | 1 |
| `clocks.py` | 1 |
| `impl33.sh` | 1 |
| `patch32.py` | 1 |
| `patch33.py` | 1 |
| `prepare_mcpu33.py` | 1 |
| `program-v33.tcl` | 1 |
| `routes/` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
