# side quest: A/B test of the IBUFDS_GTE2 flag

**Date:** 2026, Nov 4. **Original location:** project folder `refclock-scan-fabric-v2` and WSL build folder `/opt/mcpu-refclock-scan-fabric-v2` (source archive).

## Goal
Test whether one IBUFDS_GTE2 mixed-use flag written by the open flow disables the fabric clock output.

## What changed
Same scanner, with and without that flag.

## Outcome
Original: all four inputs zero. Corrected: D6/D5 ODIV2 about 78.1 MHz (a 156.25 MHz oscillator). **A real toolchain bug, verified on hardware.**

## Key evidence
[evidence/02-v14-ibufds-flag-ab-test.md](../../evidence/02-v14-ibufds-flag-ab-test.md).

## Lesson
The earlier "no reference clock" result (v3, refclock-scan v1) was an artefact of this bug.

## Files here
`files/` holds 20 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `ORIGINAL-README.md` | 1 |
| `PHYSICAL-AB-COMPARISON.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `artifacts/` | 2 |
| `baseline/` | 3 |
| `decode-scan.py` | 1 |
| `load-volatile.tcl` | 1 |
| `read-scan.tcl` | 1 |
| `rtl/` | 1 |
| `run-physical-ab-and-restore.ps1` | 1 |
| `tests/` | 2 |
| `tools/` | 4 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
