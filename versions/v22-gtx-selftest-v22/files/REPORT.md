# V22 ? preserve native reference selector controls

Concrete tool defect: the REFCLK substring classifier treated CPLLREFCLKSEL control bits as dedicated clock wires and disconnected their constant drivers. Earlier routed exports contain synthetic undriven selector bits, including designs that happened to function with a local reference. The isolated tool now excludes REFCLKSEL controls from clock disconnection and preserves them as normal routed pins. Internal-test GTGREFCLK support and dedicated-input driver rejection retained.

Integration patterns001,010,101,111 all retain correct driven values. V22 routed CPLLREFCLKSEL0/1/2 all have actual VCC drivers, selecting111; a new qualification gate rejects absent/incorrect drivers. All prior activity/loss observers retained. USER1 version22, USER2 version20.

Offline setup, physical site, active clock chain, selector drivers, detector clock and frame/selected-field checks passed. Hardware outcome pending. Requires native lock, loss flags clear, exact completed cycle counts, zero clean errors and deliberate-error response. TXINHIBIT stays high. Temporary SRAM with dual-channel readout and unconditional verified v16 restoration; no reboot or flash write.

This corrects a logical-preservation defect and tests an alternate reference; it is not yet evidence of PCIe link repair or MCPU application performance.
