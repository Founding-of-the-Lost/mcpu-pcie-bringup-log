# V20 controlled static reference-enable experiment

Parent V20 measured the generated buffer clock at100,000 edges per nominal1ms over8,034 windows, but lane0 CPLL/user clock remained inactive. This candidate adds GTREFCLK0_USED and GTREFCLK1_USED on GTX_X0Y3 only, as an explicitly unproven enable-encoding hypothesis for internal-reference use. Exactly two non-ECC frame bits differ; all logic, routing, generated-clock parameters, dynamic selector111, clock monitor and TXINHIBIT remain unchanged. Actual hardware CPLL lock and PRBS positive control are required before any functional conclusion.

Packet format stays20; image identity is the saved hash/load receipt. No production PCIe recommendation, external-link proof or analog signoff. Temporary SRAM load, collect USER1 and USER2, unconditional verified v16 restoration; no reboot or flash write.

## Physical A/B result ? November6,2026
24/24 packets valid with heartbeat. The generated reference remained100,000 edges per nominal1ms, with8,242 near100MHz windows. CPLL did not lock; user clock/counters0. The two channel reference-enable bits did not resolve the failure in this controlled image. Record as an unsuccessful hypothesis, not a repair. V16 restored and verified; no reboot or flash write. Next test exposes native CPLL reference-loss/feedback-loss flags, with a qualified50MHz loss-detector clock.
