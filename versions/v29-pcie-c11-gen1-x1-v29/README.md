# v29: PIPE K-symbol detectors: root cause

**Date:** 2026, Nov 15. **Original location:** project folder `pcie-c11-gen1-x1-v29` and WSL build folder `/opt/mcpu-pcie-c11-v29` (source archive).

## Goal
Are TLPs on the wire at all?

## What changed
12 detectors for STP/SDP/END on RX and TX PIPE data.

## Outcome
TLPs arrive (STP/END seen) and vanish without any error. **Root cause:** the 8 PCIe buffer RAMB36E1 had DOB_REG=1 but REGCLKB unconnected (V24/V26 had it connected). The netlist build had replaced the RAMs through stubs and lost that pin.

## Key evidence
[evidence/05-v28-v29-tlps-vanish.md](../../evidence/05-v28-v29-tlps-vanish.md), [files/ORIGINAL-README.md](files/ORIGINAL-README.md).

## Lesson
When a working and a failing build differ, compare every cell next to the hard block, RAM clock pins included.

## Files here
`files/` holds 15 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CLOCK-DOMAINS.json` | 1 |
| `ORIGINAL-README.md` | 1 |
| `PREPARATION.json` | 1 |
| `asm/` | 1 |
| `b29x.json` | 1 |
| `board.xdc` | 1 |
| `bramcmp.py` | 1 |
| `clkcmp.py` | 1 |
| `clocks.py` | 1 |
| `decode-v29.py` | 1 |
| `patch29.py` | 1 |
| `patch30.py` | 1 |
| `prepare_mcpu29.py` | 1 |
| `prepare_mcpu30.py` | 1 |
| `routes/` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
