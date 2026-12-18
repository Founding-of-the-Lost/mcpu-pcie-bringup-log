# mcpu-pcie-bringup-log

The lab notebook of getting a PCIe endpoint to work on a Kintex-7 XC7K325T "Base C" board with the **open-source**
7-series flow (Yosys, nextpnr-xilinx / openXC7, prjxray). It took about 37 numbered builds, plus GTX self-tests,
clock scans and JTAG observers, from 29 October to 8 December 2026.

This repository is the **history**, kept so others can see what failed and why. Most of it is failures. The working
build lives in [k7-pcie-endpoint](https://github.com/Founding-of-the-Lost/k7-pcie-endpoint). Nothing here is needed to build it.

Related repositories:
- [k7-pcie-endpoint](https://github.com/Founding-of-the-Lost/k7-pcie-endpoint): the final working Gen1 x1 endpoint with DMA, and its build fixes.
- [k7-pcie-driver](https://github.com/Founding-of-the-Lost/k7-pcie-driver): the Windows driver.
- [mcpu-notes](https://github.com/Founding-of-the-Lost/mcpu-notes): project hub (idea, timeline, reviews, retrospective).
- [mcpu-fabric-experiments](https://github.com/Founding-of-the-Lost/mcpu-fabric-experiments): the on-chip experiments before PCIe.
- [mcpu-change-filter](https://github.com/Founding-of-the-Lost/mcpu-change-filter): the 1 GB DDR3 change-filter experiment built on this endpoint.

## The story in one page

**Setting.** A hobby design (the "MCPU", revision C11) worked on the board over UART. The next step was to put it on
PCIe in a Windows PC. Vivado could generate the PCIe IP for free, but implementing for the XC7K325T needs a paid
licence. So synthesis, place and route and bitstream had to be open source.

**Weeks 1-2: the link never comes up (v1 to v25).**
- Gen2 (250 MHz) did not meet timing. Gen1 x1 with a fixed 125 MHz PIPE clock and a 125 MHz user clock on the 64-bit
  interface did. That image was flashed and put in the PC. Windows saw nothing.
- About 25 diagnostic builds followed. Each added a read-only JTAG observer (BSCANE2) to watch the PHY from inside the chip.
  They found real toolchain bugs:
  - A wrong `IBUFDS_GTE2` IN_USE flag disabled the reference buffer's fabric output. Every clock counter built on it read
    zero, which for a week looked like "the slot gives no reference clock". It was an instrumentation artefact (v13/v14).
  - Legacy nextpnr's `pack_io` treats any port whose name contains `REFCLK` as a clock wire. That includes `CPLLREFCLKSEL`,
    the 3-bit selector, so its constant ties were dropped. Unrouted inputs read 1, so the CPLL selected `111` (GTGREFCLK)
    instead of `010` (GTREFCLK1) (found in v22, applied in v24).
  - Start-up logic clocked from the fabric copy of the reference was moved to the board 50 MHz clock. After that the CPLL locked (v4/v5).
- Even with those fixed, every test ended the same way: receivers detected on all lanes, clocks running for about 4.6 s,
  no received data, LTSSM stuck at 0x08 (Polling.Compliance).
- **The test method was part of the problem.** Every one of these tests loaded the FPGA over JTAG and then warm-restarted the PC.

**Nov 9: the vendor's demo.** The board vendor's own Vivado-built PCIe demo also failed with JTAG load + warm restart. It
enumerated only when written to SPI flash and the PC was fully powered off and on. From then on every image went to flash.
The open-flow image booted from flash in single-bit SPI mode and took about 30-36 s to configure, far too late for the BIOS.
A patched bitstream header (SPI x4, faster config clock) fixed that.

**Nov 12: the decisive fix (v26).** The open-flow bitstream was compared bit by bit with two Vivado-built bitstreams for the
same chip: the vendor's demo (built for four lanes) and an AMD reference build. Vivado turns on an input delay
(`PCIE_INT_INTERFACE` IMUX `DELAY`) on every fabric signal that drives the `PCIE_2_1` hard block, a hold-time fix. The open flow
sets none. Copying them (377 features in v26; 372 for the final MCPU design) made the link train to **L0** for the first time.

**Nov 13-16: L0, but no device (v27 to v30).** The full MCPU design trained to L0 and Windows still saw nothing. Two more
observers showed TLPs arriving on the wire (STP/END symbols) and vanishing inside the hard block, with no error. Cause: the
eight PCIe buffer RAMs used their output register (`DOB_REG=1`) but its clock pin `REGCLKB` was unconnected in this netlist.
Connecting it (v30) gave the **first enumeration**: `PCI\VEN_10EE&DEV_7021`, Gen1 x1.

**Nov 16 to Dec 8: making it right (v31 to v37).** Counter mismatches turned out to be timing on the engine path (a gate-level
simulation of the same netlist was clean); the MCPU domain moved to 40 MHz, keeping the GTX OOB clock on 50 MHz (v32 shows
what happens if you move that too). Then a change-scan block, wide MMIO reads and bus-mastering DMA were added. DMA list
bursts with an odd length of 3 or more DWORDs wedged the transmit path; padding to even length works around it. The root
cause is still unknown. v37 passed every test and became `k7-pcie-endpoint`.

## What it took, in one list

| # | Fix | Found in |
|---|---|---|
| 1 | Gen1 instead of Gen2: fixed 125 MHz PIPE clock, 125 MHz user clock with the 64-bit interface | v1 |
| 2 | Start-up flops clocked from the board 50 MHz, not the fabric copy of the reference; integer MMCM | v4, v7 |
| 3 | `IBUFDS_GTE2` IN_USE normalization | v13 / v14 |
| 4 | `CPLLREFCLKSEL` constant ties dropped by legacy nextpnr `pack_io`; routed by hand (9 FASM features per lane) | v22 / v24, v26b |
| 5 | Image in SPI flash and a full power cycle; JTAG load + warm restart never worked on this PC | Nov 9 |
| 6 | Fast boot header: SPI x4 and a faster config clock | v26 |
| 7 | 372 `PCIE_INT_INTERFACE` input-delay features, as Vivado sets them | v26 |
| 8 | PCIe buffer RAM `REGCLKB` connected | v29 / v30 |
| 9 | GTX OOB and CPLL lock-detect clocks stay on 50 MHz when the MCPU domain is slowed | v32 / v33 |
| 10 | DMA list bursts padded to an even DWORD count (workaround; cause unknown) | v36 / v37 |

## Hypotheses that were tested and did not fix the link

Missing slot reference clock (an artefact, see above), OOB clock source (v12), lane width x1 vs x4 (v15), RXOOB_CFG
electrical-idle threshold (v16), removing the MCPU entirely (v9b), integer vs fractional MMCM alone (v7), reference index
(v2), TRNTCFGGNT tie (v27g). Several were real defects or reasonable changes; none was the blocker on its own.

## Lessons

1. **Fix the test method first.** Weeks of "no link" results came from JTAG load + warm restart, a method that did not work
   even for the vendor's own demo. One test with a known-good image would have shown that on day one.
2. **Compare against a known-good bitstream for the same chip.** The decisive fix came from a bit-level diff, not from reasoning.
3. **Every observer needs a positive control on the path under suspicion.** The early clock counters had controls, but the
   controls bypassed the broken buffer, so they could not catch it.
4. **L0 is not enumeration.** After training, look at the transaction layer and at every cell next to the hard block,
   RAM clock pins included.
5. **Use gate-level simulation to split logic bugs from timing bugs.**
6. **Momentum is a risk.** Most of the time went into the next bug in front of the project. See the retrospective in
   [mcpu-notes](https://github.com/Founding-of-the-Lost/mcpu-notes).

## Timeline

Dates are 2026. "v" numbers follow the project's own numbering; side quests and controls have letter suffixes. The
folder names keep the original folder name after the prefix.

| Version | Date | Folder | Goal | Result |
|---|---|---|---|---|
| pre-v1 | Oct 29 | [v00a-pcie-bringup-v1](versions/v00a-pcie-bringup-v1/) | Mailbox, generator and first Gen2 x4 attempt | Sims pass; Gen2 x4 fails 250 MHz timing |
| pre-v1 | Oct 29 | [v00b-pcie-diagnostic-x1-v2](versions/v00b-pcie-diagnostic-x1-v2/) | Tiny Gen2 x1 echo endpoint (PCD1) | Offline only; never tested in a slot |
| pre-v1 | Oct 29 | [v00c-pcie-mcpu-x1-v1](versions/v00c-pcie-mcpu-x1-v1/) | Full C11 + Gen2 x1 | Fails 250 MHz by ~2%; not programmed |
| pre-v1 | Oct 29 | [v00d-pcie-linux-host-v1](versions/v00d-pcie-linux-host-v1/) | Linux BAR client | Not used on hardware |
| v1 | Oct 30 | [v01-pcie-mcpu-gen1-x1-v1](versions/v01-pcie-mcpu-gen1-x1-v1/) | Full C11 MCPU, Gen1 x1, first flash image | Timing OK, flashed; no device in Windows |
| v2 | Oct 30 | [v02-pcie-mcpu-gen1-refclk1-v2](versions/v02-pcie-mcpu-gen1-refclk1-v2/) | Reference-index fix | No device |
| v3 | Oct 30 | [v03-pcie-jtag-status-v3](versions/v03-pcie-jtag-status-v3/) | First JTAG status observer | Ref counter 0, LTSSM Detect (counter later shown blind) |
| side quest | Oct 30 | [v03s-refclock-scan-v1](versions/v03s-refclock-scan-v1/) | Scan all four MGT reference inputs | All zero (same blind buffer) |
| v4, v5 | Oct 30-31 | [v04-pcie-startup-sys50-v4](versions/v04-pcie-startup-sys50-v4/) | Start-up flops on 50 MHz; CPLL power-down/reset probe | First CPLL lock; MMCM unlocked |
| v6 | Oct 31 | [v06-pcie-txout-probe-v6](versions/v06-pcie-txout-probe-v6/) | Probe the MMCM input (TXOUTCLK) | No TXOUT progress |
| v7 | Oct 31 | [v07-pcie-mmcm-integer-v7](versions/v07-pcie-mmcm-integer-v7/) | Integer MMCM settings | LTSSM 0x08 Polling.Compliance |
| v8 | Nov 1-3 | [v08-pcie-history-v8](versions/v08-pcie-history-v8/) | Sticky start-up history observer | Clocks run ~4.6 s then stop; Polling |
| v9 | Nov 3 | [v09-pcie-minimal-link-v9](versions/v09-pcie-minimal-link-v9/) | Link-only design (mistake) | Superseded by v9b |
| v9b | Nov 3 | [v09b-pcie-minimal-link-v9b](versions/v09b-pcie-minimal-link-v9b/) | Corrected link-only design | Same failure without the MCPU |
| v10 | Nov 3 | [v10-pcie-frequency-pipe-v10](versions/v10-pcie-frequency-pipe-v10/) | Frequency observer | Rates correct, still ~4.6 s then stop |
| v11 | Nov 3 | [v11-pcie-oob-observer-v11](versions/v11-pcie-oob-observer-v11/) | OOB clock observer | No OOB clock seen |
| v11 control | Nov 3 | [v11c-pcie-oob-control-v11](versions/v11c-pcie-oob-control-v11/) | OOB observer positive control | Control passes |
| v12 | Nov 3 | [v12-pcie-oob-free50-v12](versions/v12-pcie-oob-free50-v12/) | OOB clock from the board 50 MHz | OOB fixed; link still fails |
| v13 | Nov 4 | [v13-pcie-rx-diagnostic-v13](versions/v13-pcie-rx-diagnostic-v13/) | Receiver event observer | Receiver detected; ODIV2 counter contradiction |
| v13 control | Nov 4 | [v13c-pcie-rx-control-v13](versions/v13c-pcie-rx-control-v13/) | Counter positive control | Control passes |
| side quest | Nov 4 | [v13s-refclock-scan-fabric-v2](versions/v13s-refclock-scan-fabric-v2/) | A/B test of the IBUFDS_GTE2 flag | Flag bug confirmed (78 MHz seen) |
| v14 | Nov 4-5 | [v14-pcie-refclk-fabric-v14](versions/v14-pcie-refclk-fabric-v14/) | IBUFDS_GTE2 normalization | Buffer fixed; link still fails |
| side quest | Nov 5 | [v14s-pcie-evidence-20261105](versions/v14s-pcie-evidence-20261105/) | Evidence review | Hypothesis list |
| side quest | Nov 5 | [v14t-gtx-prbs-feasibility-v1](versions/v14t-gtx-prbs-feasibility-v1/) | PRBS self-test feasibility | Plan only |
| v15 | Nov 5 | [v15-pcie-gen1-x4-v15](versions/v15-pcie-gen1-x4-v15/) | Gen1 x4 diagnostic | 4 lanes detect; no RX data |
| v16 | Nov 5-6 | [v16-pcie-rxoob-v16](versions/v16-pcie-rxoob-v16/) | RXOOB_CFG 6 to 2 | No change |
| v17 | Nov 6 | [v17-gtx-selftest-v17](versions/v17-gtx-selftest-v17/) | GTX internal PRBS self-test, round 1 | Inconclusive (forced errors not seen) |
| v17 r2 | Nov 6 | [v17r2-gtx-selftest-v17-r2](versions/v17r2-gtx-selftest-v17-r2/) | Self-test round 2 | Inconclusive |
| v17 r3 | Nov 6 | [v17r3-gtx-selftest-v17-r3](versions/v17r3-gtx-selftest-v17-r3/) | Self-test round 3 | Positive control works; clean errors |
| v17 r4 | Nov 6 | [v17r4-gtx-selftest-v17-r4](versions/v17r4-gtx-selftest-v17-r4/) | Self-test round 4: pass | PASS (internal PCS loopback) |
| v18 | Nov 6 | [v18-gtx-selftest-v18](versions/v18-gtx-selftest-v18/) | Self-test on the PCIe lane, neighbour reference | CPLL no lock (wrong direction) |
| v18 r2 | Nov 6 | [v18r2-gtx-selftest-v18-r2](versions/v18r2-gtx-selftest-v18-r2/) | Neighbour reference, corrected direction | CPLL no lock |
| v19 | Nov 6 | [v19-gtx-selftest-v19](versions/v19-gtx-selftest-v19/) | Fabric test reference (GTGREFCLK) | CPLL no lock |
| v19 control | Nov 6 | [v19c-gtx-newtool-control](versions/v19c-gtx-newtool-control/) | Newer-tool regression control | Control passes |
| v20 | Nov 6 | [v20-gtx-selftest-v20](versions/v20-gtx-selftest-v20/) | Reference monitor | Ref present; CPLL no lock |
| v20 A/B | Nov 6 | [v20b-gtx-selftest-v20-ref-enable](versions/v20b-gtx-selftest-v20-ref-enable/) | Channel reference-enable bits | No change |
| v21 | Nov 6 | [v21-gtx-selftest-v21](versions/v21-gtx-selftest-v21/) | CPLL lost flags | REFCLKLOST=1 |
| v22 | Nov 6 | [v22-gtx-selftest-v22](versions/v22-gtx-selftest-v22/) | Selector constants preserved (111) | Selector kept; CPLL no lock |
| v23 | Nov 6 | [v23-gtx-selftest-v23](versions/v23-gtx-selftest-v23/) | Selector constants preserved (101) | CPLL no lock |
| v24 | Nov 6-8 | [v24-pcie-gen1-x4-v24-selector-fix](versions/v24-pcie-gen1-x4-v24-selector-fix/) | Selector fix on the PCIe design | Selector fixed; still Polling |
| v25 | Nov 8 | [v25-gtx-selftest-v25-local-host-ref](versions/v25-gtx-selftest-v25-local-host-ref/) | Internal PCS test on PCIe lane 0 with the host clock | Inconclusive |
| (no build) | Nov 9 | - | Board vendor's own PCIe demo, built by Vivado | Enumerates only when written to flash and the PC is fully powered off and on. JTAG load + warm restart fails every time. |
| v26 | Nov 12 | [v26-pcie-v24-delay-v26](versions/v26-pcie-v24-delay-v26/) | PCIe hard-block input delays: link up | **L0 (first link)** |
| selfix v4 | Nov 12 | [v26b-pcie-mcpu-gen1-x1-selfix-v4](versions/v26b-pcie-mcpu-gen1-x1-selfix-v4/) | The same fixes on the MCPU Gen1 x1 build | fix1 no device; later fixes not recorded |
| v27, v27g | Nov 13 | [v27-pcie-c11-gen1-x1-v27](versions/v27-pcie-c11-gen1-x1-v27/) | Full C11 rebuilt with the whole recipe | L0, no device |
| v28 | Nov 15 | [v28-pcie-c11-gen1-x1-v28](versions/v28-pcie-c11-gen1-x1-v28/) | Transaction-layer observer | TL sees nothing |
| v29 | Nov 15 | [v29-pcie-c11-gen1-x1-v29](versions/v29-pcie-c11-gen1-x1-v29/) | PIPE K-symbol detectors: root cause | TLPs on the wire vanish: REGCLKB found |
| v30 | Nov 15-16 | [v30-pcie-c11-gen1-x1-v30](versions/v30-pcie-c11-gen1-x1-v30/) | REGCLKB connected: enumerated | **Enumerated**; counter mismatches |
| v31 | Nov 16 | [v31-pcie-c11-v31](versions/v31-pcie-c11-v31/) | Engine constrained at 65 MHz | No improvement |
| v32 | Nov 16 | [v32-pcie-c11-v32](versions/v32-pcie-c11-v32/) | Whole MCPU domain at 40 MHz (mistake) | Link fails (OOB clock moved) |
| v33 | Nov 16-23 | [v33-pcie-c11-gen1-x1-v33](versions/v33-pcie-c11-gen1-x1-v33/) | MCPU at 40 MHz, PHY clocks kept at 50 | Replays byte-identical |
| v34 | Nov 24-26 | [v34-pcie-c11-gen1-x1-v34](versions/v34-pcie-c11-gen1-x1-v34/) | SCN1 change-scan block | Change scan works |
| v35 | Nov 26 | [v35-pcie-c11-gen1-x1-v35](versions/v35-pcie-c11-gen1-x1-v35/) | Multi-DWORD MMIO reads | Wide reads work |
| v36 | Nov 30-Dec 2 | [v36-pcie-c11-gen1-x1-v36](versions/v36-pcie-c11-gen1-x1-v36/) | Bus-mastering DMA | Odd bursts >=3 DW wedge TX |
| v37 | Dec 6-8 | [v37-pcie-c11-gen1-x1-v37](versions/v37-pcie-c11-gen1-x1-v37/) | Even-padded DMA bursts: verified | **All tests pass** (final x1) |

## Layout

| Path | What |
|---|---|
| `versions/<name>/README.md` | One short note per attempt: goal, what changed, outcome, evidence, lesson. |
| `versions/<name>/files/` | That attempt's small project-written files: scripts, RTL, testbenches, constraints, original notes, small JSON results. |
| `tools/` | Diagnostic tools that are not in `k7-pcie-endpoint`: JTAG observer readers/decoders, FASM forensics, the nextpnr packer patch, GTX audits. |
| `evidence/` | Short excerpts of the logs and observer reads that prove each milestone. |

The files are kept as they were. Scripts have hard-coded paths from the original WSL machine (`/opt/mcpu-*`, `~/.apio/...`)
and expect build outputs that are not included. Read them; don't expect them to run as-is. To build the working design use
`k7-pcie-endpoint`.

## What is not here, and why

- **No bitstreams, flash images, netlists, routed designs or full FASM.** They are large, and the PCIe parts are
  synthesized from AMD IP.
- **No Vivado-generated files.** The `pcie_7x` / `pcie_s7` IP, `.xci`/`.dcp`, `xpm` and primitive stubs are generated
  locally by whoever builds. The Tcl recipes that generate them are included.
- **No vendor files.** The board vendor's demo, its constraints, the two Vivado reference bitstreams and their decoded
  feature dumps are not included. Only counts and conclusions drawn from them are.
- **No raw logs.** Build and JTAG logs were trimmed to the excerpts in `evidence/`.
- **No third-party code.** Pinned LiteX/LitePCIe/migen and nextpnr sources are not copied; the nextpnr change is kept as a diff.
- Personal paths, the storage server address and the JTAG cable serial number were replaced with placeholders
  (`<NAS>`, `<user>`, `<JTAG-SERIAL>`).

## Caveats

- The per-version notes were written from the original reports, which are dense and very cautious. Where a result was not
  recorded, the note says so.
- v31 and v32 have no project note of their own; they are described from the v30/v33 notes and the build folders.
- The Nov 9 vendor-demo test has no folder here (vendor files are excluded). It is recorded in the project's field notes.
- Numbers are from a nominal 50 MHz board clock and the observers' own counters, not from lab instruments.

## License

Text, figures and reports: CC BY 4.0, see `LICENSE` (reuse freely, with credit to Founding-of-the-Lost). Code and scripts: MIT, see `LICENSE-CODE`. Third-party parts keep their own licenses: files adapted from LiteX/LitePCIe/LiteDRAM keep their BSD-2-Clause notices, and anything derived from the UCI handwritten-digits dataset stays under CC BY 4.0 with its attribution. No AMD/Xilinx files are included.
