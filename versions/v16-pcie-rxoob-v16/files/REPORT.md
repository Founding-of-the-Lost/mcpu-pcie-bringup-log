# v16 controlled receiver-threshold experiment

Parent: qualified v15 Gen1 x4 diagnostic. Only RXOOB_CFG changes 6 to 2 on four GTX lanes. The assembled bitstream differs at exactly four non-ECC frame bits; all four settings decoded from the serialized image as 2. Logic and routing remain identical. JTAG record version remains 15; image identity requires the saved candidate hash/load receipt.

Hypothesis: an inappropriate electrical-idle threshold prevents recognition of host training. Xilinx AR56616 documents this change for erroneous idle detection; it is not a confirmed fix for this board and does not explain every observation. Testing is temporary SRAM only. Parent v15 is the rollback. No SPI write or host restart is performed by the loader.

Sources: https://www.xilinx.com/support/answers/56616.html (official landing page redirects to an inaccessible support UI); Xilinx-authored PDF mirror https://picture.iczhiku.com/resource/eetop/wykDTAkryQJULcxB.pdf pages39-40,57.

Expanded parent audit checked 157 available numeric GTX fields per lane at FASM level; direct comparison identified 12 encoded fields per lane requiring interpretation, not established faults. It does not validate every control or replace hardware readback.

## Physical load, November 5, 2026, 20:09 Central
Volatile programming passed DONE/CRC/ID/temperature/core-voltage guards. Four channels returned 48 valid records with advancing heartbeats, zero invalid. Link was down; no post-load reference-clock activity was observed. This is a load/readout result, not a startup test or a demonstrated repair. Next step: warm Windows restart, leaving the SRAM image intact, then read-only capture. SPI flash unchanged.


## Warm restart result ? November 6, 2026
Read-only automatic capture 20261106-043034 passed 48/48 records with zero invalid packets and progressing system heartbeats. All four lanes retained qualified receiver-present responses, but no RXVALID or RX electrical-idle exit. Clock lock lasted 4.6033478 nominal seconds (v15 comparison 4.63154582); no timing significance is established for this small difference. Final LTSSM raw0x08, previous sampled0x04. Startup and fresh host checks found no VEN_10EE endpoint.
Conclusion: RXOOB_CFG6-to-2 did not repair this failure. Keep this as a failed hypothesis rather than repeating the same restart. Root cause remains unknown. Next discriminating work should distinguish absence of incoming host signaling from a local receive-path or serialized configuration failure; do not assume receiver detection proves bidirectional traffic. Running SRAM remains v16; no programming, root-port reset or flash write was performed after restart.
