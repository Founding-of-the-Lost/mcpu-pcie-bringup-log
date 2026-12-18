# v14: IBUFDS_GTE2 normalization

**Date:** 2026, Nov 4-5. **Original location:** project folder `pcie-refclk-fabric-v14` and WSL build folder `/opt/mcpu-pcie-refclk-fabric-v14` (source archive).

## Goal
Apply the flag fix to the PCIe design.

## What changed
One config bit plus 5 ECC bits; a guarded normalization tool with 19 unit tests.

## Outcome
The direct reference counter now ran (about 50 MHz at ODIV2). Warm restart: MMCM 4.58 s, RXVALID 0, no device. The fix was real; the link still failed.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Lesson
The normalization stayed in every later build (`normalize-ibuf-fabric-flag.py` in `k7-pcie-endpoint`).

## Files here
`files/` holds 52 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `BUILD-WORKFLOW-SCOPE.md` | 1 |
| `PHYSICAL-V14.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `READINESS.json` | 1 |
| `REPORT.md` | 1 |
| `artifacts/` | 3 |
| `auto-read-on-login.ps1` | 1 |
| `check-after-restart-readonly.ps1` | 1 |
| `hardware/` | 6 |
| `load-and-test-v14.ps1` | 1 |
| `load-volatile.tcl` | 1 |
| `routes/` | 3 |
| `rtl/` | 1 |
| `tests/` | 12 |
| `tools/` | 18 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
