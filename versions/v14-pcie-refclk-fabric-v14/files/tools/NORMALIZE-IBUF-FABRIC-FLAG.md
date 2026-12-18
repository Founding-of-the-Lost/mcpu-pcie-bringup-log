# Guarded legacy GTE2 fabric-clock flag correction

`normalize-ibuf-fabric-flag.py` is now a mandatory stage of this candidate's `assemble.py`, before `fasm2frames`. Assembly consumes `assembly/endpoint.normalized.fasm`, never the raw legacy FASM. The existing qualified candidate bitstream was preserved and not regenerated. Other build scripts must explicitly adopt this guarded stage when deriving future builds.

The tool accepts the qualified flattened prepack netlist, its corresponding routed JSON, legacy FASM, the xc7k325t tilegrid, and an explicit supported part. It derives the physical tile/local-buffer index from the routed GTE2 BEL and tilegrid, identifies dedicated GTX reference and O/ODIV2 fabric clock consumers, and checks packed fabric-consumer/source identity. The supported profile requires CEB tied low and the known enabled common-mode/reset settings. Unknown parameters, consumers, topology, missing identities, or ambiguous drivers fail closed.

It only removes an existing standalone IN_USE feature when a mixed dedicated-GTX/fabric source is proven. It adds no feature, retains a GT-only flag, and leaves an already-correct mixed source unchanged. All other FASM lines are preserved. It reports input hashes, consumers, site mapping, removed features, and output hash. This is an original implementation of the upstream behavior; no upstream source was copied. The provenance is recorded under this candidate's research folder.

Example replay, writing new files only:

```sh
python3 tools/normalize-ibuf-fabric-flag.py \
  --prepack /opt/mcpu-pcie-rx-diagnostic-v13/artifacts/endpoint-input.json \
  --routed /opt/mcpu-pcie-rx-diagnostic-v13/routes/seed-3/routed.json \
  --legacy-fasm /opt/mcpu-pcie-rx-diagnostic-v13/routes/seed-3/endpoint.fasm \
  --part xc7k325tffg676-2 \
  --output tests/normalizer-replay.fasm \
  --report artifacts/NORMALIZER-REPLAY.json
python3 tests/test-normalize-ibuf-fabric-flag.py
```

Nineteen tests cover GT-only retention, mixed O/ODIV2 clocks, exact no-op behavior, malformed/ambiguous inputs and settings, packed-consumer mismatch, and actual v13-to-v14 byte-exact replay. The candidate SHA-256 remains 071c1f56f98f5eac97bac8406d97e50f91bd2f4d4462893d491a0720a13fbf15. The existing single-feature serialized-bit proof is in artifacts/SINGLE-FEATURE-BIT-AUDIT.json; the postprocessor itself makes no hardware-success or timing claim.


The integration test runs the exact assembly command in `--normalize-only` mode for both legacy-v13 and already-correct-v14 inputs. Both produce byte-identical current-v14 FASM, and the qualified bitstream/FASM hashes remain unchanged. A `--legacy-fasm` override is rejected for ordinary full builds. The candidate and original assembly script were backed up under `tests/normalizer-integration/` before integration; `INTEGRATION-RESULT.json` and per-case receipts record the checks. No frame generation or hardware access was used for this integration test.

```sh
python3 tools/assemble.py --normalize-only
python3 tests/test-normalizer-assembly-integration.py
```
