# Bounded RX writer review after the v14 clock-monitor repair

No additional applicable RX serializer correction was identified in this review.
The repaired direct ODIV2 monitor now observes approximately 50 MHz for 4580 windows,
but RXVALID and RX-active counts remain zero. A new measurement is more useful
than changing reserved analog settings without evidence.

The comparison used the legacy nextpnr-xilinx revision `0eae9fbb19dfb83cdd30d5048d8b0ba744180ad0` and newer
openXC7/nextpnr revision `f6504d2913b10157c8e45eb9f6c4b5916d67ee23`. Reviewed functions were `write_gtx_channel`,
`write_gtx_pll`, the newer `quad_channel_drp_write_used`, and the newer
`bits_from_string_default`. Exact paths, Git blob identities, line locations,
input artifact paths and raw observation context are in the adjacent JSON receipt.

The RX numeric encoding rules, defaults and inversion writes are unchanged.
The newer RXCDR_CFG helper also accepts string-valued properties; the current
numeric 72-bit value `0x03000023ff10200020` matches its emitted FASM, so that
change supplies no correction for this candidate.

[Upstream PR 115](https://github.com/openXC7/nextpnr/pull/115) corrects COMMON
ENABLE_DRP classification by inspecting channel writes. This candidate already
satisfies both the old and new conditions. Its ENABLE_DRP feature is present;
serialized FAR 0x2c98 and 0x2c99, word 50 bit 13 are both set. Therefore adding this
feature cannot repair an absent bit here. This does not prove runtime DRP
transactions complete or leave the desired register state.

[PR 111](https://github.com/openXC7/nextpnr/pull/111) and
[PR 114](https://github.com/openXC7/nextpnr/pull/114) concern GTPE2 channel/common
behavior. They do not implement a GTX CPLL RX correction for this design.
[PR 113](https://github.com/openXC7/nextpnr/pull/113) supports the mixed GTX/fabric
IBUFDS configuration already repaired in v14; its physical clock-monitor success
must not be presented as a working PCIe link.

The stronger next diagnostic is an independently clocked PRBS/near-end PMA test,
provided its reference path and initialization are qualified separately. A pass
would validate the selected internal path; external RX termination, board traces,
host transmission and PCIe training would remain separate questions. The other
agent owns that feasibility analysis. No new gateware is proposed by this report.

Primary source files:

- [Legacy GTX writer](https://github.com/openXC7/nextpnr-xilinx/blob/0eae9fbb19dfb83cdd30d5048d8b0ba744180ad0/xilinx/fasm.cc#L4739)
- [Newer GTX writer](https://github.com/openXC7/nextpnr/blob/f6504d2913b10157c8e45eb9f6c4b5916d67ee23/himbaechel/uarch/xilinx/fasm.cc#L4140)

This is a source/configuration consistency review, not independent validation
against an AMD-produced bitstream or analog measurement. No upstream code was
imported, and no reports outside this new research folder were changed. No JTAG,
programming, flash, reset or host setting operation was performed.
