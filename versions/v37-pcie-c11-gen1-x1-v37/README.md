# v37: Even-padded DMA bursts: verified

**Date:** 2026, Dec 6-8. **Original location:** project folder `pcie-c11-gen1-x1-v37` and WSL build folder `/opt/mcpu-pcie-c11-v37` (source archive).

## Goal
Work around the wedge.

## What changed
List bursts padded to an even DWORD count.

## Outcome
All replays byte-identical; MMIO and DMA tests pass, including 3- and 7-line syncs. DMA sync with 0 changes 13 us, 16 changes 29 us; full 256 KB copy about 2.8 ms. About break-even with a CPU diffing 256 KB of its own RAM (about 14 us). Root cause of the wedge still unknown. This build became `k7-pcie-endpoint`.

## Key evidence
[evidence/08-v37-dma-verified.md](../../evidence/08-v37-dma-verified.md), [files/results-20261208/v37-results-20261208.md](files/results-20261208/v37-results-20261208.md).

## Files here
`files/` holds 47 small project-written files copied from the original folder: scripts, RTL, testbenches, constraints, notes and small JSON results.
Original notes are kept as written (dense, with hashes); `ORIGINAL-README.md` is the folder's own README. Paths in them point at the original machines.

| Path | Files |
|---|---|
| `CLOCK-DOMAINS.json` | 1 |
| `PREPARATION.json` | 1 |
| `board.xdc` | 1 |
| `build-logs/` | 1 |
| `clocks.py` | 1 |
| `gen/` | 1 |
| `image/` | 3 |
| `results-20261208/` | 4 |
| `routes/` | 1 |
| `rtl/` | 5 |
| `scripts/` | 14 |
| `test_dma_port.py` | 1 |
| `test_dma_tlp.py` | 1 |
| `test_mmio_with_master.py` | 1 |
| `tools/` | 11 |

Not included: bitstreams, flash images, netlists, routed designs, full FASM, raw logs, Vivado-generated IP and anything from the board vendor.
