# C11 Gen1 x1 PCIe v28 - observer build

Same as v27 (C11 engine, mailbox, bridge untouched; TRNTCFGGNT logic as v27, not the v27g tie) except the
USER1 x4-probe's unused lane 1-3 inputs now observe the PCIE_2_1 user/config interface:
TRN RX/TX ready/valid, TRNTCFGREQ/GNT, CFGCOMMAND enables, CFGDEVSTATUS error bits, messages, hot reset,
TRNTERRDROP, link power state, TRNTBUFAV.  Sticky ever-high / ever-low since FPGA configuration.

Read: xsdb read-x4.tcl > log ; python3 decode-v28.py log out.json

Audits: constcheck 294+773 OK, delays 233/234 (TRNTECRCGEN none in refs either), selector fix present, IDs OK.
Timing: pclk 117.65/125 MHz - worst path is inside rx_probe event counter (observer only); all others met.
sha256 c11-v28-fast.bit cb592e469baa12ed7e6ceb8ea4ddace8613b3b2d14ebd3ca1af99a551ec2504b; flashed+verified 2026-11-15.
Baseline (b28x.json) before host restart: link L0, no config requests, no messages, no errors.

Why: v27/v27g train to L0 but never enumerate; V26 (constant user interface) does. See ../pcie-c11-gen1-x1-v27/README.md.

## Result after host Restart (2026-11-15 02:17)
Link retrained (txdetectrx rises 2, MMCM relock once) and stayed L0, but over ~9 min of Windows the PCIE_2_1
transaction layer saw NOTHING: TRNTCFGREQ never high (no config completion ever requested), TRNRSRCRDY never high,
no messages, no CORR/UR/NONFATAL/FATAL error bits, MEM_EN never set. TRNRDSTRDY was high (user RX not blocking).
=> host config TLPs never reach the core's TL. Not a C11/LitePCIe user-logic block. Next: v29 PIPE K-symbol
detectors (STP/SDP/END on RX and TX) to see whether TLPs are on the wire at all.
