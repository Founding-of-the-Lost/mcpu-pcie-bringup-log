# v6: Probe the MMCM input (TXOUTCLK)

**Date:** 2026, Oct 31. **Original location:** project folder `pcie-txout-probe-v6` and WSL build folder `/opt/mcpu-pcie-txout-probe-v6` (source archive).

## Goal
See whether the GTX TXOUTCLK reaches the MMCM.

## What changed
Counter clock moved to the MMCM input (TXOUTCLK via BUFG); two probe bits show MMCM reset and GT TX reset.

## Outcome
After JTAG reconfiguration the CPLL did not relock; the TXOUT counter read zero.

## Key evidence
[files/hardware/STATUS-TXOUT.json](files/hardware/STATUS-TXOUT.json).

## Lesson
Snapshots after a JTAG load do not show what happens during the host's start-up. Retained history was needed (v8).

## Files here
`files/` holds 11 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `hardware/` | 5 |
| `routes/` | 3 |
| `tools/` | 3 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
