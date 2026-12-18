# v20 A/B: Channel reference-enable bits

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-selftest-v20-ref-enable` and WSL build folder `/opt/mcpu-gtx-selftest-v20-ref-enable` (source archive).

## Goal
Test two channel reference-enable bits.

## What changed
Two bits changed.

## Outcome
No change.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Files here
`files/` holds 23 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-REFENABLE.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `build-controlled-variant.py` | 1 |
| `load-volatile.tcl` | 1 |
| `restore-v16.tcl` | 1 |
| `rtl/` | 3 |
| `run-and-restore.ps1` | 1 |
| `tests/` | 3 |
| `tools/` | 10 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
