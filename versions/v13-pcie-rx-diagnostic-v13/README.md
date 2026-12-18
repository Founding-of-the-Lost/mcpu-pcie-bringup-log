# v13: Receiver event observer

**Date:** 2026, Nov 4. **Original location:** project folder `pcie-rx-diagnostic-v13` and WSL build folder `/opt/mcpu-pcie-rx-diagnostic-v13` (source archive).

## Goal
See what the receiver does during training.

## What changed
Retained PIPE-domain events: TXDETECTRX, PHYSTATUS, RXSTATUS, RXVALID, RX electrical idle; CPLL lost flags; a direct counter on the IBUFDS_GTE2 ODIV2 output.

## Outcome
One receiver-detect with RXSTATUS 011 (far-end termination present), but RXVALID never and RX idle never low. The direct ODIV2 counter stayed at zero **while other monitors showed the reference running**. That contradiction pointed at the IBUFDS_GTE2 fabric output itself.

## Key evidence
[files/REPORT.md](files/REPORT.md), [files/hardware/warm-restart-20261104/RESULT.json](files/hardware/warm-restart-20261104/RESULT.json).

## Lesson
When two instruments disagree, the disagreement is the finding.

## Files here
`files/` holds 47 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `ORIGINAL-README.md` | 1 |
| `PHYSICAL-CONTROL-AND-ACTUAL.json` | 1 |
| `QUALIFICATION.json` | 1 |
| `READINESS.json` | 1 |
| `REPORT.md` | 1 |
| `artifacts/` | 2 |
| `auto-read-on-login.ps1` | 1 |
| `check-after-restart-readonly.ps1` | 1 |
| `hardware/` | 1 |
| `load-volatile.tcl` | 1 |
| `research/` | 3 |
| `routes/` | 9 |
| `rtl/` | 1 |
| `run-control-and-actual.ps1` | 1 |
| `tests/` | 7 |
| `tools/` | 15 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
