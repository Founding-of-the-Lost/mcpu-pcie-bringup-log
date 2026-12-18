# Installed PCIe clock investigation — 2026-10-30

## Result
PCIe communication is not working yet. A read-only on-chip JTAG probe now provides physical evidence that narrows the problem to the PCIe reference-clock path before link training.

The current temporary FPGA SRAM image is `5d32d6552c1d3f9e2bfc836938fbf9e08b15c375aea3677debc8bb4befda4c44`. It contains the corrected reference-index Gen1 x1 MCPU plus the diagnostic probe. The persistent SPI image remains the earlier Gen1 v1; it has not been updated during this investigation. Power cycling therefore restores the older image.

## Physical tests

| Test | Evidence | Outcome |
|---|---|---|
| Actual PCIe reference probe, first read | 12 valid USER2 packets | System50MHz heartbeat advances; reference heartbeat zero; CPLL/MMCM unlocked; PERSTn high; user_reset high; LTSSM0; link down |
| Independent repeat | 12 valid packets | Same status |
| Positive control | Change only 24 diagnostic counter FF clock inputs from PCIe reference to known system50MHz | 12/12 reference Gray bytes exactly match Gray encoding of system progress byte; monitor works physically |
| Restore actual reference probe | 12 valid packets | Reference heartbeat returns to zero; system heartbeat still advances; both locks remain low |
| Windows enumeration | Present-device query before and after testing | No present PCI VEN_10EE endpoint |
| FPGA configuration checks | Vivado after each temporary load | DONE asserted, CRC/IDCODE/overtemperature fault flags clear; rollback path available |

Positive-control image SHA256: `f6a7bf7d4ac59f7e8c9c79a86dec8fa22e4076f3f11445d5f4e0f60f10b63a7c`. This is a diagnostic control, not a PCIe repair. It was removed and the actual-reference image restored successfully.

All JTAG status reads used 3MHz. Across the actual-reference/control/restore sequence there are 48 valid status packets, including 12 positive-control samples. LTSSM is sampled asynchronously; repeated stable status is informative but this is not a protocol analyzer.

## Offline checks and corrections

- Diagnostic wiring additions preserve the original MCPU/native PCIe netlist exactly when removed.
- Fixed a diagnostic merge allocation error: new wire identifiers must exceed every original net, port, and cell identifier, including unused named nets. Rejected builds retained.
- Rejected the carry-counter build because the router reported no interior paths for its reference counter. Rebuilt diagnostic counters with LUT logic so timing is actually reported.
- Final actual-reference route reported seven required clock domains passing: system56.25/50MHz, user173.82/125, PIPE208.12/125, clk125218.53/125, PCIe input1428.57/100, diagnostic reference238.38/100, JTAG295.42/50. Numbers are reported Fmax/required frequency, not measured silicon speed or complete timing signoff.
- Verified BSCAN USER2 and native site; audited physical MMCM-to-buffer paths and expected pads.
- Both actual and positive-control images passed 27,850-frame, 2,812,850-word configuration round trips excluding ECC bits. Deliberate bit corruption was detected. This is not full RTL or silicon equivalence proof.

## Interpretation and next breakpoint

The actual monitored PCIe reference-clock path is not progressing, and the positive control demonstrates the readout chain works. This does not distinguish motherboard clock gating, incorrect board reference-pin assumptions, or a fault/misconfiguration in the physical input path. The IBUFDS_GTE2 enable is tied low and its emitted defaults match AMD documentation; that excludes a simple disabled-enable mistake, not all implementation faults.

The motherboard may have disabled a slot clock after failing to find the original boot image. That is a hypothesis, not a demonstrated cause. A warm restart with the corrected SRAM image retained is the next controlled host-level experiment when the user is available. No reboot was performed while the user was away. Do not power off or move the board while testing; power cycling loses this temporary image. If a warm restart does not produce reference progress, investigate exact board reference routing and motherboard slot clock settings before more MCPU changes.

No BIOS changes, security changes, driver installations, persistent flash writes, or changes to other host devices were performed. PCIe throughput, BAR access, DMA, whole-PC acceleration, and energy savings remain untested.

## Primary references

- AMD UG953 IBUFDS_GTE2: https://docs.amd.com/r/2024.1-English/ug953-vivado-7series-libraries/IBUFDS_GTE2
- AMD PG054: https://www.amd.com/content/dam/xilinx/support/documents/ip_documentation/pcie_7x/v3_3/pg054-7series-pcie.pdf
- Intel700-series PCH clock/clock-request documentation: https://cdrdv2-public.intel.com/743835/743835-004.pdf

These documents support the debugging method and possible clock-management mechanisms; they do not establish the exact board wiring or current motherboard clock state.
