# Independent GTX self-test v17

Purpose: isolate internal transceiver/toolchain operation from host training. One GTX_X0Y4 uses the independently measured D6/D5 onboard156.25MHz reference and near-end PMA loopback, nominal2.5Gb/s PRBS7. This is a different quad from the PCIe lanes. Passing cannot establish original-quad, external trace, host signaling, PCIe or MCPU application performance.

External transmit is inhibited: packed TXINHIBIT driven by PSEUDO_VCC; requested TX_LOOPBACK_DRIVE_HIZ restored by a guarded single-feature correction because the legacy FASM output omitted it. Only normal input pads are G22,D6,D5; no PCIe core or external serial PAD exists in this design.

Test phases: settle, clean, force PRBS errors, settle, final clean. Each phase has2^23 nominal125MHz user cycles. Success requires all locks/reset completions, exact cycle counts, zero clean-window errors, nonzero injected errors and no lock loss. Three or more completed records must agree on counts. Counters are observed after settling; no general multi-bit CDC/analog signoff claimed.

Simulation exercises sequencer and synthetic error behavior, not the analog GTX. Decoder positive/negative tests require missing injection or health/error defects to reject success. Offline setup targets pass; selected serialized CPLL, buffer and high-impedance settings verified with frame-word roundtrip. Hardware outcome pending.

Reference: AMD/Xilinx UG476 loopback and PRBS chapters, https://docs.amd.com/api/khub/documents/SgVweevU5cLv0LyXoCVoPg/content . No new upstream HDL imported; native primitive parameters derive from existing vendor-generated project artifacts.

## First physical result ? November6,2026
Candidate8df1ccf15882ee3ff80dbbaba57c5db8a6278f402ecbc794ec35a4723f48049a loaded successfully.12/12 self-test packets valid with system heartbeat. MMCM/CPLL locks, RX/TX reset completion and exact cycle counts were observed. Clean and final-clean errors were0, but forced-error count was also0. The injected-error positive control failed; this is NOT a PRBS pass or proof of a functioning data path.

The initial host wrapper incorrectly supplied Select-String positional arguments; attempt1 logs confirm loading and restoration. Explicit-path/pattern preflight fixed it, and attempt2 captured the above physical data. Both attempts restored v16; no flash writes or host restarts.

Self-test design review found TXBUF_EN=TRUE with inherited TX_XCLK_SEL=TXUSR and TXOUTCLKSEL=REFCLK. R2 corrects buffered-TX selection to TXOUT and TXOUTCLKPMA per UG476. The original PCIe design uses TXBUF_EN=FALSE, so this self-test mismatch is not established as its fault. R2 offline checks are in progress; do not infer a broken board from the inconclusive R1 test.
