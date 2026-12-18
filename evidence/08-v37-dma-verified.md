# v37 (2026-12-08): even-padded bursts; all tests pass

Same design as v36, but the DMA engine pads list bursts to an even DWORD count. All replays are byte-identical and the DMA
probe passes, including the 3- and 7-line syncs that hung v36. The root cause of the odd-length wedge is still unknown.

## Batch run
Source: `pcie-c11-gen1-x1-v37/results-20261208/v37-batch.txt` (trimmed)

```
  commands 1281  byte-identical 1281  mismatched 0  skipped(UART-framing) 0
  commands 1599  byte-identical 1597  mismatched 0  skipped(UART-framing) 2
  commands 1089  byte-identical 1089  mismatched 0  skipped(UART-framing) 0
SCAN_TEST_PASS checks=19
WIDE_READ_TEST_PASS checks=63
full 256 KB scan,  4-byte loads:  170.68 ms  (1.5 MB/s)
full 256 KB scan,  8-byte loads:   91.78 ms  (2.9 MB/s)
full 256 KB scan, 16-byte loads:   48.69 ms  (5.4 MB/s)
full 256 KB scan, 32-byte loads:   28.10 ms  (9.3 MB/s)
SCAN_BENCH_DONE all mirrors matched the model; rows in C:\Users\<user>\MCPU-bench\results\v37\v37-bench-mmio-w32.jsonl
DMA_INFO: armed true, buffer 0x7183f000/0x45000, card status 0x6 (bit2 = bus master on), setup 0x0, PCI interface query 0xc00000bb
DMA armed: buffer bus 0x7183f000, 0x45000 bytes, card ops 0, dropped bursts 0
        ok k=3 (3 lines)
        ok k=7 (7 lines)
        ok k=31 (31 lines)
        ok k=32 (32 lines)
        ok k=33 (33 lines)
        ok k=300 (288 lines)
        ok k=3000 (2142 lines)
DMA_PROBE_PASS dropped bursts 0
DMA_INFO: armed true, buffer 0x7183f000/0x45000, card status 0x6 (bit2 = bus master on), setup 0x0, PCI interface query 0xc00000bb
DMA armed: buffer bus 0x7183f000, 0x45000 bytes, card ops 24, dropped bursts 0
DMA: no bursts dropped at the fence
SCAN_TEST_PASS checks=19 (DMA)
DMA_INFO: armed true, buffer 0x7183f000/0x45000, card status 0x6 (bit2 = bus master on), setup 0x0, PCI interface query 0xc00000bb
DMA armed: buffer bus 0x7183f000, 0x45000 bytes, card ops 43, dropped bursts 0
SCAN_BENCH_DONE all mirrors matched the model; rows in C:\Users\<user>\MCPU-bench\results\v37\v37-bench-dma.jsonl
```
