# PCIe installation plan ? preparation, not installation approval

Status: NOT READY for a useful PCIe MCPU test. Full open-source routing failed on MMCM CLKOUT3 to BUFG_4. Corrected EDIF import into Vivado passes, but opt_design is blocked by the missing Implementation/xc7k325t license. No deployable PCIe bitstream has been accepted. The validated candidate11 JTAG image and board flash are unchanged.

## Host and slot

Read-only host inventory identifies MSI PRO Z790-A MAX WIFI (MS-7E07), Windows 11 x64. Manufacturer specification identifies PCI_E3 as a chipset-connected PCIe 4.0 x4 slot. This is the candidate slot; physical accessibility and GPU clearance remain unverified. PCI_E2 and PCI_E4 provide only x1. Source: https://www.msi.com/Motherboard/PRO-Z790-A-MAX-WIFI/Specification

An FPGA Gen2 x4 endpoint should negotiate its own supported generation, but link training on this board has not been demonstrated. A riser adds a signal-integrity variable; direct installation is preferable when practical. No BIOS setting changes are currently required or authorized by this plan.

## Conditions before physical installation

1. Accept complete routing and timing at the actual clock rates, including 250 MHz domains; check dedicated clocks and hard-block configuration. A successful process exit or placement alone is insufficient.
2. Verify the reference pin assignments against the actual C-FMC revision, including PERST voltage, reference clock, lane ordering and polarity. Published related-board constraints are supporting evidence, not continuity measurements of this board.
3. Produce and independently check the actual bitstream. Preserve candidate11 and a tested recovery path.
4. Establish a boot procedure. Volatile JTAG configuration disappears when power is removed. No PCIe image has been written to flash, and flash part/mode/contents have not been independently verified. Do not assume that inserting the current board will expose the new endpoint.
5. Use a reviewed slot-power-only arrangement for initial PCIe testing. Manufacturer documents slot power, but simultaneous DC-IN/USB/slot power isolation has not been verified. Do not connect these sources together based on this plan. Debug-cable power behavior must be resolved before a powered JTAG procedure.
6. Shut the computer down, remove AC power and install only after the above checks. This plan does not authorize hot plugging.

## First powered test after acceptance

Record Windows PCI enumeration before and after installation. tools/Get-PcieInventory.ps1 performs read-only enumeration and optionally writes JSON. artifacts/HOST-PCIE-BEFORE-INSTALL.json is the current baseline (26 devices). The share's PowerShell execution policy rejected directly executing the script; its read-only commands were executed inline without changing policy. Run a reviewed local copy or these same commands under the normal policy; no security setting changes are needed.

A newly enumerated PCI device proves enumeration only. Confirm negotiated generation/width, BAR size, device status, and errors. Do not bind an arbitrary generic physical-memory driver. Windows BAR access needs a suitable driver; none is supplied or installed. WSL does not automatically expose this Windows PCI device to a native Linux driver.

Then validate the MCP1 magic and ABI in BAR0 using ordered 32-bit device reads, followed by one exclusive-owner command/result/ACK exchange and full regression fixtures. The existing Rust RegisterIo interface and mock tests do not supply this hardware backend. Do not enable bus mastering/DMA: the current endpoint has no DMA implementation.

## Meaning of completion

Installation/PCI enumeration, mailbox correctness, application speed, and CPU-plus-MCPU benefit are separate milestones. No PCIe bandwidth or whole-system acceleration measurement exists yet.
