from typing import Any, Dict, List, Optional, Union

from .environment import Environment
from .error_reporter import ErrorReporter
from .runtime_error import RuntimeError
from .expr import (
    Expr,
    Assign,
    Binary,
    Call,
    Get,
    Grouping,
    Literal,
    Logical,
    Set as SetExpr,
    Super,
    This,
    Unary,
    Variable,
)
from .stmt import (
    Stmt,
    Block,
    Class,
    Expression,
    Function,
    If,
    Print,
    Return,
    Var,
    While,
)
from .lox_callable import LoxCallable, LoxFunction, ReturnException
from .lox_class import LoxClass, LoxInstance
from .token_type import Token, TokenType


from .expr import ExprVisitor
from .stmt import StmtVisitor

class Interpreter(ExprVisitor, StmtVisitor):
    def __init__(self, error_reporter: ErrorReporter):
        self.error_reporter = error_reporter
        self.globals = Environment()
        self.environment = self.globals
        self.locals: Dict[Expr, int] = {}
        
        # Define native functions
        class Clock(LoxCallable):
            @property
            def arity(self) -> int:
                return 0
            
            def call(self, interpreter: 'Interpreter', arguments: List[Any]) -> float:
                import time
                return time.time()
            
            def __str__(self) -> str:
                return "<native fn>"
        
        self.globals.define("clock", Clock())

    def interpret(self, statements: List[Stmt]) -> None:
        try:
            for statement in statements:
                self.execute(statement)
        except RuntimeError as error:
            self.error_reporter.runtime_error(error)

    def execute(self, stmt: Stmt) -> None:
        stmt.accept(self)

    def resolve(self, expr: Expr, depth: int) -> None:
        self.locals[expr] = depth

    def execute_block(self, statements: List[Stmt], environment: Environment) -> None:
        previous = self.environment
        try:
            self.environment = environment
            for statement in statements:
                self.execute(statement)
        finally:
            self.environment = previous

    # Expression visitor methods
    def visit_assign_expr(self, expr: Assign) -> Any:
        value = self.evaluate(expr.value)
        
        distance = self.locals.get(expr)
        if distance is not None:
            self.environment.assign_at(distance, expr.name, value)
        else:
            self.globals.assign(expr.name, value, self.error_reporter)
        
        return value

    def visit_binary_expr(self, expr: Binary) -> Any:
        left = self.evaluate(expr.left)
        right = self.evaluate(expr.right)

        operator_type = expr.operator.type
        
        if operator_type == TokenType.MINUS:
            self.check_number_operands(expr.operator, left, right)
            return float(left) - float(right)
        elif operator_type == TokenType.SLASH:
            self.check_number_operands(expr.operator, left, right)
            return float(left) / float(right)
        elif operator_type == TokenType.STAR:
            self.check_number_operands(expr.operator, left, right)
            return float(left) * float(right)
        elif operator_type == TokenType.PLUS:
            if isinstance(left, float) and isinstance(right, float):
                return left + right
            if isinstance(left, str) and isinstance(right, str):
                return left + right
            raise RuntimeError(
                expr.operator,
                "Operands must be two numbers or two strings."
            )
        elif operator_type == TokenType.GREATER:
            self.check_number_operands(expr.operator, left, right)
            return float(left) > float(right)
        elif operator_type == TokenType.GREATER_EQUAL:
            self.check_number_operands(expr.operator, left, right)
            return float(left) >= float(right)
        elif operator_type == TokenType.LESS:
            self.check_number_operands(expr.operator, left, right)
            return float(left) < float(right)
        elif operator_type == TokenType.LESS_EQUAL:
            self.check_number_operands(expr.operator, left, right)
            return float(left) <= float(right)
        elif operator_type == TokenType.BANG_EQUAL:
            return not self.is_equal(left, right)
        elif operator_type == TokenType.EQUAL_EQUAL:
            return self.is_equal(left, right)

        # Unreachable
        return None

    def visit_call_expr(self, expr: Call) -> Any:
        callee = self.evaluate(expr.callee)
        
        arguments = []
        for argument in expr.arguments:
            arguments.append(self.evaluate(argument))
        
        if not isinstance(callee, LoxCallable):
            raise RuntimeError(
                expr.paren,
                "Can only call functions and classes."
            )
        
        if len(arguments) != callee.arity:
            raise RuntimeError(
                expr.paren,
                f"Expected {callee.arity} arguments but got {len(arguments)}."
            )
        
        return callee.call(self, arguments)

    def visit_get_expr(self, expr: Get) -> Any:
        obj = self.evaluate(expr.obj)
        if isinstance(obj, LoxInstance):
            return obj.get(expr.name)
        
        raise RuntimeError(
            expr.name, "Only instances have properties."
        )

    def visit_grouping_expr(self, expr: Grouping) -> Any:
        return self.evaluate(expr.expression)

    def visit_literal_expr(self, expr: Literal) -> Any:
        return expr.value

    def visit_logical_expr(self, expr: Logical) -> Any:
        left = self.evaluate(expr.left)

        if expr.operator.type == TokenType.OR:
            if self.is_truthy(left):
                return left
        else:
            if not self.is_truthy(left):
                return left

        return self.evaluate(expr.right)

    def visit_set_expr(self, expr: SetExpr) -> Any:
        obj = self.evaluate(expr.obj)
        
        if not isinstance(obj, LoxInstance):
            raise RuntimeError(
                expr.name, "Only instances have fields."
            )
        
        value = self.evaluate(expr.value)
        obj.set_property(expr.name, value)
        return value

    def visit_super_expr(self, expr: Super) -> Any:
        distance = self.locals[expr]
        superclass = self.environment.get_at(distance, "super")
        obj = self.environment.get_at(distance - 1, "this")
        
        method = superclass.find_method(expr.method.lexeme)
        if method is None:
            raise RuntimeError(
                expr.method,
                f"Undefined property '{expr.method.lexeme}'."
            )
        
        return method.bind(obj)

    def visit_this_expr(self, expr: This) -> Any:
        return self.look_up_variable(expr.keyword, expr)

    def visit_unary_expr(self, expr: Unary) -> Any:
        right = self.evaluate(expr.right)

        if expr.operator.type == TokenType.MINUS:
            self.check_number_operand(expr.operator, right)
            return -float(right)
        elif expr.operator.type == TokenType.BANG:
            return not self.is_truthy(right)

        # Unreachable
        return None

    def visit_variable_expr(self, expr: Variable) -> Any:
        return self.look_up_variable(expr.name, expr)

    def look_up_variable(self, name: Token, expr: Expr) -> Any:
        distance = self.locals.get(expr)
        if distance is not None:
            return self.environment.get_at(distance, name.lexeme)
        else:
            return self.globals.get(name, self.error_reporter)

    # Statement visitor methods
    def visit_block_stmt(self, stmt: Block) -> None:
        self.execute_block(stmt.statements, Environment(self.environment))

    def visit_class_stmt(self, stmt: Class) -> None:
        superclass = None
        if stmt.superclass is not None:
            superclass = self.evaluate(stmt.superclass)
            if not isinstance(superclass, LoxClass):
                raise RuntimeError(
                    stmt.superclass.name,
                    "Superclass must be a class."
                )
        
        self.environment.define(stmt.name.lexeme, None)
        
        if stmt.superclass is not None:
            self.environment = Environment(self.environment)
            self.environment.define("super", superclass)
        
        methods = {}
        for method in stmt.methods:
            function = LoxFunction(
                method, self.environment, method.name.lexeme == "init"
            )
            methods[method.name.lexeme] = function
        
        klass = LoxClass(stmt.name.lexeme, superclass, methods, self.error_reporter)
        
        if superclass is not None:
            self.environment = self.environment.enclosing
        
        self.environment.assign(stmt.name, klass, self.error_reporter)

    def visit_expression_stmt(self, stmt: Expression) -> None:
        self.evaluate(stmt.expression)

    def visit_function_stmt(self, stmt: Function) -> None:
        function = LoxFunction(stmt, self.environment, False)
        self.environment.define(stmt.name.lexeme, function)

    def visit_if_stmt(self, stmt: If) -> None:
        if self.is_truthy(self.evaluate(stmt.condition)):
            self.execute(stmt.then_branch)
        elif stmt.else_branch is not None:
            self.execute(stmt.else_branch)

    def visit_print_stmt(self, stmt: Print) -> None:
        value = self.evaluate(stmt.expression)
        print(self.stringify(value))

    def visit_return_stmt(self, stmt: Return) -> None:
        value = None
        if stmt.value is not None:
            value = self.evaluate(stmt.value)
        
        raise ReturnException(value)

    def visit_var_stmt(self, stmt: Var) -> None:
        value = None
        if stmt.initializer is not None:
            value = self.evaluate(stmt.initializer)
        
        self.environment.define(stmt.name.lexeme, value)

    def visit_while_stmt(self, stmt: While) -> None:
        while self.is_truthy(self.evaluate(stmt.condition)):
            self.execute(stmt.body)

    # Helper methods
    def evaluate(self, expr: Expr) -> Any:
        return expr.accept(self)

    def is_truthy(self, obj: Any) -> bool:
        if obj is None:
            return False
        if isinstance(obj, bool):
            return bool(obj)
        return True

    def is_equal(self, a: Any, b: Any) -> bool:
        if a is None and b is None:
            return True
        if a is None:
            return False
        return a == b

    def check_number_operand(self, operator: Token, operand: Any) -> None:
        if isinstance(operand, float):
            return
        raise RuntimeError(
            operator, "Operand must be a number."
        )

    def check_number_operands(self, operator: Token, left: Any, right: Any) -> None:
        if isinstance(left, float) and isinstance(right, float):
            return
        raise RuntimeError(
            operator, "Operands must be numbers."
        )

    def stringify(self, obj: Any) -> str:
        if obj is None:
            return "nil"
        
        if isinstance(obj, float):
            text = str(obj)
            if text.endswith(".0"):
                text = text[:-2]
            return text
        
        return str(obj)
