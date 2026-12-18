# v1: Full C11 MCPU, Gen1 x1, first flash image

**Date:** 2026, Oct 30. **Original location:** project folder `pcie-mcpu-gen1-x1-v1` and WSL build folder `/opt/mcpu-pcie-mcpu-gen1-x1-v1` (source archive).

## Goal
Get a full MCPU image that meets timing and try it in the PC.

## What changed
Separately generated Gen1-only core, fixed 125 MHz PIPE BUFG instead of the 125/250 MHz mux, user clock 125 MHz (64-bit interface), MCPU 50 MHz.

## Outcome
Timing passed (MCPU 58.5/50, user 146.8/125, PIPE 218.1/125 MHz). Written to SPI flash (x1 mode, slow). First installation: no device in Windows. An offline audit then found a reference-index mismatch: COMMON used GTREFCLK1 but the CHANNEL used GTREFCLK0, because the old packer maps them differently. Much later (v29) this netlist was also found to have the PCIe buffer RAM REGCLKB defect, so it could never have enumerated.

## Key evidence
[files/ORIGINAL-README.md](files/ORIGINAL-README.md), [files/deployment/BOOT-IMAGE-CHANGE-PLAN.md](files/deployment/BOOT-IMAGE-CHANGE-PLAN.md).

## Lesson
Meeting timing is not the same as working. The defects that mattered were invisible to timing and simulation.

## Files here
`files/` holds 39 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CHECKPOINT.json` | 1 |
| `INSTALL-NEXT.md` | 1 |
| `ORIGINAL-README.md` | 1 |
| `artifacts/` | 1 |
| `deployment/` | 4 |
| `endpoint-generated/` | 2 |
| `gen1_phy.py` | 1 |
| `generate-cdc-boundary.py` | 1 |
| `generate-endpoint.py` | 1 |
| `hardware/` | 8 |
| `mcpu_wishbone_control.py` | 1 |
| `routes/` | 3 |
| `rtl/` | 3 |
| `stable_comb_emitter.py` | 1 |
| `tests/` | 2 |
| `tools/` | 8 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
