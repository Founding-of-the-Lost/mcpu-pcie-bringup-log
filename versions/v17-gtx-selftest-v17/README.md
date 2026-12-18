# v17: GTX internal PRBS self-test, round 1

**Date:** 2026, Nov 6. **Original location:** project folder `gtx-selftest-v17` and WSL build folder `/opt/mcpu-gtx-selftest-v17` (source archive).

## Goal
Prove the transceiver data path works on its own, with the onboard 156.25 MHz oscillator, without the host.

## What changed
Hand-written self-test: internal PCS loopback, PRBS, error injection, TX inhibited, JTAG readout. GTX_X0Y4 (next to the PCIe lanes).

## Outcome
Locks and reset completion OK, but the injected-error count was also zero, so the positive control failed. Inconclusive.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Lesson
A test that cannot fail is not a test.

## Files here
`files/` holds 19 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `PHYSICAL-V17.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `build.ys` | 1 |
| `build/` | 1 |
| `load-volatile.tcl` | 1 |
| `restore-v16.tcl` | 1 |
| `rtl/` | 2 |
| `run-and-restore.ps1` | 1 |
| `tests/` | 2 |
| `tools/` | 7 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
