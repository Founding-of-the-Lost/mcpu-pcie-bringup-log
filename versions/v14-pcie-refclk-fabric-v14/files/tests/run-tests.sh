#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
export PATH="~/.apio/packages/oss-cad-suite/bin:$PATH"
iverilog -g2012 -Wall -s rx_diagnostic_tb -o tests/rx-diagnostic-sim rtl/rx-diagnostic.v tests/rx-diagnostic-tb.v
vvp tests/rx-diagnostic-sim > tests/rx-diagnostic-sim.log
cat tests/rx-diagnostic-sim.log
iverilog -g2012 -Wall -s jtag_snapshot_tb -o tests/jtag-snapshot-sim rtl/rx-diagnostic.v tests/jtag-snapshot-tb.v
vvp tests/jtag-snapshot-sim > tests/jtag-snapshot-sim.log
cat tests/jtag-snapshot-sim.log
iverilog -g2012 -Wall -s counter_boundaries_tb -o tests/counter-boundaries-sim rtl/rx-diagnostic.v tests/counter-boundaries-tb.v
vvp tests/counter-boundaries-sim > tests/counter-boundaries-sim.log
cat tests/counter-boundaries-sim.log
python3 tests/decoder-test.py > tests/decoder-test.log 2>&1
cat tests/decoder-test.log
