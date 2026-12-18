# v35: Multi-DWORD MMIO reads

**Date:** 2026, Nov 26. **Original location:** project folder `pcie-c11-gen1-x1-v35` and WSL build folder `/opt/mcpu-pcie-c11-v35` (source archive).

## Goal
Make full reads faster.

## What changed
Multi-DWORD read completions (up to 128 B); `constcheck2.py` (handles BRKH_INT crossings); driver READWIDE IOCTL.

## Outcome
Full 256 KB scan time fell from about 170 ms (4-byte loads) to about 28 ms (32-byte loads).

## Key evidence
`files/`; numbers repeated in v37 `widetest`.

## Lesson
Reads are latency-bound (about 3 us each); wider reads help, DMA helps more.

## Files here
`files/` holds 27 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CLOCK-DOMAINS.json` | 1 |
| `PREPARATION.json` | 1 |
| `asm/` | 1 |
| `board.xdc` | 1 |
| `clocks.py` | 1 |
| `driver/` | 3 |
| `gen/` | 1 |
| `host/` | 3 |
| `image/` | 2 |
| `routes/` | 1 |
| `rtl/` | 2 |
| `scripts/` | 7 |
| `sim/` | 3 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
