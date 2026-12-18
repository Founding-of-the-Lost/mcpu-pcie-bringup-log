# v18: Self-test on the PCIe lane, neighbour reference

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-selftest-v18` and WSL build folder `/opt/mcpu-gtx-selftest-v18` (source archive).

## Goal
Run the passing test on GTX_X0Y3 (PCIe lane 0) using the oscillator in the quad above.

## What changed
Reference via GTNORTHREFCLK0 (selector 011).

## Outcome
CPLL never locked. The direction was wrong: from the quad above it is GTSOUTHREFCLK0 (101).

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Files here
`files/` holds 19 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-V18.json` | 1 |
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
