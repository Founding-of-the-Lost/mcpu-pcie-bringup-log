# Independent transceiver diagnostic: prospective test plan

Status: offline feasibility only. The FPGA retains v14. No generated Wizard profile, simulation result, or proposed test below establishes hardware success.

The 2026-11-05 startup capture established 4,580 nominal1ms windows with the selected PCIe reference active, expected100/125MHz derived clocks and4.58048024nominal seconds of MMCMlock. The receiver observer retained zero RXVALID and zero RX-electrical-idle-low cycles; no link or Windows endpoint appeared. The clock-buffer correction repaired observation but did not repair the link. Repeating the same startup is not the next experiment.

## Stage1: qualify an independent clock source without host restart

Use the already observed D6/D5 oscillator, nominal156.25MHz, and an AMD-generated standalone DIRECT-mode GTX configuration. Select only the actual PCIe lane0 channel GTX_X0Y3. UG476 permits the adjacent-quad source; its direction must be checked against the generated primitive, actual routing and serialized CPLLREFCLKSEL. Expected path is IBUFDS_GTE2_X0Y2.O to channel GTSOUTHREFCLK0 with selector101, not the divided ODIV2 output. Do not infer correct routing merely from a requested Wizard property.

Start with a clock-only candidate: hold serial datapaths in documented power-down/reset states, keep CPLL available, and use independent50MHz telemetry to observe source progress and CPLL lock. Do not call clock qualification a PRBS/receive-path test. Check board I/O locations, reference-source mux, CPLL/divider settings, all required clock domains, routed clock paths and serialized features before any SRAM load. Preserve the v14 rollback bytes and startup evidence. Do not write SPI flash.

## Stage2: qualify the controller and serial test before interpreting errors

Use near-end PMA loopback and the built-in PRBS31 generator/checker. The controller must apply the documented RX reset after entering/exiting PMA loopback and must wait for live clocks, PLL/reset status and settling. A valid test needs a clean observation interval, deliberate TX error injection detected at RX, clean recovery, and independently recorded checker/data/clock activity. Zero error count with no activity is a failure to establish a working test.

The native non-PCIe active state uses TXPD00, TXDETECTRX0 and TXELECIDLE0. Forcing TXELECIDLE1 while keeping the generic active state is not the documented quiet guard. TXINHIBIT1 is documented to force static TXP/TXN levels, but the inspected primary guide does not establish whether it preserves internal PMA-loopback traffic. A later permanently inhibited hardware test could provide positive evidence if it also passes error injection and recovery; a failed inhibited test would remain inconclusive about transceiver health. Do not infer high impedance or correct internal propagation from a reserved attribute name. TX_LOOPBACK_DRIVE_HIZ must retain the generated recommended setting; the legacy serializer has a spelling discrepancy for this parameter and requires its own audit if any nondefault setting is ever needed.

A model pass does not qualify a physical PRBS candidate. Root must review the exact candidate and output behavior before loading it. This is an engineering check within the already authorized reversible FPGA work.

## Scope and rejection conditions

Reject any profile whose effective line rate, physical channel, reference selector, native mode, data width or clock-generation assumptions differ from the requested design. The first Wizard attempt demonstrated why this matters: per-GT0 rate properties were disabled with GT3 selected, and the generated rate remained3.125Gbps despite requesting2.5Gbps. That attempt is preserved as rejected; it is not a usable candidate.

Do not use the archived v14 build-and-qualify/run-implementation helpers as a new-project build recipe: they retain v13 absolute roots. The qualified v14 assembly script does use the guarded clock-buffer normalizer, but a future standalone profile needs fresh explicit project roots and independent route/serialization qualification. No existing qualified bitstream should be regenerated while testing build scripts.

An internal PRBS success would test part of the serializer/deserializer path and tool-generated configuration. It would not establish external lane continuity, motherboard lane mapping, receiver termination, PCIe training, DMA, 8b/10b behavior (the proposed test bypasses it), or MCPU application acceleration. Those remain separate measurements.

Primary references: AMD UG476 v1.12.1, adjacent-clock sharing pp36?38/46?48, power-down p90, loopback pp91?92, TX controls p157 and reserved attributes p163: https://docs.amd.com/api/khub/documents/SgVweevU5cLv0LyXoCVoPg/content . Installed AMD GT Wizard3.6 metadata is used to generate an explicit profile; generated-source assertions and provenance must be preserved.
