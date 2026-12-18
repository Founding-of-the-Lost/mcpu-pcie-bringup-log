# Physical clock-scanner A/B result - 2026-11-04

{
  "recorded_utc": "2026-11-05T03:07:45.513334+00:00",
  "running_image": "v14",
  "candidate_sha256": "071c1f56f98f5eac97bac8406d97e50f91bd2f4d4462893d491a0720a13fbf15",
  "configuration_bit_changes_from_v13": 1,
  "additional_ecc_bit_changes": 5,
  "logic_and_routing_unchanged": true,
  "buffer_mode_repair_demonstrated_on_board": true,
  "paired_original_valid_packets": 20,
  "paired_corrected_valid_packets": 20,
  "paired_invalid_packets": 0,
  "live_pair": [
    "D6",
    "D5"
  ],
  "observed_odiv2_mhz_coarse": 78.1150159744409,
  "inferred_input_mhz_coarse": 156.2300319488818,
  "measurement_scope": "Relative counter estimate using nominal50MHz system clock; not precision-calibrated frequency",
  "same_windows_boot_for_comparison": true,
  "v14_restoration_and_three_channel_read_pass": true,
  "v14_warm_startup_capture_performed": false,
  "pcie_link_verified": false,
  "one_time_readonly_startup_collection_registered": true,
  "host_restarted_by_agent_this_experiment": false,
  "spi_flash_written": false,
  "next_test": "Windows Restart with v14 retained, then automatic three-channel read without programming"
}

The scanner was temporary and input-only. V14 was restored and validated afterward. This is clock-buffer evidence, not a PCIe or MCPU performance result. Full context: ../pcie-refclk-fabric-v14/REPORT.md.
