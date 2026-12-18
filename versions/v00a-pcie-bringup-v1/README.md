# pre-v1: Mailbox, generator and first Gen2 x4 attempt

**Date:** 2026, Oct 29. **Original location:** project folder `pcie-bringup-v1` and WSL build folder `/opt/mcpu-pcie-bringup-v1` (source archive).

## Goal
Put the existing C11 MCPU engine behind a PCIe BAR, using only open tools for implementation.

## What changed
New AXI-Lite mailbox around the unchanged C11 engine. LiteX/LitePCIe endpoint generator (pinned migen/litex/litepcie) with a Gen2 x4 `pcie_7x` core and a 4 KB BAR0. Rust `RegisterIo` client. CDC, reset and TLP simulations. Board pin research.

## Outcome
Simulation passed in Icarus and XSim (2,686 valid engine commands per simulator, plus fault-injection negatives). Full routing first failed on an MMCM output to BUFG route (the BUFGs were in the wrong clock-region half; moving four BUFGs fixed it). After that it routed, but the 250 MHz user and PIPE clocks failed timing (best about 112 / 152 MHz). Vivado implementation was not an option: it needs a paid licence for the XC7K325T.

## Key evidence
[files/ORIGINAL-README.md](files/ORIGINAL-README.md), [files/artifacts/READINESS.json](files/artifacts/READINESS.json), the engineering log in [mcpu-notes](https://github.com/Founding-of-the-Lost/mcpu-notes).

## Lesson
Gen2 x4 at 250 MHz was out of reach for this flow and design. Step down the link rate before anything else.

## Files here
`files/` holds 91 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `INSTALLATION-PLAN.md` | 1 |
| `ORIGINAL-README.md` | 1 |
| `artifacts/` | 11 |
| `endpoint-generated/` | 2 |
| `generate-cdc-boundary.py` | 1 |
| `generate-endpoint-before-import-guard.py` | 1 |
| `generate-endpoint-ip.tcl` | 1 |
| `generate-endpoint.py` | 1 |
| `generate-project.tcl` | 1 |
| `generate-tlp-boundary-before-emitter.py` | 1 |
| `generate-tlp-boundary-stable.py` | 1 |
| `generate-tlp-boundary.py` | 1 |
| `host/` | 2 |
| `mcpu_wishbone_control.py` | 1 |
| `pcie-all-native-interface-probe.py` | 1 |
| `pcie-before-map-audit-il.py` | 1 |
| `pcie-before-map-audit-proc.py` | 1 |
| `pcie-before-map-audit.py` | 1 |
| `pcie-diagnostic-view-probe.py` | 1 |
| `pcie-explicit-library-selection-probe.py` | 1 |
| `pcie-native-attributes-probe.py` | 1 |
| `pcie-native-location-audit.py` | 1 |
| `probe.tcl` | 1 |
| `research/` | 4 |
| `rtl/` | 3 |
| `run-cdc-xsim.py` | 1 |
| `run-reset-and-nonharmonic-xsim.py` | 1 |
| `run-reset-v2-icarus.py` | 1 |
| `run-tlp-negative-checks.py` | 1 |
| `run-tlp-xsim.py` | 1 |
| `run-xsim.py` | 1 |
| `stable_comb_emitter.py` | 1 |
| `synthesize-project.tcl` | 1 |
| `tests/` | 16 |
| `tools/` | 24 |
| `validate-reset-v2-checkpoint.py` | 1 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
