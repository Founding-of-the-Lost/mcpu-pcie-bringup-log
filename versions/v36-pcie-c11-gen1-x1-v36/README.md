# v36: Bus-mastering DMA

**Date:** 2026, Nov 30-Dec 2. **Original location:** project folder `pcie-c11-gen1-x1-v36` and WSL build folder `/opt/mcpu-pcie-c11-v36` (source archive).

## Goal
DMA the changed lines into one fenced host buffer.

## What changed
DMA engine with a hardware address fence; driver 1.2.x enables bus mastering through config-space IRPs because Windows refused BUS_INTERFACE_STANDARD.

## Outcome
Full copies and 1-2 line syncs worked. A list burst of 3 (or 7) DWORDs wedged the card's TX path: MMIO returns 0xFFFFFFFF, link still up, only an FPGA reload recovers. Simulations of the packetizer and the engine were clean.

## Key evidence
[evidence/07-v36-dma-odd-burst-wedge.md](../../evidence/07-v36-dma-odd-burst-wedge.md), [files/work-20261202/v36-dma-findings-20261202.md](files/work-20261202/v36-dma-findings-20261202.md).

## Lesson
Probe sizes one step at a time so a hang points at its trigger.

## Files here
`files/` holds 84 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CLOCK-DOMAINS.json` | 1 |
| `PREPARATION.json` | 1 |
| `asm/` | 1 |
| `board.xdc` | 1 |
| `clocks.py` | 1 |
| `driver/` | 2 |
| `gen/` | 1 |
| `host/` | 2 |
| `image/` | 2 |
| `routes/` | 1 |
| `rtl/` | 2 |
| `scripts/` | 8 |
| `sim/` | 4 |
| `work-20261202/` | 57 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
