from pathlib import Path
import json, hashlib, datetime
stage=Path(r'C:\Users\<user>\AppData\Local\Temp\mcpu-pcie-oob-free50-v12')
base=Path(r'<NAS>\FPGA')
backup=base/'backups'/'oob-free50-v12-qualified-20261103'
backup.mkdir(parents=True,exist_ok=True)
for name in ('CURRENT-STATUS.md','report.md'):
    src=base/name
    target=backup/('before-'+name)
    if not target.exists(): target.write_bytes(src.read_bytes())
report='''# Documented receiver-clock bypass v12 - 2026-11-03

A concrete, reversible repair candidate is loaded in FPGA SRAM. Its actual receiver OOB clock measures 50 MHz on hardware. PCIe has not linked or enumerated, and no warm restart has been performed with this candidate. This is a tested implementation of a repair hypothesis, not a demonstrated repair of the PCIe link.

## Intended change and source evidence

Native GTXE2_CHANNEL CLKRSVD[0] is connected to the board's existing buffered G22 50 MHz clock instead of the old divided PIPE clock. PCS_RSVD_ATTR remains 0x1cf: external OOB selection bit 3 and OOB power bit 8 remain enabled. All native parameters, PCIe reference connections, PLL/MMCM settings, resets, serial pins, and receiver tuning are unchanged.

The locally generated AMD pcie_s7_pipe_wrapper.v, lines 135-137, explicitly documents PCIE_OOBCLK_MODE=2 as 50.00 MHz with one BUFG; line 1641 bypasses the divider for modes other than 1. The GT wrapper selects CLKRSVD for nonzero modes. This direct native-input override implements that documented clock behavior while leaving the unused old divider in place. The wrapper parameter itself remains 1. USER3 reset/selector flags describe the legacy divider, not control of the new clock.

AMD source path: C:/Users/<user>/AppData/Local/Temp/mcpu-pcie-gen1-x1-v1/endpoint-ipgen/mcpu_gen1.gen/sources_1/ip/pcie_s7/source/pcie_s7_pipe_wrapper.v. Source facts are recorded in AMD-MODE2-SOURCE-FACTS.json. AMD UG476 documents CLKRSVD/OOB selection: https://docs.amd.com/api/khub/documents/SgVweevU5cLv0LyXoCVoPg/content . No upstream implementation code was imported for this change.

## Offline checks

Reverting the one native input bit exactly restores the qualified 50 MHz control-v11 input JSON. Removing the observer and reverting that bit exactly restores the v10 functional input. An independent review confirmed cell/parameter preservation and found no additional mode-2 dependency in the generated wrapper. Native input and observer share the same buffered source. The packed/routed path was traced to GTXE2_CHANNEL_X0Y3/CLKRSVD0.

Fresh placement and routing completed in 13.546 and 42.185 seconds. All seven required reported setup domains pass with unchanged targets, including the 125 MHz PIPE path (143.97 MHz reported achievable) and 50 MHz system path (77.89 MHz). Native clock/pad/receiver serialization audits pass. The 27,850-frame roundtrip passes. These checks do not establish full hold timing, CDC correctness, analog PHY performance, or protocol interoperability.

Candidate SHA-256: b1699ac77ccb2aa3a4077ae21c15a8f2068f01b20f2093252d28bad5acb23059.
Rollback v11 SHA-256: ebece9371eb8bff1cfc8139a5d65d83cda97869c3da8e604474d000523f52435.

## Physical measurements

Temporary programming completed with DONE=1 and CRC/IDCODE errors=0; initial temperature 28.9 C and VCCINT approximately 0.998 V. PHYSICAL-FREE50.json records 12 valid USER3 OOB and 12 valid USER2 frequency frames with no rejected frames. The new OOB path gives max/last 50,000 cycles per nominal 1 ms and advances continuously. The observer measures the actual native-input source; this does not independently prove analog idle-detection operation.

A standard Microsoft pnputil hardware scan completed successfully (exit 0). A subsequent collection, oob-post-restart-20261103-192740-*, again has 12 valid packets per channel, zero rejected packets, and 50,000-cycle OOB windows. The 16-bit cumulative window counters have saturated at 65,535 as designed. Main CPLL/MMCM are unlocked, observed reference/PIPE counters have no progress since programming, PERSTn is released, RX remains idle, and link is down. No present Windows VEN_10EE device was found. A successful scan/collection receipt is not a link-pass result.

Despite the reader filename, all v12 collections so far are PRE-RESTART. Windows last boot remains 2026-11-03 02:40:49 local. Earlier v10 retained-image startup data showed approximately 4.65 seconds of expected 100/125 MHz clock activity; that is historical evidence from another image, not a v12 startup result. External clock gating remains a hypothesis, not a proven cause.

## Recovery and next test

SPI boot flash is unchanged and still contains the older Gen1 v1 image. Use Windows Restart rather than shut down/power cycling to retain v12 SRAM. After restart, run check-after-restart-readonly.ps1 WITHOUT programming again; it collects boot/PnP data, USER3 OOB192, and USER2 frequency512. No application BARs or MCPU engine are active in this minimal link-isolation image; full MCPU source and prior tested images remain archived.

A one-time read-only collection helper has been staged and integration-tested. No startup registration or host restart has been performed. Any agent-initiated restart requires explicit user approval because the current Windows session may contain unsaved work. No unknown root-port reset, BIOS/security change, driver installation, or additional flash write was attempted.
'''
(stage/'REPORT.md').write_text(report,encoding='utf-8')
status='''## Latest: documented 50 MHz receiver-clock bypass v12 loaded; link not established (2026-11-03)

Current SRAM hash: b1699ac77ccb2aa3a4077ae21c15a8f2068f01b20f2093252d28bad5acb23059. Only the native OOB-clock input changes from the old divided clock to existing buffered board 50 MHz; AMD-generated wrapper documents this external-clock mode. Exact-inverse, independent review, native/pad/frame audits and all seven required setup domains pass. Physical reads confirm 50,000 OOB cycles per nominal ms, with 12 valid USER3 plus 12 valid USER2 packets and no rejected frames. Successful Windows hardware rescan did not start the main PCIe clock path: CPLL/MMCM unlocked, no reference/PIPE progress since reprogramming, RX idle, link down, no VEN_10EE device. This is a repair candidate, not a working PCIe result.

No v12 warm restart yet: last Windows boot is 2026-11-03 02:40:49 local. Next test is Windows Restart retaining SRAM, then pcie-oob-free50-v12/check-after-restart-readonly.ps1 WITHOUT reprogramming. A read-only collection helper is tested but not registered for startup. No agent restart executed. SPI flash remains older Gen1 v1; power cycling loses v12. USER3 flags still describe the unused legacy divider. Minimal link image has no application BAR/MCPU engine. Backups: backups/oob-free50-v12-qualified-20261103, with v11 rollback retained. Details and raw logs: pcie-oob-free50-v12/REPORT.md. Older pending actions below are historical. No build running.

'''
current=base/'CURRENT-STATUS.md'
if not current.read_text(encoding='utf-8-sig').startswith(status.splitlines()[0]):
    current.write_bytes(status.encode('utf-8')+current.read_bytes())
log=base/'report.md'
entry='\n\n## Documented OOB 50 MHz repair candidate, physical pre-restart checks - 2026-11-03\n\n'+status.split('\n\n',1)[1]+'\n'
if '## Documented OOB 50 MHz repair candidate, physical pre-restart checks - 2026-11-03' not in log.read_text(encoding='utf-8-sig'):
    with log.open('ab') as out: out.write(entry.encode('utf-8'))
print(json.dumps({'report_bytes':(stage/'REPORT.md').stat().st_size,'backup':str(backup),'flash_write':False,'restart_executed':False,'startup_registered':False},indent=2))
