# v17 r2: Self-test round 2

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-selftest-v17-r2` and WSL build folder `/opt/mcpu-gtx-selftest-v17-r2` (source archive).

## Goal
Fix the TX clock selection for buffered TX (TXOUT/TXOUTCLKPMA per UG476).

## What changed
TX_XCLK_SEL / TXOUTCLKSEL corrected.

## Outcome
Still zero forced errors. Inconclusive.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Files here
`files/` holds 19 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-V17.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `build.ys` | 1 |
| `build/` | 1 |
| `load-volatile.tcl` | 1 |
| `restore-v16.tcl` | 1 |
| `rtl/` | 2 |
| `run-and-restore.ps1` | 1 |
| `tests/` | 2 |
| `tools/` | 7 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
