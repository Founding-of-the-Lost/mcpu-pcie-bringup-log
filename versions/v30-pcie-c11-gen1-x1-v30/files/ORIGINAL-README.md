# C11 Gen1 x1 PCIe v30 - REGCLKB fix

v30 = v29 (PIPE symbol detectors) + PCIe TLP buffer RAM fix: the 8 pcie_bram_top RAMB36E1 (DOB_REG=1) now have
REGCLKB = CLKBWRCLK (user clock), as in V24/V26.  Bitstream check: BRAM_CLK0_0/BRAM_CLK1_0 (hard-wired to
REGCLKBL/U) were driven by NOTHING in v29 and every earlier C11 build; in v30 and V26 they are driven by the same
global clock as the RAM port clock.

Audits: constcheck 294+773 OK, delays 233/234, selector fix present, IDs OK. Timing met (pclk 133.6/125).
sha256 c11-v30-fast.bit ca0efe0bbf3a512d4e36e7834bcee026dc807e41ccc205e9f8592b4684846ca3, flashed+verified 2026-11-15.

Baseline before host restart: CFGMSGRECEIVED ever_high = 1 - first time a C11 build's PCIe core decoded a received
TLP (the DL_Up Set_Slot_Power_Limit message). v29 saw the same TLP on the wire and lost it.

## RESULT 2026-11-16: ENUMERATED
After host Restart Windows lists PCI\VEN_10EE&DEV_7021&SUBSYS_000710EE&REV_00 ("PCI Memory Controller", class 05/80),
PCI bus 5 device 0, current link Gen1 x1, problem code 28 (no driver) - first C11 build ever to enumerate.

## First PCIe hardware results (2026-11-16, Windows test-signed mcpubar driver)
- Identity: MCP1 / ABI 1 / ready.  NOTE: every 32-bit BAR word arrives byte-reversed (LitePCIe PHY endianness "big"
  vs endpoint "little" in generate-endpoint.py). mcpupcie.exe auto-detects from the magic and swaps both directions.
- query x1000: all identical MCN8/ABI10 snapshots; mean 125.8 us, best 120.9 us per command + 158-byte reply.
- Replays vs recorded UART (byte-for-byte, 158 bytes):
    primary 1597/1597 identical (2 UART framing tests n/a)   134.5 us mean   120x faster
    counter 1161/1281 identical, 120 differ                  137.3 us mean   118x faster
    context  149/1089 identical, 940 differ                  132.3 us mean   122x faster
  Every difference is ONLY in the evaluations/suppressed work counters (always exactly 4 fewer evaluations; one tick
  classified is_no_work). Published values, popped results, read values, ticks, cycles, context fields all identical.
  RTL simulation of the same mailbox+engine matches all 3967 commands (replay-sim in v27 folder), so this is the
  physical build: engine critical path 19.0/20 ns with 17.6 ns routing, source fabric_engine.execute[8] spanning
  (53,102)->(183,186).  v31 re-implements v30 with the engine constrained at 65 MHz (runs at 50) for margin.
- Origin of the REGCLKB defect: tools/build-full-mcpu-x1.py replaces RAMB36E1/RAMB18E1 with private-vendor-interfaces stubs.

## Diagnosis of the evaluations/suppressed mismatch (2026-11-16)
Gate-level simulation: candidate11 fabric_engine.v (sha 96d51bfb...) synthesized with the same Yosys 0.63+173
synth_xilinx -family xc7 -flatten flow, simulated in XSim with Xilinx unisims behind the real mcpu_axil_mailbox.v
and the mailbox-replay testbench: counter campaign ALL 1281 commands, all 158 reply bytes identical
(hardware v30: 120 mismatched). => synthesized logic is correct; the hardware error is physical timing on the
engine path fabric_engine.execute[*] -> last_b[*] (nextpnr estimate 19.0/20 ns, optimistic). v31 (65 MHz target)
did not improve placement (51.3 MHz). v32: whole MCPU sys_clk domain at 40 MHz from a dedicated MMCM.
