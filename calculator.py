"""
Blue CLI Calculator
--------------------
An object-oriented command-line calculator with a blue-themed UI.

Run:
    python calculator.py
"""

from __future__ import annotations
import math
from dataclasses import dataclass, field
from typing import Callable

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    BLUE = Fore.CYAN
    DBLUE = Fore.BLUE
    WHITE = Fore.WHITE
    DIM = Style.DIM
    BOLD = Style.BRIGHT
    RESET = Style.RESET_ALL
except ImportError:
    # Fallback to raw ANSI codes if colorama isn't installed
    BLUE = "\033[96m"
    DBLUE = "\033[94m"
    WHITE = "\033[97m"
    DIM = "\033[2m"
    BOLD = "\033[1m"
    RESET = "\033[0m"


# ---------------------------------------------------------------------------
# Core calculator logic
# ---------------------------------------------------------------------------

class CalculatorError(Exception):
    """Raised for calculator-specific errors (e.g. divide by zero)."""


@dataclass
class Operation:
    symbol: str
    name: str
    func: Callable[..., float]
    arity: int = 2  # number of operands required


class Calculator:
    """Holds calculator state: operations registry and history."""

    def __init__(self) -> None:
        self.history: list[str] = []
        self.operations: dict[str, Operation] = {}
        self._register_defaults()

    def _register_defaults(self) -> None:
        self.register(Operation("1", "Add (+)", lambda a, b: a + b))
        self.register(Operation("2", "Subtract (-)", lambda a, b: a - b))
        self.register(Operation("3", "Multiply (*)", lambda a, b: a * b))
        self.register(Operation("4", "Divide (/)", self._divide))
        self.register(Operation("5", "Power (^)", lambda a, b: a ** b))
        self.register(Operation("6", "Modulo (%)", self._modulo))
        self.register(Operation("7", "Square Root (√)", math.sqrt, arity=1))

    def register(self, op: Operation) -> None:
        self.operations[op.symbol] = op

    @staticmethod
    def _divide(a: float, b: float) -> float:
        if b == 0:
            raise CalculatorError("Cannot divide by zero.")
        return a / b

    @staticmethod
    def _modulo(a: float, b: float) -> float:
        if b == 0:
            raise CalculatorError("Cannot modulo by zero.")
        return a % b

    def calculate(self, symbol: str, a: float, b: float | None = None) -> float:
        op = self.operations.get(symbol)
        if op is None:
            raise CalculatorError("Unknown operation selected.")
        if op.arity == 1:
            result = op.func(a)
            self.history.append(f"{op.name.split()[0]}({a}) = {result}")
        else:
            result = op.func(a, b)
            self.history.append(f"{a} {op.symbol_display(op)} {b} = {result}" if False else
                                 f"{a} {self._infix(op.name)} {b} = {result}")
        return result

    @staticmethod
    def _infix(name: str) -> str:
        # Extract the symbol inside parentheses, e.g. "Add (+)" -> "+"
        start = name.find("(")
        end = name.find(")")
        return name[start + 1:end] if start != -1 and end != -1 else name


# ---------------------------------------------------------------------------
# UI layer (blue theme)
# ---------------------------------------------------------------------------

class UI:
    WIDTH = 46

    @staticmethod
    def _line(char: str = "─") -> str:
        return f"{DBLUE}{char * UI.WIDTH}{RESET}"

    @classmethod
    def banner(cls) -> None:
        print()
        print(f"{DBLUE}╔{'═' * UI.WIDTH}╗{RESET}")
        print(f"{DBLUE}║{RESET}{BOLD}{BLUE}{'BLUE CLI CALCULATOR'.center(UI.WIDTH)}{RESET}{DBLUE}║{RESET}")
        print(f"{DBLUE}╚{'═' * UI.WIDTH}╝{RESET}")

    @classmethod
    def menu(cls, calculator: Calculator) -> None:
        print(cls._line())
        for symbol, op in calculator.operations.items():
            print(f"  {BOLD}{BLUE}{symbol}{RESET}. {WHITE}{op.name}{RESET}")
        print(f"  {BOLD}{BLUE}H{RESET}. {WHITE}Show History{RESET}")
        print(f"  {BOLD}{BLUE}Q{RESET}. {WHITE}Quit{RESET}")
        print(cls._line())

    @staticmethod
    def prompt(text: str) -> str:
        return input(f"{BLUE}{text}{RESET}")

    @staticmethod
    def result(value: float) -> None:
        print(f"{BOLD}{DBLUE}➜  Result: {WHITE}{value}{RESET}\n")

    @staticmethod
    def error(message: str) -> None:
        print(f"{Fore.RED if 'Fore' in globals() else chr(27)+'[91m'}✖ {message}{RESET}\n")

    @staticmethod
    def info(message: str) -> None:
        print(f"{DIM}{BLUE}{message}{RESET}\n")

    @classmethod
    def show_history(cls, calculator: Calculator) -> None:
        print(cls._line())
        if not calculator.history:
            print(f"{DIM}{WHITE}  No calculations yet.{RESET}")
        else:
            for i, entry in enumerate(calculator.history, 1):
                print(f"  {BLUE}{i:>2}.{RESET} {WHITE}{entry}{RESET}")
        print(cls._line())
        print()

    @staticmethod
    def goodbye() -> None:
        print(f"\n{BOLD}{BLUE}Thanks for calculating. Goodbye!{RESET}\n")


# ---------------------------------------------------------------------------
# Application controller
# ---------------------------------------------------------------------------

class CalculatorApp:
    def __init__(self) -> None:
        self.calculator = Calculator()
        self.ui = UI()

    def _read_number(self, label: str) -> float:
        while True:
            raw = self.ui.prompt(f"  Enter {label}: ")
            try:
                return float(raw)
            except ValueError:
                self.ui.error("Please enter a valid number.")

    def run(self) -> None:
        self.ui.banner()
        while True:
            self.ui.menu(self.calculator)
            choice = self.ui.prompt("Choose an option: ").strip().upper()

            if choice == "Q":
                self.ui.goodbye()
                break
            if choice == "H":
                self.ui.show_history(self.calculator)
                continue

            op = self.calculator.operations.get(choice)
            if op is None:
                self.ui.error("Invalid option. Try again.")
                continue

            try:
                a = self._read_number("first number" if op.arity == 2 else "number")
                b = self._read_number("second number") if op.arity == 2 else None
                result = self.calculator.calculate(choice, a, b)
                self.ui.result(result)
            except CalculatorError as exc:
                self.ui.error(str(exc))
            except Exception as exc:  # safety net for unexpected issues
                self.ui.error(f"Unexpected error: {exc}")


if __name__ == "__main__":
    try:
        CalculatorApp().run()
    except KeyboardInterrupt:
        print(f"\n{BOLD}{BLUE}Interrupted. Goodbye!{RESET}")