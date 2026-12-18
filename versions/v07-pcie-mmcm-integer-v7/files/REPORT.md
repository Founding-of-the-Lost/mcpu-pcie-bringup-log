# Integer-MMCM candidate and clock-path investigation

Date:2026-10-31. Current image is a temporary SRAM candidate; PCIe is not linked and Windows BAR/DMA/performance testing remains unavailable.

## Important new physical observation

After the user's host restart, v5 produced12 valid status packets with CPLLLOCK=1, power-down/reset deasserted, PERSTn released, MMCMLOCK=0, LTSSM0 and no link. The old fabric-reference counter remained zero. This demonstrates a native transceiver PLL can lock despite that counter; it does not prove continuous clock delivery or a measured100MHz frequency. Evidence:pcie-startup-sys50-v4/hardware/post-restart-20261031.

Reconfiguration with probe-only v6 then produced12 packets with CPLLLOCK=0, MMCMLOCK=0, no progress at the MMCM input, and MMCM reset/GT transmitter reset both low. Because the PLL did not relock after this configuration, those zero TXOUT samples do not isolate the downstream clock-manager problem under locked-PLL conditions. Host slot-clock behavior or initialization timing may matter; neither is proven.

## Candidate v7

The previous MMCM uses feedback multiplier12.5 with three used output dividers10, targeting125MHz from nominal100MHz. This toolchain emits fractional-enable features but POWER_REG0x0100; upstream comparisons report fractional MMCMs using different power settings, among other fractional encoding issues. This is a plausible issue, not a confirmed cause here.

V7 instead uses integer feedback multiplier10 and three used dividers8. The used125MHz targets remain the same; nominal internal VCO becomes1000MHz rather than1250MHz. Unused CLKOUT1 divider5 becomes4 to retain its modeled250MHz target. Exactly five native MMCM parameters change; inverse restoration matches the prior netlist exactly. No native transceiver, MCPU, probe or routing connection changes.

The already-routed v6 implementation is preserved. An explicitly un-routed fragment is generated ONLY to obtain the MMCM native configuration features; it is never assembled or programmed by itself. Only the MMCME2_ADV feature block from that fragment replaces the corresponding block in the complete routed FASM. All non-MMCM feature lines are preserved exactly in order. Exact FASM delta:15 removed,9 added, confined to this native macro. The MMCM internal feedback route and dedicated output-buffer routes remain unchanged.

## Checks and limitations

- Encoded feedback counter=10 and used output counters=8; no fractional enables/waveform fields remain. Integer POWER_REG0x0100 and FILTREG1_RESERVED0x008 are present.
- Prior v6 route passed all6 required reported clock targets. V7 inherits those routing/frequency checks because routing and used frequencies are unchanged. It is NOT a fresh full timing/CDC/hold signoff; hard-block jitter and behavior still require silicon testing.
- Native/pad/dedicated-clock audits pass on the updated parameter netlist.
- Complete27,850-frame/2,812,850-word configuration roundtrip passes excluding ECC bits; deliberate corruption is detected. This is not full RTL/silicon equivalence.
- FPGA temporary programming passes DONE/CRC/IDCODE checks.
-12 valid v7 pre-restart packets: system heartbeat progressing; CPLL/MMCM unlocked, MMCMreset/GTtxreset low, no TXOUT progress, LTSSM0/linkdown. No success is claimed from merely loading the image.
- A normal Windows UAC-elevated pnputil hardware scan was attempted as a possible alternative to reboot. Windows reported elevation canceled; pnputil did NOT run. The result file has completed=null, which is not success. No bypass or repeat elevation was attempted.
- No agent-triggered reboot, BIOS/security change, driver installation or SPI flash write occurred.

## Current state and next experiment

Current temporary image SHA256386e8bfcff0e484ed5413b533cb9762b528ebc690d643d48da8313f0d243c573.
V6 rollback SHA256ae1ad7cb75fa5465348676f5bfbc4191b7659c3d75f02ab8e32cd8b4982f320b.
V5 prior PLL-locked image SHA25640f6b153db2af6d0762fbf544e67c077b170323317f3d372976c20f087cb9640 retained.

Persistent boot flash remains the older Gen1 v1; power cycling discards the current candidate. Next controlled experiment: user-timed Windows Restart while keeping the FPGA/JTAG connected, then READ STATUS WITHOUT REPROGRAMMING. The helper hardware/check-after-restart-readonly.ps1 reads Windows boot/detection state and USER2 status only; syntax and expected/unrelated PCI vendor-ID controls pass. It does not load firmware or change host configuration.

PRIVATE DIAGNOSTIC LAYOUT: use hardware/read-txout.tcl and hardware/decode-txout.py. STATUS_LAYOUT=TXOUT_MMCM_RST_V1 is required. Bits36/37 mean MMCM_RST/GT_TX_RESET and the counter byte monitors the actual MMCM input via GTX TXOUTCLK/BUFG. Do not use prior v3 or v5 packet interpretations. The real PCIe MCPU control protocol is unchanged.

After restart, check CPLL lock, MMCM input progress, MMCM lock, native reset flags, LTSSM/link and Windows enumeration. If input progresses, estimate its frequency conditionally from Gray-byte progress relative to the known50MHz system clock, with aliasing and synchronization limits stated. Do not infer clock frequency from CPLLLOCK alone. Link-up is still only a prerequisite for host/application performance work.

## Provenance

Upstream MMCM investigation and comments, including fractional register comparisons and later board retest:
https://github.com/openXC7/nextpnr/issues/43
Pinned source examined:
https://github.com/openXC7/nextpnr-xilinx/blob/0eae9fbb19dfb83cdd30d5048d8b0ba744180ad0/xilinx/fasm.cc
Device specifications:
https://docs.amd.com/v/u/en-US/ds182_Kintex_7_Data_Sheet

These sources motivate this controlled alternative; they do not establish the cause on this board. No external implementation code was imported. Reports, source inputs, native fragment, exact changes, audit scripts, complete assembled image, frame receipts and physical logs are saved here and in backups/mmcm-integer-v7-20261031. No builds remain running.


## Warm-restart result (supersedes pending experiment)

84 valid retained-image samples: CPLL locked; MMCM unlocked; input counter fixed at nonzero Gray0x6f; PERSTn released; native MMCM/GT TX resets low; LTSSM0x08 Polling Compliance; no link or Windows endpoint. Includes60 varied-spacing samples. No reprogramming or flash/host changes. Full evidence and limits: hardware/post-restart-20261031/REPORT.md. Current configuration preserved; next useful change is independent startup-history instrumentation, not another identical restart.
