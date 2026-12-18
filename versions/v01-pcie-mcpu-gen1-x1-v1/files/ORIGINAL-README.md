# Deployment update: persistent boot image programmed and SPI-boot verified

Approved flash deployment and full readback passed; SPI boot register checks passed; C11 restored and3969commands passed. See INSTALL-NEXT.md and hardware/approved-spi-boot/RESULT.json. The prior offline-only status below is retained as build history.

---

# MCPU Gen1 x1 candidate

This is the full unchanged candidate11 MCPU with a Gen1 x1 PCIe control interface. It has passed the listed offline checks. It has not been loaded onto the FPGA or tested in a PCIe slot. No DMA or onboard DDR3 support is added.

## What changed

The prior Gen2 interface missed its 250 MHz PIPE target. This isolated profile uses a separately AMD-generated Gen1-only native core, with maximum and target link speed Gen1, and a fixed125MHz PIPE buffer replacing the dynamic125/250MHz clock mux. User clock stays125MHz and MCPU clock stays50MHz. This trades link capability for a less demanding interface clock. Engine, mailbox and reset RTL hashes remain unchanged. It does not establish Gen2 operation or host speedup.

## Results

| Domain | Target MHz | Reported achievable MHz |
|---|---:|---:|
| MCPU | 50 | 58.53 |
| PCIe user | 125 | 146.78 |
| PIPE | 125 | 218.10 |
| Clock125 | 125 | 190.59 |

Achievable values are offline timing estimates, not actual operating frequencies. Implementation uses the conservative -1 timing database and the bit header names the board's -2 package. Placement318.25s, clock correction5.93s, routing641.48s. The minimum timing-report gate passes; this is not complete setup/hold/native-clock/CDC signoff.

All22376 packed fabric registers map to six reviewed clock domains. Three active MMCM output routes were independently walked to their BUFG inputs and avoid general IMUX/FAN routing. Final VCC7524/7524 and GND8323/8323 sinks routed, zero final holdouts; five local constant LUTs were used during repair.

Digital boundary regressions at125/50MHz passed1599 primary rows (1597 engine commands) and1089 context rows/commands, including158-byte snapshots. The simulated boundary replaces the physical PCIe hard block and excludes the actual MMCM/buffers and analog link; it is not a physical link or metastability test.

Native audit checks Gen1,x1,BAR0=4KiB,class058000,eight expected external pads with only native MGT TX outputs. Frame roundtrip verifies27850 frames/2812850 words excluding ECC word50 low13bits; deliberate bit corruption detected. SPI packaging checks all715402 IntelHEX records/checksums and exact BIN/bit payload identity. These checks do not prove RTL-to-silicon equivalence or actual PCB wiring.

## Candidate and recovery

Candidate: routes/seed-1-corrected/assembly/mcpu-gen1-x1.bit
SHA256: a70318f018a1e7e068dd362eac5a46bb159d38cb3a64e8ae1128535669541176

SPIx1 files and independent packaging audit are in deployment. They are prepared files only: no flash erase/program has been performed. Existing private flash backup is in ../backups/boot-flash-readonly-20261029T075230Z; both32MiB reads matched c5703edc29b2efb35fafc551d0294443561adba5baafad6e7526ed4448105665. Last physically validated application remains C11 on the bench.

## Before installation

Persistent programming needs separate explicit approval and a reviewed rollback procedure. Exact-revision power isolation and boot selection remain unverified. Manufacturer documents slot power for BaseC; initial installation should use slot power alone, with DC-IN/UART/JTAG USB disconnected and PC shut down/unplugged during insertion. Do not connect multiple power sources or hot-plug. Uncompressed SPIx1 boot may miss cold-start enumeration; a warm restart can be a diagnostic step, not a guarantee.

Windows can enumerate the endpoint but has no prepared kernel BAR driver. The native Linux client in ../pcie-linux-host-v1 can identify MCP1 and query it; WSL synthetic tests do not expose a Windows-owned physical endpoint. Stop all access before removal/reconfiguration. No host-memory DMA/bus mastering is needed for this control interface.

## Reproduction and provenance

EXPORT-MANIFEST.json binds exported files; reports bind tested inputs. Source generator imports the previously pinned Migen/LiteX/LitePCIe dependencies under the original local build-deps layout. gen1_phy.py is a modified BSD-2-Clause LitePCIe PHY with its original copyright/SPDX header preserved. AMD-generated core sources and private primitive interfaces are not redistributed here; they must be regenerated/obtained through the local AMD installation. The generated mixed bitstream is not claimed to be entirely open-source licensed. Original Gen2 and diagnostic projects are preserved separately.
