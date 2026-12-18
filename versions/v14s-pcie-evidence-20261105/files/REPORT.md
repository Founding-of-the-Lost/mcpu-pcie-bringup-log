# PCIe evidence review - 2026-11-05

The unresolved task is PCIe link establishment. Recent work has focused on that interface; the MCPU application cannot be evaluated over PCIe until a link exists. This review collects additional host evidence and a fresh noninvasive hardware baseline. It does not report a fix.

## New collection

| Evidence | Result | Limit |
| --- | --- | --- |
| Present PCI inventory | 26 devices; no Xilinx endpoint | An inventory is not an electrical measurement |
| Root-bus bridge topology | Seven direct root-bus PCI bridges, six with enumerated children and one without | The empty bridge is not proved to be the FPGA's slot |
| System log since this boot | 306 events examined; none matched the PCI/WHEA/Kernel-PnP/ACPI provider filter | Pre-link problems may produce no event; silence does not clear the hardware |
| Three Kernel-PnP logs | 17 events examined; none identifies the Xilinx endpoint | Recorded virtual-network/USB warnings do not identify this PCIe failure |
| Live root link-property queries | Empty results on the queried roots; complete inventory exposes no root link-speed/width values | Empty means unavailable, not link speed zero |
| Link-property positive control | Existing NVIDIA endpoint returns speed encoding4 and width16 | Confirms usable endpoint property access, not FPGA/root-port health |
| Raw SMBIOS slot records | Seven generic names; decoded BDFs differ from misleading CIM values | They do not provide a trustworthy match to the four printed motherboard slot labels |
| Fresh FPGA baseline | 12 valid records per channel, 36 total, zero invalid | Reading existing telemetry is not a new loopback test |

The original host collector selected five root ports by friendly-name wording. Replay analysis includes the two CPU root bridges with different names and therefore finds seven. The raw original receipt retains its five name-matched count; ANALYSIS.json explicitly records the corrected structural count. The temporary summary's null-child counting ambiguity is corrected by deriving child lists from raw property data. No root device was reset based on a guessed slot assignment.

Current FPGA capture: collection-20261105-125010. It occurred during the same Windows boot as collection-20261105-114312. Across all fresh packets, retained clock/PHY/event history is unchanged; system heartbeat continues. No new receive-valid or electrical-idle-low event appeared. Expected reference and internal clock windows remain4580, with4.58048024nominal seconds MMCMlock accumulated during startup. This is a confirmed persistent failure after startup, not a second startup trial. No programming, FPGA reset, flash write, Windows restart, PCI rescan, BIOS change or driver installation occurred during this evidence collection.

## What the recorded state actually means

AMD PG0543.3 defines the stable raw state0x08 as Polling Compliance, Send_Pattern, and0x04 as Polling Active. That identifies the states recorded by our existing observer. It does not provide a complete transition trace or prove that a valid serial pattern reached the motherboard. Intermediate states can be missed by the independent observer.

The clock-observation repair is established, but the FPGA still reports no incoming receive activity. One PHYSTATUS/raw011 result remains consistent with local transmitter receiver detection. Our packet does not retain concurrent power-state/TXDETECTRX qualification, so the detection result is not yet fully qualified. PHYSTATUS totals include unrelated PHY operations and must not be treated as received packets or repeated successful detections.

The data does not establish whether the motherboard detected the FPGA receiver, whether it transmitted training sequences, whether the FPGA receiver/termination was configured and powered correctly, or whether the serialized configuration exactly reproduces a known-good AMD implementation. It also does not establish why the reference clock stops after the failed startup. Its disappearance might follow failed training; we have not proved it initiated the failure.

## Data that will distinguish the remaining causes

1. Independently clocked internal transceiver test: use the known onboard source, qualify the physical reference route and initialization, then require live data/checker progress, a clean interval, forced-error detection and clean recovery. The existing generated profile is only preparation. No clock-only or PRBS test image has been routed or run. An inhibited loopback failure would be inconclusive if inhibition suppresses the internal path.
2. Time-ordered startup evidence: record PERST changes, reference progress, PLL lock/loss, TX/RX reset and user-ready, same-PIPE-cycle receiver-detect control/power/result, transmit data/control activity, receive activity, and LTSSM changes. Preserve timestamps and overflow counts after clocks stop; distinguish independent system-clock observations from native PIPE-clock events. Check reset-release timing against AMD's startup requirements. A full trace should resolve ordering, not merely add another cumulative counter.
3. Independent known-good control: a tested PCIe image for the exact board/revision would separate board/host compatibility from our implementation flow. Current source/default/frame checks are useful but are not an independent vendor-generated configuration comparison. Public manufacturer material lists the example but the inspected page does not provide its bitstream. No vendor message has been sent.

The next physical experiment should answer one of these questions with a documented pass/fail interpretation. Repeating the same restart, installing an endpoint function driver before enumeration, or collecting more identical steady-state snapshots will not establish the missing training sequence. Current v14 stays loaded; another restart is not requested by this report.

Sources and exact scope are recorded in SOURCES.json. Raw OS properties, event XML, both FPGA captures and a replay analyzer are preserved alongside this report. ANALYSIS.json's pass means dataset consistency only. Nothing here is a PCIe-throughput, DMA, MCPU performance or energy result.
