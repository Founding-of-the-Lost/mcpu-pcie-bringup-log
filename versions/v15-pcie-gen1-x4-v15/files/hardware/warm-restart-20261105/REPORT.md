# Gen1 x4 PCIe experiment v15

Status: offline qualified, not yet loaded. Candidate SHA256 c5a7145dcafee872c7f913fcbc69019c45f96cf5a9dcfd049ef39f9a2ad49ad0. V14 rollback is SHA256071c1f56f98f5eac97bac8406d97e50f91bd2f4d4462893d491a0720a13fbf15. No persistent flash operation is included.

The user requested testing x4 after reviewing a solved width-sensitive case on a different board/cable. That case is motivation for a controlled experiment, not proof of our root cause. This image is a connection diagnostic without the MCPU application, DMA, or active application BAR. It advertises Gen1 maximumwidth4 with reversal enabled; actual negotiated width must be measured after successful training. The diagnostic device ID is7024.

## Configuration and source

AMD Vivado2025.2 generated pcie_7x3.3 Gen1x4,100MHz reference,64bit interface and125MHz user clocks. The generator requires at least one BAR, so source generation uses4KiB BAR0 and the final minimal native endpoint sets all BAR attributes tozero, matching the previous diagnostic. Native transaction tie-offs match v14 except the intentionally distinct device ID and newly active lane inputs. Existing local pinned LitePCIe/Migen/LiteX dependencies were reused; notices remain. Generated AMD sources are retained in the private evidence package, with no redistribution-license conclusion.

Logical lanes0/1/2/3 use GTX_X0Y3/Y2/Y1/Y0. RX pairs areJ4/J3,L4/L3,N4/N3,R4/R3; TX pairsH2/H1,K2/K1,M2/M1,P2/P1. The reference isK6/K5. Existing qualified corrections are retained across all four channels: reference1 selection, continuously enabled input buffer with the mixed-use flag normalized, independent50MHz startup/OOB/loss-detection clocks, and integer10/8 MMCM outputs at125MHz. COMMON QPLL reference selection also matches reference1. Pad-derived COMMON/IBUF packing is used; early explicit BEL assignments produced an inconsistent COMMON reference-use flag, and those builds were rejected before programming. Both attributes were removed together, so the exact internal cause of that packing interaction is not established.

## Validation and rejected builds

Two new-observer simulations and RTL-to-decoder interoperation pass, including single8ns events retained after PIPE stops and rejection of receiver detection outside concurrentP1. Four malformed identity/reserved-bit packets are rejected. The new USER1 record supplies per-lane activity and first coherent qualified detector context, plus selected width/reversal and lane lock/reset state. Current CDC fields are independent observations, not an atomic multi-domain trace. Native first detector context is source-coherent; full physical skew/CDC validation is not claimed.

Seeds3/4 missed125MHz PIPE timing because of the old diagnostic32bit counter's LUT chain. Re-synthesizing it with carry chains improved PIPE but removed reference-domain timing coverage; seed5 was not accepted. The final observer splits only the PIPE increment into8bit sections with registered lookahead carries, preserving exact values and output latency. SAT proves arithmetic and carry invariants over all32bit states; full512bit RTL payload comparison covers8/16/24/32bit boundaries, randomized events and clock stop. Reference counting retains its previously reported LUT mapping. The intermediate6/7 builds did not pass the final reference-packing gate. Onlyseed8 is qualified.

Final eight setup targets pass: PIPE127.60/125MHz, user199.48/125, DRP299.04/125, system75.18/50, JTAG179.40/50, OOB158.81/100(conservative; actual input50), dividedreference135.03/50, TXOUT-buffer157.28/100. These are reported setup results from conservative-1 chipdb on a-2 device, not full hold/CDC/analog signoff or measured operating maximums. Four dedicated MMCM-to-BUFG routes and all20pad assignments pass. All16serial pad chains were checked against native package functions. All four channel receiver/OOB fields and core Gen1/maxwidth4/BAR0=0 were reverse-decoded from serialized configuration via the installed database. The2,812,850 frame-word roundtrip excludes low13ECC bits at word50. Those checks share the toolchain database and are not independent AMD bitstream equivalence.

## Physical experiment

The reviewed procedure loads SRAM only, verifies configuration DONE/CRC/ID and board-monitor readings, then reads12valid/0invalid packets on each of four JTAG chains with independent system progress. Failure after a successful load restores hash-verified v14. New USER1 record identifies version15/requestedGen1x4; USER2 frequency512v10, USER3 OOB192v11, and USER4 RX512v13 retain their layouts. File hashes and USER1 identify this wider image. A packet-validation pass is not a PCIe-link pass.

If no reference clock returns after loading, another user-approved Windows Restart is needed to test retained v15 during host startup. Do not reprogram before collecting startup evidence. Cold power loss reloads the older SPI image. No reboot is requested or executed by the build scripts.


## Physical v15 load, 2026-11-05
First load succeeded, but a missing decode-history.py host dependency interrupted final decoding; the guarded loader restored v14 successfully. Host tools r2 adds that dependency and imports every decoder before hardware access. All 48 first-attempt records subsequently decoded without invalid packets.
The repaired loader then loaded the unchanged qualified v15 bitstream and validated 48 records (12 on each JTAG channel), with advancing system heartbeat. Collection: 20261105-151058. No PCIe link, reference clock activity, MMCM lock, or CPLL lock was observed after this load. This is not a startup test and does not prove x4 link failure or success. Warm Windows restart remains pending. SPI flash was not written.


## v15 warm restart, 2026-11-05 15:28 Central
Automatic read-only capture 20261105-153023 passed: 48 valid records, zero invalid; all channels had advancing heartbeat. All four lanes retained qualified P1 receiver-detect present responses (first context 0xdb), CPLL lock and RX/TX reset completion. No lane retained RXVALID or exit from RX electrical idle. Reference/PIPE clocks measured nominal 100/125 MHz for 4630 windows; MMCM locked for 4.63154582 nominal seconds before clocks stopped. Final raw LTSSM 0x08, previous sampled 0x06; these are compliance states, not link configuration or L0 (AMD PG054). No present VEN_10EE endpoint.
This rejects x4 width alone as a sufficient repair in this tested image/slot. It establishes local receiver termination detection on four lanes, not bidirectional packet communication. Root cause remains unknown; absence of host training input and a receiver-path failure are not yet distinguished.
A source-netlist audit compared all four native GTX cells to the freshly generated AMD IP: zero parameter changes; only five intended input changes per channel (OOB clock, loss-detector clock, reference selector and reference inputs). This does not independently validate bitstream encoding or physical signals. No further programming, reset or flash write was performed.
Reference: https://docs.amd.com/r/en-US/pg054-7series-pcie/GTX-Transceiver-Ports
