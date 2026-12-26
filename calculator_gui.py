"""Handheld-style calculator GUI built with tkinter (standard library)."""

from __future__ import annotations

import os
import re
import tkinter as tk

from calculator import CalculationError, evaluate, format_result

# Palette inspired by a classic desktop/handheld calculator.
CASE_BG = "#333942"
CASE_HIGHLIGHT = "#4b535f"
CASE_SHADOW = "#1c2026"
LCD_BG = "#cdd8c4"
LCD_INK = "#1c291d"
LCD_DIM = "#5f705e"
FONT_KEY = ("Segoe UI", 12, "bold")
FONT_DISPLAY = ("Consolas", 28, "bold")
FONT_SUB = ("Consolas", 10)


def preprocess(expression: str) -> str:
    """Convert calculator notation into Python AST-compatible syntax."""
    text = expression.replace("−", "-").replace("×", "*").replace("÷", "/")
    text = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"(\1/100)", text)
    return text.replace(")%", ")/100")


def pretty(expression: str) -> str:
    return expression.replace("*", "×").replace("/", "÷").replace("-", "−").replace("pi", "π")


def ends_with_value(expression: str) -> bool:
    return bool(re.search(r"(?:[\dπ)]|ans|pi)$", expression))


class CalculatorGUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Calculator")
        self.geometry("356x560")
        self.resizable(False, False)
        self.configure(bg=CASE_SHADOW)
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
        if os.path.exists(icon_path):
            self.iconbitmap(icon_path)

        self.expr = ""
        self.answer = "0"
        self.previous = ""
        self.just_evaluated = False
        self.memory = 0.0
        self.last_answer = 0.0
        self.error = False
        self.buttons: dict[str, tk.Button] = {}

        self._build_case()
        self._bind_keys()
        self._render()

    def _build_case(self) -> None:
        # Outer shell with a raised bevel to mimic molded plastic.
        shell = tk.Frame(self, bg=CASE_BG, bd=3, relief="raised", highlightbackground=CASE_HIGHLIGHT)
        shell.pack(fill="both", expand=True, padx=6, pady=6)
        shell.grid_columnconfigure(0, weight=1)

        self._build_branding(shell)
        self._build_display(shell)
        self._build_keypad(shell)
        self._build_footer(shell)

    def _build_branding(self, parent: tk.Frame) -> None:
        bar = tk.Frame(parent, bg=CASE_BG, height=34)
        bar.pack(fill="x", padx=14, pady=(12, 4))
        bar.pack_propagate(False)

        tk.Label(bar, text="CALC·15", bg=CASE_BG, fg="#d6dbe3",
                 font=("Segoe UI", 12, "bold")).pack(side="left")

        # Small faux solar panel on the right.
        solar = tk.Canvas(bar, width=74, height=18, bg="#1b2b3c", highlightthickness=1,
                          highlightbackground="#0f1822", bd=0)
        solar.pack(side="right")
        for x in (18, 37, 56):
            solar.create_line(x, 0, x, 18, fill="#39536d")
        solar.create_line(0, 9, 74, 9, fill="#39536d")

    def _build_display(self, parent: tk.Frame) -> None:
        bezel = tk.Frame(parent, bg="#1a1e23", bd=2, relief="sunken")
        bezel.pack(fill="x", padx=14, pady=(2, 12))

        self.lcd = tk.Canvas(bezel, bg=LCD_BG, height=96, highlightthickness=0,
                             bd=0, cursor="xterm")
        self.lcd.pack(fill="x", padx=4, pady=4)

        # Subtle horizontal LCD segments for a realistic liquid-crystal look.
        for y in range(8, 96, 6):
            self.lcd.create_line(0, y, 340, y, fill="#c4d0bb", width=1)

        self.status_text = self.lcd.create_text(10, 14, anchor="nw", text="",
                                                fill=LCD_DIM, font=FONT_SUB, tags="status")
        self.top_text = self.lcd.create_text(320, 14, anchor="ne", text="",
                                             fill=LCD_DIM, font=FONT_SUB, tags="top")
        self.main_text = self.lcd.create_text(320, 78, anchor="se", text="0",
                                              fill=LCD_INK, font=FONT_DISPLAY, tags="main")

    def _build_keypad(self, parent: tk.Frame) -> None:
        pad = tk.Frame(parent, bg=CASE_BG)
        pad.pack(fill="both", expand=True, padx=14)
        for col in range(5):
            pad.grid_columnconfigure(col, weight=1, uniform="keys")

        # (label, token, style, colspan)
        layout = [
            ("√", "sqrt", "fn", 1), ("x²", "square", "fn", 1), ("xʸ", "^", "fn", 1),
            ("π", "pi", "fn", 1), ("AC", "clear", "clear", 1),
            ("(", "(", "fn", 1), (")", ")", "fn", 1), ("MC", "mc", "fn", 1),
            ("MR", "mr", "fn", 1), ("÷", "/", "op", 1),
            ("7", "7", "num", 1), ("8", "8", "num", 1), ("9", "9", "num", 1),
            ("M+", "m+", "fn", 1), ("×", "*", "op", 1),
            ("4", "4", "num", 1), ("5", "5", "num", 1), ("6", "6", "num", 1),
            ("⌫", "backspace", "fn", 1), ("−", "-", "op", 1),
            ("1", "1", "num", 1), ("2", "2", "num", 1), ("3", "3", "num", 1),
            ("Ans", "ans", "fn", 1), ("+", "+", "op", 1),
            ("0", "0", "num", 2), (".", ".", "num", 1), ("%", "%", "fn", 1),
            ("=", "equals", "equals", 1),
        ]

        styles = {
            "num":  {"bg": "#e2e5ea", "fg": "#1d222a", "active": "#c9cfd8"},
            "fn":   {"bg": "#7b8491", "fg": "#f4f6f9", "active": "#656e7b"},
            "clear": {"bg": "#c94f4f", "fg": "#ffffff", "active": "#ad3d3d"},
            "op":   {"bg": "#3f6bb5", "fg": "#ffffff", "active": "#315894"},
            "equals": {"bg": "#e57c2f", "fg": "#ffffff", "active": "#c66622"},
        }

        row = 0
        col = 0
        for label, token, style, colspan in layout:
            spec = styles[style]
            button = tk.Button(
                pad, text=label, font=FONT_KEY, bg=spec["bg"], fg=spec["fg"],
                activebackground=spec["active"], activeforeground=spec["fg"],
                relief="raised", bd=2, overrelief="flat", highlightthickness=0,
                command=lambda t=token, b=label: self._press(t, b),
            )
            button.grid(row=row, column=col, columnspan=colspan, sticky="nsew",
                        padx=3, pady=3, ipady=8)
            self.buttons[label] = button
            col += colspan
            if col >= 5:
                col = 0
                row += 1
                pad.grid_rowconfigure(row - 1, weight=1, uniform="rows")

    def _build_footer(self, parent: tk.Frame) -> None:
        tk.Label(parent, text="SOLAR · 10 DIGITS", bg=CASE_BG, fg="#8c95a3",
                 font=("Segoe UI", 8)).pack(pady=(0, 10))

    def _bind_keys(self) -> None:
        self.bind("<Key>", self._on_key)

    def _on_key(self, event: tk.Event) -> None:
        key = event.char
        if key in "0123456789.+-*/^()%":
            self._press(key, key)
        elif key in ("\r", "="):
            self._press("equals", "=")
        elif key == "\x1b":
            self._press("clear", "AC")
        elif event.keysym == "BackSpace":
            self._press("backspace", "⌫")
        elif key.lower() == "p":
            self._press("pi", "π")

    def _flash(self, button: tk.Button | None) -> None:
        if button is None:
            return
        button.configure(relief="sunken")
        self.after(90, lambda: button.configure(relief="raised"))

    def _press(self, token: str, label: str) -> None:
        self._flash(self.buttons.get(label))
        self.error = False

        if token == "clear":
            self.expr, self.previous, self.answer = "", "", "0"
            self.just_evaluated = False
        elif token == "backspace":
            if self.just_evaluated:
                self.expr, self.just_evaluated = "", False
            else:
                self.expr = self.expr[:-1]
        elif token == "equals":
            self._calculate()
            return
        elif token == "mc":
            self.memory = 0.0
        elif token == "mr":
            if self.just_evaluated:
                self.expr, self.just_evaluated = "", False
            if self.memory:
                if ends_with_value(self.expr):
                    self.expr += "*"
                self.expr += format_result(self.memory)
        elif token == "m+":
            try:
                value = float(self.answer if self.just_evaluated else (evaluate(preprocess(self.expr), self.last_answer) if self.expr else 0.0))
                self.memory += value
            except (CalculationError, ValueError):
                pass
        elif token == "square":
            if not self.just_evaluated and ends_with_value(self.expr):
                self.expr += "^2"
        elif token == "sqrt":
            if self.just_evaluated:
                self.expr, self.just_evaluated = "", False
            if ends_with_value(self.expr):
                self.expr += "*"
            self.expr += "sqrt("
        elif token in "+-*/^":
            self._append_operator(token)
        elif token == "(":
            if self.just_evaluated:
                self.expr, self.just_evaluated = "", False
            if ends_with_value(self.expr):
                self.expr += "*"
            self.expr += "("
        elif token == ")":
            if not self.just_evaluated and self.expr.count("(") > self.expr.count(")") and ends_with_value(self.expr):
                self.expr += ")"
        elif token == "%":
            if self.just_evaluated:
                self.expr = self.answer
                self.just_evaluated = False
            if ends_with_value(self.expr):
                self.expr += "%"
        elif token in {"pi", "ans"}:
            if self.just_evaluated:
                self.expr, self.just_evaluated = "", False
            if ends_with_value(self.expr):
                self.expr += "*"
            self.expr += "pi" if token == "pi" else "ans"
        else:  # digits and decimal point
            if self.just_evaluated:
                self.expr, self.just_evaluated = "", False
            if token == "." and re.search(r"\d*(\.\d*)?$", self.expr) and "." in re.search(r"\d*(\.\d*)?$", self.expr).group():
                pass
            else:
                self.expr += token

        self._render()

    def _append_operator(self, operator: str) -> None:
        if self.just_evaluated:
            self.expr = self.answer
            self.just_evaluated = False
        if self.expr == "":
            if operator == "-":
                self.expr = "-"
            return
        if self.expr[-1] in "+-*/^":
            self.expr = self.expr[:-1] + operator
        elif self.expr.endswith("sqrt("):
            return
        else:
            self.expr += operator

    def _calculate(self) -> None:
        if not self.expr and not self.just_evaluated:
            return
        expression = self.previous if self.just_evaluated else self.expr
        closed = expression + ")" * max(0, expression.count("(") - expression.count(")"))
        try:
            value = evaluate(preprocess(closed), self.last_answer)
            self.answer = format_result(value)
            self.last_answer = value
            self.previous = pretty(closed)
            self.expr = ""
            self.just_evaluated = True
        except CalculationError:
            self.answer = "Error"
            self.previous = pretty(closed)
            self.just_evaluated = True
            self.error = True
        self._render()

    def _render(self) -> None:
        main = self.answer if self.just_evaluated else (pretty(self.expr) or "0")
        self.lcd.itemconfigure(self.main_text, text=main, fill="#b23a3a" if self.error else LCD_INK)
        top = f"{self.previous} =" if self.just_evaluated else ""
        self.lcd.itemconfigure(self.top_text, text=top)
        self.lcd.itemconfigure(self.status_text, text="M" if self.memory else "")


def main() -> None:
    CalculatorGUI().mainloop()


if __name__ == "__main__":
    main()
