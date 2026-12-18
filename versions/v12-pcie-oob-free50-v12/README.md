# v12: OOB clock from the board 50 MHz

**Date:** 2026, Nov 3. **Original location:** project folder `pcie-oob-free50-v12` and WSL build folder `/opt/mcpu-pcie-oob-free50-v12` (source archive).

## Goal
Feed the GTX OOB clock from the board 50 MHz clock (a mode the AMD wrapper documents) instead of the divided PIPE clock.

## What changed
One native input changed.

## Outcome
OOB clock measured 50,000 counts per ms. Warm restart: same failure (MMCM lock 4.60 s, RX idle never low, LTSSM 0x08). No device.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Lesson
A missing OOB clock was not the cause.

## Files here
`files/` holds 47 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-FREE50.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `artifacts/` | 4 |
| `auto-read-on-login.ps1` | 1 |
| `check-after-restart-readonly.ps1` | 1 |
| `finalize-repair-report.py` | 1 |
| `hardware/` | 5 |
| `load-free50.tcl` | 1 |
| `oob-post-restart-20261103-192317-boot.json` | 1 |
| `oob-post-restart-20261103-192317-frequency.json` | 1 |
| `oob-post-restart-20261103-192317-oob.json` | 1 |
| `oob-post-restart-20261103-192317-pnp.json` | 1 |
| `oob-post-restart-20261103-192349-boot.json` | 1 |
| `oob-post-restart-20261103-192349-frequency.json` | 1 |
| `oob-post-restart-20261103-192349-oob.json` | 1 |
| `oob-post-restart-20261103-192349-pnp.json` | 1 |
| `oob-post-restart-20261103-192740-boot.json` | 1 |
| `oob-post-restart-20261103-192740-frequency.json` | 1 |
| `oob-post-restart-20261103-192740-oob.json` | 1 |
| `oob-post-restart-20261103-192740-pnp.json` | 1 |
| `routes/` | 3 |
| `rtl/` | 1 |
| `tests/` | 2 |
| `tools/` | 13 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
