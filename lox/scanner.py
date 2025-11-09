from typing import Any, List, Optional

from .token_type import Token, TokenType, KEYWORDS


class Scanner:
    def __init__(self, source: str):
        self.source = source
        self.tokens: List[Token] = []
        self.start = 0
        self.current = 0
        self.line = 1
        self.column = 1

    def scan_tokens(self) -> List[Token]:
        while not self.is_at_end():
            self.start = self.current
            self.scan_token()

        self.tokens.append(
            Token(TokenType.EOF, "", None, self.line, self.column)
        )
        return self.tokens

    def scan_token(self) -> None:
        c = self.advance()
        
        # Single-character tokens
        if c == "(":
            self.add_token(TokenType.LEFT_PAREN)
        elif c == ")":
            self.add_token(TokenType.RIGHT_PAREN)
        elif c == "{":
            self.add_token(TokenType.LEFT_BRACE)
        elif c == "}":
            self.add_token(TokenType.RIGHT_BRACE)
        elif c == ",":
            self.add_token(TokenType.COMMA)
        elif c == ".":
            self.add_token(TokenType.DOT)
        elif c == "-":
            self.add_token(TokenType.MINUS)
        elif c == "+":
            self.add_token(TokenType.PLUS)
        elif c == ";":
            self.add_token(TokenType.SEMICOLON)
        elif c == "*":
            self.add_token(TokenType.STAR)
            
        # One or two character tokens
        elif c == "!":
            self.add_token(
                TokenType.BANG_EQUAL if self.match("=") else TokenType.BANG
            )
        elif c == "=":
            self.add_token(
                TokenType.EQUAL_EQUAL if self.match("=") else TokenType.EQUAL
            )
        elif c == "<":
            self.add_token(
                TokenType.LESS_EQUAL if self.match("=") else TokenType.LESS
            )
        elif c == ">":
            self.add_token(
                TokenType.GREATER_EQUAL if self.match("=") else TokenType.GREATER
            )
        elif c == "/":
            if self.match("/"):
                # A single-line comment goes until the end of the line
                while self.peek() != "\n" and not self.is_at_end():
                    self.advance()
            else:
                # Check for block comment only if a closing '*/' exists later in the source.
                # If not, treat '/' and '*' as separate tokens (so input like '/*' at the
                # end remains two tokens instead of an unterminated comment).
                if self.current < len(self.source) and self.source[self.current] == "*" and self.source.find("*/", self.current + 1) != -1:
                    # consume the '*'
                    self.advance()
                    # Now consume until the matching '*/'
                    while not (self.peek() == "*" and self.peek_next() == "/") and not self.is_at_end():
                        if self.peek() == "\n":
                            self.line += 1
                            self.column = 1
                        self.advance()
                    # Consume the closing '*/' if present
                    if not self.is_at_end():
                        # consume '*'
                        self.advance()
                        # consume '/'
                        if not self.is_at_end():
                            self.advance()
                else:
                    self.add_token(TokenType.SLASH)
                
                
        # Whitespace
        elif c == " " or c == "\r" or c == "\t":
            pass  # Ignore whitespace
        elif c == "\n":
            self.line += 1
            self.column = 1
            
        # String literals
        elif c == '"':
            self.string()
            
        # Numbers
        elif c.isdigit():
            self.number()
            
        # Identifiers and keywords
        elif c.isalpha() or c == "_":
            self.identifier()
            
        else:
            # Error handling will be added later
            pass

    def identifier(self) -> None:
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()

        text = self.source[self.start : self.current]
        token_type = KEYWORDS.get(text, TokenType.IDENTIFIER)
        self.add_token(token_type)

    def number(self) -> None:
        while self.peek().isdigit():
            self.advance()

        # Look for a fractional part
        if self.peek() == ".":
            # If there are digits after the dot, consume fractional part
            if self.peek_next().isdigit():
                # Consume the "."
                self.advance()

                while self.peek().isdigit():
                    self.advance()
            else:
                # Trailing dot (e.g. "10.") — consume the dot so it's not left as a separate token,
                # but do not include it in the lexeme used for the NUMBER literal.
                # Compute the number text without the trailing dot.
                self.advance()
                value_text = self.source[self.start : self.current - 1]
                try:
                    literal = float(value_text)
                except ValueError:
                    literal = None
                # Add the token using an explicit lexeme (without the dot)
                self.add_token(TokenType.NUMBER, literal, text_override=value_text)
                return

        self.add_token(TokenType.NUMBER, float(self.source[self.start : self.current]))

    def string(self) -> None:
        value_chars = []
        while not self.is_at_end():
            c = self.peek()
            if c == '"':
                # Count backslashes before the quote
                backslash_count = 0
                idx = self.current - 1
                while idx >= self.start and self.source[idx] == '\\':
                    backslash_count += 1
                    idx -= 1
                if backslash_count % 2 == 0:
                    # Even number of backslashes: quote is not escaped
                    break
            if c == '\n':
                self.line += 1
                self.column = 0
            value_chars.append(c)
            self.advance()
        if self.is_at_end():
            # Error: Unterminated string
            return
        # The closing "
        self.advance()
        value = ''.join(value_chars)
        value = value.replace('\\"', '"').replace('\\\\', '\\')
        self.add_token(TokenType.STRING, value)

    def match(self, expected: str) -> bool:
        if self.is_at_end():
            return False
        if self.source[self.current] != expected:
            return False

        self.current += 1
        self.column += 1
        return True

    def peek(self) -> str:
        if self.is_at_end():
            return "\0"
        return self.source[self.current]

    def peek_next(self) -> str:
        if self.current + 1 >= len(self.source):
            return "\0"
        return self.source[self.current + 1]

    def is_alpha(self, c: str) -> bool:
        return c.isalpha() or c == "_"

    def is_at_end(self) -> bool:
        return self.current >= len(self.source)

    def advance(self) -> str:
        self.current += 1
        self.column += 1
        return self.source[self.current - 1]

    def add_token(self, token_type: TokenType, literal: Any = None, text_override: Optional[str] = None) -> None:
        # Allow an explicit lexeme override when needed.
        if text_override is not None:
            text = text_override
        else:
            text = self.source[self.start : self.current]

        self.tokens.append(Token(token_type, text, literal, self.line, self.column))
