# v11 control: OOB observer positive control

**Date:** 2026, Nov 3. **Original location:** project folder `mcpu-pcie-oob-control-v11` and WSL build folder `/opt/mcpu-pcie-oob-control-v11` (source archive).

## Goal
Calibrate the v11 observer.

## What changed
Observer input on the known 50 MHz clock.

## Outcome
12/12 valid packets at 50,000 counts per ms.

## Key evidence
[files/POSITIVE-CONTROL.json](files/POSITIVE-CONTROL.json).

## Lesson
Each new observer got its own positive control from here on.

## Files here
`files/` holds 24 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `POSITIVE-CONTROL.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `artifacts/` | 2 |
| `load-oob-control.tcl` | 1 |
| `routes/` | 3 |
| `rtl/` | 1 |
| `tests/` | 2 |
| `tools/` | 13 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
