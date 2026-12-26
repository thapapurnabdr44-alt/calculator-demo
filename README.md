# Python Calculator Demo

A small, dependency-free calculator built with Python 3. It uses `ast` to safely evaluate expressions — no `eval()` or `exec()`.

## GUI calculator (default)

A handheld-style calculator with a faux LCD display, beveled keys, solar-panel detail, keyboard support, memory keys (`MC`, `MR`, `M+`), and an icon:

```powershell
python calculator_gui.py
```

Buttons: `√`, `x²`, `xʸ`, `π`, `AC`, `(`, `)`, `MC`, `MR`, `M+`, `⌫`, `%`, `Ans`, `0-9`, `.`, `+`, `−`, `×`, `÷`, `=`.

Keyboard: digits, operators, `Enter`/`=` to calculate, `Esc` to clear, `Backspace`, `p` for π.

## Command-line calculator

```powershell
python main.py
```

Example session:

```text
calc> 2 + 3 * (4 - 1)
11
calc> ans / 2
5.5
calc> sqrt(16) + pi
7.1415926536
calc> history
```

Commands: `history`, `clear`, `help`, `quit` / `exit`.

## Supported syntax

- Operators: `+`, `-`, `*`, `/`, `//`, `%`, `**`, unary `+`/`-`
- Parentheses and operator precedence
- Constants: `pi`, `e`, `ans` (previous result)
- Functions: `abs`, `sqrt`, `sin`, `cos`, `tan`, `log`, `exp`, `round`

## Build a Windows executable

With PyInstaller installed (`python -m pip install pyinstaller`):

```powershell
python -m PyInstaller --onefile --windowed --clean --name calculator --icon icon.ico --distpath . calculator_gui.py
```

This produces `calculator.exe` in the project folder (ignored by Git). For a console-only build, use `main.py` without `--windowed`.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Project layout

| File | Purpose |
| --- | --- |
| `calculator.py` | Safe AST expression evaluator and `Calculator` state class |
| `calculator_gui.py` | Handheld-style tkinter GUI |
| `main.py` | Interactive CLI |
| `icon.ico` | Application icon |
| `tests/` | Unit tests |
