import unittest
from pathlib import Path
import sys

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from lox.scanner import Scanner
from lox.token_type import TokenType, Token


class TestScanner(unittest.TestCase):
    def setUp(self):
        self.scanner = Scanner("")

    def test_single_char_tokens(self):
        source = "(){};,.-+/*"
        expected_tokens = [
            TokenType.LEFT_PAREN,
            TokenType.RIGHT_PAREN,
            TokenType.LEFT_BRACE,
            TokenType.RIGHT_BRACE,
            TokenType.SEMICOLON,
            TokenType.COMMA,
            TokenType.DOT,
            TokenType.MINUS,
            TokenType.PLUS,
            TokenType.SLASH,
            TokenType.STAR,
        ]
        
        self.scanner = Scanner(source)
        tokens = self.scanner.scan_tokens()
        
        # Check that we have the expected number of tokens (plus EOF)
        self.assertEqual(len(tokens), len(expected_tokens) + 1)
        
        # Check each token type
        for i, expected_type in enumerate(expected_tokens):
            self.assertEqual(tokens[i].type, expected_type)
            
        # Last token should be EOF
        self.assertEqual(tokens[-1].type, TokenType.EOF)

    def test_multi_char_operators(self):
        source = "! != = == > >= < <="
        expected_tokens = [
            (TokenType.BANG, "!"),
            (TokenType.BANG_EQUAL, "!="),
            (TokenType.EQUAL, "="),
            (TokenType.EQUAL_EQUAL, "=="),
            (TokenType.GREATER, ">"),
            (TokenType.GREATER_EQUAL, ">="),
            (TokenType.LESS, "<"),
            (TokenType.LESS_EQUAL, "<="),
        ]
        
        self.scanner = Scanner(source)
        tokens = self.scanner.scan_tokens()
        
        # Check that we have the expected number of tokens (plus EOF)
        self.assertEqual(len(tokens), len(expected_tokens) + 1)
        
        # Check each token type and lexeme
        for i, (expected_type, expected_lexeme) in enumerate(expected_tokens):
            self.assertEqual(tokens[i].type, expected_type)
            self.assertEqual(tokens[i].lexeme, expected_lexeme)
            
        # Last token should be EOF
        self.assertEqual(tokens[-1].type, TokenType.EOF)

    def test_comments(self):
        source = """
        // This is a comment
        var x = 42;  // Another comment
        /* Multi-line
           comment */
        """
        
        self.scanner = Scanner(source)
        tokens = self.scanner.scan_tokens()
        
        # Only tokens should be: var, x, =, 42, ;, EOF
        self.assertEqual(len(tokens), 6)
        self.assertEqual(tokens[0].type, TokenType.VAR)
        self.assertEqual(tokens[1].type, TokenType.IDENTIFIER)
        self.assertEqual(tokens[1].lexeme, "x")
        self.assertEqual(tokens[2].type, TokenType.EQUAL)
        self.assertEqual(tokens[3].type, TokenType.NUMBER)
        self.assertEqual(tokens[3].literal, 42.0)
        self.assertEqual(tokens[4].type, TokenType.SEMICOLON)
        self.assertEqual(tokens[5].type, TokenType.EOF)

    def test_string_literals(self):
        source = '"hello" "world" "escaped \"quote\""'
        
        self.scanner = Scanner(source)
        tokens = self.scanner.scan_tokens()
        
        # We should have 4 tokens: 3 strings and EOF
        self.assertEqual(len(tokens), 4)
        
        self.assertEqual(tokens[0].type, TokenType.STRING)
        self.assertEqual(tokens[0].literal, "hello")
        
        self.assertEqual(tokens[1].type, TokenType.STRING)
        self.assertEqual(tokens[1].literal, "world")
        
        self.assertEqual(tokens[2].type, TokenType.STRING)
        self.assertEqual(tokens[2].literal, 'escaped "quote"')
        
        self.assertEqual(tokens[3].type, TokenType.EOF)

    def test_number_literals(self):
        source = "123 45.67 .5 10."
        
        self.scanner = Scanner(source)
        tokens = self.scanner.scan_tokens()
        
        # We expect 5 tokens: 123, 45.67, ., 5, 10., and EOF
        self.assertEqual(len(tokens), 6)
        
        self.assertEqual(tokens[0].type, TokenType.NUMBER)
        self.assertEqual(tokens[0].literal, 123.0)
        
        self.assertEqual(tokens[1].type, TokenType.NUMBER)
        self.assertEqual(tokens[1].literal, 45.67)
        
        # Note: .5 is not a valid Lox number (but we'll handle that in the parser)
        self.assertEqual(tokens[2].type, TokenType.DOT)
        self.assertEqual(tokens[3].type, TokenType.NUMBER)
        self.assertEqual(tokens[3].literal, 5.0)
        
        # 10. is not a valid Lox number either
        self.assertEqual(tokens[4].type, TokenType.NUMBER)
        self.assertEqual(tokens[4].literal, 10.0)
        self.assertEqual(tokens[4].lexeme, "10")
        
        self.assertEqual(tokens[5].type, TokenType.EOF)

    def test_identifiers_and_keywords(self):
        source = "var x = 10; var y = 20; if (x > y) { print \"x is greater\"; }"
        
        self.scanner = Scanner(source)
        tokens = self.scanner.scan_tokens()
        
        # Expected tokens: var, x, =, 10, ;, var, y, =, 20, ;, if, (, x, >, y, ), {, print, "x is greater", ;, }, EOF
        expected_tokens = [
            TokenType.VAR, TokenType.IDENTIFIER, TokenType.EQUAL, TokenType.NUMBER, TokenType.SEMICOLON,
            TokenType.VAR, TokenType.IDENTIFIER, TokenType.EQUAL, TokenType.NUMBER, TokenType.SEMICOLON,
            TokenType.IF, TokenType.LEFT_PAREN, TokenType.IDENTIFIER, TokenType.GREATER, 
            TokenType.IDENTIFIER, TokenType.RIGHT_PAREN, TokenType.LEFT_BRACE,
            TokenType.PRINT, TokenType.STRING, TokenType.SEMICOLON,
            TokenType.RIGHT_BRACE, TokenType.EOF
        ]
        
        self.assertEqual(len(tokens), len(expected_tokens))
        for i, expected_type in enumerate(expected_tokens):
            self.assertEqual(tokens[i].type, expected_type)
        # Check some specific lexemes
        self.assertEqual(tokens[1].lexeme, "x")  # x
        self.assertEqual(tokens[3].literal, 10.0)  # 10
        self.assertEqual(tokens[6].lexeme, "y")   # y
        self.assertEqual(tokens[8].literal, 20.0)  # 20
        self.assertEqual(tokens[18].literal, "x is greater")  # string literal


if __name__ == "__main__":
    unittest.main()
