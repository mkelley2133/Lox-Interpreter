from lox.scanner import Scanner

source = 'var x = 10; var y = 20; if (x > y) { print "x is greater"; }'
scanner = Scanner(source)
tokens = scanner.scan_tokens()
print('len tokens =', len(tokens))
for i, t in enumerate(tokens):
    print(i, t.type, repr(t.lexeme), repr(t.literal))

# Also print expected_tokens the test uses
from lox.token_type import TokenType
expected_tokens = [
    TokenType.VAR, TokenType.IDENTIFIER, TokenType.EQUAL, TokenType.NUMBER, TokenType.SEMICOLON,
    TokenType.VAR, TokenType.IDENTIFIER, TokenType.EQUAL, TokenType.NUMBER, TokenType.SEMICOLON,
    TokenType.IF, TokenType.LEFT_PAREN, TokenType.IDENTIFIER, TokenType.GREATER, 
    TokenType.IDENTIFIER, TokenType.RIGHT_PAREN, TokenType.LEFT_BRACE,
    TokenType.PRINT, TokenType.STRING, TokenType.SEMICOLON,
    TokenType.RIGHT_BRACE, TokenType.EOF
]
print('\nexpected types:')
for i,t in enumerate(expected_tokens):
    print(i, t)
