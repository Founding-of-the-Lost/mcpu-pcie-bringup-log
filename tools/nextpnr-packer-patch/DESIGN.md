# Isolated GTGREFCLK packer correction

{
  "recorded_utc": "2026-11-06T21:50:18.293094+00:00",
  "problem": "GTGREFCLK is an internal-fabric test input per UG476 but pack_io rejects a BUFG driver as though this were a dedicated hardwired reference",
  "scope": "Isolated xc7 GTX packer handling only; preserve dedicated GTREFCLK and QPLL validation; leave other architectures untouched",
  "hypothesis": "Keeping GTGREFCLK as a routed fabric clock and recording _GTGREFCLK_USED will permit the existing FASM writer to serialize the internal-test selection",
  "validation": [
    "Build isolated binary from pinned source",
    "Pack/route V19 with GTGREFCLK driven by BUFG",
    "Negative control: BUFG driving GTREFCLK0 must still fail",
    "Require setup, sites, TX inhibition, serialized selected fields and frame roundtrip before hardware",
    "Use PRBS clean/injected/clean outcome and unconditional v16 restore"
  ],
  "limitations": [
    "Test reference only, not production PCIe clock",
    "Open-source routing/database coverage may still be incomplete",
    "No hardware repair claimed by tool build"
  ],
  "base_revision": "f6504d2913b10157c8e45eb9f6c4b5916d67ee23"
}
