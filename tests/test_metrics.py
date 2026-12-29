import io
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

from fontTools.ttLib import TTFont

from build import cli, metrics

ROOT = Path(__file__).resolve().parents[1] / "glowsong-base-1.009"
FILES = (
    "GlowSongBase-Regular.ttf",
    "GlowSongBaseMono-Regular.ttf",
    "GlowSongGBBase-Regular.ttf",
    "GlowSongGBBaseMono-Regular.ttf",
    "GlowSongExtA-Regular.ttf",
)


class SharedMetricsTest(unittest.TestCase):
    def test_all_published_faces_share_layout_metrics(self):
        for filename in FILES:
            with self.subTest(filename=filename):
                font = TTFont(ROOT / filename)
                os2, hhea, post, head = (font["OS/2"], font["hhea"],
                                         font["post"], font["head"])
                self.assertEqual((os2.sTypoAscender, os2.sTypoDescender,
                                  os2.sTypoLineGap), (220, -36, 36))
                self.assertEqual((os2.usWinAscent, os2.usWinDescent), (232, 60))
                self.assertEqual((hhea.ascent, hhea.descent, hhea.lineGap),
                                 (232, -60, 0))
                self.assertEqual(os2.xAvgCharWidth, 128)
                self.assertEqual((os2.usWeightClass, os2.usWidthClass), (400, 5))
                self.assertEqual(os2.fsSelection, 0x40)
                self.assertEqual(os2.panose.bSerifStyle, 2)
                self.assertEqual((os2.usDefaultChar, os2.usBreakChar,
                                  os2.usMaxContext), (0, 32, 1))
                self.assertEqual((os2.ySubscriptXSize, os2.ySubscriptYSize,
                                  os2.ySubscriptXOffset, os2.ySubscriptYOffset),
                                 (128, 128, 0, 16))
                self.assertEqual((os2.ySuperscriptXSize, os2.ySuperscriptYSize,
                                  os2.ySuperscriptXOffset, os2.ySuperscriptYOffset),
                                 (128, 128, 0, 128))
                self.assertEqual((os2.yStrikeoutSize, os2.yStrikeoutPosition),
                                 (12, 65))
                self.assertEqual((post.underlinePosition, post.underlineThickness),
                                 (-22, 12))
                self.assertEqual((post.formatType, post.italicAngle), (3.0, 0))
                self.assertEqual((head.flags, head.lowestRecPPEM, head.macStyle),
                                 (0x0B, 12, 0))
                expected_fixed = int("Mono" in filename)
                self.assertEqual(post.isFixedPitch, expected_fixed)

    def test_ink_fits_box_and_vertical_rules_fill_it(self):
        for filename in FILES:
            with self.subTest(filename=filename):
                font = TTFont(ROOT / filename)
                glyf = font["glyf"]
                for name in font.getGlyphOrder():
                    glyph = glyf[name]
                    if getattr(glyph, "numberOfContours", 0) > 0:
                        self.assertGreaterEqual(glyph.yMin, -60, name)
                        self.assertLessEqual(glyph.yMax, 232, name)
                if filename != "GlowSongExtA-Regular.ttf":
                    cmap = font.getBestCmap()
                    self.assertEqual(tuple(metrics.ink_extent(font)), (232, 60))
                    for cp in range(0x2500, 0x25A0):
                        glyph = glyf[cmap[cp]]
                        if getattr(glyph, "numberOfContours", 0) > 0:
                            self.assertGreaterEqual(glyph.yMin, -60, hex(cp))
                            self.assertLessEqual(glyph.yMax, 232, hex(cp))
                    rule = glyf[cmap[0x2502]]
                    self.assertEqual((rule.yMin, rule.yMax), (-60, 232))


class RequestedToolsTest(unittest.TestCase):
    def test_missing_requested_steps_fail(self):
        with patch.object(cli.ffsimplify, "available", return_value=False):
            with self.assertRaisesRegex(RuntimeError, "--fontforge requested"):
                cli.build_target("ext_a", None, use_fontforge=True, use_hinting=False)
        with patch.object(cli.hint, "available", return_value=False):
            with self.assertRaisesRegex(RuntimeError, "--hinting requested"):
                cli.build_target("ext_a", None, use_fontforge=False, use_hinting=True)

    def test_cli_exits_nonzero_for_missing_requested_tool(self):
        with patch.object(cli.vector, "open_sources", return_value=None), \
                patch.object(cli.hint, "available", return_value=False), \
                redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as raised:
                cli.main(["ext_a", "--hinting"])
        self.assertEqual(raised.exception.code, 1)
        self.assertIn("--hinting requested", err.getvalue())


if __name__ == "__main__":
    unittest.main()
