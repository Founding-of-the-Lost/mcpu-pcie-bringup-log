# pre-v1: Linux BAR client

**Date:** 2026, Oct 29. **Original location:** project folder `pcie-linux-host-v1`.

## Goal
A host tool to talk to the BAR without writing a Windows driver.

## What changed
Static Linux x86_64 Rust client (identify, echo, query) with 11 synthetic tests.

## Outcome
Never used on hardware: the PC runs Windows and WSL cannot map a Windows-owned PCIe device. A Windows WDM driver was written later (v26b onward; see `k7-pcie-driver`).

## Key evidence
[files/ORIGINAL-README.md](files/ORIGINAL-README.md).

## Lesson
Check where the device will actually be owned before writing host code.

## Files here
`files/` holds 5 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `Cargo.toml` | 1 |
| `ORIGINAL-README.md` | 1 |
| `src/` | 3 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
