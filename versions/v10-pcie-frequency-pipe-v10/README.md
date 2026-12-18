# v10: Frequency observer

**Date:** 2026, Nov 3. **Original location:** project folder `pcie-frequency-pipe-v10` and WSL build folder `/opt/mcpu-pcie-frequency-pipe-v10` (source archive).

## Goal
Check that the reference and PIPE clocks run at the right rates.

## What changed
512-bit observer measuring counts per millisecond on the MMCM input and the PIPE clock.

## Outcome
Warm restart: 4,650 windows at about 100 / 125 MHz, one MMCM lock of 4.65 s, then nothing. RX never active, LTSSM 0x08.

## Key evidence
[files/REPORT.md](files/REPORT.md), [files/hardware/warm-restart-20261103/REPORT.md](files/hardware/warm-restart-20261103/REPORT.md).

## Lesson
Clock rates were right while they ran.

## Files here
`files/` holds 34 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `artifacts/` | 2 |
| `check-after-restart-readonly.ps1` | 1 |
| `frequency-post-restart-20261103-022625-boot.json` | 1 |
| `frequency-post-restart-20261103-022625-pnp.json` | 1 |
| `frequency-post-restart-20261103-022625.json` | 1 |
| `hardware/` | 5 |
| `load-frequency.tcl` | 1 |
| `research/` | 1 |
| `routes/` | 3 |
| `rtl/` | 2 |
| `tests/` | 5 |
| `tools/` | 9 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
