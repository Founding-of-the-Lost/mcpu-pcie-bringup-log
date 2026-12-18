# V19 ? original PCIe lane0 with internal-test reference

Purpose: obtain an independent internal PCS PRBS control on GTX_X0Y3 (PCIe lane0) without host startup clocks or restart. GTGREFCLK receives100MHz from the50MHz-based MMCM. CPLL5x5 and divide2 produce nominal2.5Gb/s; native TXOUTCLKPMA supplies125MHz user clock. TXINHIBIT remains driven high. The unused D6/D5 input/source COMMON stays present but does not clock this CPLL. This is AMD UG476 internal-testing mode, not a production PCIe clock or jitter/analog signoff.

An isolated nextpnr-himbaechel source correction retains GTGREFCLK as a routed fabric input rather than rejecting/disconnecting it as a dedicated reference. Pinned upstream revision f6504d2913b10157c8e45eb9f6c4b5916d67ee23. Original tools/source unchanged. Integration tests: old tool rejects the test input; corrected tool preserves it and still rejects a fabric-driven dedicated GTREFCLK0.

Physical site constraints were translated from legacy BEL syntax to equivalent LOC settings. Eight unselected constant-zero north/south COMMON pins omitted under powered-down-QPLL and static-selector guards, reusing a prior documented project workaround. Exact inverse reconstructs source. A long router run completed successfully in219.3s; an unnecessary retry was canceled and the successful route was preserved separately with hashes. No timing targets relaxed.

Selected serialization and2,812,850 frame-word roundtrip checks passed (low13ECC bits excluded). The initial qualification wrongly expected COMMON-style reference flags in a CHANNEL; it was corrected to audit the actual GTGREFCLK wire chain. Its last connection is classified always-on in ppips_gtx_channel_3.db and therefore requires no configuration bits. Local dedicated-reference flags remain disabled. A requested high-impedance feature absent from the writer is restored by a guarded correction, but remains a reserved attribute and is not relied upon instead of TXINHIBIT.

Positive-control requirement: PLL/reset health, exact cycle counts, zero errors in both clean windows and nonzero deliberately injected errors. Simulation and decoder controls passed; actual hardware outcome pending. Packet version19/config1. Unconditional hash-verified v16 restoration after temporary SRAM test. No reboot or SPI flash write.

References: AMD/Xilinx UG476 https://docs.amd.com/api/khub/documents/SgVweevU5cLv0LyXoCVoPg/content ; ProjectX-Ray fixed-PIP database accompanies the source checkout. No external PCIe or MCPU performance proof from this test.

## V19 physical result
Candidate753a96abb138f7a4f895ecca86d68a6793374bf87aa5009c1581d9d8dc42438c loaded;12 valid packets with heartbeat. MMCM locked, but CPLL did not lock, reset completion false and PRBS counters0. This remains a clock-delivery/configuration failure before data testing; no lane0 data-path or board-fault verdict. V16 restoration confirmed. No reboot or flash write.

Follow-up validation: tool patch refined to activate only for real BUFG/BUFGCTRL-driven GTX GTGREFCLK, preserving old tied-off-input handling. Positive/negative packing controls passed again. The known three-load-passing v17R4 control is being rebuilt with that newer tool to separate general implementation differences from internal-reference-specific behavior. The production/legacy router and original tracked source remain unchanged; isolated revision1 and revision2 histories retained.
