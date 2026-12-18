# V21 ? native CPLL reference/feedback loss witnesses

V20 proved a nominal100MHz generated clock at its buffer, but CPLL did not lock. A two-channel-reference-enable-bit A/B candidate did not change that result. V21 adds the native CPLLREFCLKLOST and CPLLFBCLKLOST outputs to USER1 status bits9/10 (payload89/90), version21/config1. Loss-detector clock is the same stable50MHz system source; source-to-routed binding checked. USER2 frequency monitor retains its unchanged version20 format.

Purpose: separate the native PLL reporting lost reference from lack of lock despite a reference. Independent status fields are not an atomic analog measurement; startup and detector qualification matter. The generated reference remains nominal100MHz and external transmission remains inhibited. No new clock-enable bits or PLL frequency settings introduced in this candidate.

Sequencer and decoder tests passed, including asserted loss preventing a PRBS pass. Reported50MHz system,100MHz reference,125MHz user and JTAG setup targets passed; selected serialized clock/GT fields, physical sites, fixed input route and frame roundtrip verified. No full hold/CDC/jitter signoff. Hardware result pending. Temporary SRAM, collect both channels, unconditional verified v16 restoration; no restart or flash write.

## Physical V21 result ? November6,2026
24valid records,0invalid, advancing heartbeats on both channels. In all12 USER1 records: CPLLREFCLKLOST=1, CPLLFBCLKLOST=0, CPLLLOCK=0, resets incomplete and PRBS not started. In all12 USER2 records:100,000 reference-buffer edges per nominal1ms; last near100MHz window count8,258, user clock0. Native loss-detector clock is independent50MHz, as required by UG476.

Interpretation: this independent test reference is generated and active at its buffer, but the PLL's phase-frequency detector reports lost selected reference. Delivery/selection into this test PLL is the next issue to isolate. This is NOT proof that the original PCIe failure has the same cause: the original host-clock startup did achieve PLL locks and then failed training. No board-damage/data-path-failure conclusion follows. The older three-load control and newer-tool regression control both passed internal PCS PRBS clean/injected/clean tests on the adjacent quad.

V16 restored with DONE/CRC/ID/temperature/core-voltage guards; no Windows restart or SPI flash write. All raw records, source revisions, selected serialization checks and failed hypotheses preserved.
Reference: AMD/Xilinx UG476 Table2-9, https://docs.amd.com/api/khub/documents/SgVweevU5cLv0LyXoCVoPg/content .
