"""Tests for the nbs module."""

# pylint: disable=missing-class-docstring,missing-function-docstring,too-few-public-methods
from unittest.mock import patch

import pytest

from src.nbs.nbs import (
    parse_number,
    eval_expr,
    format_binary,
    show_number,
    show_help,
    main,
    VERSION,
)


# ── parse_number ──────────────────────────────────────────────────────────────


class TestParseNumber:
    # Decimal
    def test_decimal(self):
        assert parse_number("42") == 42

    def test_decimal_zero(self):
        assert parse_number("0") == 0

    def test_decimal_negative(self):
        assert parse_number("-1") == -1

    def test_decimal_with_spaces(self):
        assert parse_number("  42  ") == 42

    # Hex
    def test_hex_0x_prefix(self):
        assert parse_number("0xFF") == 255

    def test_hex_x_prefix(self):
        assert parse_number("xFF") == 255

    def test_hex_uppercase(self):
        assert parse_number("0XAB") == 0xAB

    # Binary
    def test_binary_0b_prefix(self):
        assert parse_number("0b1010") == 10

    def test_binary_b_prefix(self):
        assert parse_number("b1010") == 10

    # Octal
    def test_octal_0o_prefix(self):
        assert parse_number("0o77") == 63

    def test_octal_o_prefix(self):
        assert parse_number("o77") == 63

    # Float
    def test_float(self):
        assert parse_number("3.14") == 3.14

    def test_float_zero(self):
        assert parse_number("0.0") == 0.0

    # Errors
    def test_invalid_raises(self):
        with pytest.raises(ValueError):
            parse_number("hello")

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            parse_number("")


# ── eval_expr ─────────────────────────────────────────────────────────────────


class TestEvalExpr:
    def test_addition(self):
        assert eval_expr("1 + 2") == 3

    def test_bitwise_and(self):
        assert eval_expr("0xFF & 0x0F") == 0x0F

    def test_bitwise_or(self):
        assert eval_expr("0xA0 | 0x05") == 0xA5

    def test_bitwise_xor(self):
        assert eval_expr("0xFF ^ 0xAA") == 0x55

    def test_bitwise_not(self):
        assert eval_expr("~0") == -1

    def test_left_shift(self):
        assert eval_expr("1 << 8") == 256

    def test_right_shift(self):
        assert eval_expr("256 >> 4") == 16

    def test_complex_arithmetic(self):
        assert eval_expr("10 + 3 * 2") == 16

    def test_parens(self):
        assert eval_expr("(10 + 3) * 2") == 26

    def test_float_result_becomes_int(self):
        assert eval_expr("4 / 2") == 2
        assert isinstance(eval_expr("4 / 2"), int)

    def test_hex_literals_in_expr(self):
        assert eval_expr("0x10 + 0x20") == 0x30

    def test_octal_in_expr(self):
        assert eval_expr("0o10 + 1") == 9

    def test_binary_in_expr(self):
        assert eval_expr("0b100 + 1") == 5

    def test_invalid_identifier_rejected(self):
        with pytest.raises(ValueError, match="Invalid expression"):
            eval_expr("import os")

    def test_invalid_syntax(self):
        with pytest.raises(ValueError, match="Invalid expression"):
            eval_expr("1 +")

    def test_underscore_rejected(self):
        with pytest.raises(ValueError, match="Invalid expression"):
            eval_expr("__import__('os')")


# ── format_binary ─────────────────────────────────────────────────────────────


class TestFormatBinary:
    def test_zero(self):
        assert format_binary(0) == "0b0000"

    def test_one(self):
        assert format_binary(1) == "0b0001"

    def test_255(self):
        assert format_binary(255) == "0b1111 1111"

    def test_leading_zeros_stripped(self):
        # Should not have 6 groups of 0000 before the value
        result = format_binary(15)
        assert result == "0b1111"

    def test_32bit_value(self):
        result = format_binary(0xFFFFFFFF)
        assert result == "0b1111 1111 1111 1111 1111 1111 1111 1111"

    def test_larger_than_32_bits(self):
        result = format_binary(1 << 32)
        # Should still produce valid grouped output
        assert result.startswith("0b")
        # All groups should be 4 chars
        groups = result[2:].split(" ")
        for g in groups:
            assert len(g) == 4

    def test_negative_twos_complement(self):
        result = format_binary(-1)
        assert result == "0b1111 1111 1111 1111 1111 1111 1111 1111"

    def test_negative_small(self):
        result = format_binary(-5)
        assert "0b" in result
        # -5 in 32-bit twos complement = 0xFFFFFFFB
        assert format_binary(-5) == format_binary(0xFFFFFFFB)

    def test_float_returns_na(self):
        assert format_binary(3.14) == "N/A"

    def test_custom_bits(self):
        result = format_binary(255, bits=8)
        assert result == "0b1111 1111"

    def test_custom_bits_negative(self):
        result = format_binary(-1, bits=8)
        assert result == "0b1111 1111"


