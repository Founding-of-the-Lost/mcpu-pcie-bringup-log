# v19: Fabric test reference (GTGREFCLK)

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-selftest-v19` and WSL build folder `/opt/mcpu-gtx-selftest-v19` (source archive).

## Goal
Feed the CPLL from a fabric clock through GTGREFCLK.

## What changed
Patched nextpnr packer (revision 1/2, see `../../tools/nextpnr-packer-patch/`) so a BUFG may drive GTGREFCLK.

## Outcome
CPLL did not lock.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Files here
`files/` holds 28 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-V19.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `artifacts/` | 2 |
| `build-patched-tool/` | 5 |
| `build.ys` | 1 |
| `load-volatile.tcl` | 1 |
| `qualified-route-source/` | 2 |
| `restore-v16.tcl` | 1 |
| `rtl/` | 2 |
| `run-and-restore.ps1` | 1 |
| `tests/` | 2 |
| `tools/` | 8 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
