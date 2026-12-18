# v26: PCIe hard-block input delays: link up

**Date:** 2026, Nov 12. **Original location:** project folder `pcie-v24-delay-v26`.

## Goal
After the vendor demo test of Nov 9 (only flash + cold power-on works), compare the open-flow bitstream with two Vivado-built references bit by bit.

## What changed
Vivado enables `PCIE_INT_INTERFACE` IMUX delay features on the inputs of the PCIE_2_1 block (vendor demo 375, AMD reference 179). The open flow sets none. `adddelays.py` copied the reference delays onto every input this design drives: 377 features. Also `fastboot.py`: SPI x4 and about 50 MHz config clock (the old image took about 30 s to load from flash). Written to flash.

## Outcome
**Link up: LTSSM 21 to 22 (L0), stable.** First L0 with the open flow.

## Key evidence
[evidence/04-v26-link-up-L0.md](../../evidence/04-v26-link-up-L0.md).

## Lesson
Diff against a known-good bitstream from the same chip. The decisive fix was a hold-time setting no simulation would show.

## Files here
`files/` holds 11 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `ORIGINAL-README.md` | 1 |
| `adddelays.py` | 1 |
| `consensus.py` | 1 |
| `fb.json` | 1 |
| `intent.py` | 1 |
| `pciedelay.py` | 1 |
| `pinmap_lib.py` | 1 |
| `pinties.py` | 1 |
| `rxb.json` | 1 |
| `v26.sh` | 1 |
| `x4b.json` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
