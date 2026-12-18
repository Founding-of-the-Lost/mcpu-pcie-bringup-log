# v9: Link-only design (mistake)

**Date:** 2026, Nov 3. **Original location:** project folder `pcie-minimal-link-v9` and WSL build folder `/opt/mcpu-pcie-minimal-link-v9` (source archive).

## Goal
Remove the MCPU and keep only the PHY, to separate PHY problems from application problems.

## What changed
Application TRN inputs tied off, BARs disabled, MCPU pruned.

## Outcome
A review found it also cleared TRNRFCPRET and TRNRNPREQ, which must stay at 1. Replaced by v9b before any restart test.

## Key evidence
[files/REPORT.md](files/REPORT.md).

## Lesson
Blanket tie-offs change more than intended. Review a diagnostic as carefully as the design.

## Files here
`files/` holds 22 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `artifacts/` | 1 |
| `attempts/` | 2 |
| `check-after-restart-readonly.ps1` | 1 |
| `history-post-restart-20261103-010324-boot.json` | 1 |
| `history-post-restart-20261103-010324-pnp.json` | 1 |
| `history-post-restart-20261103-010324.json` | 1 |
| `load-minimal.tcl` | 1 |
| `routes/` | 3 |
| `tests/` | 1 |
| `tools/` | 8 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
