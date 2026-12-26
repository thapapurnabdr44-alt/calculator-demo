"""Unit tests for the calculator demo."""

import unittest

from calculator import CalculationError, Calculator, evaluate, format_result


class EvaluateTests(unittest.TestCase):
    def test_precedence_and_parentheses(self):
        self.assertEqual(evaluate("2 + 3 * 4"), 14.0)
        self.assertEqual(evaluate("(2 + 3) * 4"), 20.0)
        self.assertEqual(evaluate("-2 ** 2"), -4.0)

    def test_operators(self):
        self.assertEqual(evaluate("10 / 4"), 2.5)
        self.assertEqual(evaluate("10 // 4"), 2.0)
        self.assertEqual(evaluate("10 % 4"), 2.0)
        self.assertEqual(evaluate("2 ** 10"), 1024.0)

    def test_functions_and_constants(self):
        self.assertEqual(evaluate("sqrt(16) + abs(-3)"), 7.0)
        self.assertAlmostEqual(evaluate("sin(pi / 2)"), 1.0)
        self.assertEqual(evaluate("round(3.14159, 2)"), 3.14)
        self.assertAlmostEqual(evaluate("log(e)"), 1.0)
        self.assertEqual(evaluate("2 + ans", last_answer=5), 7.0)

    def test_rejects_unsafe_input(self):
        for bad in ["__import__('os')", "open('x')", "(1).__class__", "1; 2", ""]:
            with self.subTest(expression=bad), self.assertRaises(CalculationError):
                evaluate(bad)

    def test_rejects_math_errors(self):
        for bad in ["1 / 0", "1 % 0", "sqrt(-1)", "2 ** 10000", "10 ** 400"]:
            with self.subTest(expression=bad), self.assertRaises(CalculationError):
                evaluate(bad)

    def test_format_result(self):
        self.assertEqual(format_result(10.0), "10")
        self.assertEqual(format_result(0.0), "0")
        self.assertEqual(format_result(2.5), "2.5")
        self.assertTrue(format_result(1e15).startswith("1e+"))


class CalculatorTests(unittest.TestCase):
    def test_history_and_ans(self):
        calc = Calculator(max_history=2)
        self.assertEqual(calc.calculate("2 + 2"), 4.0)
        self.assertEqual(calc.calculate("ans * 3"), 12.0)
        self.assertEqual(calc.calculate("sqrt(9)"), 3.0)
        self.assertEqual(len(calc.history), 2)
        self.assertEqual(calc.history[0], ("ans * 3", 12.0))
        calc.clear_history()
        self.assertEqual(calc.history, [])

    def test_failed_calculation_does_not_change_answer(self):
        calc = Calculator()
        calc.calculate("7 * 2")
        with self.assertRaises(CalculationError):
            calc.calculate("1 / 0")
        self.assertEqual(calc.answer, 14.0)
        self.assertEqual(len(calc.history), 1)


if __name__ == "__main__":
    unittest.main()
