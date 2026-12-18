# v19 control: Newer-tool regression control

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-newtool-control` and WSL build folder `/opt/mcpu-gtx-newtool-control` (source archive).

## Goal
Check the patched tool does not break the known-good test.

## What changed
v17 r4 rebuilt with the patched tool.

## Outcome
Pass, same as the old tool.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Files here
`files/` holds 20 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-NEWTOOL-CONTROL.json` | 1 |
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
