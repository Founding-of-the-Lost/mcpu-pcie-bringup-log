# v15 and v24 (2026-11-05, 2026-11-08): receivers detected, link stuck in Polling.Compliance

Both images were loaded over JTAG and then a warm Windows restart was done. The four lanes detect the host's receivers, the
host reference clock runs for about 4.6 s, but no lane ever sees valid receive data and the LTSSM ends at raw 0x08
(Polling.Compliance). v24 already had the CPLLREFCLKSEL selector fix, so the selector alone was not enough.
Lesson found later: JTAG-load + warm restart never worked on this PC, even for the vendor's own demo.

## v15 warm-startup result
Source: `pcie-gen1-x4-v15/WARM-STARTUP-RESULT.json` (trimmed)

```
{
  "recorded_utc": "2026-11-05T21:34:55.961228+00:00",
  "collection": "20261105-153023",
  "valid_records": 48,
  "invalid_records": 0,
  "read_only": true,
  "warm_startup_performed": true,
  "pcie_link_up": false,
  "host_vendor_10ee_present": false,
  "all_four_qualified_receiver_present": true,
  "all_four_rxvalid_ever": [
    false,
    false,
    false,
    false
  ],
  "clock_locked_seconds_nominal": 4.63154582,
  "ltssm_raw": 8,
  "previous_sampled_ltssm_raw": 6,
  "interpretation": "Receiver detection succeeded on every lane; no valid receive data or link. Detection is local analog termination sensing, not proof of host receiving FPGA traffic. No cause or repair established."
}
```

## v24 warm-startup result
Source: `pcie-gen1-x4-v24-selector-fix/WARM-STARTUP-RESULT.json` (trimmed)

```
{
  "scope": "V24 warm-startup digital history, not full analog proof or PCIe success",
  "candidate_sha256": "3125fde53fdf6dd0041d825625143de3bf722dc950379ea3798d780da2c4183e",
  "valid_frames": 48,
  "invalid_frames": 0,
  "all_four_qualified_receiver_present": true,
  "any_rxvalid_ever": false,
  "any_rxactive_ever": false,
  "mmcm_locked_seconds_nominal": 4.58565434,
  "ltssm_raw": 8,
  "previous_ltssm_raw": 6,
  "ref_100mhz_windows": 4585,
  "pipe_125mhz_windows": 4585,
  "link_up_ever": false,
  "windows_xilinx_endpoint_present": false,
  "programmed_this_collection": false,
  "flash_written": false,
  "limitation": "CPLL and reset flags sampled in a stopped clock domain may retain their previous state. Clock windows are relative to nominal SYS50, not independently calibrated."
}
```
