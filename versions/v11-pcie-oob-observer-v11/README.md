# v11: OOB clock observer

**Date:** 2026, Nov 3. **Original location:** project folder `mcpu-pcie-oob-observer-v11` and WSL build folder `/opt/mcpu-pcie-oob-observer-v11` (source archive).

## Goal
Check the native out-of-band (electrical idle) clock, CLKRSVD[0].

## What changed
USER3 observer on the divided OOB clock; a separate control image samples the known 50 MHz clock.

## Outcome
Control: 50,000 counts per ms. Actual image after restart: no OOB clock counts. (The JTAG reader also needed the USER3 instruction re-asserted before every read.)

## Key evidence
[files/REPORT.md](files/REPORT.md), `files/oob-post-restart-*-oob.json`.

## Lesson
Led to the v12 OOB-clock hypothesis.

## Files here
`files/` holds 29 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `QUALIFICATION.json` | 1 |
| `REPORT.md` | 1 |
| `artifacts/` | 2 |
| `check-after-restart-readonly.ps1` | 1 |
| `load-oob-actual.tcl` | 1 |
| `oob-post-restart-20261103-114502-boot.json` | 1 |
| `oob-post-restart-20261103-114502-frequency.json` | 1 |
| `oob-post-restart-20261103-114502-oob.json` | 1 |
| `oob-post-restart-20261103-114502-pnp.json` | 1 |
| `routes/` | 3 |
| `rtl/` | 1 |
| `tests/` | 4 |
| `tools/` | 11 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
