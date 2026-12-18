# Controlled PCIe startup-clock and native-control investigation

Date:2026-10-30. PCIe link/Windows enumeration still unproven; no improvement in link state yet.

## New evidence

The on-chip JTAG probe now directly samples GTXE2_CHANNEL.CPLLPD and CPLLRESET. With the startup sequence clocked from the known50MHz board clock,12 valid physical samples show BOTH LOW: power-down deasserted and reset released. PERSTn is high, CPLL/MMCM remain unlocked, LTSSM0 and link down. System heartbeat advances; fabric reference heartbeat remains zero. Windows still has no present VEN_10EE device.

This verifies release of the native controls, not the existence, frequency, or integrity of the external clock. A host warm restart with this newly enabled startup path is the next controlled test: previous host restart occurred before this change, and the slot clock may have been disabled after that failed initialization. That gating explanation remains a hypothesis. No reboot was initiated by the agent.

## Change and validation

Variant v4 changes exactly9 clock-input connections of the vendor startup shift-register implementation from the suspect100MHz buffered reference to working system50MHz. All native transceiver parameters/reference-clock connections/pads and MCPU logic remain unchanged. Exact inverse restores the prior netlist. Physical slice clock compatibility passes.

Simulation uses the actual locally generated vendor startup module: power-down deasserts after96cycles, reset asserts at120cycles and deasserts at128cycles. At50MHz these transitions take twice as long (PD1910ns; reset2390..2550ns). The stopped-clock negative control stays powered down. This is source-level sequence testing, not analog PCIe simulation.

Variant v4 passes all7 required reported clock domains, native/pad/dedicated-MMCM-route checks, and full27,850-frame configuration roundtrip excluding ECC bits with deliberate corruption detected. Physical v4 load passes DONE/CRC checks but does not establish a link.

Variant v5 changes only TWO first-stage probe synchronizer data inputs, to sample actual CPLLPD/CPLLRESET. Native controls themselves are untouched. Exact inverse restores v4. Required reported clock domains pass (system60.49/50MHz,user173.82/125,PIPE204.46/125,clk125212.13/125,reference-counter238.38/100,JTAG295.42/50,PCIe-input1428.57/100). These are partial tool timing checks, not complete signoff. Configuration-frame roundtrip and negative corruption control pass.

An attempted reuse of fully routed JSON failed a nextpnr first_dot assertion. That attempt is retained; a fresh route succeeded instead. No failed build was loaded.

## Current image and decoder

Current SRAM: native-control diagnostic v5 SHA25640f6b153db2af6d0762fbf544e67c077b170323317f3d372976c20f087cb9640.
Rollback v4 SHA25679ed6790c825e9ddee8ff78affb1978f5ce3d53b7d382bab7770c369ded5947a.
Earlier v3 SHA2565d32d6552c1d3f9e2bfc836938fbf9e08b15c375aea3677debc8bb4befda4c44 retained.

IMPORTANT: v5 is a PRIVATE ALTERNATE diagnostic layout. Its64-bit USER2 packet still has the same magic/version, but bits36/37 now mean CPLLPD/CPLLRESET, NOT RXelectricalIdle/userReset. Use only read-pd-reset.tcl and decode-pd-reset.py; parser requires STATUS_LAYOUT=STARTUP_PD_RST_V1 and validates the new labels. The MCPU PCIe control interface is unchanged. Do not use the earlier generic diagnostic decoder on this image.

Persistent flash remains older Gen1 v1, SHAa70318f018a1e7e068dd362eac5a46bb159d38cb3a64e8ae1128535669541176. A power cycle discards current corrections. Use Windows Restart for the pending controlled host test, leave board/JTAG connected, and do not move hardware while powered.

## Source review and qualifications

The upstream report describes a similar dead fabric clock holding startup power-down asserted on Artix hardware:
https://github.com/openXC7/nextpnr-xilinx/issues/100
The maintainer reports a bitstream-level fix with a silicon caveat. Our GTX routed graph contains an explicit dedicated path, so we cannot claim the exact same defect. The controlled startup-clock bypass was used to test its consequences on this board, not to assume that diagnosis.

https://github.com/chili-chips-ba/openPCIE/blob/main/4.build/hw_build.openXC7/README.md describes a related startup-clock workaround on different hardware. No external HDL was imported.

The newer ODIV2 selection database fix is already present locally, so the earlier divided-output scanner did use the divided selection; no database upgrade was applied:
https://github.com/openXC7/prjxray-db/pull/41

A matching-named numeric GTX FASM/parameter audit passes142 comparisons after explicit field encodings are applied. This is not complete native-block equivalence. Motherboard present-root-port child inspection identifies NIC/Wi-Fi/NVMe children and one empty port but does not map the FPGA's physical slot unambiguously. MSI lists E3 as x4 and E4 as x1 electrically, both relevant to physical slot identification:
https://ca.msi.com/Motherboard/PRO-Z790-A-MAX-WIFI/Specification

No flash writes, BIOS/security changes, driver installation, root-port reset, or host reboot occurred during this experiment. All current images, rollbacks, test receipts and hardware logs are backed up. No build is left running.
