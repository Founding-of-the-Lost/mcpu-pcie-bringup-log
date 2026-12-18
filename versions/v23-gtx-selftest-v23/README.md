# v23: Selector constants preserved (101)

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-selftest-v23` and WSL build folder `/opt/mcpu-gtx-selftest-v23` (source archive).

## Goal
Same fix, south reference.

## What changed
Selector 101 preserved.

## Outcome
CPLL still did not lock. (Internal-test clock paths remained unsolved; the work moved back to PCIe.)

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Files here
`files/` holds 20 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-V23.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `build/` | 2 |
| `load-volatile.tcl` | 1 |
| `restore-v16.tcl` | 1 |
| `rtl/` | 2 |
| `run-and-restore.ps1` | 1 |
| `tests/` | 2 |
| `tools/` | 8 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
