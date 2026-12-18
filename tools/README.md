# Diagnostic tools

Tools written during the bring-up that are **not** in [k7-pcie-endpoint](https://github.com/Founding-of-the-Lost/k7-pcie-endpoint).
The build fixes and audits that the working design needs (`fastboot.py`, `adddelays.py`, `delaygap.py`, `constcheck2.py`,
`intent.py`, `normalize-ibuf-fabric-flag.py`, `pinmap_lib.py`, ...) live there and are not repeated here.

They are copied as they were used. Paths are hard-coded for the original WSL machine (`/opt/mcpu-toolchain-source/prjxray-db/...`
and similar); edit them before use. The JTAG cable serial in the Tcl readers was replaced with `<JTAG-SERIAL>`.

| Folder | What | Notes |
|---|---|---|
| `jtag-observers/` | `read-*.tcl` (xsdb) and `decode-*.py` for the BSCANE2 observers: start-up history (v8), frequency (v10), OOB clock (v11), RX diagnostic (v13), x4 per-lane status (v15), transaction-layer flags (v28), PIPE K-symbols (v29). | The observer RTL is in `k7-pcie-endpoint/rtl/observers/`. Each layout has a magic and a version; a decoder rejects the wrong layout. The readers re-assert the IR before every DR scan (found necessary in v11). |
| `gtx-selftest-readers/` | Reader/decoder for the GTX internal PRBS self-test (v17-v25) and the reference monitor (v20), plus `debug-fields.py` (decoded GTX settings of a candidate). | |
| `fasm-forensics/` | `pciedelay.py`: map `PCIE_INT_INTERFACE` delayed IMUX outputs to `PCIE_2_1` pins and compare with the pins a design drives. `consensus.py`: bits where two Vivado references agree and a candidate differs, per tile. `pinties.py`: classify each GTX input pin as GND / VCC / default-1 / logic in a decoded FASM. `findpin.py`, `clknode.py`: trace PCIe pins and clock nodes. `bramcmp.py`, `clkcmp.py`: compare the PCIe buffer RAMs and their clocks between two routed netlists (this found the REGCLKB defect). | `pciedelay.py`, `findpin.py`, `clknode.py` `exec` a `pinmap_lib.py` from the same folder: copy it from `k7-pcie-endpoint/tools/`. `clkcmp.py` needs `bramcmp.py` next to it. |
| `gtx-audits/` | Serialized-receiver audit, native-route audit and the expanded per-lane GTX field audit (`expanded-native-audit.py`) used in v12-v15. | They check that the bitstream says what the netlist says. |
| `nextpnr-packer-patch/` | Diffs against nextpnr's **himbaechel** xilinx `pack_io.cc` (base `f6504d29`): rev 1/2 let a BUFG drive `GTGREFCLK`; rev 3 stops `REFCLKSEL` selector bits being treated as clock wires. `SELECTOR-BUG.md` describes the bug; pack/selector test scripts. | Not used for the final build, which keeps the unpatched legacy nextpnr-xilinx and hand-routes the selector instead. Only the diffs are here, not the patched source files. |
| `host-evidence/` | Read-only Windows PowerShell collectors (PCI inventory, root ports, events) and the evidence analyzer from 2026-11-05. | They only read. Their output contains machine details; it is not included. |
| `workflow/` | Parallel, cached Icarus test runner and a bitstream frame round-trip check. | Written during the earlier on-chip work (Oct 28). `ORIGINAL-README.md` explains the runner. |
