# v25: Internal PCS test on PCIe lane 0 with the host clock

**Date:** 2026, Nov 8. **Original location:** project folder `gtx-selftest-v25-local-host-ref` and WSL build folder `/opt/mcpu-gtx-selftest-v25-local-host-ref` (source archive).

## Goal
Run the PRBS self-test on GTX_X0Y3 using the host's 100 MHz reference.

## What changed
Selector 010, native TXOUTCLK user clock, TX inhibited, no PCIe core.

## Outcome
Start-up read: MMCM locked, CPLL not locked, no PRBS result. Inconclusive.

## Key evidence
[files/REPORT.md](files/REPORT.md), [files/read-20261108-015202-receipt.json](files/read-20261108-015202-receipt.json).

## Files here
`files/` holds 26 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `DESIGN.md` | 1 |
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `STARTUP-READY.json` | 1 |
| `artifacts/` | 1 |
| `auto-read-on-login.ps1` | 1 |
| `build/` | 2 |
| `collect-readonly.ps1` | 1 |
| `load-volatile.tcl` | 1 |
| `prepare-startup.ps1` | 1 |
| `restore-v24.tcl` | 1 |
| `rtl/` | 2 |
| `tests/` | 3 |
| `tools/` | 9 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
