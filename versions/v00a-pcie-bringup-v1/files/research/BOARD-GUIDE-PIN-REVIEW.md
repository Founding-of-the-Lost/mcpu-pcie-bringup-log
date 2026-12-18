# Board guide and PCIe pin reference review

The board-specific LiteX integration for the exact OpenSourceSDRLab URL is PR698. It provides an optional PCIe target, though the discussion does not show a hardware link test. A separate full pinout in the same author's Grande-Risco-5 project contains the PCIe assignments below. Its PCIe section is commented out: this is a reference, not a demonstrated active PCIe design.

| Signal | Published reference |
| --- | --- |
| System clock | G22, LVCMOS33 |
| PCIe reset | A12, LVCMOS33 |
| PCIe reference clock P/N | K6/K5 |
| RX0..3 P | J4 L4 N4 R4 |
| RX0..3 N | J3 L3 N3 R3 |
| TX0..3 P | H2 K2 M2 P2 |
| TX0..3 N | H1 K1 M1 P1 |

This source resolves the 1.8V-versus3.3V inconsistency in favor of3.3V for the board-family reference. It corroborates the physically tested G22/C22/B20 signals, but those matches do not independently establish that all PCIe nets match the user's C-FMC revision. The two sources share an author and must not be counted as independent hardware measurements.

We can continue offline implementation using a clearly marked reference mapping. No full schematic is required merely to test device placement. Hardware programming still needs a justified revision match and completed timing/link/boot validation. No downloaded HDL or example code was imported.

The Japanese BaseC openXC7 guide is useful for device/toolchain bring-up but does not demonstrate PCIe. A22-page general guide from the PCIe-port author's repository was read and rejected as board-specific evidence because it covers Colorlight hardware. Source URLs, hashes and qualifications are in BOARD-GUIDE-PIN-REVIEW.json.
