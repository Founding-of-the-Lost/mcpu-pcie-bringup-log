# v31: Engine constrained at 65 MHz

**Date:** 2026, Nov 16. **Original location:** WSL build folder `/opt/mcpu-pcie-c11-v31` (source archive).

## Goal
Get timing margin on the engine path.

## What changed
Engine clock constrained at 65 MHz (still runs at 50).

## Outcome
Placement did not improve (about 51.3 MHz).

## Key evidence
[files/PREPARATION.json](files/PREPARATION.json), [files/CLOCK-DOMAINS.json](files/CLOCK-DOMAINS.json) (from the WSL source archive; no project note).

## Files here
`files/` holds 5 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CLOCK-DOMAINS.json` | 1 |
| `PREPARATION.json` | 1 |
| `board.xdc` | 1 |
| `clocks.py` | 1 |
| `routes/` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
