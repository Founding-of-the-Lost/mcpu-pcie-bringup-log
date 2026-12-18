# v2: Reference-index fix

**Date:** 2026, Oct 30. **Original location:** project folder `pcie-mcpu-gen1-refclk1-v2` and WSL build folder `/opt/mcpu-pcie-mcpu-gen1-refclk1-v2` (source archive).

## Goal
Fix the COMMON/CHANNEL reference-clock index mismatch.

## What changed
All native reference inputs, selectors and SIM selectors moved to index 1 (eight field edits). FASM diff: 3 removed and 3 added features.

## Outcome
Loaded over JTAG with the card in the PC. Still no device. (v26b later found that this build's CPLLREFCLKSEL pins were not routed at all.)

## Key evidence
[files/CHECKPOINT.json](files/CHECKPOINT.json).

## Lesson
A plausible bug fix that changes nothing on the bus needs a way to see inside the chip. That led to v3.

## Files here
`files/` holds 20 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CHECKPOINT.json` | 1 |
| `artifacts/` | 2 |
| `hardware/` | 5 |
| `routes/` | 3 |
| `rtl/` | 3 |
| `tests/` | 1 |
| `tools/` | 5 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
