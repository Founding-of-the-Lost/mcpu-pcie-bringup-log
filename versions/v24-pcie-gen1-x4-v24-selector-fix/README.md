# v24: Selector fix on the PCIe design

**Date:** 2026, Nov 6-8. **Original location:** project folder `pcie-gen1-x4-v24-selector-fix` and WSL build folder `/opt/mcpu-pcie-gen1-x4-v24-selector-fix` (source archive).

## Goal
Apply the CPLLREFCLKSEL fix to the Gen1 x4 endpoint.

## What changed
All four CPLL selectors and the QPLL selector proven driven 010 after routing. Extended audit of 684 serialized GTX values.

## Outcome
JTAG load + warm restart: same as before (receivers detected, clocks about 4.6 s, LTSSM 0x08). It was later written to flash too; the v26 note describes that failure as receiving signal but looping in Polling/Compliance.

## Key evidence
[evidence/03-v15-v24-polling-compliance.md](../../evidence/03-v15-v24-polling-compliance.md), [files/REPORT.md](files/REPORT.md).

## Lesson
A real fix can look like no fix when another fault and a broken test method hide it.

## Files here
`files/` holds 33 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-V24.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `STARTUP-READY.json` | 1 |
| `WARM-STARTUP-RESULT.json` | 1 |
| `artifacts/` | 5 |
| `auto-read-on-login.ps1` | 1 |
| `build/` | 2 |
| `check-after-restart-readonly.ps1` | 1 |
| `load-volatile.tcl` | 1 |
| `preflight-decoders.py` | 1 |
| `restore-v16.tcl` | 1 |
| `run-and-restore.ps1` | 1 |
| `tests/` | 1 |
| `tools/` | 14 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
