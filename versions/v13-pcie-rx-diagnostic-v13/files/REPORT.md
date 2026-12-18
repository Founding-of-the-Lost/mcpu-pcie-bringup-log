## Retained v13 startup result - 2026-11-04

Windows boot12:21:56Central; automaticread12:47:28. Twelvevalidrecordsperchannel,36total,noneinvalid. Main100/125MHzclocks4616qualifiedwindows, MMCM4.6175662nominalseconds, one interval. NewretainedPIPEevents: TXDETECTRXrise1, PHYSTATUScycles8290, rawRXSTATUS011withPHYexactly1cycle, otherPHY8289; RXVALID0andRXidlelow0. Thisisconsistentwithfar-endterminationdetection,butthepacketdoesnotretainconcurrentP1/TXDETECTRXqualificationand8290isnotadetectioncount. NoWindowsendpoint/link.

Criticalmeasurementcorrection: directODIV2historyremainszeroevenwhileothermonitorsrecordrunningclocks. Known50positivecontrolqualifiedcounter/transportbutbypassedactualODIV2BUFG. TheactualnativeODIV2paththereforeremainsunqualified; zerocannotestablishabsentphysicalclock. NativeCPLLlostflagseverlow/currenthighsuggestactivitythenlossbutdonotretainordering. Source-level investigation of IBUFDS_GTE2 fabric-output enable is now warranted. Currentimageunchangedandnoidenticalrestartrequested. Rawresults: hardware/warm-restart-20261104.

## Current hardware result - 2026-11-04

V13 actual receiver diagnostic is now loaded in volatile SRAM (SHA256 fed1ccfc3cb0ac25e7c4e98930f4a740bd9ecd097f802e6f3718598db41f7128). The formerly pending native-route audit passed. A separately qualified known50 control was loaded first: twelve valid USER4 packets measured max/last 50,000 cycles per nominal ms; USER2 and USER3 each provided twelve valid packets. The control clocks the reference counter directly from the existing system BUFG, bypassing the added actual-ODIV2 BUFG. This validates the counter and packet transport; actual ODIV2/BUFG connectivity is separately audited structurally, not established by that bypass control.

Actual v13 was then loaded and all three channels again returned twelve valid packets each, none rejected (72 valid across the two images). Programming/status checks pass: DONE=1, CRC/IDCODE errors=0, temperature30.8C, VCCINT0.999V. After reload, direct ODIV2 count remains0 and native CPLLREFCLKLOST=1 with CPLLFBCLKLOST=0. Main CPLL/MMCM remain unlocked and link down. Native clock-loss reporting now corroborates the absent digital reference observation, but does not distinguish motherboard/PCB clock absence from an input-path/configuration fault. No v13 warm restart has occurred, so receiver-detection events during host initialization remain unmeasured.

The original factory flash backup was also fully checked for the hard PCIe/GTX regions, including its MFWR compression: all164 target frames explicitly receive zero data, no later FDRI write overlaps, link speed/width decode0, and all16GTX channels decode unused. Reproducible replay and negative controls are in research/factory. That backup is not a working PCIe reference. No original backup was changed.

The current exact-image read-only helper is check-after-restart-readonly.ps1. A single HKCU RunOnce entry (MCPU-v13-readonly-startup-status) will invoke it at the next login, without programming/recovery actions. It collects USER4 RX512v13, USER3 OOB192v11 and USER2 frequency512v10 with exactly12valid/0invalid packets required each. Receipt success means collection, not link success. Windows Restart preserves SRAM; shutdown/power cycling reloads the older flash image. No host restart or flash programming was performed by the agent.

# Targeted receive-path diagnostic v13 - 2026-11-03

## Motivation and current hardware result

V12 retained-image warm restart completed at 22:01:26 Central. Twenty-four valid JTAG records show the intended 50 MHz OOB clock, correct approximately 100/125 MHz main clocks for 4.60273276 seconds, no sampled RX activity, no link and no Windows endpoint. A documented OOB clock bypass did not repair the link. The approximately 48 ms duration difference from v10 is from single runs and does not establish an improvement or regression. V12 remains installed while this diagnostic is prepared offline.

