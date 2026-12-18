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

## R2 candidate
Buffered transmit clock selection corrected to TX_XCLK_SEL=TXOUT and TXOUTCLKSEL=010. All digital simulation, setup, routing, frame and selected serialized fields requalified. Candidate hash e05f99c472c6bf769d15942f5fe186bcc44aca15f6f654652475259ddd03dbd9. Transmitter inhibit and serialized loopback high-impedance remain enabled. R2 hardware outcome pending. Packet format remains17.

## R2 physical result ? November6,2026
Requalified candidate e05f99c472c6bf769d15942f5fe186bcc44aca15f6f654652475259ddd03dbd9 loaded successfully.12/12 packets valid, advancing heartbeat, MMCM/CPLL locks and RX/TX reset completion. Exactly8,388,608 clean-window cycles and41,943,041 total sequencer cycles. Clean, forced-error and final-clean error counters were all0. The forced-error positive control therefore failed again: INCONCLUSIVE, not a working PRBS/data-path demonstration. V16 restoration confirmed by DONE/CRC/ID/temperature/core-voltage guards. No host reboot or flash programming.

Important limitation: TXINHIBIT=1 remains enabled, and its interaction with internal PMA loopback has not been independently established. Do not diagnose board damage, original PCIe receive failure or host fault from this test. The transmitted-output high-impedance attribute is marked reserved in UG476; its feature presence is verified but it is not a substitute for TXINHIBIT or an independent electrical guarantee. Any earlier prose describing it as a second independently proven inhibit overstates the available evidence; TXINHIBIT is the documented active control.

Current conclusion: an independent clocked transceiver can lock and finish reset without a PCIe restart, but the intended PRBS self-test still lacks a passing positive control. PCIe root cause remains unresolved. No further restart requested.
Source: UG476, TX configurable driver attributes and loopback sections. https://docs.amd.com/api/khub/documents/SgVweevU5cLv0LyXoCVoPg/content ; readable Xilinx-authored mirror https://manuals.plus/m/fe42d89e954e624eec369eafa573cff9ff586ac947f6bdc860b32025d0f73ffe .
