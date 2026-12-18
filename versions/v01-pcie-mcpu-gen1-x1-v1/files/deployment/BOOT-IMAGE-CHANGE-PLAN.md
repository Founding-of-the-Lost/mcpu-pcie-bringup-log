# Execution complete with user approval

The reviewed image was programmed, independently read back in full, booted from SPI, and C11 restored and retested. See ../hardware/approved-spi-boot/RESULT.json and ../INSTALL-NEXT.md. Original proposal follows as history.

---

# Proposed persistent boot-image change ? not executed

Purpose: retain the full Gen1 x1 MCPU PCIe image across power-off so the board can start from PCIe slot power without a programming USB cable. Existing factory flash contents would be replaced in the programmed image range. This is separate from the completed temporary JTAG load/restore test.

Candidate SPIx1 MCS: mcpu-gen1-x1-spi1-ihex.mcs
SHA256 d6941470c4a6723ba8e36da8d4b9460529a1130ad454e375d22504f7f4cecf3e
Candidate SPI payload:11443612bytes; BIN SHA25646e7509ccdade76e139dc8a89a1a4b1e55a1fdc517922f9e6fb2b362a3ae5cb4.
Candidate bitstream SHA256a70318f018a1e7e068dd362eac5a46bb159d38cb3a64e8ae1128535669541176.

Target: Digilent/<JTAG-SERIAL>,xc7k325t_0;32MiB Macronix JEDEC C22019. Reviewed Vivado profile mx25l25673g-spi-x1_x2_x4 aliases MX25L25645G. Read-only JTAG status reports mode pins M[2:0]=001 (Master SPI). Current image and candidate both pass configuration DONE/CRC checks; this does not validate cold SPI boot.

Recovery: two independent original32MiB reads remain in ../../backups/boot-flash-readonly-20261029T075230Z; both hashc5703edc29b2efb35fafc551d0294443561adba5baafad6e7526ed4448105665, rechecked before preparing this plan. Hash-verified C11 SRAM image remains available for JTAG recovery. C11 temporary loading does not restore original flash; persistent rollback requires reprogramming the saved full flash bytes and readback verification.

Proposed execution:
1. Remain on the existing bench supply/JTAG connections; do not install in PCIe or change supplies during flashing. Reverify target, image/recovery hashes and supply status.
2. Load AMD flash helper temporarily, read current flash before erasing, and require equality to the saved backup. If it differs, stop and preserve it without writing.
3. Program only the reviewed SPI image range and verify it with Vivado. Read back flash and independently compare programmed bytes to the exact SPI BIN payload; verify remaining contents against the expected preserved/erased range.
4. Restore C11 to SRAM and rerun a physical recovery test. Preserve all logs/readback receipts. The next power cycle would load the new persistent PCIe image.
5. Only after successful programming/readback: shut down/unplug the PC, disconnect board DC-IN/JTAG/UART USB, and install with slot power alone. No simultaneous supplies. Exact-revision isolation of USB/DC/slot remains unverified; manufacturer documents BaseC slot power.
6. Check enumeration before BAR access. Uncompressed SPIx1 configuration may be too late for cold enumeration; allow configuration to complete and use a warm restart as a diagnostic. No cold-boot discovery guarantee. Physical link, BAR access and functional MCPU tests must follow; no DMA is implemented.

Persistent change has not been performed. Earlier explicit permission covered flash readback with temporary helper and C11 restoration; this proposed action writes a different persistent boot image.
