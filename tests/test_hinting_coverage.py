"""The two halves of the hinting split must name the same codepoints.

`build/hint.py` decides which codepoints go to ttfautohint
(`LETTER_RANGES`), which are left bare (`UNHINTED_SYMBOLS`) and which the
held-out classes cover. `build/hcfg.json` is the other half: its fourth pass
subtracts exactly those ranges from the hinter's own pass, so no glyph is
hinted twice and none falls between the two. Neither file can see the other,
and a change to one alone is silent - the product still builds, and only a
rendered frame shows the glyph hinted by the wrong model or by none.

The fourth pass is a `difference`: the universal range minus the three
upstream passes minus the letters minus the held-out set. That shape is
asserted here too, because it is what keeps the exclusion from drifting away
from the passes it is supposed to complement.
"""
import json
import unittest
from pathlib import Path

from build import hint

CONFIG = (Path(__file__).resolve().parents[1] / "glowsong-base-1.008"
          / "build" / "hcfg.json")

UNIVERSAL = [0, 0x10FFFF]


def passes():
    data = json.loads(CONFIG.read_text(encoding="utf-8"))
    return data["hintOptions"]["passes"]


def selector(index):
    return passes()[index]["hintOptions"]["unicodeRange"]


def number_ranges(node) -> list:
    """Every [lo, hi] pair inside a selector, as flat tuples."""
    if isinstance(node, dict):
        out = []
        for value in node.values():
            out.extend(number_ranges(value))
        return out
    if isinstance(node, list):
        if len(node) == 2 and all(isinstance(v, int) for v in node):
            return [(node[0], node[1])]
        out = []
        for value in node:
            out.extend(number_ranges(value))
        return out
    return []


def merged(ranges) -> list:
    """Sort and join overlapping or touching ranges, dropping duplicates."""
    out = []
    for lo, hi in sorted(ranges):
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


class HintingCoverageTest(unittest.TestCase):
    def test_four_passes_with_the_last_one_holding_the_complement(self):
        all_passes = passes()
        self.assertEqual(len(all_passes), 4)
        excluded = selector(3)["difference"]
        self.assertEqual(excluded[0], UNIVERSAL)
        # The complement repeats the three upstream passes' own selectors,
        # so a pass added there cannot be forgotten here.
        self.assertEqual(excluded[1:4], [selector(0), selector(1), selector(2)])
        self.assertEqual(len(excluded), 6)

    def test_letters_are_excluded_from_chlorophytum(self):
        excluded = number_ranges(selector(3)["difference"][4])
        self.assertEqual(merged(excluded), merged(hint.LETTER_RANGES))

    def test_held_out_codepoints_are_excluded_from_chlorophytum(self):
        excluded = number_ranges(selector(3)["difference"][5])
        self.assertEqual(merged(excluded), merged(hint.UNHINTED_SYMBOLS))

    def test_a_single_codepoint_added_on_one_side_is_caught(self):
        # The guard has to bite on a list that breaks the rule, not only agree
        # with the list that happens to be in the tree.
        broken = hint.UNHINTED_SYMBOLS + ((0x0061, 0x0061),)
        excluded = number_ranges(selector(3)["difference"][5])
        self.assertNotEqual(merged(excluded), merged(broken))


if __name__ == "__main__":
    unittest.main()
