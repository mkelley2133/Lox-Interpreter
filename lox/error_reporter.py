import sys
from .token_type import TokenType
from typing import Optional
from .token_type import Token


class ErrorReporter:
    def __init__(self):
        self.had_error = False
        self.had_runtime_error = False

    def error(self, token: Token, message: str) -> None:
        if token.type == TokenType.EOF:
            self.report(token.line, " at end", message)
        else:
            self.report(token.line, f" at '{token.lexeme}'", message)

    def report(self, line: int, where: str, message: str) -> None:
        print(f"[line {line}] Error{where}: {message}", file=sys.stderr)
        self.had_error = True

    def runtime_error(self, error: 'RuntimeError') -> None:
        print(f"{error}", file=sys.stderr)
        self.had_runtime_error = True
