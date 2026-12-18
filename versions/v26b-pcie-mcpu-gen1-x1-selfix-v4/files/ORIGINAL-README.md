# MCPU Gen1 x1 PCIe - selector fix v4 (2026-11-12)

Source: pcie-mcpu-gen1-refclk1-v2 legacy nextpnr-xilinx route (bit sha 01410059...), unchanged except:
1. selector-fix.fasm: lane GTXE2_CHANNEL (tile GTX_CHANNEL_3_X219Y202) CPLLREFCLKSEL pins were unrouted
   (pack_io dropped their constant ties), so unconfigured IMUX inputs read 1 -> CPLLREFCLKSEL=111 (GTGREFCLK):
   the CPLL never saw the PCIe reference clock. Added the same 9 routing lines V24 uses -> 010 (GTREFCLK1).
   Decoded bit diff vs original = exactly INT_R_X89Y191.IMUX11.GFAN0 and IMUX15.GFAN1 (identical to V24 decode).
2. tools/fastboot.py: BSPI=0x26B + BSPI_READ and COR0 OSCFSEL=21 (SPI x4, ~50 MHz) copied from the vendor
   Vivado bitstream; frame data byte-identical. Old image needed ~36 s to boot from SPI x1 - far too slow for PCIe.
3. A himbaechel full re-route was tried and did not converge (overuse rising), so the legacy route was kept.

Flash: mcpu-selfix-fast.mcs (SPIx4) programmed + verified 2026-11-12, booted DONE=1 CRC=0.
bit sha256 e6ddf3ad98c98a8a65fcd56655335b2c144bbb17fc2c8ce4ab11b9c92109b871
Pre-vendor flash backup: ../backups/flash-backup-before-vendor-pcie-20261109
windows-driver/: mcpubar.sys (WDM, BAR0-only aligned 32-bit IOCTLs) + mcpupcie.exe client, built with mingw-w64 in WSL.
Not yet tested: enumeration, BAR access, MCPU commands over PCIe.

## fix2 (flashed 2026-11-12)
fix1 alone did not enumerate. Also removed GTX_COMMON_X219Y179.IBUFDS_GTE2_Y1.IN_USE with the V24 guarded tool normalize-ibuf-fabric-flag.py (refclk also feeds fabric cpllpd_refclk_inst; vendor and V24 both lack this flag). Decoded diff vs original = 3 features. bit sha256 8aebc91e76d1e25bfa1a878bf85be42275e635725ac43cd7f38c652e3fe04720

## fix3 (flashed 2026-11-12)
fix2 + 372 PCIE_INT_INTERFACE input-delay features (the hold fix that made V26 reach L0). Decoded diff vs fix2 = exactly those 372. bit sha256 b77b91db08c2fb5ed234806ce0234dd82a527cd98edbf2261d4a9f3b4fa08468
