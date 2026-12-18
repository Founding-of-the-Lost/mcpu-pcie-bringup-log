# V24 selector-preserving Gen1 x4 endpoint

Corrected compiler preserves four CPLL and one QPLL driven selector values 010. Source frequencies and protocol packet versions remain from V15; packet version 15 identifies the diagnostic protocol, not this artifact revision. Candidate SHA256: 3125fde53fdf6dd0041d825625143de3bf722dc950379ea3798d780da2c4183e.

Required setup, exact sites/pads, dedicated MMCM routes through canonical chipdb pip endpoints, selected serialized fields and 2,812,850 frame words passed. No full hold/CDC or analog signoff is claimed. An initial incorrect XDC pathname and the legacy route-format checker failure are retained in records. The canonical audit resolves actual pip endpoints instead of weakening the path requirement.

First physical load returned 48 valid packets, 12 per channel, zero invalid, advancing heartbeats. No direct host reference-clock activity, PLL lock, link or Windows endpoint was observed in this post-startup window. SYS50 OOB monitor counted 50,000 per nominal millisecond. Thus this run cannot test behavior while host startup supplies the reference clock. V16 was restored and verified; no flash writes or restart.

Next experiment: load V24 into volatile SRAM and retain it through a user-approved Windows Restart. Read-only startup capture must not reprogram or reset the FPGA. PCIe success requires measured link and Windows enumeration; none established yet.
