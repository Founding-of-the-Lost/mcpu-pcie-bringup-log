# v8: Sticky start-up history observer

**Date:** 2026, Nov 1-3. **Original location:** project folder `pcie-history-v8` and WSL build folder `/opt/mcpu-pcie-history-v8` (source archive).

## Goal
Record what happens during host start-up, not only after it.

## What changed
256-bit USER2 history: ever-high/ever-low flags, first-lock timestamps, last clock progress, previous LTSSM.

## Outcome
After a warm restart: MMCM and CPLL did lock; the input clock then stopped about 4.6 s later; RX never active; LTSSM 0x08 (previous 0x06).

## Key evidence
[files/REPORT.md](files/REPORT.md), [files/research/20261103/REPORT.md](files/research/20261103/REPORT.md).

## Lesson
The host clock runs for about 4.6 s and then stops. That pattern repeated in every warm-restart test until v26.

## Files here
`files/` holds 39 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `artifacts/` | 3 |
| `attempts/` | 4 |
| `check-after-restart-readonly.ps1` | 1 |
| `hardware/` | 7 |
| `load-history.tcl` | 1 |
| `research/` | 1 |
| `routes/` | 6 |
| `rtl/` | 1 |
| `tests/` | 4 |
| `tools/` | 9 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
