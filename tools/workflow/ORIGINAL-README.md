# Faster development checks

The runner uses bounded parallel subprocesses (default4, maximum8), isolated content-keyed working directories and per-key exclusive locks. It snapshots RTL and test inputs, checks source consistency before accepting results, and requires an explicit PASS marker with no fatal/error. A subprocess timeout fails the run. No shared simulator work library is used.

Cache keys include RTL, fixtures, selected testbench, runner, compile flags/top, simulator wrapper scripts, actual Icarus binaries/plugins and packaged shared libraries. A reused receipt must match the log hash and successful completion. Cached results are labeled REUSED_NOT_FRESH; they are development feedback, never fresh acceptance or evidence after a design change. --fresh forces another run. Stale RUNNING.lock files are not automatically removed: inspect whether a process remains active before clearing them.

Run inside WSL/Linux from a local tool copy:
python3 parallel_checks.py --root /opt/mcpu-context-v8-candidate5 --cache /opt/mcpu-fast-check-cache --jobs 4 transport memory prefetch

This tool is separate from the frozen core and existing physical acceptance worker. It creates no bitstream and programs nothing. It does not change place-and-route or claim GPU acceleration of routing. Memory-heavy suites still need conservative concurrency. Current implementation runs Icarus; XSim is not supported by this runner yet.

Tests:8 completion/failure-marker cases and8 integration cases for reuse, changed source/fixture/tool identity, corrupted logs, zero-exit fatal, compile failure and locking. Real notification regression measured fresh2.28s versus reused0.62s overall, including tool/input hashing, under concurrent background routing. Single small observation only; not a general acceleration claim. Source and runner changes invalidate prior caches intentionally.

GPU work lives separately in ../gpu-reference-v1. It actually uses the RTX3080Ti to check simple batched state semantics, with full transfer/startup overhead reported. It is not yet an automatic oracle for the full MCPU model.
