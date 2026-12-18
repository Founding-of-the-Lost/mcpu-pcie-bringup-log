# MCPU PCIe preparation v1

This is a tested control-interface prototype, not a PCIe-ready board image. Candidate11 remains loaded and physically validated; no new pins, flash contents, kernel drivers or hardware configuration were changed by this project.

## Implemented

`rtl/mcpu_axil_mailbox.v` provides a 32-bit AXI-Lite slave in the MCPU engine clock domain, with independently buffered AW/W channels, byte strobes, held B/R responses under backpressure, a one-command mailbox, frozen response snapshots, sequence-matched acknowledgement and reset-time quarantine of commands already accepted by the engine. `attention` is a level held until acknowledgement. It is not an MSI interrupt implementation.

The engine copy is byte-identical to candidate11 (SHA256 96d51bfbc372d44a036d76aba01041e2b342853e555ddf4abe0eba7a509c375b). A separate generated physical endpoint wrapper now includes PCIe streaming clock-domain crossing; this integration has not been physically validated. UART and this adapter must not simultaneously own the same engine without arbitration; none has been silently added.

The dependency-free `host` Rust crate implements device identity checks, ordered command staging, bounded polling, immutable response reads, sequence verification and acknowledgement. `RegisterIo` requires an exclusive device owner and properly ordered hardware I/O. There is no Windows/Linux driver backend, BAR mapping, DMA or host-memory access implementation here.

## Register ABI 1

All offsets are byte addresses, 32-bit little-endian accesses. Unsupported/unaligned accesses return AXI SLVERR. Staging is locked while a command is busy or a response is pending.

| Offset | Access | Meaning |
| --- | --- | --- |
| 0x000 | R | Magic MCP1, numeric 0x3150434d |
| 0x004 | R | Register ABI 1 |
| 0x008 | R | bit0 busy, bit1 response pending, bit2 engine ready |
| 0x00c | R | Most recently accepted 32-bit sequence |
| 0x010 | R | Captured 8-bit engine status |
| 0x020 | RW | opcode[7:0], flags[15:8]; byte strobes supported |
| 0x024..0x030 | RW | Four command argument words; byte strobes supported |
| 0x034 | W | Submit sequence; requires all byte strobes and an idle ready engine |
| 0x038 | W | Acknowledge exact sequence; requires pending result and all strobes |
| 0x100..0x19c | R | Frozen 158-byte native engine snapshot, padded with two zero bytes |

The native snapshot contains MCN8 and engine ABI 10, but is not a UART packet: sequence/opcode/status are separate register metadata and UART CRC is absent. Do not feed these register bytes directly to the UART packet parser. PCIe integrity mechanisms do not replace higher-level sequence/ownership checks.

Reset clears transport requests/results. An already issued engine command is allowed to finish and its abandoned completion is discarded; submissions remain blocked until it drains. Reset does not reset retained engine state. A long command therefore can keep the transport busy after reset; no unsafe forced retry or implicit cancellation is provided.

## Verified scope

Icarus and native XSim pass protocol tests plus real-engine primary 1599 fixture rows (1597 valid engine commands) and context-safety 1089 commands. Protocol tests include skewed/simultaneous AW/W, B/R backpressure, byte writes, unavailable/busy engines, premature/partial/wrong acknowledgements, frozen multiword snapshots and reset during an outstanding command. Five deliberately faulty adapter variants are detected. Rust has seven passing tests, formatting and strict Clippy checks. Adapter-only Yosys synthesis has no inferred latches. No PCIe throughput, CDC, routed frequency, slot enumeration or driver validation is claimed.

## Full endpoint and new verification

The board-independent `endpoint-generated/mcpu_pcie_endpoint.v` connects a generated AMD Gen2 x4 hard-block wrapper, LitePCIe TLP handling and 250 MHz PCIe / 50 MHz system streaming CDC to Wishbone, AXI-Lite, this mailbox and the unchanged candidate11 engine. There is no DMA or interrupt delivery; host software polls the one-command mailbox. The BAR contract uses little-endian payload byte lanes explicitly rather than the upstream big-endian default.

`mcpu_wishbone_control.py` is a BSD-2-Clause derivative of the pinned LitePCIe bridge. It preserves write byte enables, propagates invalid-read errors to Unsupported Request completions, and restricts the control interface to single-DWORD requests. Unsupported multiword writes are drained without register effects; unsupported multiword reads return UR. Posted-write errors cannot be reported by an ordinary completion; the host must verify mailbox status/sequence rather than assume submission succeeded. This is a control interface, not a bulk data path.

The TLP-boundary test excludes the actual PHY/link/CDC and injects packets in the system clock domain. Icarus and native XSim each pass primary1597 and context-safety1089 valid engine commands with complete158-byte snapshot comparisons. Each simulator executes125,844 read and19,014 single-word write transactions across the two suites, plus unsupported-write rejection probes. The checks cover all16 write-strobe masks, output backpressure, tag wraparound, invalid-read UR completions, unsupported lengths, exact sequence ACK and incorrect ACK rejection. Two injected bridge faults (forced write strobes and ignored read errors) fail for the expected reasons. See `artifacts/ICARUS-TLP-*.json`, `XSIM-TLP-*.json`, and `TLP-NEGATIVE-CHECKS.json`.

