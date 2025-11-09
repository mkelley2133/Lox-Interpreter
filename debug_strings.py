from lox.scanner import Scanner

src = '"hello" "world" "escaped \\\"quote\\\""'
print('SOURCE:', src)
scanner = Scanner(src)
tokens = scanner.scan_tokens()
for i, t in enumerate(tokens):
    print(i, t.type, repr(t.lexeme), repr(t.literal))
