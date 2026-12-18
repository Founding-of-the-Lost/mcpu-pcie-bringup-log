# v26 (2026-11-12): first link training to L0 with the open flow

V24 plus the 377 PCIE_INT_INTERFACE input-delay features copied from two Vivado-built reference bitstreams, plus the fast
SPI x4 boot header, written to flash. LTSSM raw 22 (0x16) is L0; the previous sample was 21. The 100 MHz reference
(about 99,817 counts per ms) and the 125 MHz PIPE clock (about 124,771 per ms) run and the MMCM never lost lock.

## History/frequency observer, last frame
Source: `pcie-v24-delay-v26/fb.json` (trimmed)

```
{
 "system_ms": 25534,
 "ltssm_raw": 22,
 "previous_sampled_ltssm_raw": 21,
 "flags_now": {
  "perst_n": true,
  "mmcm_locked": true,
  "cpll_locked": true,
  "link_up": true,
  "tx_reset_done": true,
  "rx_idle": false,
  "user_reset": false,
  "rx_reset_done": true
 },
 "frequency": {
  "ref_max_count": 99817,
  "pipe_max_count": 124771,
  "mmcm_lock_rises": 1,
  "mmcm_lock_falls": 0
 }
}
```

## x4 lane observer, lane 0
Source: `pcie-v24-delay-v26/x4b.json` (trimmed)

```
{
 "gtx_site": "GTXE2_CHANNEL_X0Y3",
 "rx_valid_ever": true,
 "qualified_present_response_seen": true,
 "first_qualified_rxstatus_raw": 3,
 "cpll_lock": true
}
```

## Project note
Source: `pcie-v24-delay-v26/README.md` (trimmed)

```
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
```
