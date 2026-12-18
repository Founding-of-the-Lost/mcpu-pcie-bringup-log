# v14 (2026-11-04): one wrong IBUFDS_GTE2 flag hid every reference clock

Same Windows boot, same input-only clock scanner, two bitstreams. "original" is what the open flow wrote; "corrected" clears one
IBUFDS_GTE2 mixed-use (IN_USE) flag. With the flag cleared, the fabric divided output (ODIV2) of the D6/D5 reference input
shows about 78.1 MHz, consistent with a 156.25 MHz oscillator. Before, every input read zero.
This fixed the instrumentation; it did not fix PCIe.

## A/B summary
Source: `refclock-scan-fabric-v2/PHYSICAL-AB-COMPARISON.json` (trimmed)

```
case original: valid_frames=20 invalid=0
   refclk pins H6/H5: progress=False  est_MHz(ODIV2)=0.000
   refclk pins K6/K5: progress=False  est_MHz(ODIV2)=0.000
   refclk pins D6/D5: progress=False  est_MHz(ODIV2)=0.000
   refclk pins F6/F5: progress=False  est_MHz(ODIV2)=0.000
case corrected: valid_frames=20 invalid=0
   refclk pins H6/H5: progress=False  est_MHz(ODIV2)=0.000
   refclk pins K6/K5: progress=False  est_MHz(ODIV2)=0.000
   refclk pins D6/D5: progress=True  est_MHz(ODIV2)=78.115
   refclk pins F6/F5: progress=False  est_MHz(ODIV2)=0.000
```
