# v15: Gen1 x4 diagnostic

**Date:** 2026, Nov 5. **Original location:** project folder `pcie-gen1-x4-v15` and WSL build folder `/opt/mcpu-pcie-gen1-x4-v15` (source archive).

## Goal
Try all four lanes (a KC705 case reported x4 working where x1 failed).

## What changed
Gen1 x4 core, x4 per-lane observer (USER1).

## Outcome
Warm restart: all four lanes detected the host receivers, CPLLs locked, but no lane ever saw valid data. LTSSM 0x08 (previous 0x06). A netlist audit found zero parameter changes on the four GTX cells versus fresh AMD IP.

## Key evidence
[evidence/03-v15-v24-polling-compliance.md](../../evidence/03-v15-v24-polling-compliance.md), [files/REPORT.md](files/REPORT.md).

## Lesson
Width was not the cause.

## Files here
`files/` holds 58 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-V15.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `READINESS.json` | 1 |
| `REPORT.md` | 1 |
| `WARM-STARTUP-RESULT.json` | 1 |
| `artifacts/` | 1 |
| `attempt1-PHYSICAL-V15.json` | 1 |
| `auto-read-on-login.ps1` | 1 |
| `check-after-restart-readonly.ps1` | 1 |
| `gen1_phy.py` | 1 |
| `generate-endpoint.py` | 1 |
| `generate-x4-v2.tcl` | 1 |
| `generate-x4.tcl` | 1 |
| `hardware/` | 3 |
| `load-and-test-v15.ps1` | 1 |
| `load-volatile.tcl` | 1 |
| `preflight-decoders.py` | 1 |
| `restore-v14.tcl` | 1 |
| `routes/` | 13 |
| `rtl/` | 2 |
| `stable_comb_emitter.py` | 1 |
| `tests/` | 6 |
| `tools/` | 16 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
