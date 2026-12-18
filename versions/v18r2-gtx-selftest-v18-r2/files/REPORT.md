# V18: original PCIe lane0 internal PCS-loopback test

Derived from the three-load passing v17R4 control. GT siteX0Y3 is original PCIe lane0. Near-end PCS loopback001, TXINHIBIT1, reference onboard D6/D5(156.25MHz nominal) supplied through GTNORTHREFCLK0/CPLLREFCLKSEL011. Native TXOUTCLK supplies user clock. Local source COMMON remains quad1 with reference enabled; quad0 COMMON provides bias with QPLL powered down and no unnecessary QPLL reference. The initial attempt connecting a reference to that powered-down QPLL failed packing; logs preserved.

Offline simulation, setup/routing/frame/selected serialization checks passed. The neighboring-quad reference is an additional hardware hypothesis: successful routing is not proof of a running CPLL. Actual locks, clean windows and deliberate-error response are required for a pass. No external link/analog/PCIe application proof. Packet version18, config1. Temporary SRAM only with unconditional verified v16 restoration.

## V18 first physical result
12valid snapshots, heartbeat, independent MMCM lock; CPLL did not lock, resets did not finish and test counters remained0. This does not test or condemn lane0 data-path health. V16 restored/verified; no reboot or flash write. The reference source is in quad1 above destinationquad0. UG476 calls the relevant input GTSOUTHREFCLK0 (south-bound from quad above), selector101; this attempt incorrectly used GTNORTHREFCLK0/011. R2 corrects that error and is under offline qualification.

## V18R2 candidate
Reference direction corrected to GTSOUTHREFCLK0/CPLLREFCLKSEL101: sourcequad1 is above destinationquad0, per UG476 clock direction definitions. Initial V18 north-reference results above are historical and do not apply as a hardware result for this candidate. Simulation, reported setup, implementation and selected serialization gates passed. Hardware result pending.

## V18R2 physical result ? November6,2026
12/12 valid packets and advancing heartbeat. MMCM locked, but lane0 CPLL did not lock; RX/TX reset completion false, all test counters0. Correcting the neighboring-reference direction alone did not establish a usable clock in this implementation. No lane0 PRBS result is available, and this does not imply damaged hardware. Earlier PCIe startup captures did show locks on this lane with the host reference. V16 restored with DONE/CRC/ID/temperature/core-voltage checks. No restart or SPI write.

Break point: V17R4 is now a known-good internal PCS PRBS control, passing three separate initializations on GTX_X0Y4 with native user clock and injected-error response. Moving that test to original PCIe GTX_X0Y3 is blocked at the neighboring-reference setup, before data testing. Do not confuse this with the original PCIe failure, where the local host reference does run briefly. Further work should establish clock delivery to that test or use a documented internal-testing clock path, not repeat identical Windows restarts or declare a working external link.
