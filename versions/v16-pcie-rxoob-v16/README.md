# v16: RXOOB_CFG 6 to 2

**Date:** 2026, Nov 5-6. **Original location:** project folder `pcie-rxoob-v16` and WSL build folder `/opt/mcpu-pcie-rxoob-v16` (source archive).

## Goal
Test an electrical-idle threshold hypothesis (Xilinx AR 56616).

## What changed
RXOOB_CFG changed on four lanes; exactly four frame bits differ.

## Outcome
Warm restart: no change. Failed hypothesis.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Files here
`files/` holds 31 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-V16.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `READINESS.json` | 1 |
| `REPORT.md` | 1 |
| `WARM-STARTUP-RESULT.json` | 1 |
| `auto-read-on-login.ps1` | 1 |
| `build-controlled-variant.py` | 1 |
| `check-after-restart-readonly.ps1` | 1 |
| `hardware/` | 3 |
| `load-and-test-v16.ps1` | 1 |
| `load-volatile.tcl` | 1 |
| `preflight-decoders.py` | 1 |
| `restore-v15.tcl` | 1 |
| `tools/` | 16 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
