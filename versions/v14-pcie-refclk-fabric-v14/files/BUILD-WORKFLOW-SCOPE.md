# V14 build workflow scope

V14 is a one-feature assembly derivative of the already qualified v13 routed design. Its supported assembly path is tools/assemble.py, which invokes the guarded GTE2 normalizer before fasm2frames. The --normalize-only mode replays that exact stage without changing the candidate bitstream. Existing integration tests exercise the legacy-v13 and already-correct-v14 FASM cases.

Other helper scripts were copied as archival provenance. In particular tools/build-and-qualify.py and tools/run-implementation.py still refer to /opt/mcpu-pcie-rx-diagnostic-v13. They are not a full-rebuild entry point for v14 and must not be invoked as if they rebuilt or qualified this project. Likewise, future standalone projects require fresh explicit roots and must integrate/requalify the normalizer for their actual supported profile; the current v14 assembly guard does not automatically modify every earlier project or every future build.

The original qualified candidate and input/routed JSON remain unchanged. No fresh place/route, full-build reproducibility, or future-profile qualification is claimed by the normalization replay. This caveat was recorded during the2026-11-05 follow-up audit; no archived helper or qualified artifact was executed or overwritten.
