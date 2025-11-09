import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.abspath('.'))

from lox.scanner import Scanner

def test_scanner():
    # Simple test case
    source = """
    // This is a comment
    var x = 42 + 3.14;
    print "Hello, World!";
    if (x > 10) {
        print "x is greater than 10";
    }
    """
    
    print("Testing scanner with source:")
    print(source)
    print("\nTokens:")
    
    scanner = Scanner(source)
    tokens = scanner.scan_tokens()
    
    for token in tokens:
        print(f"{token.type.name}: {token.lexeme!r} {f'= {token.literal}' if token.literal is not None else ''}")
    
    print("\nScanner test completed!")

if __name__ == "__main__":
    test_scanner()
