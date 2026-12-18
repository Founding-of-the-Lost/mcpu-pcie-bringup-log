# v3: First JTAG status observer

**Date:** 2026, Oct 30. **Original location:** project folder `pcie-jtag-status-v3` and WSL build folder `/opt/mcpu-pcie-jtag-status-v3` (source archive).

## Goal
See what the PCIe PHY is doing, through JTAG, while the card sits in the PC.

## What changed
Read-only BSCANE2 USER2 probe: PERST#, MMCM/CPLL lock, link, RX idle, raw LTSSM, system and reference-clock counters. Positive control build with the reference counter on the known 50 MHz clock.

## Outcome
50 MHz heartbeat advanced; reference counter stayed at zero; both PLLs unlocked; LTSSM 0 (Detect). The positive control proved the readout path. At the time this pointed at a missing slot clock. It was wrong: the counter was blind (see v13/v14).

## Key evidence
[evidence/01-v03-reference-counter-reads-zero.md](../../evidence/01-v03-reference-counter-reads-zero.md), [files/hardware/installed-20261030/INVESTIGATION.md](files/hardware/installed-20261030/INVESTIGATION.md).

## Lesson
A positive control on the readout path is not a positive control on the input path. The counter's own clock buffer was the broken part.

## Files here
`files/` holds 46 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CHECKPOINT.json` | 1 |
| `artifacts/` | 2 |
| `hardware/` | 12 |
| `routes/` | 8 |
| `rtl/` | 1 |
| `tests/` | 2 |
| `tools/` | 20 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
