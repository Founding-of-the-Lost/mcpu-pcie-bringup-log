# Public PCIe comparison cases - checked 2026-11-05

Working Kintex-7 PCIe implementations and solved related failures are public. No exact matching solved case was verified for this BaseC board, host and current bitstream/toolchain combination. The references below must not be presented as tested fixes on our hardware.

| Reference | What it establishes | Applicability limit |
| --- | --- | --- |
| https://github.com/regymm/pcie_7x | Maintainer reports Gen1/Gen2x1 on Kintex-7, GTX support, openXC7 compatibility and tested hosts/boards | Listed Kintex boards are YPCB480T and HVS70T, not our BaseC325T; do not load other-part bitstreams |
| https://bochenjingxin.com/enterprise/products/92fbf1de-fae9-4707-abc7-4e628b02ae84 | Manufacturer lists Kintex7-BaseC XDMA/PCIe lesson27 plus schematic/hardware materials | Manufacturer says electronic materials must be requested; inspected public page does not supply the reference bitstream. Existence is advertised, not independently tested here |
| https://adaptivesupport.amd.com/s/question/0D52E00006hps9NSAQ/pcie-over-cable-no-userlinkup?language=en_US | Author reports KC705 example works directly; via an expansion cable x4Gen1/Gen2 works while x1/x2 do not | Different board, cable/redriver and ISE flow. Our card is directly installed. This supports a controlled width/lane-mapping comparison, not an unconditional x4 fix |
| https://adaptivesupport.amd.com/s/question/0D52E00006iHm5wSAC/artix-7-pcie-endpoint-device-not-recognized?language=en_US | Similar raw0x08 compliance failure; AMD discusses host reset and actual lane placement | Thread explicitly says unresolved at one point; it is an analogous diagnostic discussion, not a solved matching case; Artix GTP differs from Kintex GTX |
| https://github.com/regymm/pcie_7x/issues/2 | Kintex480T motherboard-reset-related issue and linked build notes | Title says not working yet. Web view did not establish a verified resolution. Do not label it solved |

The openXC7 mixed-use clock-buffer correction already used in v14 is itself an upstream-informed fix with local physical evidence. That is separate from the unresolved PCIe link. Avoid describing working endpoints on other boards as an exact known-good control for ours. A vendor reference for the actual board would be a stronger control, and the public implementations are useful source/configuration comparison targets. No source imported or hardware changed by this research.
