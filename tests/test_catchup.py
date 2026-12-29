"""The tiling block's y mapping: one table, loud on an unmeasured value."""
import unittest

from build import catchup


class YMapTest(unittest.TestCase):
    def test_each_kind_reads_its_measured_row_and_lands_in_the_line_box(self):
        cases = (
            ("none", -31, -60),
            ("none", 225, 232),
            ("light", 20, -3),
            ("heavy", 113, 105),
            ("both", 82, 57),
        )
        for kind, value, expected in cases:
            with self.subTest(kind=kind, value=value):
                self.assertEqual(catchup._map_y(value, kind), expected)

    def test_the_four_former_fallback_values_are_explicit_rows(self):
        for value, expected in ((-24, -52), (90, 78), (104, 94), (218, 224)):
            with self.subTest(value=value):
                self.assertEqual(catchup.Y_NONE[value], expected + 4)
                self.assertEqual(catchup._map_y(value, "none"), expected)

    def test_an_unmeasured_y_raises_instead_of_drifting(self):
        with self.assertRaises(KeyError):
            catchup._map_y(13, "none")


class PassthroughTest(unittest.TestCase):
    def test_a_non_tiling_codepoint_comes_back_as_the_same_object(self):
        glyph = object()
        self.assertIs(catchup.adjust(0x41, glyph), glyph)


if __name__ == "__main__":
    unittest.main()
