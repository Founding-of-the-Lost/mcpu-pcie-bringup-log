# v17 r3: Self-test round 3

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-selftest-v17-r3` and WSL build folder `/opt/mcpu-gtx-selftest-v17-r3` (source archive).

## Goal
Make the error-injection path visible.

## What changed
Error-injection fix.

## Outcome
Injected errors now counted, but the clean windows had errors too (38,303 of 8,388,608 cycles). Fail.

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
