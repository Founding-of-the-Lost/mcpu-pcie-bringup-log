# v32: Whole MCPU domain at 40 MHz (mistake)

**Date:** 2026, Nov 16. **Original location:** WSL build folder `/opt/mcpu-pcie-c11-v32` (source archive).

## Goal
Slow the MCPU clock domain.

## What changed
Everything on the old 50 MHz net moved to 40 MHz, including the GTX OOB clock and CPLL lock-detect clock.

## Outcome
The link failed to train, with 8b10b decode/disparity errors (as recorded in the v33 note).

## Key evidence
[files/CLOCK-DOMAINS.json](files/CLOCK-DOMAINS.json).

## Lesson
The GTX OOB clock must stay at 50 MHz.

## Files here
`files/` holds 6 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CLOCK-DOMAINS.json` | 1 |
| `PREPARATION.json` | 1 |
| `asm/` | 1 |
| `board.xdc` | 1 |
| `clocks.py` | 1 |
| `routes/` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
