# pre-v1: Tiny Gen2 x1 echo endpoint (PCD1)

**Date:** 2026, Oct 29. **Original location:** project folder `pcie-diagnostic-x1-v2` and WSL build folder `/opt/mcpu-pcie-diagnostic-x1-v1` (source archive).

## Goal
A small transport-only design to test PCIe without the big engine.

## What changed
Echo-only engine (`PCD1` BAR identity, opcode E0) behind the same endpoint generator, Gen2 x1.

## Outcome
Routed and met the 250 MHz PIPE target offline (253.55 MHz). It was never written to flash or tested in a slot.

## Key evidence
[files/INSTALLATION-CHECKPOINT.md](files/INSTALLATION-CHECKPOINT.md).

## Lesson
A small design closes timing easily; the full engine at 250 MHz did not.

## Files here
`files/` holds 26 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `INSTALLATION-CHECKPOINT.md` | 1 |
| `deployment/` | 3 |
| `endpoint-generated/` | 2 |
| `generate-endpoint.py` | 1 |
| `mcpu_wishbone_control.py` | 1 |
| `qualified-seed1/` | 3 |
| `rtl/` | 3 |
| `stable_comb_emitter.py` | 1 |
| `tests/` | 3 |
| `tools/` | 8 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
