import sys
from typing import List, Optional

from lox.scanner import Scanner
from lox.token_type import Token, TokenType
from lox.parser import Parser
from lox.interpreter import Interpreter
from lox.resolver import Resolver
from lox.error_reporter import ErrorReporter


class Lox:
    def __init__(self):
        self.error_reporter = ErrorReporter()
        self.interpreter = Interpreter(self.error_reporter)
        self.had_error = False

    def run_file(self, path: str) -> None:
        try:
            with open(path, 'r', encoding='utf-8') as file:
                source = file.read()
            self.run(source)
            if self.had_error:
                sys.exit(65)
        except IOError as e:
            print(f"Error reading file {path}: {e}", file=sys.stderr)
            sys.exit(74)

    def run_prompt(self) -> None:
        try:
            while True:
                try:
                    line = input("> ")
                    self.run(line)
                    self.had_error = False  # Reset error flag for REPL
                except EOFError:
                    print()
                    break
                except KeyboardInterrupt:
                    print("\nUse Ctrl+D or type 'exit' to quit.")
        except KeyboardInterrupt:
            print("\nGoodbye!")

    def run(self, source: str) -> None:
        scanner = Scanner(source)
        tokens: List[Token] = scanner.scan_tokens()

        # Stop if there was a scanning error
        if self.had_error:
            return

        # Parse the tokens
        parser = Parser(tokens)
        statements = parser.parse()

        # Stop if there was a parsing error
        if self.had_error:
            return

        # Resolve variable bindings
        resolver = Resolver(self.error_reporter, self.interpreter)
        resolver.resolve(statements)

        # Stop if there was a resolution error
        if self.had_error:
            return

        # Execute the program
        self.interpreter.interpret(statements)

    @classmethod
    def token_error(cls, token: Token, message: str) -> None:
        if token.type == TokenType.EOF:
            cls.report(token.line, " at end", message)
        else:
            cls.report(token.line, f" at '{token.lexeme}'", message)
    
    @classmethod
    def error(cls, line: int, message: str) -> None:
        cls.report(line, "", message)

    @classmethod
    def report(cls, line: int, where: str, message: str) -> None:
        print(f"[line {line}] Error{where}: {message}", file=sys.stderr)
        cls.had_error = True


def main() -> None:
    lox = Lox()
    
    if len(sys.argv) > 2:
        print("Usage: pylox [script]", file=sys.stderr)
        sys.exit(64)
    elif len(sys.argv) == 2:
        lox.run_file(sys.argv[1])
    else:
        lox.run_prompt()


if __name__ == "__main__":
    main()
