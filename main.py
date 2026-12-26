"""Interactive command-line calculator demo."""

from calculator import CalculationError, Calculator, format_result

HELP = """Commands:
  <expression>   Calculate (e.g. 2 + 3 * (4 - 1), sqrt(16), pi * 2)
  ans            Reuse the previous answer
  history        Show recent calculations
  clear          Clear history
  help           Show this help
  quit / exit    Leave the calculator

Supported: + - * / // % **, parentheses, unary +/-, ans, pi, e,
           abs, sqrt, sin, cos, tan, log, exp, round"""


def main() -> None:
    calc = Calculator()
    print("Python Calculator Demo — type 'help' for commands, 'quit' to exit.")

    while True:
        try:
            expression = input("calc> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not expression:
            continue

        command = expression.lower()
        if command in {"quit", "exit", "q"}:
            break
        if command == "help":
            print(HELP)
            continue
        if command == "history":
            if not calc.history:
                print("No calculations yet.")
            else:
                for i, (expr, value) in enumerate(calc.history, 1):
                    print(f"  {i:>2}. {expr} = {format_result(value)}")
            continue
        if command == "clear":
            calc.clear_history()
            print("History cleared.")
            continue

        try:
            result = calc.calculate(expression)
            print(format_result(result))
        except CalculationError as exc:
            print(f"Error: {exc}")

    print("Goodbye!")


if __name__ == "__main__":
    main()
