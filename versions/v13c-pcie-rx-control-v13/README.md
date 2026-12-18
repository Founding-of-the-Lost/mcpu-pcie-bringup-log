# v13 control: Counter positive control

**Date:** 2026, Nov 4. **Original location:** project folder `pcie-rx-control-v13` and WSL build folder `/opt/mcpu-pcie-rx-control-v13` (source archive).

## Goal
Calibrate the v13 counters.

## What changed
Counters on the known 50 MHz clock.

## Outcome
50,000 counts per ms. Note: this bypassed the real ODIV2 buffer, so it could not catch the buffer defect.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Lesson
Positive controls must include the part under suspicion.

## Files here
`files/` holds 40 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `artifacts/` | 3 |
| `check-after-restart-readonly.ps1` | 1 |
| `load-volatile.tcl` | 1 |
| `routes/` | 9 |
| `rtl/` | 1 |
| `tests/` | 7 |
| `tools/` | 16 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
