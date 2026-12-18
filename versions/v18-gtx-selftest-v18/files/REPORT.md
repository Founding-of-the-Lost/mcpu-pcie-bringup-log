# V18: original PCIe lane0 internal PCS-loopback test

Derived from the three-load passing v17R4 control. GT siteX0Y3 is original PCIe lane0. Near-end PCS loopback001, TXINHIBIT1, reference onboard D6/D5(156.25MHz nominal) supplied through GTNORTHREFCLK0/CPLLREFCLKSEL011. Native TXOUTCLK supplies user clock. Local source COMMON remains quad1 with reference enabled; quad0 COMMON provides bias with QPLL powered down and no unnecessary QPLL reference. The initial attempt connecting a reference to that powered-down QPLL failed packing; logs preserved.

Offline simulation, setup/routing/frame/selected serialization checks passed. The neighboring-quad reference is an additional hardware hypothesis: successful routing is not proof of a running CPLL. Actual locks, clean windows and deliberate-error response are required for a pass. No external link/analog/PCIe application proof. Packet version18, config1. Temporary SRAM only with unconditional verified v16 restoration.

## V18 first physical result
12valid snapshots, heartbeat, independent MMCM lock; CPLL did not lock, resets did not finish and test counters remained0. This does not test or condemn lane0 data-path health. V16 restored/verified; no reboot or flash write. The reference source is in quad1 above destinationquad0. UG476 calls the relevant input GTSOUTHREFCLK0 (south-bound from quad above), selector101; this attempt incorrectly used GTNORTHREFCLK0/011. R2 corrects that error and is under offline qualification.
