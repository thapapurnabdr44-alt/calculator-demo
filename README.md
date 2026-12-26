# Python Calculator Demo

A small, dependency-free command-line calculator built with Python 3. It uses `ast` to safely evaluate expressions — no `eval()` or `exec()`.

## Run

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

## Supported syntax

- Operators: `+`, `-`, `*`, `/`, `//`, `%`, `**`, unary `+`/`-`
- Parentheses and operator precedence
- Constants: `pi`, `e`, `ans` (previous result)
- Functions: `abs`, `sqrt`, `sin`, `cos`, `tan`, `log`, `exp`, `round`

## Commands

| Command | Description |
| --- | --- |
| `history` | Show recent calculations |
| `clear` | Clear history |
| `help` | Show help text |
| `quit` / `exit` | Exit the program |

## Build a Windows executable

With PyInstaller installed (`python -m pip install pyinstaller`):

```powershell
python -m PyInstaller --onefile --console --clean --name calculator --distpath . main.py
```

This produces `calculator.exe` in the project folder (ignored by Git).

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Project layout

| File | Purpose |
| --- | --- |
| `calculator.py` | Safe AST expression evaluator and `Calculator` state class |
| `main.py` | Interactive CLI |
| `tests/test_calculator.py` | Unit tests |
