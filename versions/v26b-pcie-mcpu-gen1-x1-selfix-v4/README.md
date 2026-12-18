# selfix v4: The same fixes on the MCPU Gen1 x1 build

**Date:** 2026, Nov 12. **Original location:** project folder `pcie-mcpu-gen1-x1-selfix-v4` and WSL build folder `/opt/mcpu-pcie-mcpu-gen1-x1-selfix-v4` (source archive).

## Goal
Apply the fixes to the earlier MCPU image (v2 route).

## What changed
fix1: hand-routed CPLLREFCLKSEL=010 (9 routing features; the pins were unrouted, so they read 1 and selected 111) plus the fast boot header. fix2: IBUFDS_GTE2 IN_USE normalization. fix3: plus 372 input-delay features. A himbaechel re-route did not converge, so the legacy route was kept. First Windows WDM driver (`mcpubar`).

## Outcome
fix1 did not enumerate. Results for fix2/fix3 are not recorded in this folder. This netlist has the REGCLKB defect found in v29, so it could not have enumerated.

## Key evidence
[files/ORIGINAL-README.md](files/ORIGINAL-README.md).

## Lesson
372 is the delay count for the MCPU design; it stayed the reference set in the final repo.

## Files here
`files/` holds 12 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `IBUF-NORMALIZE.json` | 1 |
| `ORIGINAL-README.md` | 1 |
| `tools/` | 5 |
| `windows-driver/` | 5 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
