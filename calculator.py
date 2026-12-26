"""Safe arithmetic expression evaluator using Python's AST (no eval/exec)."""

from __future__ import annotations

import ast
import math
import operator
from dataclasses import dataclass, field

BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

FUNCTIONS = {
    "abs": abs,
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "exp": math.exp,
    "round": round,
}

CONSTANTS = {"pi": math.pi, "e": math.e}


class CalculationError(ValueError):
    """Raised when an expression cannot be evaluated."""


def evaluate(expression: str, last_answer: float = 0.0) -> float:
    """Evaluate a mathematical expression, returning a finite float.

    Only numbers, arithmetic operators, parentheses, named constants, and
    whitelisted single-value functions are allowed.
    """
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError as exc:
        raise CalculationError(f"Invalid expression: {exc.msg}") from exc

    constants = {**CONSTANTS, "ans": last_answer}

    def visit(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return visit(node.body)

        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return float(node.value)

        if isinstance(node, ast.Name) and node.id in constants:
            return float(constants[node.id])

        if isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPERATORS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)) and right == 0:
                raise CalculationError("Division by zero")
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise CalculationError("Exponent too large")
            try:
                return float(BINARY_OPERATORS[type(node.op)](left, right))
            except (OverflowError, ValueError, TypeError, ZeroDivisionError) as exc:
                raise CalculationError(str(exc)) from exc

        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPERATORS:
            return float(UNARY_OPERATORS[type(node.op)](visit(node.operand)))

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCTIONS:
            func = FUNCTIONS[node.func.id]
            expected = 2 if node.func.id == "round" else 1
            if len(node.args) != expected or node.keywords:
                raise CalculationError(f"{node.func.id}() expects {expected} argument(s)")
            args = [visit(arg) for arg in node.args]
            if node.func.id == "round" and len(args) == 2:
                if not args[1].is_integer():
                    raise CalculationError("round() digits must be an integer")
                args[1] = int(args[1])
            try:
                return float(func(*args))
            except (OverflowError, ValueError, TypeError) as exc:
                raise CalculationError(str(exc)) from exc

        raise CalculationError("Unsupported syntax in expression")

    result = visit(tree)
    if not math.isfinite(result):
        raise CalculationError("Result is not a finite number")
    return 0.0 if result == 0 else result


def format_result(value: float) -> str:
    """Format a float without unnecessary trailing zeros."""
    if abs(value) >= 1e12 or (value != 0 and abs(value) < 1e-9):
        return f"{value:.10g}"
    return f"{value:.10f}".rstrip("0").rstrip(".")


@dataclass
class Calculator:
    """Stateful calculator with history and an `ans` value."""

    history: list[tuple[str, float]] = field(default_factory=list)
    answer: float = 0.0
    max_history: int = 50

    def calculate(self, expression: str) -> float:
        result = evaluate(expression, last_answer=self.answer)
        self.answer = result
        self.history.append((expression.strip(), result))
        self.history = self.history[-self.max_history:]
        return result

    def clear_history(self) -> None:
        self.history.clear()
