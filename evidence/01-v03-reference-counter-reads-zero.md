# v3 (2026-10-30): the on-chip reference-clock counter reads zero

First installed JTAG status probe on the Gen1 x1 image. The 50 MHz system counter advances, but the counter on the PCIe
reference clock stays at zero, both PLLs are unlocked and the LTSSM sits in Detect (0). At the time this looked like "no
reference clock from the slot". **Later (v13/v14) it turned out the counter itself was blind**: the IBUFDS_GTE2 fabric
output was disabled by a wrong IN_USE flag, so this zero was an instrumentation defect, not proof of a missing clock.
Note also that this was a JTAG SRAM load plus warm restart, a method that never produced a working link on this PC.

## Decoded USER2 packets
Source: `pcie-jtag-status-v3/hardware/installed-20261030/STATUS-DECODED.json` (trimmed)

```
{"perst_n": true, "mmcm_locked": false, "cpll_locked": false, "user_link_up": false, "rx_electrical_idle": true, "ltssm_raw": 0, "system_progress_byte": 248, "reference_gray_progress_byte": 0}
{"perst_n": true, "mmcm_locked": false, "cpll_locked": false, "user_link_up": false, "rx_electrical_idle": true, "ltssm_raw": 0, "system_progress_byte": 40, "reference_gray_progress_byte": 0}
{"perst_n": true, "mmcm_locked": false, "cpll_locked": false, "user_link_up": false, "rx_electrical_idle": true, "ltssm_raw": 0, "system_progress_byte": 87, "reference_gray_progress_byte": 0}
{"perst_n": true, "mmcm_locked": false, "cpll_locked": false, "user_link_up": false, "rx_electrical_idle": true, "ltssm_raw": 0, "system_progress_byte": 135, "reference_gray_progress_byte": 0}
... 12 frames total, all with reference_gray_progress_byte = [0]
```
