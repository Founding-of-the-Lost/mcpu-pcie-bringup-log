# Next step: powered-off PCIe installation test

Persistent image: full MCPU Gen1 x1, bitstream SHA256a70318f018a1e7e068dd362eac5a46bb159d38cb3a64e8ae1128535669541176. User-approved programming, Vivado verify, full32MiB independent readback and JTAG-triggered Master-SPI boot all passed. C11 is currently running in SRAM and passed3969 recovery commands; next power-up loads the new PCIe image. Original flash is preserved in the private backup folders.

1. Shut down the PC and disconnect its AC power. Disconnect the board DC-IN, JTAG USB and UART USB. Do not insert/remove with power connected. Secure the board/riser against contact with the chassis or other boards.
2. Use a physically accessible slot with at least one electrical lane; motherboard specifications identify PCI_E3 as x4 and suitable for this x1 bring-up if mechanically clear. Use slot power alone. Do not reconnect DC-IN or USB while installed: exact revision power isolation is not established.
3. Power on. Bench SPI boot command took36.439seconds; this is not a precise cold-start timing measurement. The card may miss initial discovery. If absent, let the system remain powered for at least a minute, then perform a normal warm restart without removing power and check again. This is a diagnostic step, not guaranteed recovery from wiring/link errors.
4. Check enumeration for VEN_10EE/DEV_7021. deployment/Get-Gen1EndpointStatus.ps1 is read-only and records available negotiated link speed/width; expected is Gen1 x1. Missing driver code28 is separate from failure to enumerate. If share execution policy prevents running a script, do not alter policy just for this check; equivalent read-only commands can be run locally by the agent.
5. Only after enumeration/link/error checks proceed to BAR identity and commands. Native Linux client ../pcie-linux-host-v1 is prepared; WSL synthetic tests do not grant access to the Windows-owned card. No Windows BAR kernel driver is installed. No PCIe functional or CPU-benefit result is claimed yet.

Rollback: power off/unplug before removing the card. Bench JTAG can load the preserved C11 image. Restoring original persistent behavior requires reprogramming the full saved factory flash bytes and verifying readback; C11 SRAM loading alone is not a flash rollback. Never connect external DC/USB alongside slot power on the basis of an assumption.

Evidence: hardware/approved-spi-boot/RESULT.json. Private full-flash archive: ../backups/approved-gen1-flash-20261030T071807Z. ReadbackSHA256ce1ec1f548125b70cf6928680897b06a86d8da85b0d35084520df8ca718ae128.
