# side quest: Evidence review

**Date:** 2026, Nov 5. **Original location:** project folder `pcie-evidence-20261105`.

## Goal
Collect host-side evidence and list testable hypotheses.

## What changed
Read-only host inventory, event logs, LTSSM decoding, public case search.

## Outcome
No Xilinx device, no WHEA or PnP event naming the failure. Raw LTSSM 0x08 = Polling.Compliance per PG054. Public references existed (e.g. regymm/pcie_7x on other Kintex boards), none an exact fix.

## Key evidence
[files/REPORT.md](files/REPORT.md), [files/HYPOTHESES.csv](files/HYPOTHESES.csv), [files/ONLINE-CASES.md](files/ONLINE-CASES.md).

## Lesson
Writing hypotheses down with a test for each kept the search honest.

## Files here
`files/` holds 7 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `ANALYSIS.json` | 1 |
| `HYPOTHESES.csv` | 1 |
| `ONLINE-CASES.md` | 1 |
| `REPORT.md` | 1 |
| `analyze-evidence.py` | 1 |
| `collect-host-evidence-v2.ps1` | 1 |
| `collect-host-evidence.ps1` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
