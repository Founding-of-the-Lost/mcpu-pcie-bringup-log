# V20 ? measure actual internal test reference before changing clock enables

Lane0 PCS self-test retained, version20/config1. Independent USER2 clock monitor measures reference-buffer and user-clock edge counts per nominal1ms (50,000 system-clock ticks), transferring Gray counters to the50MHz observation domain. Reference target100MHz, user target125MHz. Ratios use the nominal board50MHz clock, not calibrated frequency or jitter measurement. Partial windows/CDC uncertainty remain.

Digital tests cover running100/125MHz ratios, stopping the reference, retained peak/progress evidence, identity/reserved fields and stopped-clock decoder controls. All four reported setup domains passed; selected serialized fields, fixed input PIP, TX inhibition and frame-word roundtrip passed. Hardware result pending.

The same newer router has now passed a hardware regression on the previously three-load-passing dedicated-reference control (GT_X0Y4). The prior V19 internal-reference attempt on lane0 did not achieve CPLL lock. This monitor discriminates a missing/wrong generated clock from a later CPLL-reference selection problem; no PCIe fix is claimed. External transmit remains inhibited. Temporary SRAM test, both channels collected, then unconditional verified v16 restore; no reboot or flash write.

## Physical result ? November6,2026
Generated reference clock observed near100MHz on chip; lane0 CPLL did not lock. This separates reference generation/activity from transceiver input/mux/enable configuration; it does not condemn the lane data path. All diagnostic packets valid with heartbeat; v16 restored with status guards. No reboot or flash write. Full exact results in PHYSICAL-V20.json.
