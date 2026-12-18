# v9b: Corrected link-only design

**Date:** 2026, Nov 3. **Original location:** project folder `pcie-minimal-link-v9b` and WSL build folder `/opt/mcpu-pcie-minimal-link-v9b` (source archive).

## Goal
Same as v9, but keep every original constant TRN input.

## What changed
Only eight dynamic application inputs tied; FASM delta from v9 is exactly two routes.

## Outcome
Warm restart: same as v8 (locks, clock stops after about 4.6 s, RX idle, LTSSM 0x08). No device.

## Key evidence
[files/hardware/warm-restart-20261103/REPORT.md](files/hardware/warm-restart-20261103/REPORT.md).

## Lesson
The MCPU logic was not the cause.

## Files here
`files/` holds 28 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `SECOND-LOOK-PHYSICAL.json` | 1 |
| `artifacts/` | 2 |
| `check-after-restart-readonly.ps1` | 1 |
| `hardware/` | 5 |
| `history-post-restart-20261103-013922-boot.json` | 1 |
| `history-post-restart-20261103-013922-pnp.json` | 1 |
| `history-post-restart-20261103-013922.json` | 1 |
| `load-minimal.tcl` | 1 |
| `routes/` | 3 |
| `tests/` | 1 |
| `tools/` | 9 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
