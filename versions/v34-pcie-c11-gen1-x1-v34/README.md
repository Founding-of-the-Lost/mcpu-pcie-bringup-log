# v34: SCN1 change-scan block

**Date:** 2026, Nov 24-26. **Original location:** project folder `pcie-c11-gen1-x1-v34` and WSL build folder `/opt/mcpu-pcie-c11-v34` (source archive).

## Goal
Add the change filter: a 256 KB card buffer that reports only changed lines.

## What changed
`rtl/mcpu_scan.v` in the mailbox; Rust `mcpu-scan` host tool; several seeds (only some met timing).

## Outcome
Worked on hardware: the scan was much faster than a full read when few lines changed, and no faster when most changed.

## Key evidence
`files/` (scripts, RTL, sim).

## Files here
`files/` holds 25 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CLOCK-DOMAINS.json` | 1 |
| `PREPARATION.json` | 1 |
| `asm/` | 1 |
| `assemble34.sh` | 1 |
| `audit34.sh` | 1 |
| `board.xdc` | 1 |
| `clocks.py` | 1 |
| `host/` | 1 |
| `image/` | 3 |
| `impl34.sh` | 1 |
| `mkmcs14.tcl` | 1 |
| `prep34.sh` | 1 |
| `prepare_mcpu34.py` | 1 |
| `program-v34.tcl` | 1 |
| `regen-pcie-ip.tcl` | 1 |
| `routes-seed3/` | 1 |
| `routes/` | 1 |
| `rtl/` | 2 |
| `sim/` | 2 |
| `w_build34.sh` | 1 |
| `w_synth34.sh` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
