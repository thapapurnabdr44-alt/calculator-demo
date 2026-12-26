"""Tests for calculator GUI notation helpers (no window required)."""

import unittest

from calculator_gui import ends_with_value, pretty, preprocess


class NotationTests(unittest.TestCase):
    def test_preprocess_percent(self):
        self.assertEqual(preprocess("200 + 10%"), "200 + (10/100)")
        self.assertEqual(preprocess("(2+3)%"), "(2+3)/100")

    def test_preprocess_symbols(self):
        self.assertEqual(preprocess("6×7÷2−1"), "6*7/2-1")

    def test_pretty(self):
        self.assertEqual(pretty("6*7/2-1"), "6×7÷2−1")

    def test_ends_with_value(self):
        self.assertTrue(ends_with_value("12"))
        self.assertTrue(ends_with_value("pi"))
        self.assertTrue(ends_with_value("ans"))
        self.assertTrue(ends_with_value("(2+3)"))
        self.assertFalse(ends_with_value("12+"))
        self.assertFalse(ends_with_value("sqrt("))


if __name__ == "__main__":
    unittest.main()
