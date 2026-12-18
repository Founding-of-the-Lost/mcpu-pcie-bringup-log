# C11 Gen1 x1 PCIe v33 - MCPU domain at 40 MHz (timing margin)

v33 = v30 (REGCLKB fix, PIPE symbol observers) + a dedicated MMCM (clk50 x20 /25) driving the MCPU domain at 40 MHz
through a BUFGCTRL released on LOCKED.  MCPU domain = C11 fabric_engine, mcpu_axil_mailbox, LitePCIe bridge/CDC
read side.  Kept on the raw 50 MHz global exactly as v30: GTX CLKRSVD[0] (OOB clock) and CPLLLOCKDETCLK, the 9 V24
start-up flops, all JTAG observers.  (v32 moved everything incl. the GTX OOB clock to 40 MHz -> link failed to train
with 8b10b decode/disparity errors.)

Why: v30 hardware differed from RTL only in evaluations/suppressed counters; gate-level sim of the same synthesis
matched all 1281 counter commands (see ../pcie-c11-gen1-x1-v30) -> physical timing on execute->last_b.
Timing: MCPU 50.47 MHz achievable at 40 MHz (~5 ns slack), raw 50 MHz domain 72.79, all PCIe clocks met.
Audits: constcheck 294+773 OK, delays 233/234, selector fix, IDs OK.
sha256 c11-v33-fast.bit ad211d5004e682e44e43305b1f56fc5944fa48cfe87f90813c7c908822aeb724, flashed+verified 2026-11-16.
After flash: L0 on first receiver detect, rxstatus only {0,3}.
C11 behaviour is clock-for-clock identical to v30; wall time per MCPU clock is 25 ns instead of 20 ns.
