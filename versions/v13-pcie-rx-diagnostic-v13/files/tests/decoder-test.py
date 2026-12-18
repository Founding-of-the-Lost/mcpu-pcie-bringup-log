import importlib.util
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("decoder", ROOT / "tools/decode-rx-diagnostic.py")
decoder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(decoder)


class DecoderTests(unittest.TestCase):
    def setUp(self):
        log = (ROOT / "tests/rx-diagnostic-sim.log").read_text()
        self.word = int(re.search(r"PAYLOAD_HEX=([0-9a-f]+)", log).group(1), 16)

    def test_actual_simulation_layout(self):
        result = decoder.decode(self.word)
        self.assertEqual(result["version"], 13)
        self.assertTrue(result["loss_detector_clock_enabled_config"])
        self.assertEqual(result["txdetectrx_rises"], 1)
        self.assertEqual(result["phystatus_cycles"], 65535)
        self.assertEqual(result["rxvalid_cycles"], 1)
        self.assertEqual(result["rxelecidle_low_cycles"], 1)
        self.assertEqual(result["phystatus_rxstatus_raw_values_seen"], [0, 2, 3])
        self.assertEqual(result["phystatus_with_raw_rxstatus_011_cycles"], 1)
        self.assertEqual(result["phystatus_with_other_raw_rxstatus_cycles"], 5)
        self.assertEqual(result["direct_ref_max_count_per_ms"], 100)
        self.assertEqual(result["direct_ref_current_window_delta"], 100)
        self.assertEqual(result["direct_ref_nonzero_windows"], 65535)
        self.assertEqual(result["first_phystatus_observed_sys_ms"], 6)
        self.assertEqual(result["first_txdetectrx_rise_observed_sys_ms"], 6)
        self.assertEqual(result["first_rxvalid_observed_sys_ms"], 6)
        self.assertEqual(result["first_rxelecidle_low_observed_sys_ms"], 6)
        self.assertTrue(all(result["cpll_lost_ever_high"].values()))
        self.assertTrue(all(result["cpll_lost_ever_low"].values()))
        self.assertEqual(result["pipe_ever_high_bits"]["rxstatus_bitmask"], 3)
        self.assertNotIn("rxstatus_raw", result["pipe_ever_high_bits"])

    def test_identity_reserved_range_and_type_rejections(self):
        for bad in (self.word ^ 1, self.word ^ (1 << 32),
                    self.word | (1 << 41), self.word | (1 << 86),
                    1 << 512, -(1 << 511) - 1, True, "123"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    decoder.decode(bad)

    def test_signed_xsdb_value(self):
        high = self.word | (1 << 511)
        self.assertEqual(decoder.decode(high), decoder.decode(high - (1 << 512)))

    def test_loss_flag_validity_config(self):
        result = decoder.decode(self.word & ~(1 << 40))
        self.assertFalse(result["loss_flags_qualified_by_config_only"])

    def test_log_identity_progress_and_mixed_frame(self):
        # Advance only the system-time field without altering packet identity.
        words = [self.word + (i << 48) for i in range(3)]
        text = "STATUS_LAYOUT=USER4_RX512_V13\nSTATUS_JTAG_HZ=3000000\n"
        text += "STATUS_WORD=0\n" + "".join(f"STATUS_WORD={w}\n" for w in words)
        result = decoder.parse(text)
        self.assertEqual(len(result["frames"]), 3)
        self.assertEqual(len(result["invalid_frames"]), 1)
        self.assertTrue(result["system_progress_observed"])
        self.assertFalse(result["pipe_progress_observed"])
        for bad in (text.replace("V13", "V12"),
                    text.replace("3000000", "6000000"),
                    text.replace("3000000", "0"),
                    "\n".join(text.splitlines()[:-1])):
            with self.assertRaises(ValueError):
                decoder.parse(bad)
        (ROOT / "tests/decoder-example.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
