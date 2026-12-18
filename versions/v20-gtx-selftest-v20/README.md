# v20: Reference monitor

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-selftest-v20` and WSL build folder `/opt/mcpu-gtx-selftest-v20` (source archive).

## Goal
Check the generated test reference is really there.

## What changed
Fabric monitor on the generated reference.

## Outcome
Reference measured near 100 MHz on chip; CPLL still did not lock.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Files here
`files/` holds 24 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-V20.json` | 1 |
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
