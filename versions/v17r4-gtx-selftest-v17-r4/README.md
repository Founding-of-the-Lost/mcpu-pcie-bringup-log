# v17 r4: Self-test round 4: pass

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-selftest-v17-r4` and WSL build folder `/opt/mcpu-gtx-selftest-v17-r4` (source archive).

## Goal
Remove the clean-window errors.

## What changed
User clock from the native TXOUTCLKPMA instead of a separate 50 MHz-derived 125 MHz clock.

## Outcome
**Pass** on three separate loads: zero clean errors, injected errors seen. An internal PCS loopback, not the serial link.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Lesson
Clock the user side from the transceiver's own clock.

## Files here
`files/` holds 23 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-V17.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `THREE-LOAD-RESULTS.json` | 1 |
| `build.ys` | 1 |
| `build/` | 1 |
| `load-volatile.tcl` | 1 |
| `restore-v16.tcl` | 1 |
| `rtl/` | 2 |
| `run-and-restore.ps1` | 1 |
| `tests/` | 2 |
| `tools/` | 7 |
| `trial-1/` | 1 |
| `trial-2/` | 1 |
| `trial-3/` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
