# Startup-history diagnostic v8

Offline build in progress, 2026-10-31. Do not program until simulation, merge, route/timing, native/pad/clock, and independent frame serialization checks pass. Current physical FPGA remains v7; no flash writes.

Purpose: distinguish historical and current PCIe clock activity. This does not attempt another PHY fix. Functional design retains the previously qualified nine startup clock moves to50MHz and five integer-MMCM parameter changes; inverse merge audit restores the v2 input exactly after removing the probe and reverting those changes. Existing native outputs/controls are observed; no new native output port or functional feedback is added. Probe adds1266 mapped cells. Placement/routing changes require fresh timing checks.

Simulation: history core passes stopped-at-start, running, stopped, resumed clocks; a temporary MMCM lock; persistent high/low flags; first-event timestamp retention; previous sampled LTSSM; Gray rollover. Handshake simulation passes coherent256-bit capture, busy-zero rejection/recovery, serial LSB order and unselected capture. Five decoder tests cover65536 Gray encodings plus24-bit boundaries, malformed/old identities, reserved fields, missing timestamps and32-bit millisecond wrapping. These do not simulate native GTX/MMCM analog behavior, physical BSCAN or prove CDC timing.

Private USER2 format,256bits, LSBfirst; magic4d435048, version8. Mandatory marker HISTORY256_V8. Old64-bit readers/decoders are incompatible and must not be used. Capture requests a fresh snapshot and returns the previous ready snapshot; first response can be zero and busy responses are zero.

Fields:31:0 magic;39:32 version;55:40 live flags;71:56 ever-high flags;87:72 ever-low flags;119:88 system_ms;143:120 full synchronized24-bit registered TXOUT Gray count;175:144 last observed progress_ms;207:176 first MMCM-lock_ms;239:208 first CPLL-lock_ms;245:240 sampled LTSSM;251:246 previous sampled LTSSM;252 progress-ever;253 MMCM-ever;254 CPLL-ever;255 reserved0.

Flags bit0 PERSTn,1MMCMlock,2CPLLlock,3link,4MMCMreset,5GTtxreset,6TXPD0,7TXPD1,8TXuserrdy,9TXresetdone,10RXidle,11CPLLpowerdown,12CPLLreset,13userreset,14reserved0,15RXresetdone. Timestamps resolution1ms from nominal50MHz board clock, wrap after2^32ms. A timestamp of0 is valid when its corresponding seen bit is set. Sticky-low flags are gated until the synchronizer pipeline becomes valid, preventing false initialization history. Short pulses can be missed. Asynchronous sampled multibit LTSSM/flags do not establish cycle-accurate ordering. Registered Gray bus crosses via two stages; routing skew/metastability require physical CDC review beyond digital tests.

TX count wraps every2^24 clock cycles. Comparing full Gray counts each50MHz tick reduces the previous high-byte alias issue, but does not establish an analog clock frequency or cover arbitrary clocks. last_progress means a sampled count change, not an independently measured final edge. Avoid subtracting first-event timestamps across rollover without considering modulo ordering.

Current build uses pinned classic nextpnr/openXC7 and source/db revisions inherited from v7. No external HDL imported. Native licenses and final project distribution licensing remain as previously recorded.


## First route rejected (2026-11-01)
Seed1 placement289.36s and route797.27s completed, but required50MHz system domain achieved48.77MHz. Other five reported domains passed their targets. Critical path is existing fabric_engine logic:1.4ns logic plus19.1ns routing; no history-probe cell on the reported path. Candidate was not assembled/programmed. Retry seed2 with identical RTL, connections and clock constraints; seed1 results and tool revisions preserved. This is a placement hypothesis, not a proven fix.


## Qualified and temporarily loaded (2026-11-01)

Seed2 fresh placement327.37s, routing962.41s. Required reported MHz achieved/target: system61.93/50, user176.93/125, clk125193.05/125, PIPE184.67/125, MMCM-input239.01/100, JTAG105.13/50. All six clock coverage checks, no-functional-feedback/inverse audit, native/pad/dedicated-MMCM-route audit pass. Frame roundtrip27850frames/2812850words passes excluding ECCword50low13, negative corruption detected. This is setup Fmax evidence, not complete hold/CDC/analog signoff.

Temporary SRAM candidate SHA256 `3ee04263dbe2e87d482b5fc9afe0a000a182c1b3f0de1ce4286f3e218c7baad3`. Vivado programming DONE/CRC/IDCODE checks pass; temperature34.5C, VCCINT0.995V. No flash write. V7 rollback hash verified and retained.

Initial hardware12/12 valid256-bit packets: system milliseconds progress14261..14940; CPLL and MMCM never-locked flags false, TXOUT count0/progress-ever false, PERSTn1, MMCM reset0, GT TX reset0, TXPD=10, TXuserrdy0, TX/RXresetdone0, RXidle1, userreset1, LTSSM0. Sticky flags show CPLLPD and CPLLRESET each observed HIGH and LOW, with both currentlyLOW: physical readout verifies these startup transitions were remembered. Clock-start/stop and lock histories are not yet physically exercised, since no clock progress/lock occurred since load. No Windows endpoint. Do not equate this diagnostic success with a working PCIe link or MCPU speed/energy benefit.

Next controlled experiment: user-timed Windows Restart while retaining SRAM, then run check-after-restart-readonly.ps1 WITHOUT reprogramming. This differs from prior restart tests by retaining full counter and startup lock/progress histories. Compare current flags with ever-high/low, first lock timestamps, last-progress timestamp, LTSSM and Windows detection. Use Restart rather than power-off; boot flash is older v1. No agent reboot, BIOS/security/driver changes or elevated PnP scan occurred.


## Retained-image restart result (2026-11-03)
MMCM and CPLL DID lock (first sampled at same1ms tick); last input-clock progress4612ms later, nowstatic. RX never sampled active, link never sampled up, LTSSM08/previous06, Windows endpointabsent. This supersedes the initial never-locked baseline. See hardware/post-restart-20261103/SUMMARY.json and research/20261103/REPORT.md for detailed primary-source review and next checks. Current v8 retained, no programming/flash/host changes.