PG054 Table 2-11 maps LTSSM 0x04 to Polling.Active and 0x08 to Polling.Compliance/Send_Pattern. Local receiver detection and opposite-direction detection are asymmetric. The retained state and idle observation suggest investigating the FPGA receive path/termination and the opposite direction, but do not prove a board fault or absent host waveform. Source: https://www.amd.com/content/dam/xilinx/support/documents/ip_documentation/pcie_7x/v3_3/pg054-7series-pcie.pdf . Independent protocol-level corroboration, not an applicable register recipe: Intel P-Tile debug flow https://cdrdv2-public.intel.com/704816/ug_ptile_pcie_avst-20-4-4-0-0-683059-704816.pdf .

## Diagnostic scope

An additional USER4 BSCAN observer samples TXDETECTRX, TXELECIDLE, PHYSTATUS, RXVALID, RXELECIDLE and RXSTATUS in the active PIPE clock domain. Retained Gray counters transfer short-event counts to the independent 50 MHz system domain; a single 8 ns PIPE event must survive even if PIPE stops immediately afterward. Other sticky flags and fields are not an atomic multi-domain snapshot. The 512-bit request/acknowledge JTAG snapshot uses the existing unconditional buffered TCK, preserving USER2 and USER3.

A direct IBUFDS_GTE2.ODIV2 observer complements the existing TXOUTCLK and PIPE clocks. CPLLREFCLKLOST and CPLLFBCLKLOST are attached as diagnostic outputs. The sole intentional native input change from v12 is CPLLLOCKDETCLK from zero to existing buffered board 50 MHz. AMD UG476 page 49 explicitly requires a stable independent clock for these two lost-clock outputs, and states that this input does not affect ordinary CPLL lock detection, reset or power-down functions. Source: https://docs.amd.com/api/khub/documents/SgVweevU5cLv0LyXoCVoPg/content . This is an explicit native input change, not a bit-identical passive observer. No reset or analog-tuning experiment is combined with it.

The merge script pins the qualified v12 input hash, preserves all native parameters and top-level pads, and proves that removing added cells/aliases and reverting the documented native attachments/input exactly restores the complete v12 input JSON. This does not prove physical equivalence across placement/routing. USER4 config bit 0 labels the loss-detector-clock connection; correct routing must also pass before treating its flags as meaningful.

## Existing configuration audit

research/expanded-v12-native-audit contains a reproducible, hash-pinned audit. It verifies 142 numeric GTX parameter vectors, two COMMON fields, 14 constant routing paths, four explicit GND mux encodings and ten VCC default muxes. PCIe RX termination is the documented 800 mV mode: RX_CM_SEL=3, PMA_RSV2[7:6]=01, concatenated PMA_RSV2[4]/RX_CM_TRIM=1010. Two unrelated encoder shortcomings are recorded but not changed. These checks use the same XRay database as assembly; they are not independent AMD-bitstream validation, SRAM readback, board continuity, rail measurement or proof of analog termination.

## Qualification and limitations

Qualification results belong in QUALIFICATION.json and tests/ logs. This report does not declare a successful link or authorize a restart/flash write. No v13 hardware measurement exists until this diagnostic is actually loaded and read. A successful simulation, routed setup check or frame roundtrip does not prove hold timing, CDC placement constraints or analog interoperability. A quiet ODIV2 monitor also needs clock-routing/control qualification before it can establish physical reference absence. No SPI flash write is part of this diagnostic.


## Breakpoint - 2026-11-04

V13 simulations and five decoder tests pass. First seed2 placement was rejected at 121.97 MHz against 125 MHz PIPE; the critical path was an existing history counter spread across routing, not a newly diagnosed PCIe fault. Seed3 passes all eight required setup domains, with PIPE 126.45 MHz against 125 MHz and unchanged targets. Frame roundtrip and the existing receiver-serialization audit pass. Candidate hash is recorded in READINESS.json.

The new ODIV2/CPLL-detector native-route audit is incomplete. There has been no physical V13 test or load. READINESS.json explicitly marks V13 not ready to program. V12 remains installed, with its failed warm-start evidence already backed up. A verified vendor PCIe implementation for the exact board has not been obtained, and the factory backup has not yet been established as a PCIe control. Work stops at this reviewable breakpoint; no additional restart, flash write or hardware change has been made.
