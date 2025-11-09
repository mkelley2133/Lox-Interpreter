from abc import ABC, abstractmethod
from typing import Any, List, TYPE_CHECKING

if TYPE_CHECKING:
    from .interpreter import Interpreter

from .environment import Environment
from .stmt import Function


class LoxCallable(ABC):
    @abstractmethod
    def call(self, interpreter: 'Interpreter', arguments: List[Any]) -> Any:
        pass

    @property
    @abstractmethod
    def arity(self) -> int:
        pass


class LoxFunction(LoxCallable):
    def __init__(self, declaration: Function, closure: Environment, is_initializer: bool = False):
        self.declaration = declaration
        self.closure = closure
        self.is_initializer = is_initializer

    def call(self, interpreter: 'Interpreter', arguments: List[Any]) -> Any:
        # Create a new environment for the function call
        environment = Environment(self.closure)
        
        # Bind parameters to arguments
        for i, param in enumerate(self.declaration.params):
            environment.define(param.lexeme, arguments[i])
        
        # Execute the function body in the new environment
        try:
            interpreter.execute_block(self.declaration.body, environment)
        except ReturnException as return_value:
            # Handle return statement
            if self.is_initializer:
                return self.closure.get_at(0, "this")
            return return_value.value
        
        # Handle constructors
        if self.is_initializer:
            return self.closure.get_at(0, "this")
        
        # Default return value for functions without a return statement
        return None

    @property
    def arity(self) -> int:
        return len(self.declaration.params)
    
    def bind(self, instance: 'LoxInstance') -> 'LoxFunction':
        environment = Environment(self.closure)
        environment.define("this", instance)
        return LoxFunction(self.declaration, environment, self.is_initializer)


class ReturnException(Exception):
    def __init__(self, value: Any):
        super().__init__()
        self.value = value
