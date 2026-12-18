# v21: CPLL lost flags

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-selftest-v21` and WSL build folder `/opt/mcpu-gtx-selftest-v21` (source archive).

## Goal
Ask the PLL what it sees.

## What changed
CPLLREFCLKLOST / CPLLFBCLKLOST exposed, with a proper 50 MHz lock-detect clock.

## Outcome
CPLLREFCLKLOST=1: the reference is active at its buffer but the PLL does not see it. A selection problem.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Lesson
The PLL's own status flags located the fault faster than any fabric counter.

## Files here
`files/` holds 24 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-V21.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `build/` | 2 |
| `load-volatile.tcl` | 1 |
| `restore-v16.tcl` | 1 |
| `rtl/` | 3 |
| `run-and-restore.ps1` | 1 |
| `tests/` | 3 |
| `tools/` | 10 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
