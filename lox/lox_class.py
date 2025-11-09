from typing import Any, Dict, List, Optional, cast, TYPE_CHECKING

if TYPE_CHECKING:
    from .interpreter import Interpreter

from .lox_callable import LoxCallable, LoxFunction
from .error_reporter import ErrorReporter
from .token_type import Token


class LoxClass(LoxCallable):
    def __init__(
        self, 
        name: str, 
        superclass: Optional['LoxClass'], 
        methods: Dict[str, LoxFunction],
        error_reporter: ErrorReporter
    ):
        self.name = name
        self.superclass = superclass
        self.methods = methods
        self.error_reporter = error_reporter

    def call(self, interpreter: 'Interpreter', arguments: List[Any]) -> Any:
        instance = LoxInstance(self, self.error_reporter)
        
        initializer = self.find_method("init")
        if initializer is not None:
            initializer.bind(instance).call(interpreter, arguments)
        
        return instance

    def find_method(self, name: str) -> Optional[LoxFunction]:
        if name in self.methods:
            return self.methods[name]
        
        if self.superclass is not None:
            return self.superclass.find_method(name)
        
        return None

    @property
    def arity(self) -> int:
        initializer = self.find_method("init")
        if initializer is None:
            return 0
        return initializer.arity

    def __str__(self) -> str:
        return self.name


class LoxInstance:
    def __init__(self, klass: LoxClass, error_reporter: ErrorReporter):
        self.klass = klass
        self.fields: Dict[str, Any] = {}
        self.error_reporter = error_reporter

    def get(self, name: Token) -> Any:
        if name.lexeme in self.fields:
            return self.fields[name.lexeme]
        
        method = self.klass.find_method(name.lexeme)
        if method is not None:
            return method.bind(self)
        
        self.error_reporter.error(name, f"Undefined property '{name.lexeme}'.")
        return None

    def set_property(self, name: Token, value: Any) -> None:
        self.fields[name.lexeme] = value

    def __str__(self) -> str:
        return f"{self.klass.name} instance"
