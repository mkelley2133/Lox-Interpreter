# Lox Interpreter in Python

A complete implementation of the Lox programming language interpreter in Python, following "Crafting Interpreters" by Robert Nystrom. This implementation covers all features from chapters 1-13 of the book.

## Features

### Language Features
- [x] Lexical analysis (Scanner)
- [x] Parsing (Recursive descent parser)
- [x] Abstract Syntax Tree (AST) generation
- [x] Interpreter with proper scoping
- [x] Functions and closures
- [x] Control flow (if/else, while, for)
- [x] Variables and lexical scoping
- [x] Classes and instances
- [x] Inheritance and `super`
- [x] Error handling and reporting

### Additional Features
- Clean, modular Python implementation
- Comprehensive test suite
- Interactive REPL
- Clear error messages

## Prerequisites

- Python 3.7 or higher
- No additional dependencies required

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Lox-Interpreter
   ```

## Usage

### Running a Lox Script
```bash
python main.py path/to/script.lox
```

### Starting the REPL
```bash
python main.py
```

## Project Structure

```
Lox-Interpreter/
├── lox/                    # Core implementation
│   ├── __init__.py
│   ├── environment.py      # Variable environments
│   ├── error_reporter.py   # Error handling
│   ├── expr.py            # Expression classes
│   ├── interpreter.py     # Interpreter implementation
│   ├── lox.py             # Main Lox class
│   ├── lox_callable.py    # Callable interface
│   ├── lox_class.py       # Class implementation
│   ├── parser.py          # Parser implementation
│   ├── resolver.py        # Variable resolution
│   ├── runtime_error.py   # Runtime error handling
│   ├── scanner.py         # Lexical analysis
│   ├── stmt.py            # Statement classes
│   └── token_type.py      # Token definitions
├── tests/                 # Test files by chapter
│   ├── chapter04_scanning.lox
│   ├── chapter05_parsing.lox
│   ├── chapter10_functions.lox
│   ├── chapter12_classes.lox
│   └── chapter13_inheritance.lox
├── main.py               # Entry point
├── README.md             # This file
└── TESTING.md            # Detailed testing documentation
```

## Testing

Run the test suite:

```bash
# Run all tests
python -m unittest discover -s tests

# Or run individual test files
python main.py tests/chapter04_scanning.lox
python main.py tests/chapter05_parsing.lox
# ... and so on
```

See [TESTING.md](TESTING.md) for detailed test documentation and expected outputs.

## Resources

- [Crafting Interpreters](https://craftinginterpreters.com/) - The book this implementation is based on
- [Lox Language Specification](https://craftinginterpreters.com/the-lox-language.html)

## License

This project is open source and available under the [MIT License](LICENSE).

## Usage

### Running the REPL
```bash
cargo run
```

### Running a Lox script
```bash
cargo run -- path/to/script.lox
```

## Testing
```bash
# Run all tests
cargo test
```
