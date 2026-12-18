# v36 (2026-12-02): DMA list burst of 3 DWORDs wedges the card

Bus-mastering DMA into one fenced host buffer. Syncs of 1 and 2 changed lines work; 3 lines hangs. After the hang every
MMIO read returns 0xFFFFFFFF while JTAG shows the link still up. Only an FPGA reload recovers it.

## dmaprobe
Source: `pcie-c11-gen1-x1-v36/work-20261202/v36-dmaprobe-2.txt` (trimmed)

```
SCAN_TEST_PASS checks=19
DMA armed: buffer bus 0x7183f000, 0x45000 bytes, card ops 0, dropped bursts 0
step  1 start: empty dirty sync #0 (sequence word only): card status 0x6, ops 0
step  2 start: empty dirty sync #1 (sequence word only): card status 0x6, ops 1
step  3 start: empty dirty sync #2 (sequence word only): card status 0x6, ops 2
step  4 start: frame k=1 -> DMA dirty sync of 1 lines: card status 0x6, ops 3
        ok k=1 (1 lines)
step  5 start: frame k=2 -> DMA dirty sync of 2 lines: card status 0x6, ops 4
        ok k=2 (2 lines)
step  6 start: frame k=3 -> DMA dirty sync of 3 lines: card status 0x6, ops 5
DMA sequence 6 never arrived (raw 0x5000000); card status 0xffffffff
```

## after the hang
Source: `pcie-c11-gen1-x1-v36/work-20261202/v36-after-hang.txt` (trimmed)

```
open \\.\McpuBar0 (run as Administrator; driver loaded?): Custom { kind: InvalidData, error: "not an MCP1 mailbox: 
0xffffffff" }
```
