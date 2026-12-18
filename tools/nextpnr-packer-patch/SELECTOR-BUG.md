# Reference selector disconnected as a clock

Observed in both legacy routed exports and the unmodified newer packer: CPLLREFCLKSEL bits are disconnected and exported as synthetic undriven nets. The substring REFCLK clock classifier accidentally matches REFCLKSEL controls. New correction excludes selector controls from dedicated-clock disconnection/driver validation; they remain ordinary routed control inputs.

This is a concrete logical preservation defect. It is a plausible cause of alternate-reference failures, not yet a measured PCIe repair. Validate 001/010/101/111 selector patterns as packed constants, preserve dedicated-clock driver rejection, and require physical loopback controls and restoration before claiming behavior. Earlier revision2 exact-graph regression intentionally included the now-known dropped controls and is historical, not sufficient acceptance of this correction.
