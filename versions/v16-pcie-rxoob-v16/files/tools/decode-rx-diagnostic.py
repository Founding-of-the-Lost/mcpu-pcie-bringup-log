"""Decode USER4 retained receiver observations, not analog or link proof."""
from pathlib import Path
import json
import re
import sys

MAGIC = 0x4D435052
LAYOUT = "USER4_RX512_V13"
PIPE_FLAGS = ("txdetectrx", "txelecidle", "phystatus", "rxvalid", "rxelecidle")


def decode(value):
    if (not isinstance(value, int) or isinstance(value, bool)
            or not -(1 << 511) <= value < (1 << 512)):
        raise ValueError("Not a 512-bit signed/unsigned integer")
    value &= (1 << 512) - 1

    def field(start, width):
        return (value >> start) & ((1 << width) - 1)

    if field(0, 32) != MAGIC or field(32, 8) != 13:
        raise ValueError("Wrong USER4 receiver diagnostic identity")
    if field(40, 8) & ~1 or field(86, 2):
        raise ValueError("Reserved config/status bits nonzero")

    def pipe(start):
        return {**{name: bool(field(start + i, 1))
                   for i, name in enumerate(PIPE_FLAGS)},
                "rxstatus_raw": field(start + 5, 3)}

    def loss(start):
        return {"refclk_lost": bool(field(start, 1)),
                "fbclk_lost": bool(field(start + 1, 1))}

    enabled = bool(field(40, 1))
    mask = field(320, 8)
    result = {
        "raw_hex": f"{value:0128x}", "version": 13,
        "loss_detector_clock_enabled_config": enabled,
        "loss_flags_qualified_by_config_only": enabled,
        "system_ms": field(48, 32),
        "cpll_lost_current": loss(80),
        "cpll_lost_ever_high": loss(82),
        "cpll_lost_ever_low": loss(84),
        "direct_ref_last_nonzero_count_per_ms": field(88, 24),
        "direct_ref_max_count_per_ms": field(112, 24),
        "direct_ref_nonzero_windows": field(136, 16),
        "direct_ref_50mhz_windows": field(152, 16),
        "direct_ref_last_progress_ms": field(168, 32),
        "pipe_current_sampled": pipe(200),
        "pipe_ever_high_bits": pipe(208),
        "pipe_ever_low_bits": pipe(216),
        "pipe_cycle_count_mod32": field(224, 32),
        "txdetectrx_rises": field(256, 16),
        "phystatus_cycles": field(272, 16),
        "rxvalid_cycles": field(288, 16),
        "rxelecidle_low_cycles": field(304, 16),
        "phystatus_rxstatus_seen_mask": mask,
        "phystatus_rxstatus_raw_values_seen": [i for i in range(8) if mask & (1 << i)],
        "phystatus_with_raw_rxstatus_011_cycles": field(328, 16),
        "phystatus_with_other_raw_rxstatus_cycles": field(344, 16),
        "first_phystatus_observed_sys_ms": field(360, 32),
        "first_txdetectrx_rise_observed_sys_ms": field(392, 32),
        "first_rxvalid_observed_sys_ms": field(424, 32),
        "first_rxelecidle_low_observed_sys_ms": field(456, 32),
        "direct_ref_current_window_delta": field(488, 24),
    }
    # Upper three bits in ever-high/low fields are bitwise history, not coherent
    # RXSTATUS values. Keep raw bit masks instead of mislabeling them as a code.
    for key, start in (("pipe_ever_high_bits", 208), ("pipe_ever_low_bits", 216)):
        result[key].pop("rxstatus_raw")
        result[key]["rxstatus_bitmask"] = field(start + 5, 3)
    return result


def parse(text):
    if not re.search(r"^STATUS_LAYOUT=" + LAYOUT + r"\s*$", text, re.M):
        raise ValueError("Wrong layout")
    hz = re.search(r"^STATUS_JTAG_HZ=(\d+)\s*$", text, re.M)
    if not hz or not 0 < int(hz.group(1)) <= 5000000:
        raise ValueError("JTAG rate missing/excessive")
    frames, invalid = [], []
    for index, word in enumerate(re.findall(r"^STATUS_WORD=(-?\d+)\s*$", text, re.M)):
        try:
            frames.append(decode(int(word)))
        except ValueError as error:
            invalid.append({"index": index, "reason": str(error)})
    if len(frames) < 3:
        raise ValueError("Fewer than 3 valid receiver diagnostic frames")
    return {
        "scope": "Observer only. Native PIPE-domain retained events; independent fields "
                 "are not an atomic PIPE snapshot. First-event times are sys-domain "
                 "observation times, not exact event times. 16-bit counts saturate. "
                 "Clock measurement needs physical input/BUFG route qualification. "
                 "Lost-clock flags require qualified enabled stable CPLLLOCKDETCLK. "
                 "No analog, full CDC/skew, link, enumeration or performance proof.",
        "jtag_hz": int(hz.group(1)), "frames": frames, "invalid_frames": invalid,
        "system_progress_observed": len({f["system_ms"] for f in frames}) > 1,
        "pipe_progress_observed": len({f["pipe_cycle_count_mod32"] for f in frames}) > 1,
    }


if __name__ == "__main__":
    data = Path(sys.argv[1]).read_bytes()
    text = (data.decode("utf-16") if data[:2] in (b"\xff\xfe", b"\xfe\xff")
            else data.decode("utf-8", errors="replace"))
    result = parse(text)
    Path(sys.argv[2]).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
