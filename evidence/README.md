# Evidence

Short excerpts that back each milestone in the main README. Each file names its source file in the original project
folders (also under `versions/<name>/files/` where small enough). JTAG observer reads were decoded by the tools in
`../tools/jtag-observers/`. Counts per millisecond use the nominal 50 MHz board clock.

| File | Shows |
|---|---|
| `01-v03-reference-counter-reads-zero.md` | The first "no reference clock" reading, later shown to be an instrumentation artefact. |
| `02-v14-ibufds-flag-ab-test.md` | One IBUFDS_GTE2 flag hid every reference clock (A/B on the same boot). |
| `03-v15-v24-polling-compliance.md` | All lanes detect receivers, no data, LTSSM 0x08, with JTAG load + warm restart. |
| `04-v26-link-up-L0.md` | First L0 after adding the PCIe input delays and the fast boot header (flash + power-on). |
| `05-v28-v29-tlps-vanish.md` | Link at L0, TLP symbols on the wire, nothing reaches the transaction layer; then REGCLKB connected. |
| `06-v30-enumerated-first-replays.md` | First enumeration and first command replays over PCIe. |
| `07-v36-dma-odd-burst-wedge.md` | The odd-length DMA burst wedge. |
| `08-v37-dma-verified.md` | The final x1 build passing every test. |
