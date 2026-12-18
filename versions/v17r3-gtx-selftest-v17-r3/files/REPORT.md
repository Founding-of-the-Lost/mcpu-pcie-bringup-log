# Internal self-test v17 R3

Independent GT_X0Y4, onboard156.25MHz reference D6/D5, nominal2.5Gb/s PRBS7; near-end PCS parallel loopback001. Transmitter TXINHIBIT remains1. This tests a different quad from PCIe, and is not an external link or system-performance test. R2 buffered-TX clock correction retained. Distinct packet config byte1 identifies PCS; earlier PMA tests use2.

Digital sequencer simulation, synthetic decoder positive/negative controls, reported setup timing and frame/selected serialized attribute checks passed. Hardware test must detect deliberate injected errors and return zero errors in both clean windows. Missing positive control means inconclusive. V16 restoration runs unconditionally after readout. No reboot or flash write.

Reference: AMD/Xilinx UG476 near-end PCS loopback requires RXBUF_EN=TRUE and RX_XCLK_SEL=RXREC; both retained. No RXOUTCLK-based fabric clock is used. https://docs.amd.com/api/khub/documents/SgVweevU5cLv0LyXoCVoPg/content . Prior RocketIO documentation says TXINHIBIT disables serial loopback; applicability to this GTX is a hypothesis, not an established root cause.

## R3 physical result ? November6,2026
All12 packets valid with heartbeat; v16 restored and verified. Locks and reset completion held. Clean-window error cycles: 38303 of 8388608. Injected-error cycles: 8388570. Final-clean errors: 43772. Positive error-observation control now responds, but clean errors reject a PRBS pass. These are error-cycle counts, not a bit-error-rate measurement. R4 changes the user clock from independent50MHz-derived125MHz to native TXOUTCLKPMA125MHz; separate oscillator drift is a hypothesis, not established causation. No PCIe repair, flash write or restart.
