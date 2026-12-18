# v28: Transaction-layer observer

**Date:** 2026, Nov 15. **Original location:** project folder `pcie-c11-gen1-x1-v28` and WSL build folder `/opt/mcpu-pcie-c11-v28` (source archive).

## Goal
See whether config requests reach the core.

## What changed
Unused x4-probe inputs now watch the PCIE_2_1 user/config interface (sticky flags).

## Outcome
After a restart the link stayed L0 for about 9 minutes, but the transaction layer saw nothing: no config request, no received TLP, no error bit.

## Key evidence
[evidence/05-v28-v29-tlps-vanish.md](../../evidence/05-v28-v29-tlps-vanish.md).

## Lesson
The fault was below the transaction layer, not in the C11 logic.

## Files here
`files/` holds 17 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CLOCK-DOMAINS.json` | 1 |
| `ORIGINAL-README.md` | 1 |
| `PREPARATION.json` | 1 |
| `a28f.json` | 1 |
| `a28r.json` | 1 |
| `a28x.json` | 1 |
| `asm/` | 1 |
| `assemble28.sh` | 1 |
| `audit28.sh` | 1 |
| `b28x.json` | 1 |
| `board.xdc` | 1 |
| `clocks.py` | 1 |
| `decode-v28.py` | 1 |
| `impl28.sh` | 1 |
| `prepare_mcpu28.py` | 1 |
| `program-v28.tcl` | 1 |
| `timing.json` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
