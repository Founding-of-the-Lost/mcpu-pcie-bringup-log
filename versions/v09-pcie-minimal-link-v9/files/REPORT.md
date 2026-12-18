# Minimal link-only diagnostic v9 ? 2026-11-03

Derived from v8 prepack input. Native application TRN inputs become constants: TLP and application DLLP injection disabled, receive ready enabled; BAR and ROM apertures disabled. Pruning removes unused MCPU/transport cells. GTX/COMMON/MMCM parameters and startup256-bit v8-format history retained. No external HDL imported. This is not an MCPU benchmark or application BAR endpoint. Native link/configuration protocol remains enabled. Exact inverse before pruning and explicit change receipt saved. Fresh timing/native/pad/clock/frame gates required before programming. Current FPGA remains v8; flash unchanged.

Initial offline attempt rejected before placement because opt_clean -purge removed clock aliases required by constraints. Failed input/log retained in attempts/initial-clock-alias-loss. Regenerated with opt_clean (without -purge); no MCPU cells remain and all six explicit clock aliases survive. No constraint weakened.

Retry placement5.98s and route40.68s pass all6 reported setup targets. Retry watcher initially saw previous failed RESULT.json before the new build overwrote it and stopped safely. Restarted qualification against completed successful result; no implementation gate skipped. Local AMD wrapper confirms TRNTSRCRDY=reg_tvalid && !disable_trn, so0 disables application injection.


## Qualification and physical baseline (2026-11-03)

Placement5.98s, route40.68s. Required reported achieved/targetMHz: system213.95/50, user415.80/125, clk125225.38/125, PIPE282.89/125, MMCMinput210.97/100, JTAG199.32/50. These maxima describe the small diagnostic, not the MCPU or a physical speed measurement. All six clock coverage, pad/native/dedicated-MMCM and27850-frame roundtrip gates pass; deliberate corruption detected. Receiver configuration fields independently decoded from serialized candidate using the current XRay database also match, including enabled OOB power. This is not independent validation of the database's silicon mapping, full hold/CDC signoff or PCB continuity.

Candidate SHA25628289a55028d40cec04f1f4010b5fd8eb2c9938b9f37091a047e6ec389e49bfe temporarily loaded. Vivado DONE/CRC/IDCODE pass;30.8C,VCCINT0.998V. Persistent SPI flash remains older v1. V8 rollback3ee04263dbe2e87d482b5fc9afe0a000a182c1b3f0de1ce4286f3e218c7baad3 independently hash-verified and saved before loading.

Initial post-load (NOT post-v9-restart)12 valid packets, zero invalid: independent system time21385..22079ms advances. Neither PLL ever locked since this load; no MMCM-input progress; PERSTn1, MMCMreset0/GTtxreset0,CPLLPD0/CPLLreset0,TXPD10,TXuserrdy0,TX/RXresetdone0,RXidle1,userreset1,LTSSM0. Windows endpoint absent. Initial helper filenames contain post-restart for consistency, but host has not restarted since this v9 programming. Do not call these samples a warm-restart test.

The changed controlled experiment is a USER Windows Restart retaining v9 SRAM, followed by check-after-restart-readonly.ps1 WITHOUT reprogramming. Prior restarts initialized clocks with v8. This diagnostic removes backend/application work, while retaining PHY configuration and startup history. Placement/routing also changes, so success would demonstrate a viable link configuration but not by itself prove the MCPU logic caused the earlier failure. Failure would focus attention on shared PHY/board/host issues. Current image is a link diagnostic, not the complete MCPU; use the verified v8 rollback when returning to MCPU tests. No DMA/application TLP injection and no memory BARs are enabled. Native PCIe link/configuration remains active. No host reboot, rescan, BIOS/security/driver change or SPI write was performed by the agent.


## Second-look correction: do not use v9 as final restart baseline
Independent review2026-11-03 found blanket TRN tie-offs needlessly disabled TRNRFCPRET and TRNRNPREQ, originallyconstant1. This does not prove the cause of prior pre-link failure but confounds a clean link-only experiment. Corrected v9b preserves all original constant TRN controls, changes only8 explicit dynamic ports and disables BARs/ROM. Positive corrected/negative old-v9 contract checks added. v9 evidence retained. Wait for v9b qualification/load before restarting.
