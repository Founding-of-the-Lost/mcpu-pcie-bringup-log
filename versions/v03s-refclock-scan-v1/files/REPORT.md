# Four-pair transceiver clock-input investigation

Date:2026-10-30. PCIe communication is still not working.

## Physical result

A temporary standalone FPGA diagnostic monitored all four bonded MGT reference-clock differential input pairs in the XC7K325T FFG676 package: H6/H5, K6/K5, D6/D5, F6/F5. All normal external pads were inputs. No GTX channel, PCIe transmitter, GPIO output, host driver, or flash programming was used.

| Test | Samples | Result |
|---|---:|---|
| Existing MCPU diagnostic at start |12| System heartbeat advances; monitored PCIe reference remains zero; CPLL/MMCM unlocked; reset released; LTSSM0; no link |
| Standalone direct-output scan with shared receiver defaults |20| All four reference counters stay zero; system heartbeat advances; all packets valid |
| Standalone divided-output scan with shared receiver defaults |20| All four reference counters stay zero; system heartbeat advances; all packets valid |
| Restored original MCPU diagnostic |12| System heartbeat advances; same absent reference progress and unlocked PLLs |

The physical monitor positive control from the preceding investigation remains relevant: all12 samples matched the known50MHz system clock exactly. The new96-bit four-input packet protocol was separately simulated with active and stopped clocks and all four fields checked. The Gray-byte decoder passed exhaustive256-value conversion checks. Neither these controls nor configuration roundtrips prove the analog receiver implementation is correct.

No alternate active MGT reference input was found by these monitors. This is NOT a direct oscilloscope measurement and does not prove the motherboard is electrically supplying no clock. Motherboard clock/slot behavior, exact board routing, and open-source implementation limitations remain possible. Windows still has no present PCI VEN_10EE endpoint. Its last-boot timestamp changed since the previous checkpoint, while the USER2 diagnostic remains running; the monitored condition persists after that host boot.

## Diagnostic correction and rejected attempts

The initial standalone scan lacked shared receiver settings because the pinned nextpnr backend writes CLKSWING_CFG from its GTXE2_COMMON emitter, not its IBUFDS_GTE2 emitter. Its all-zero result is retained but is not counted as qualified evidence above.

A four-bit CLKSWING-only correction was assembled and frame-delta checked but NOT loaded. Instead, the qualified scanners explicitly instantiate retained, powered-down GTXE2_COMMON macros in both quads so shared swing and bias defaults are emitted by the backend. Audits check both physical COMMON locations and emitted CLKSWING11/BIAS_CFG0x40000001000. An intermediate build removed unused COMMON macros and was rejected by the feature audit; the retained version passed.

Primary backend source: https://github.com/openXC7/nextpnr-xilinx/blob/0eae9fbb19dfb83cdd30d5048d8b0ba744180ad0/xilinx/fasm.cc
The full MCPU image already had its shared receiver defaults; this diagnostic correction does not fix its PCIe link.

## Validation and images

Both qualified scanners passed reported timing for system50MHz, JTAG50MHz, and all four reference-counter domains at a conservative200MHz budget. The divided scan verifies each counter BUFG is connected to its own IBUFDS_GTE2 ODIV2. Both images pass full configuration-frame roundtrips excluding ECC bits, with deliberate corruption detected. These are partial checks, not complete timing or silicon signoff.

- Shared-default direct scan SHA256:525abf679fbe4117c6b23943803329350ae3d74679c2467a19e97c6ce7d7e2fd
- Shared-default divided scan SHA256:b07c2c026eaa17ba0179f3cd6adc72b6de1097ed14f3f57d3b6be7b3217dc440
- Restored MCPU diagnostic SHA256:5d32d6552c1d3f9e2bfc836938fbf9e08b15c375aea3677debc8bb4befda4c44

Temporary programming passed DONE/CRC/IDCODE checks. Monitoring during shared scan:29.8C,VCCINT0.998V,VCCAUX1.805V,VCCBRAM0.999V; these are not power measurements. Final MCPU restoration passed configuration checks and12 valid physical status reads. Persistent SPI flash remains the old Gen1 v1 image; power cycling loses this corrected diagnostic image.

## Host checks and next useful work

The active Windows AC power plan already has PCIe Link State Power Management OFF. No power-plan changes were made. No reboot, BIOS setting, security setting, driver install, root-port reset, or flash write was performed during this session.

The next useful breakpoint is motherboard/board reference-clock verification: inspect exact slot and firmware clock settings with the user, obtain exact-revision schematic information, or measure the slot/board clock with suitable equipment. Do not assume that changing MCPU filter logic or increasing compute will resolve this pre-link clock issue. Do not move the installed board while powered.

Raw qualified build backups:backups/refclock-scan-shared-defaults-20261030 and backups/refclock-scan-divided-20261030. Rejected initial source/build retained in backups/refclock-scan-v1-20261030. Sources, protocol tests, decoder, load/read/restore logs and decoded hardware samples accompany this report.
