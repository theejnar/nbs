# nbs

**n base show** — a command-line tool to display numbers in binary, decimal, hex, and octal simultaneously. Supports an interactive REPL with history and expression evaluation.

## Installation

```sh
# recommended (isolated install via uv)
uv tool install /path/to/nbs

# or with pip
pip install /path/to/nbs
```

## Usage

### Command line

Pass one or more numbers or expressions as arguments:

```sh
$ nbs 255
0b1111 1111  255  0xff  0o377

$ nbs 0xFF 0b1010 42
0b1111 1111  255  0xff  0o377
0b1010  10  0xa  0o12
0b0010 1010  42  0x2a  0o52
```

### Interactive REPL

Run `nbs` with no arguments to enter the REPL:

```sh
$ nbs
nbs> 2500
0b1001 1100 0100  2500  0x9c4  0o4704
nbs> 0xFF & 0x0F
0b1111  15  0xf  0o17
nbs> 1 << 8
0b0001 0000 0000  256  0x100  0o400
nbs> quit
```

Command history is persisted across sessions in `~/.nbs_history`.

### Input formats

| Format | Examples |
| --- | --- |
| Decimal | `42`, `255` |
| Hexadecimal | `0xFF`, `xFF` |
| Binary | `0b1010`, `b1010` |
| Octal | `0o77`, `o77` |
| Float | `3.14` |

### Expressions

Arithmetic and bitwise expressions are supported:

```text
0xFF & 0x0F    bitwise AND
0xA0 | 0x05    bitwise OR
0xFF ^ 0xAA    bitwise XOR
~0xFF          bitwise NOT
1 << 8         left shift
10 + 3 * 2     arithmetic
```

### REPL commands

| Command | Action |
| --- | --- |
| `help`, `h`, `?` | Show help |
| `quit`, `q`, `exit` | Exit |

## Output

Each number is displayed in four bases, color-coded in the terminal:

```text
binary  decimal  hex  octal
```

## Testing

Run the test suite with coverage:

```sh
pytest --cov --cov-report=term-missing
```

To generate an HTML coverage report:

```sh
pytest --cov --cov-report=html
```

Open `htmlcov/index.html` in your browser to view the detailed coverage report.

## Requirements

Python 3.13+

## License

MIT
