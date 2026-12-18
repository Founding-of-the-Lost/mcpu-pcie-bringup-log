# v7: Integer MMCM settings

**Date:** 2026, Oct 31. **Original location:** project folder `pcie-mmcm-integer-v7` and WSL build folder `/opt/mcpu-pcie-mmcm-integer-v7` (source archive).

## Goal
Rule out the fractional MMCM setting as the reason the MMCM never locked.

## What changed
Equivalent integer 10/8 MMCM (five parameters); routing and all other FASM unchanged.

## Outcome
After a warm restart: CPLLLOCK=1, MMCM still unlocked, LTSSM 0x08 (Polling.Compliance) for the first time instead of Detect. No device.

## Key evidence
[files/hardware/post-restart-20261031/REPORT.md](files/hardware/post-restart-20261031/REPORT.md).

## Lesson
LTSSM moved from Detect to Polling: the PHY was now talking, but not training. The integer MMCM stayed in all later builds.

## Files here
`files/` holds 21 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `REPORT.md` | 1 |
| `artifacts/` | 2 |
| `hardware/` | 15 |
| `qualified-assembly/` | 1 |
| `tools/` | 2 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
