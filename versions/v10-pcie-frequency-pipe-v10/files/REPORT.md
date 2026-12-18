# Frequency/lock-history observation v10 ? 2026-11-03

Corrected minimal link-only v9b PHY controls retained. Old1266-cell observer replaced with3260-cell frequency observer; no functional feedback.512-bit USER2, magic4d435046/version10, new reader/decoder required. Independent50MHz millisecond timebase measures registered Gray-counter increments for actual MMCM input and pclk_clk feeding GTX TXUSRCLK/RXUSRCLK and PIPE_OOBCLK_IN. Internal observer port nameduser_clk is bound to PIPE, not separate USERCLK2 or generated nativeCLKRSVD0 OOB.47 counter/Gray registers rebound (MSBs share one FF); inverse restores the first unprogrammed USERCLK-branch candidate exactly. No PHY change.

Peak/last nonzero counts per nominal1ms window;100MHz/125MHz input and125MHz PIPE bin counts; accumulated MMCMlocked50MHz cycles; lock-rise/fall counts and first loss ms. Partial windows affect peak/last. Separate bins do not prove simultaneous/continuous operation.16-bit event/window counters saturate;32-bit locked cycles saturate~85.9s at50MHz. Gray CDC skew/metastability is not physically signed off; repeated in-range windows are stronger evidence than a single maximum.24-bit modulo requires fewer than2^24clock cycles/window. No analog/frequency trace/throughput/energy proof. First USERCLK-branch build preserved unprogrammed.

Fresh qualification/protocol tests required before hardware. Current FPGA stays v9b, flash unchanged. Source and audits retained.

## Qualified and temporarily loaded

Full implementation/native/pad/dedicated-MMCM route and frame roundtrip qualification passed. Candidate SHA256cae70cf99e24530073eb30baeb6ab9aef19b9e15bd91fd36a97225b5b88225a7. Simulation passes stopped/start/stop/resume100vs125MHz input and125MHz output distinction; exact six-cycle lock pulse with synchronization latency; byte carry;32-bit high-time and16-bit edge/window saturation; first-loss retention; observed natural24-bit rollover with one bin increment per full window.512-bit snapshot simulation uses nonzero upper-half measurement data, checks serial order, busy rejection/recovery and unselected capture. Four decoder test groups exercise every packed field, malformed/old identities and absent/zero timestamps. Independent RTL review found no blocking temporal/packing error; limitations documented above. All non-probe functional cells/aliases preserved in merge audit.

Temporary programming passes native DONE/CRC/IDCODE checks;32.7C,VCCINT0.998V. Initial12 valid512-bit packets, zero invalid, system heartbeat/time advances. Neither PLL locked and all frequency/lock counters0 since reload; this is NOT a v10 warm-restart result. The unprogrammed USERCLK-branch v10 is not the installed image. Only installed PIPE version should be used with tools/read-frequency.tcl and tools/decode-frequency.py, mandatory FREQUENCY512_V10 layout; prior256-bit readers are incompatible.

To collect the new evidence, user Windows Restart retaining FPGA/JTAG, then check-after-restart-readonly.ps1 WITHOUT programming. This changed measurement is necessary to distinguish correct reference/PIPE rates with stable lock from wrong-rate/intermittent clocking; no new PHY setting is being tested. Flash stillolderv1; power-off loses candidate. Corrected v9b rollback0aac3a25b2c4e658fede58c9255c8c9f22a964df52ed9e5dec3bba2607fe203f verified before load. Full MCPU/v8 backups remain. No link, application throughput or power benefit claimed.


## Warm-restart result
4650 approximately100MHz input and125MHz PIPE windows; one MMCM rise/fall and4.6505692s accumulated lock. RXneveractive/linkneverup/LTSSM08. Evidence:hardware/warm-restart-20261103. Check actual divided native OOB clock before speculative PHY changes.
