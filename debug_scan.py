from lox.scanner import Scanner

src = 'var x = 10; var y = 20; if (x > y) { print "x is greater"; }'
print('SOURCE:', src)
scanner = Scanner(src)
tokens = scanner.scan_tokens()
for i, t in enumerate(tokens):
    print(i, t.type, repr(t.lexeme), repr(t.literal))
