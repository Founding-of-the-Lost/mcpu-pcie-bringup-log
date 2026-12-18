# PCIe installation checkpoint

Windows does not need to restart for offline preparation. Do not update FTDI, reboot, install drivers, or change BIOS settings as part of this preparation.

## Accepted evidence

The Gen2 x1 PCD1 diagnostic has an offline routed implementation meeting the reported clock constraints (250 MHz PIPE requirement, 253.55 MHz achieved). Its bitstream SHA-256 is e23016c534cb3d03117701af18c4b0464e6238764c33a33bbcf1ac7127e56bdb. Frame roundtrip and native configuration audits passed. This is a transport echo diagnostic, not the MCPU or proof of a physical PCIe link.

The full C11 MCPU x1 implementation has NOT closed timing: best 245.4 MHz against 250 MHz; two further seeds reached 217.86 and 223.71 MHz. Do not program these failed builds. C11 remains the last physically tested running design. After flash readback and restoration, three physical campaigns passed 3,969 commands.

Two independent 32 MiB boot-flash reads match SHA-256 c5703edc29b2efb35fafc551d0294443561adba5baafad6e7526ed4448105665. Backups are in backups/boot-flash-readonly-20261029T075230Z. The original flash was not erased or programmed. Preserve these private recovery files.

## Prepared host test

../pcie-linux-host-v1 contains a static Linux x86_64 BAR client, 11 passing synthetic Linux tests, and usage instructions. It can identify PCD1 and perform an echo, or identify MCP1 and query it. WSL testing does not expose a Windows-owned physical PCIe card. A native Linux boot or a proper Windows kernel BAR driver is still needed for actual mailbox access. No Windows driver has been installed; enumeration alone is possible in Windows.

## Remaining gates before physical installation

1. Resolve exact-board power selection and SPI boot behavior. The board-family reference supports slot power; simultaneous external DC/USB power isolation remains unverified. Do not combine supplies based on the listing.
2. Review a persistent diagnostic programming and rollback procedure against the saved flash profile and hashes. Offline SPIx1 BIN/MCS packages are in deployment; their presence does not authorize flash erasure or programming. Obtain explicit approval before changing persistent boot contents.
3. Confirm usable physical slot clearance. MSI lists PCI_E3 as electrical x4; the diagnostic uses lane 0 only. Related-board pin references and package legality are checked, but the user's exact PCB traces are not independently verified.
4. After an accepted boot image is deployed and verified, fully shut down, disconnect AC, and disconnect DC-IN, UART USB and JTAG USB before installing. Initial slot test uses slot power alone. Do not hot-plug. Secure the board so exposed conductors cannot contact the chassis.
5. On boot, check enumeration for vendor 10ee/device 7021, negotiated speed/width and errors. If absent, a warm restart may distinguish slow FPGA configuration from other causes; absence alone does not identify the cause. No initial cold-boot discovery is guaranteed.
6. Use the native Linux client for identity and a single echo before repeated transport tests. Preserve logs and pending commands; never reconfigure or remove the FPGA while BAR memory is mapped.

## Recovery and limits

If the card prevents boot, shut down and disconnect AC before removing it. Recover on the bench using the known JTAG connection, the hash-verified C11 image, and the saved boot-flash backup. Restoration of persistent flash is a separate deliberate write operation requiring a verified device/profile and approval. Loading C11 over JTAG alone does not restore persistent flash.

No PCIe image has been loaded, no actual PCIe link or DMA has been tested, and no PCIe CPU-speedup claim is justified. Onboard DDR3 is not initialized. Diagnostic success would establish a transport path only.
