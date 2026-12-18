# v30 (2026-11-16): first C11 build to enumerate; first replays over PCIe

Windows listed PCI\VEN_10EE&DEV_7021 (Gen1 x1). Every 32-bit BAR word arrived byte-reversed; the client detects this from the
magic word and swaps. Primary replays matched byte for byte; counter and context replays differed only in evaluation and
suppressed-work counters. A gate-level simulation of the same synthesis matched all 1281 counter commands, so the cause was
physical timing on the engine path. v33 moved the MCPU domain to 40 MHz and fixed it.

## Identity and query
Source: `pcie-c11-gen1-x1-v30/hardware-pcie/run-tests.out.txt` (trimmed)

```
note: BAR words are byte-reversed on this image; client swaps every 32-bit word
BAR0 phys=0x830ff000 len=4096  magic=0x3150434d(MCP1) abi=1 state=0x4
info_exit=0
note: BAR words are byte-reversed on this image; client swaps every 32-bit word
BAR0 phys=0x830ff000 len=4096  magic=0x3150434d(MCP1) abi=1 state=0x4
query OK x1000: mean 125.8 us, best 120.9 us per full command+158-byte reply
```

## Replay summary
Source: `pcie-c11-gen1-x1-v30/hardware-pcie/run-replay.out.txt` (trimmed)

```
line 21 op 10: MISMATCH first byte 24 pcie 3c uart 40
line 22 op 10: MISMATCH first byte 24 pcie 3c uart 40
line 23 op 13: MISMATCH first byte 24 pcie 3c uart 40
line 24 op 12: MISMATCH first byte 24 pcie 3c uart 40
line 25 op 12: MISMATCH first byte 24 pcie 3c uart 40
...
  commands 1281  byte-identical 1161  mismatched 120  skipped(UART-framing) 0
  PCIe: total 0.176 s, mean 137.3 us, best 121.2 us, worst 299.6 us per command
  UART (recorded): total 20.716 s, mean 16171.9 us  ->  118x faster end to end
replay_counter_exit=3
  commands 1599  byte-identical 1597  mismatched 0  skipped(UART-framing) 2
  PCIe: total 0.215 s, mean 134.5 us, best 120.9 us, worst 455.2 us per command
  UART (recorded): total 25.826 s, mean 16171.3 us  ->  120x faster end to end
replay_primary_exit=0
  commands 1089  byte-identical 149  mismatched 940  skipped(UART-framing) 0
  PCIe: total 0.144 s, mean 132.3 us, best 121.4 us, worst 277.8 us per command
  UART (recorded): total 17.600 s, mean 16161.2 us  ->  122x faster end to end
replay_context_exit=3
```

## Gate-level simulation of the same netlist
Source: `pcie-c11-gen1-x1-v30/gate-level-sim/xsim.log` (trimmed)

```
progress 0/1281 mismatched_cmds=0
progress 200/1281 mismatched_cmds=0
progress 400/1281 mismatched_cmds=0
progress 600/1281 mismatched_cmds=0
progress 800/1281 mismatched_cmds=0
progress 1000/1281 mismatched_cmds=0
progress 1200/1281 mismatched_cmds=0
ALL_MAILBOX_REPLAY_PASS commands=1281 all 158 reply bytes identical
```
