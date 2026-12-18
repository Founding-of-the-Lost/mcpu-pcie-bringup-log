# Base C-FMC board-document lookup - 2026-10-29 UTC

The manufacturer explicitly documents PCIe-slot power. Initial hardware planning can therefore select slot-only power, with external DC and USB connections excluded until their interactions are reviewed. This is not authorization to install/program now: exact revision/pins, cold-boot configuration, physical implementation/timing and driver validation remain gates. No claim is made that simultaneous sources are safe.

A matching public schematic was not retrieved. The search covered English/Chinese board/file names, GitHub code/repository/issue/PR searches, full relevant repository trees and releases, reseller downloads, public seller forum and public site assets. Local matching filenames were also checked. OneDrive referenced documentation remains unavailable; no authenticated/personal browser files were accessed or copied.

New evidence: LiteX issue648 records that the contributor received XDC from the supplier and later obtained permission to publish pin information. Initial PR654 contains only limited board support. The older public PCIe archive has resetE17 and refclockH6 and was rejected for this board; sharing the FPGA package does not establish matching PCB wiring. Source URLs and archive hash are in the adjacent JSON.

The exact missing vendor files are Kintex7_BaseC_SCH.pdf, the matching hardware manual, and the BaseC XDMA example including XDC/IP configuration. The manufacturer's page says board electronic materials are supplied on request. A supplier request is drafted separately, but no message has been sent.
