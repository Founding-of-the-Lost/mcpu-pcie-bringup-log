# Input-only MGT-reference scanner: fabric correction v2

This is an OFFLINE qualified candidate. It has not been loaded by its author.
The root agent owns any temporary scan and guaranteed restoration to v14.

Candidate bit: `build/assembly/mcpu-refclock-scan-fabric-v2.bit`

SHA256: `d4da745e2528d2f748c123a6fab02101e3af06280ff8c078d3950799d8aa3bbb`

The qualified divided-output baseline is copied under `baseline/` from
`/opt/mcpu-refclock-scan-v1/build/shared-common-div2`. Its image SHA256 is
`b07c2c026eaa17ba0179f3cd6adc72b6de1097ed14f3f57d3b6be7b3217dc440`.
That original image is a known rollback artifact, not a successful clock scan.
All original scans reported zero; their IN_USE configuration is now suspect.

Exactly four FASM IN_USE features were removed, one per IBUFDS_GTE2 having an
ODIV2 fabric load. No RTL, logical placement/routing, analog defaults or clock
mux settings changed. Exact physical non-ECC deltas: FAR0x2c9f and0x22c9f,
word46, bits8 and9 cleared. Only associated frame ECC bits also change.
The required shared COMMON defaults, two powered-down COMMON macros and all
other serialized bits remain as the qualified baseline. No GTX channel or
PCIe core/transmitter exists. The nine normal pads are inputs only: system50MHz
G22 plus H6/H5, K6/K5, D6/D5 and F6/F5. Nothing drives those differential pads.

`artifacts/QUALIFICATION.json` records all2,812,850 frame-word comparisons,
full new serialization roundtrip, unrelated-bit negative control, input scope,
and inherited timing/path gates. The exact six original reported domains still
pass: system50MHz, JTAG50MHz, four reference counters at conservative200MHz.
These inherited checks are not new physical timing/CDC/analog signoff. Original
protocol simulation was re-run and passes all four fields, active/stopped clocks,
identity/version/padding and heartbeat. Decoder controls pass all256 Gray bytes,
all four packet fields including modulo changes, and rate/padding/version rejection.

Reassemble/qualify: `python3 tools/build-and-qualify.py`. Re-run the existing
protocol test with Icarus14 using `tests/tb_scan.sv` and `rtl/mcpu_refclock_scan.v`.
No placement or routing run is required for this exact feature-only candidate.

## Reader and packet

Exact copies of the existing canonical read-only reader and decoder are
`tools/read-scan.tcl` and `tools/decode-scan.py`. They were copied, not executed.
Canonical origin is `<NAS>\refclock-scan-v1\hardware`.
Reader target: xc7k325t, cable<JTAG-SERIAL>, IRlen6; JTAG3MHz; USER2IR3;
20reads of96bits with50ms waits; restores BYPASS63. The existing reader sets
IR3 once; a robust caller may reassert it before each DR sequence. Do not use
USER3/USER4 readers for this scanner. The snapshot protocol returns the previous
completed snapshot; initial zero is discarded by decoder identity validation.

| Bits | Meaning |
|---|---|
|31:0|Magic4d435243|
|39:32|Reference0 upper Gray byte, H6/H5|
|47:40|Reference1 upper Gray byte, K6/K5|
|55:48|Reference2 upper Gray byte, D6/D5|
|63:56|Reference3 upper Gray byte, F6/F5|
|71:64|System binary upper byte|
|79:72|Version1|
|95:80|Zero padding|

Each reference source is IBUFDS_GTE2.ODIV2 through its own BUFG. The counters
are24bit, and only upper8Gray bits are transferred. The decoder converts these
to upper8binary bits. It estimates OUTPUT-clock MHz by progress relative to the
nominal50MHz system heartbeat; estimates are coarse, may alias after full24bit
wraps between samples, and are not independent frequency measurements. A
156.25MHz input should yield approximately78.125MHz; a100MHz input approximately
50MHz. Multiply reported output estimates by2 only when inferring input rates.
Pin source/board oscillator wiring remains unverified until measured.

The goal is a physical positive control using any independently running onboard
oscillator without requiring another host restart. No activity would leave the
fabric clock path or board-source assumptions unresolved. Activity would qualify
this scanner path; it would not establish a PCIe link or a working MCPU benchmark.

The one-feature rationale follows the newer upstream fabric-load classification:
[openXC7 fasm.cc at f6504d2913b10157c8e45eb9f6c4b5916d67ee23](https://github.com/openXC7/nextpnr/blob/f6504d2913b10157c8e45eb9f6c4b5916d67ee23/himbaechel/uarch/xilinx/fasm.cc#L3271-L3311).
No third-party HDL was imported; source and protocol tools are existing project
artifacts. This work performed no JTAG access, FPGA programming, host changes,
reset or flash operation.
