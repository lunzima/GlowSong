"""A build that cannot start says why, in one line, and exits nonzero.

`build.cli` reports a step whose tools are missing as a RuntimeError already.
The other ways the pipeline stops - a source font whose metrics are not the
pinned release, an outline outside the line box, a missing archive - are
ValueError and FileNotFoundError, and used to reach the user as a traceback.
"""
import io
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from build import cli


class CliErrorTest(unittest.TestCase):
    def test_a_value_error_prints_one_line(self):
        with patch.object(cli.vector, "open_sources", return_value=None), \
                patch.object(cli.vector, "build",
                             side_effect=ValueError("sources lack 1 codepoints, "
                                                    "first U+4E00")), \
                redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as raised:
                cli.main(["ext_a"])
        self.assertEqual(raised.exception.code, 1)
        self.assertIn("error: sources lack 1 codepoints", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())

    def test_a_missing_archive_points_at_fetch_sources(self):
        with patch.object(cli.vector, "open_sources",
                          side_effect=FileNotFoundError("SourceHanSerifSC.zip")), \
                redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as raised:
                cli.main(["ext_a"])
        self.assertEqual(raised.exception.code, 1)
        self.assertIn("error:", err.getvalue())
        self.assertIn("python -m build.fetch_sources", err.getvalue())


if __name__ == "__main__":
    unittest.main()
