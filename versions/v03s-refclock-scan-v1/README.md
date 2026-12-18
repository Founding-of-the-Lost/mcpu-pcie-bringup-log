# side quest: Scan all four MGT reference inputs

**Date:** 2026, Oct 30. **Original location:** project folder `refclock-scan-v1` and WSL build folder `/opt/mcpu-refclock-scan-v1` (source archive).

## Goal
Find out whether any reference clock arrives on any of the four MGT reference pairs.

## What changed
Input-only design with counters on all four reference pairs (direct and divided outputs).

## Outcome
All four counters read zero. ASPM was already off. Same blind-buffer defect as v3, found later.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Lesson
Two instruments that share one hidden defect agree with each other and are both wrong.

## Files here
`files/` holds 26 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `REPORT.md` | 1 |
| `build/` | 4 |
| `final-source/` | 13 |
| `hardware/` | 8 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
