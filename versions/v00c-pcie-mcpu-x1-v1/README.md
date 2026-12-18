# pre-v1: Full C11 + Gen2 x1

**Date:** 2026, Oct 29. **Original location:** project folder `pcie-mcpu-x1-v1` and WSL build folder `/opt/mcpu-pcie-mcpu-x1-v1` (source archive).

## Goal
Full MCPU with a Gen2 x1 link (still a 250 MHz PIPE clock).

## What changed
Same generator, x1. Several seeds, an RX-filter placement-locality experiment, and a fix for a newer-nextpnr (himbaechel) failure routing GND to `GTSOUTHREFCLK1` on GTXE2_COMMON.

## Outcome
Best 245.4 MHz against 250 MHz; other seeds 217.9 and 223.7 MHz. The locality experiment reached 245.2 MHz. Not programmed.

## Key evidence
`files/` (scripts, audits).

## Lesson
Gen2 timing is the wrong fight. Next: a Gen1-only core with a fixed 125 MHz PIPE clock.

## Files here
`files/` holds 31 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `artifacts/` | 3 |
| `endpoint-generated/` | 2 |
| `experiments/` | 9 |
| `generate-endpoint.py` | 1 |
| `mcpu_wishbone_control.py` | 1 |
| `routes/` | 4 |
| `rtl/` | 3 |
| `stable_comb_emitter.py` | 1 |
| `tests/` | 1 |
| `tools/` | 6 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
