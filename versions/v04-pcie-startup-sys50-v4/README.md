# v4, v5: Start-up flops on 50 MHz; CPLL power-down/reset probe

**Date:** 2026, Oct 30-31. **Original location:** project folder `pcie-startup-sys50-v4` and WSL build folder `/opt/mcpu-pcie-startup-sys50-v4` (source archive).

## Goal
openXC7 issue #100 reported dead IBUFDS_GTE2-to-BUFG fabric clocks holding PCIe start-up in reset on Artix. Test whether the same happens here.

## What changed
v4: nine start-up register clocks moved from the 100 MHz fabric reference to the board 50 MHz clock. v5 (subfolder `pd-reset-probe-v5`): adds native CPLLPD/CPLLRESET to the probe.

## Outcome
v4 alone: no change. v5 showed CPLLPD and CPLLRESET released. After a warm restart (Oct 31): **CPLLLOCK=1 for the first time**, but the MMCM stayed unlocked and LTSSM stayed in Detect.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Lesson
First real progress came from moving logic off the suspect fabric reference clock. The 50 MHz start-up workaround stayed in every later build.

## Files here
`files/` holds 26 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `REPORT.md` | 1 |
| `final-source-checkpoint/` | 12 |
| `hardware/` | 11 |
| `routes/` | 2 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
