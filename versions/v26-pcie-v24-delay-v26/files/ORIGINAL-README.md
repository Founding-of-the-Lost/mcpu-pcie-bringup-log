# V26 = V24 + PCIe hard-block input delays  (2026-11-12)  -> PCIe LINK UP (L0)

Root cause of "receiver sees signal but can't train" (LTSSM looping Polling/Compliance, rxstatus 4/7):
the open-source flow never enables PCIE_INT_INTERFACE IMUX_*_DELAY on PCIE_2_1 inputs. Vivado (vendor demo: 375,
AMD ref: 179) delays PIPERX DATA/STATUS/CHARISK/VALID/ELECIDLE/PHYSTATUS, MIM RAM data and TRN TD inputs - hold fixes.
Fix: adddelays.py copies the reference delay features (382) onto every input the candidate drives (377 applied).
Decoded diff vs V24 = exactly 377 delay features; decoded-FASM roundtrip of V24 was bit-identical first.
Also: tools/fastboot.py SPIx4 + ~50 MHz header (V24 original took ~30 s to boot from flash).

Result (JTAG recorder, link already trained before any reboot, card in bottom x1 slot):
link_up=1, LTSSM 21->22 (L0) stable, lane0 rxstatus only {0,3}, txdetectrx rises 2 (was 14,732).
bit sha256 a8f66db2c4d7e95db08c35224ea9494a5ec0acee64c0f7545581f18122bf73af ; flashed SPIx4 + verified.
Other prerequisites already found: CPLLREFCLKSEL ties (selector fix), IBUFDS_GTE2 IN_USE normalize, flash+cold boot.
Next: apply the same delays to the MCPU design (pcie-mcpu-gen1-x1-selfix-v4) for BAR access.
