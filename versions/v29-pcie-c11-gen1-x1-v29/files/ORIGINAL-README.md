# C11 Gen1 x1 PCIe v29 - PIPE symbol detectors  ->  ROOT CAUSE FOUND

v29 = v28 + 12 K-symbol detectors (STP/SDP/END, low/high byte, RX into PCIE_2_1 and TX out of it) on the USER1 probe.
Timing met (pclk 133.6/125). Flashed+verified 2026-11-15, sha256 752189c388ba31cb62160ca6244ac453c55a0f771acfa6e5c38ca45410b6e426.

Baseline (no host restart): RX STP+END seen (host sent at least one TLP, likely Set_Slot_Power_Limit at DL_Up),
RX/TX SDP+END seen (DLLPs both ways) - yet TRNTCFGREQ, TRNRSRCRDY, CFGMSGRECEIVED and all error bits stayed 0.
=> TLPs reach the block on the wire and vanish inside it without any error.

## Root cause
The 8 PCIe TLP buffer RAMB36E1s (pcie_bram_top rx/tx) have DOB_REG=1 (port-B output register) but in the
C11 endpoint synthesis (/opt/mcpu-pcie-mcpu-gen1-x1-v1/artifacts/endpoint-hybrid-mapped.json) REGCLKB is
unconnected; V24/V26 (which enumerate) have REGCLKB = user clock.  Unclocked output register => buffered TLP data
never read out => every received TLP silently lost; DLLPs (no RAM) unaffected, so the link still reaches L0/DL up.
This defect is in every build derived from that netlist (pcie-mcpu-gen1-x1-v1, selfix fix1-3, v27, v27g, v28, v29).
C11 engine RAMs (32, DOA/DOB_REG=0) are not affected.

Fix: v30 = v29 + REGCLKB := CLKBWRCLK on those 8 RAMs (prepare_mcpu30.py, source correction before all guards).
