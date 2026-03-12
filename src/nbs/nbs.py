#!/usr/bin/env python3
"""nbs - n base show: display numbers in binary, decimal, hex, and octal."""

import argparse
import os
import re
import readline
import sys

# ANSI color codes
_CYAN = "\033[36m"
_YELLOW = "\033[33m"
_GREEN = "\033[32m"
_MAGENTA = "\033[35m"
_RESET = "\033[0m"

# Pre-compiled regex patterns for eval_expr
_RE_HEX = re.compile(r"0x[0-9a-fA-F]+")
_RE_BIN = re.compile(r"0b[01]+")
_RE_OCT = re.compile(r"0o[0-7]+")
_RE_ALPHA = re.compile(r"[a-zA-Z_]")


def parse_number(s):
    """Parse a number string in decimal, hex, binary, octal, or float format."""
    s = s.strip().lower().replace(" ", "")
    if s.startswith("0x") or s.startswith("x"):
        return int(s if s.startswith("0x") else "0x" + s[1:], 16)
    if s.startswith("0b") or s.startswith("b"):
        return int(s if s.startswith("0b") else "0b" + s[1:], 2)
    if s.startswith("0o") or s.startswith("o"):
        return int(s if s.startswith("0o") else "0o" + s[1:], 8)
    if "." in s:
        return float(s)
    return int(s, 10)


def eval_expr(s):
    """Evaluate a simple expression with numbers and bitwise/arithmetic ops."""
    # Allow: hex/oct/bin literals, integers, +, -, *, //, /, %, **, <<, >>, &, |, ^, ~, (, )
    # Replace number literals with Python-compatible forms
    # e.g. bare xFF -> 0xFF, bare bFF -> 0bFF, bare o77 -> 0o77
    normalized = s.strip()
    # Only allow safe characters: digits, a-f, x, o, b, operators, parens, spaces
    # Remove all hex/bin/oct literals before checking for disallowed chars
    sanitized = _RE_HEX.sub("", normalized)
    sanitized = _RE_BIN.sub("", sanitized)
    sanitized = _RE_OCT.sub("", sanitized)
    if _RE_ALPHA.search(sanitized):
        raise ValueError(f"Invalid expression: {s}")
    try:
        result = eval(compile(normalized, "<expr>", "eval"), {"__builtins__": {}}, {})  # noqa: S307  # pylint: disable=eval-used
    except Exception as e:
        raise ValueError(f"Invalid expression: {e}") from e
    if isinstance(result, float) and result == int(result):
        result = int(result)
    return result


def format_binary(val, bits=32):
    """Format a number as a grouped binary string."""
    if isinstance(val, float):
        return "N/A"
    if val < 0:
        val = val & ((1 << bits) - 1)
    s = format(val, f"0{bits}b")
    # Pad to a multiple of 4 if needed
    remainder = len(s) % 4
    if remainder:
        s = "0" * (4 - remainder) + s
    groups = [s[i : i + 4] for i in range(0, len(s), 4)]
    # Strip leading all-zero groups via index scan (avoids O(n) pop(0))
    start = 0
    last = len(groups) - 1
    while start < last and groups[start] == "0000":
        start += 1
    return "0b" + " ".join(groups[start:])


def show_number(val):
    """Print a number in binary, decimal, hex, and octal with color."""
    bin_str = format_binary(val)
    dec_str = str(val)
    hex_str = hex(val) if isinstance(val, int) else "N/A"
    oct_str = oct(val) if isinstance(val, int) else "N/A"
    parts = [
        f"{_CYAN}{bin_str}{_RESET}",
        f"{_YELLOW}{dec_str}{_RESET}",
        f"{_GREEN}{hex_str}{_RESET}",
        f"{_MAGENTA}{oct_str}{_RESET}",
    ]
    print(" ".join(parts))


def show_help():
    """Print usage information for the interactive REPL."""
    print(
        """nbs - n base show

Input formats:
  42          decimal
  0xFF / xFF  hex
  0b1010 / b1010  binary
  0o77 / o77  octal
  3.14        float

Expressions:
  0xFF & 0x0F   bitwise AND
  1 << 8        left shift
  0xA0 | 0x05   bitwise OR
  0xFF ^ 0xAA   bitwise XOR
  ~0xFF         bitwise NOT
  10 + 3 * 2    arithmetic

Output: binary  decimal  hex  octal

Commands: help (h/?), quit (q/exit)"""
    )


VERSION = "0.1.0"


def _run_repl():
    """Run the interactive REPL."""
    histfile = os.path.expanduser("~/.nbs_history")
    try:
        if os.path.isfile(histfile):
            readline.read_history_file(histfile)
    except (FileNotFoundError, OSError):
        pass
    readline.set_history_length(1000)
    try:
        while True:
            s = input("nbs> ").strip()
            if not s:
                continue
            cmd = s.lower()
            if cmd in ("exit", "q", "quit"):
                break
            if cmd in ("help", "h", "?"):
                show_help()
                continue
            try:
                # Try as a single number first, then as an expression
                try:
                    val = parse_number(s)
                except ValueError:
                    val = eval_expr(s)
                show_number(val)
            except (ValueError, OverflowError) as e:
                print(f"Error: {e}")
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        readline.write_history_file(histfile)


def main():
    """CLI entry point: parse arguments and run in batch or REPL mode."""
    parser = argparse.ArgumentParser(
        prog="nbs",
        description="n base show — display numbers in binary, decimal, hex, octal, and ASCII",
        epilog="In interactive mode, type 'help' for more info, 'quit' to exit.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    parser.add_argument(
        "values",
        nargs="*",
        help="numbers or expressions to convert (omit for interactive REPL)",
    )
    args = parser.parse_args()

    if not args.values:
        _run_repl()
    else:
        for arg in args.values:
            try:
                try:
                    val = parse_number(arg)
                except ValueError:
                    val = eval_expr(arg)
                show_number(val)
            except (ValueError, OverflowError) as e:
                print(f"Error parsing '{arg}': {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
