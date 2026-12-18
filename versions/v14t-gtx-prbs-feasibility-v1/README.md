# side quest: PRBS self-test feasibility

**Date:** 2026, Nov 5. **Original location:** project folder `gtx-prbs-feasibility-v1`.

## Goal
Plan an independent transceiver self-test that does not depend on the host.

## What changed
GT Wizard recipe for a 2.5 Gb/s PRBS profile (recipe only; generated IP not included); RX/TX control identity check; old/new openXC7 writer comparison.

## Outcome
Offline only. Led to the hand-written self-test in v17.

## Key evidence
[files/FEASIBILITY-REPORT.md](files/FEASIBILITY-REPORT.md), [files/SYSTEM-TEST-PLAN.md](files/SYSTEM-TEST-PLAN.md).

## Files here
`files/` holds 6 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `FEASIBILITY-REPORT.md` | 1 |
| `SYSTEM-TEST-PLAN.md` | 1 |
| `generate-prbs-v3.tcl` | 1 |
| `research/` | 3 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