# ── show_number ───────────────────────────────────────────────────────────────


class TestShowNumber:
    def test_int_output(self, capsys):
        show_number(255)
        out = capsys.readouterr().out
        # Check values present (ignore ANSI codes)
        assert "255" in out
        assert "0xff" in out
        assert "0o377" in out
        assert "0b" in out

    def test_float_output(self, capsys):
        show_number(3.14)
        out = capsys.readouterr().out
        assert "3.14" in out
        assert "N/A" in out

    def test_zero_output(self, capsys):
        show_number(0)
        out = capsys.readouterr().out
        assert "0" in out
        assert "0x0" in out
        assert "0o0" in out


# ── show_help ─────────────────────────────────────────────────────────────────


class TestShowHelp:
    def test_help_output(self, capsys):
        show_help()
        out = capsys.readouterr().out
        assert "nbs - n base show" in out
        assert "Input formats:" in out
        assert "Expressions:" in out
        assert "Commands:" in out


# ── main (CLI mode) ──────────────────────────────────────────────────────────


class TestMainCLI:
    def test_single_value(self, capsys):
        with patch("sys.argv", ["nbs", "42"]):
            main()
        out = capsys.readouterr().out
        assert "42" in out

    def test_multiple_values(self, capsys):
        with patch("sys.argv", ["nbs", "255", "0o77"]):
            main()
        out = capsys.readouterr().out
        assert "255" in out
        assert "63" in out

    def test_expression_arg(self, capsys):
        with patch("sys.argv", ["nbs", "1 << 8"]):
            main()
        out = capsys.readouterr().out
        assert "256" in out

    def test_invalid_arg(self, capsys):
        with patch("sys.argv", ["nbs", "not_a_number"]):
            main()
        err = capsys.readouterr().err
        assert "Error parsing" in err

    def test_version(self):
        with patch("sys.argv", ["nbs", "--version"]):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 0

    def test_help(self):
        with patch("sys.argv", ["nbs", "--help"]):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 0


# ── main (REPL mode) ─────────────────────────────────────────────────────────


class TestMainREPL:
    def test_repl_quit(self, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=["quit"]),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()

    def test_repl_exit(self, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=["exit"]),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()

    def test_repl_q(self, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=["q"]),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()

    def test_repl_number(self, capsys, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=["255", "quit"]),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()
        out = capsys.readouterr().out
        assert "255" in out

    def test_repl_expression(self, capsys, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=["0xFF & 0x0F", "quit"]),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()
        out = capsys.readouterr().out
        assert "15" in out

    def test_repl_help(self, capsys, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=["help", "quit"]),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()
        out = capsys.readouterr().out
        assert "nbs - n base show" in out

    def test_repl_h_shortcut(self, capsys, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=["h", "quit"]),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()
        out = capsys.readouterr().out
        assert "nbs - n base show" in out

    def test_repl_question_mark(self, capsys, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=["?", "quit"]),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()
        out = capsys.readouterr().out
        assert "nbs - n base show" in out

    def test_repl_empty_input(self, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=["", "quit"]),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()

    def test_repl_invalid_input(self, capsys, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=["garbage_xyz", "quit"]),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()
        out = capsys.readouterr().out
        assert "Error:" in out

    def test_repl_eof(self, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=EOFError),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()

    def test_repl_keyboard_interrupt(self, tmp_path):
        histfile = str(tmp_path / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=KeyboardInterrupt),
            patch("os.path.expanduser", return_value=histfile),
        ):
            main()

    def test_repl_history_file_not_found(self, tmp_path):
        histfile = str(tmp_path / "nonexistent_dir" / ".nbs_history")
        with (
            patch("sys.argv", ["nbs"]),
            patch("builtins.input", side_effect=["quit"]),
            patch("os.path.expanduser", return_value=histfile),
            patch("readline.read_history_file", side_effect=FileNotFoundError),
            patch("readline.write_history_file"),
        ):
            main()


# ── VERSION ───────────────────────────────────────────────────────────────────


def test_version_string():
    assert isinstance(VERSION, str)
    assert VERSION == "0.1.0"
