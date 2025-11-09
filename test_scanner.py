import sys
import os

# Add the parent directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__))))

from lox.scanner import Scanner
from lox.token_type import TokenType

def test_scan_tokens():
    source = """
    // This is a comment
    var x = 42 + 3.14;
    print "Hello, World!";
    if (x > 10) {
        print "x is greater than 10";
    } else {
        print "x is 10 or less";
    }
    """
    
    scanner = Scanner(source)
    tokens = scanner.scan_tokens()
    
    # Print all tokens for inspection
    for token in tokens:
        print(f"{token.type.name}: {token.lexeme!r}")
    
    # Basic assertion to check if we have tokens
    assert len(tokens) > 0, "No tokens were generated"
    assert tokens[-1].type == TokenType.EOF, "Last token should be EOF"
    
    # Check for specific tokens
    token_types = [t.type for t in tokens]
    assert TokenType.VAR in token_types, "Should find 'var' keyword"
    assert TokenType.PRINT in token_types, "Should find 'print' keyword"
    assert TokenType.IF in token_types, "Should find 'if' keyword"
    assert TokenType.NUMBER in token_types, "Should find number literals"
    assert TokenType.STRING in token_types, "Should find string literals"
    
    print("All scanner tests passed!")

if __name__ == "__main__":
    test_scan_tokens()