The initial grouped combinational Verilog stalled both simulators. `stable_comb_emitter.py` emits one SystemVerilog always_comb process per target, including time-zero evaluation. A Yosys equivalence check proves all10,170 comparison points against grouped emission after exposing identical engine/mailbox/reset interfaces; it does not prove those modules internally or physical timing. Early incomplete proofs and a structural-matching experiment that introduced invalid internal pairings are retained as failed approaches. The first full replay also exposed a test-harness omission: it submitted before engine-ready; the harness now obeys the host contract. None of those failed runs is counted as acceptance.

Vivado2025.2 can generate the included pcie_7x3.3 IP, but its synthesis still fails for lack of a device Synthesis license. An ordinary open-source hybrid frontend now successfully maps the full endpoint: Slang handles vendor SystemVerilog while standard Yosys handles the wrapper/engine and real-valued MMCM parameters. Native hardware primitives are preserved. Only vendor-default UNPLACED location parameters and diagnostic metadata are normalized; a local BRAM simulation-only parameter-check block is excluded from synthesis, preserving memory initialization. Generated AMD code and private interface views remain in the local tool cache and are not distributed as open-source code.

The current reset-v2 endpoint synthesis takes231.93seconds, has no reported final structural problems and passes an independent consumed-bit/driver/configuration audit. It retains onePCIe hard block, fourGTX channels, oneMMCM and40RAMB36 primitives (32MCPU plus8PCIe). Synthesis includes preoptimization unused-BRAM warnings and port-padding/resizing warnings; mapping is not a postmapping functional-equivalence proof. Device-only packing passes with explicitly hypothetical pins. Unconstrained packing fails because dedicated reference-clock pins cannot be assigned as ordinary IO. Neither result verifies PCB wiring, placement, routing or timing. No PCIe bitstream was generated or programmed.

Dependencies are pinned in `artifacts/BUILD-DEPENDENCY-REVISIONS.json`; BSD license notices are preserved in `licenses`. Root Python generators expect the isolated dependencies under build-deps and a prepared Python environment. Linux implementation helpers use the documented local cache paths. Reproduction requires a legitimate local AMD installation/IP generation; vendor files are intentionally absent from this source package.

## Board evidence and installation gate

The community OpenSourceSDRLab platform contains a candidate x4 mapping, but also placeholder Ethernet entries and a reset-voltage conflict: A12 is in bank 16, while the platform specifies LVCMOS18 and the BaseC manufacturer states bank 16 is fixed3.3V. This mapping is not approved for programming. ClockGTX legality alone cannot verify PCB lane order/polarity, reset routing or board revision.

A public BaseC project links to a OneDrive board-document archive. Anonymous retrieval attempts returnedHTTP 403/401; archive contents and revision are not verified. The exact schematic filename `Kintex7_BaseC_SCH.pdf` is cited in another owner's hardware audit. ExternalDC/slot power interaction remains unverified. Do not install the board or combine supplies on the strength of a reseller listing.

## Reset-v2 and digital clock-crossing checks

`rtl/mcpu_reset_sync.v` asserts transport reset asynchronously and releases it after three50MHz clock edges. It combines external PERST with the PCIe core's user reset. The retained engine is not reset; its existing quarantine drains any command already accepted. Staging/sequence metadata survive transport reset, while pending results and unaccepted transport transactions are discarded. An initial test incorrectly expected staging to clear; this was corrected to the established ABI rather than changing engine behavior.

Reset-unit tests pass in Icarus and XSim across19 assertion phases, a stopped clock and reassertion during release. A one-stage-output mutation fails the expected release-edge check. Synthesis preserves threeFDPE registers, ASYNC_REG=TRUE and SHREG_EXTRACT=NO on the chain; this does not establish their physical placement or MTBF.

The new `generate-cdc-boundary.py` uses the same pinned PHYRXDatapath/PHYTXDatapath classes and FIFO configuration as the endpoint, replacing the PCIe hard block with external stream/clock/reset inputs. Both fixture sets pass in Icarus and XSim at250MHz PCIe/50MHz system, plus XSim at166.6667MHz/45.4545MHz. Each clock scenario/simulator replays2,686 valid engine commands with full snapshots, backpressure, tag wrap, errors and pending-result reset recovery. The primitive simulations use locally installed AMD FDPE/glbl models, not redistributed vendor code. The harness waits for initial reset/FIFO release before injecting traffic; an initial test injected too early and timed out. Neither these digital simulations nor the emitter proof establishes analog metastability behavior, physical timing or actual link operation.

The reset-v2 TLP-only replay also passes both fixtures in both simulators. Current source-bound receipts are RESET-V2-ICARUS-*, XSIM-TLP-*, XSIM-CDC-*, RESET-SYNC-CHECKS and RESET-MAPPED-STRUCTURE. Earlier accepted sources/evidence are preserved in the pre-reset-v2 backup; failed hypotheses remain in logs/failed-experiments.

Still required: matching schematic/power review; verified GTX/refclock/PERST constraints; physical-flow verification beyond packing; validated clock/reset crossing and reset-release synchronization; resource/timing closure; initial enumeration/BAR loopback; host driver; bounded DMA correctness; CPU+MCPU end-to-end comparison. Flash writes are not part of this stage.
