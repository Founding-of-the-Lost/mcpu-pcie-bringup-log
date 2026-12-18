# v22: Selector constants preserved (111)

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-selftest-v22` and WSL build folder `/opt/mcpu-gtx-selftest-v22` (source archive).

## Goal
The cause was found in the packer: nextpnr `pack_io` treated CPLLREFCLKSEL as a reference-clock input (name contains REFCLK) and dropped its constant ties. Test with a patched packer (revision 3).

## What changed
Selector 111 (GTGREFCLK) preserved.

## Outcome
CPLL still did not lock.

## Key evidence
[tools/nextpnr-packer-patch/SELECTOR-BUG.md](../../tools/nextpnr-packer-patch/SELECTOR-BUG.md).

## Files here
`files/` holds 23 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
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
