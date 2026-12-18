# V14 startup result - 2026-11-05

## Retained v14 startup: clock-buffer repair confirmed, PCIe still down (2026-11-05)

Windows Restart booted at 11:40:29.500 Central (17:40:29.500 UTC). The automatic read-only collection began 162.782 seconds later and validated twelve records on each of three channels: 36 valid, zero invalid. Nothing programmed or reset the FPGA during this startup collection. The running-image identity follows the prior hash-verified v14 load and retained diagnostic history; this is not a fresh SRAM configuration readback.

| Measurement | Prior v13 startup | V14 startup |
| --- | ---: | ---: |
| Direct IBUF ODIV2 peak cycles/nominal ms | 0 | 49,909 |
| Direct ODIV2 expected approximately50MHz windows | 0 | 4,580 |
| Main MMCM locked nominal seconds | 4.6175662 | 4.58048024 |
| RXVALID cycles | 0 | 0 |
| RX electrical-idle-low cycles | 0 | 0 |
| PCIe link / Windows endpoint | Absent | Absent |

V14 also recorded 4,580 expected approximately100MHz TXOUT and125MHz PIPE windows (peaks99,817/124,771), one MMCM lock rise and one fall. Direct-reference last progress was system-ms79,254,256, within one nominalms of main clock loss. Independent monitors therefore now agree on reference activity followed by loss. The earlier all-zero direct counter was an instrumentation defect; the corrected startup result confirms the repair on the actual selected PCIe reference, beyond the earlier independent-oscillator comparison.

The receiver observer retained events in the PIPE clock domain across571,504,863 cycles. It recorded one TXDETECTRX rise,8,276 PHYSTATUS cycles and exactly one PHYSTATUS cycle carrying rawRXSTATUS011. The latter is consistent with local transmitter detection of far-end receiver termination, but concurrentP1/TXDETECTRX qualification was not retained. PHYSTATUS also reports other PHY operations, so8,276 is not a receiver-detection count. RXVALID and RX-electrical-idle-low counts both remainedzero. Stable sampled LTSSM is0x08, previous0x04. Current reference- and feedback-clock-loss flags arebothhigh; stale CPLLLOCK alone does not prove a running reference.

**Outcome:** the clock-buffer correction is real and the PCIe connection still fails. The evidence locates the unresolved problem before observed receive activity; it does not distinguish external lane/host behavior from incorrect PHY configuration or prove who stopped the clock. Counts use nominal50MHz board timing, not calibrated analog instruments. No full MCPU application, DMA, throughput or CPU benefit was tested. No SPI flash write, driver/BIOS change or further restart request occurred.

Raw capture, provenance and structured result: hardware/warm-restart-20261105/RESULT.json. A SHA256-verified duplicate is saved under ../backups/refclk-fabric-v14-startup-result-20261105. Preserve v14 while investigating an independent always-clocked internal SERDES loopback and auditing receiver configuration. Those are prospective tests, not completed work. Another identical restart is not recommended.

---

Historical pre-startup report follows; its pending-startup statements are superseded above.

# Clock-buffer correction and physical comparison - 2026-11-04

V14 is loaded in volatile SRAM, and the one-time startup reader is registered. Its correction is supported by a same-boot hardware comparison: the old scanner saw no reference-clock activity; the corrected scanner saw the board oscillator on D6/D5. PCIe remains unverified/down. No v14 host-startup capture has occurred.

## Established startup result before this correction

The retained v13 startup capture has twelve valid packets from each of three channels, no rejected packets and no Windows endpoint. Correct approximately100/125MHz clocks ran for4.6175662nominal seconds. New PIPE-domain retention shows one TXDETECTRX rise,8,290PHYSTATUS cycles, exactly one PHYSTATUS cycle with rawRXSTATUS011, zeroRXVALID and zeroRX-electrical-idle-low cycles. The011 result is consistent with far-end receiver detection; concurrentP1/TXDETECTRX was not retained, so it is not an unqualified proof. PHYSTATUS also reports other PHY operations;8,290 is not a detection count. Data: ../pcie-rx-diagnostic-v13/hardware/warm-restart-20261104.

The directODIV2 counter stayedzero while independent counters recorded running clocks. Its zero therefore could not establish absent physical reference. Earlier known50 calibration verified counter/transport but bypassed the actualODIV2buffer. This contradiction motivated the clock-buffer investigation.

