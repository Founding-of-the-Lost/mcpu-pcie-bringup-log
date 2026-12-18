# Newer-toolchain regression control

This is the exact mapped/HDL test previously passing three hardware initializations as v17R4 on GTX_X0Y4 with the local156.25MHz onboard reference, native user clock, PCS loopback001 and TXINHIBIT1. Only equivalent physical LOC syntax and statically unselected COMMON ties are adapted for the newer toolchain. An exact packed-cell comparison with the unmodified newer router passed, confirming the scoped patch leaves the tied-off GTGREFCLK case unchanged.

Purpose: discriminate a newer-toolchain implementation issue from the lane0/internal-reference problem. This is not PCIe link or MCPU application proof. Offline reported setup targets, physical sites, selected serialization fields and frame roundtrip passed. Hardware result pending. Packet version17/config1 retained; image identified by hash and load receipt. V16 restored unconditionally after test; no restart or flash write.

## Physical result ? November6,2026
Newer-tool hardware regression passed: clean/injected/clean behavior agrees with the known older-tool control. All diagnostic packets valid with heartbeat; v16 restored with status guards. No reboot or flash write. Full exact results in PHYSICAL-NEWTOOL-CONTROL.json.
