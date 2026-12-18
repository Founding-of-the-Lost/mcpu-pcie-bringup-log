# C11 MCPU Gen1 x1 PCIe - v27 (2026-11-13): PCIe LINK UP (L0) with the full C11 engine

Netlist: C11 Gen1 x1 synthesis (pcie-mcpu-gen1-x1-v1 endpoint-hybrid-mapped.json, sha 9d8abbcc...), unchanged engine/mailbox/bridge.
tools/prepare_mcpu.py applies V15/V24's PCIe start-up plumbing: start-up flops on clk50 (fabric refclk BUFG removed),
integer 10/8 MMCM (125 MHz) with fixed BUFG/MMCM placement, GTX/COMMON GTREFCLK1 + selector 010, CPLLLOCKDETCLK/CLKRSVD0 = clk50,
plus transplanted JTAG observers (history/oob/rx/x4 lanes1-3 tied 0). Script asserts no C11/mailbox/bridge cell changed.
Legacy nextpnr-xilinx seed 3: all clocks pass (C11 52.6/50, pclk 127.3/125, user 144/125).
Post-route (assemble27.sh): selector FASM repair, IBUFDS IN_USE normalize, 382-ref PCIe input delays, fastboot SPIx4.
constcheck.py: all 294 GTX + 773 PCIE_2_1 constant inputs traced to source and equal the netlist value.
Recorder after flash (recorder/): link_up=1, LTSSM 21->22 (L0), lane0 present+rxvalid, CPLL lock, ref 99.8/pipe 124.8 MHz.
bit sha256 1b78d3f1ca908b40fb7cfb721f6443d32b5210495963cec3a0e57da3ef6b5119 ; flashed SPIx4 + verified.
Expected Windows ID: PCI\VEN_10EE&DEV_7021&SUBSYS_000710EE. Next: Windows driver (windows-driver in ../pcie-mcpu-gen1-x1-selfix-v4), identity, one command, campaigns.

## 2026-11-13 afternoon: v27 trained to L0 but did not enumerate after Restart
- Recorder after Restart: PERST cycled, link retrained to L0 (LTSSM 22), but Windows saw no device on Root Port #2.
- PCIE_2_1 inputs vs V24/V26 (which enumerated) differ only in the user TRN interface. Delay audit: 233/234 signal inputs delayed (only TRNTECRCGEN, which no reference delays).
- Experiment v27g: TRNTCFGGNT (config-completion transmit grant) tied to 1 as in V26, by removing INT_L_X80Y163.IMUX_L1.FAN_BOUNCE6 (an unconnected IMUX reads 1). No other bitstream change; constcheck 294+773 OK.
- c11-v27g-fast.bit sha256 d7a340b829cbffbbbd543841a4837ce4783f5de03c0bb3dbdf5667db275807d0, flashed + verified, booted to L0.