## Specific implementation discrepancy

The pinned older nextpnr writer always emits IBUFDS_GTE2.IN_USE. Newer upstream implementation instead clears it whenever O or ODIV2 drives fabric logic, including simultaneous GTX reference use. It explicitly handles GTXE2_CHANNEL and GTXE2_COMMON. CEB itself was checked low through both logical connections and positive/negative serialized mux selections; no CEB inversion error was found.

Primary source: https://github.com/openXC7/nextpnr/blob/f6504d2913b10157c8e45eb9f6c4b5916d67ee23/himbaechel/uarch/xilinx/fasm.cc#L3271-L3311 . Research/source hashes and scope are in research/IBUFDS-FABRIC-SOURCE-PROVENANCE.json.

V14 removes only GTX_COMMON_X219Y179.IBUFDS_GTE2_Y1.IN_USE from qualified v13 FASM. Full input netlist, routed JSON and RTL are byte-identical. A complete serialized comparison using bitread-C includes checksums and confirms exactly one non-ECC configuration bit cleared: FAR0x00002c9f,word46,bit9. Five associated ECC bits change. All other settings/routes remain identical. Existing setup results are inherited; there was no new place-and-route claim. The frame roundtrip and receiver audit pass. See artifacts/SINGLE-FEATURE-BIT-AUDIT.json.

## Controlled physical test without restarting Windows

The already-qualified input-only scanner was compared against the same scanner with its four erroneous IN_USE features cleared. RTL, routing, shared COMMON settings and all nine input pads are preserved. It instantiates no PCIe block, GTX channel or serial transmitter. Its six setup domains and four output clock routes inherit the qualified baseline; exact frame comparison permits four non-ECC flag changes and their ECC updates.

| Condition | Valid packets | Rejected packets | Reference activity |
| --- | ---: | ---: | --- |
| Original scanner |20|0|No activity on any of four pairs|
| Corrected scanner |20|0|D6/D5 active; ODIV2 approximately78.115MHz|

Both phases occurred during the same Windows boot, with no cable/power/BIOS change. The observed divided clock implies approximately156.23MHz at the input, consistent with the advertised156.25MHz oscillator. This is a coarse relative counter estimate using nominal50MHz, not an externally calibrated measurement. One paired experiment on one board demonstrates a repaired fabric clock-observation path. It does not prove every input's clock source, selected PCIe reference behavior during boot, external lane continuity, SERDES receive quality or PCIe interoperability.

The corrected scanner has SHA256 d4da745e2528d2f748c123a6fab02101e3af06280ff8c078d3950799d8aa3bbb; original has b07c2c026eaa17ba0179f3cd6adc72b6de1097ed14f3f57d3b6be7b3217dc440. V14 was restored afterward, and all three diagnostic formats validated. Raw A/B logs and restoration receipt are in ../refclock-scan-fabric-v2/PHYSICAL-AB-COMPARISON.json.

## Permanent build guard and remaining test

The guarded normalizer is integrated before fasm2frames. Nineteen unit tests and assembly-stage replay tests pass: legacy v13 normalizes to byte-exact v14 FASM, correct v14 is a no-op, and unsupported/ambiguous cases are rejected. The implementation is original project code; no upstream implementation source was imported. Existing candidate bytes were preserved. Receipts: artifacts/NORMALIZER-REPLAY.json and tests/normalizer-integration/INTEGRATION-RESULT.json.

Current v14 SHA256071c1f56f98f5eac97bac8406d97e50f91bd2f4d4462893d491a0720a13fbf15. V13 rollbackSHAfed1ccfc3cb0ac25e7c4e98930f4a740bd9ecd097f802e6f3718598db41f7128 remains available. Physical programming/status and restoration checks pass, with36valid packets after restoration. The post-program selected PCIe reference is inactive and link down; the A/B result does not turn that into a successful PCIe result.

Next test is a retained-image Windows Restart, then check-after-restart-readonly.ps1 WITHOUT programming. HKCU RunOnce MCPU-v14-readonly-startup-status will collect USER4RX512v13, USER3OOB192v11 and USER2frequency512v10 at next login. The record versions remain unchanged because the logic is unchanged; file hashes/load receipts identify v14. A startup receipt means collection success, not link success. No restart has been performed for v14 and no SPI flash was written. Cold power loss still reloads the older persistent image.
