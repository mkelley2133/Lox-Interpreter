from typing import Dict, List, Optional, TYPE_CHECKING

from .expr import (
    Expr,
    Variable,
    Assign,
    This,
    Super,
    Get,
    Set as SetExpr,
    ExprVisitor,
)
from .stmt import Stmt, Function, Class, Var, StmtVisitor
from .token_type import Token, TokenType
from .error_reporter import ErrorReporter
if TYPE_CHECKING:
    from .interpreter import Interpreter


class FunctionType:
    NONE = "NONE"
    FUNCTION = "FUNCTION"
    INITIALIZER = "INITIALIZER"
    METHOD = "METHOD"


class ClassType:
    NONE = "NONE"
    CLASS = "CLASS"
    SUBCLASS = "SUBCLASS"


class Resolver(ExprVisitor, StmtVisitor):
    def __init__(self, error_reporter: ErrorReporter, interpreter: 'Interpreter'):
        self.scopes: List[Dict[str, bool]] = []
        self.current_function = FunctionType.NONE
        self.current_class = ClassType.NONE
        self.error_reporter = error_reporter
        self.interpreter = interpreter

    def resolve(self, statements: List[Stmt]) -> None:
        for statement in statements:
            self.resolve_statement(statement)

    def resolve_statement(self, stmt: Stmt) -> None:
        stmt.accept(self)

    def resolve_expression(self, expr: Expr) -> None:
        expr.accept(self)

    def resolve_local(self, expr: Expr, name: Token) -> None:
        for i in range(len(self.scopes) - 1, -1, -1):
            if name.lexeme in self.scopes[i]:
                # Record distance from current scope for interpreter lookups
                distance = len(self.scopes) - 1 - i
                self.interpreter.resolve(expr, distance)
                return

    def resolve_function(self, function: Function, function_type: str) -> None:
        enclosing_function = self.current_function
        self.current_function = function_type

        self.begin_scope()
        for param in function.params:
            self.declare(param)
            self.define(param)
        
        self.resolve(function.body)
        self.end_scope()
        
        self.current_function = enclosing_function

    def begin_scope(self) -> None:
        self.scopes.append({})

    def end_scope(self) -> None:
        self.scopes.pop()

    def declare(self, name: Token) -> None:
        if not self.scopes:
            return
            
        if name.lexeme in self.scopes[-1]:
            self.error_reporter.error(
                name, "Already a variable with this name in this scope."
            )
        
        self.scopes[-1][name.lexeme] = False

    def define(self, name: Token) -> None:
        if not self.scopes:
            return
        self.scopes[-1][name.lexeme] = True

    # Statement visitor methods
    def visit_block_stmt(self, stmt: 'Block') -> None:
        self.begin_scope()
        self.resolve(stmt.statements)
        self.end_scope()

    def visit_class_stmt(self, stmt: 'Class') -> None:
        enclosing_class = self.current_class
        self.current_class = ClassType.CLASS
        
        self.declare(stmt.name)
        self.define(stmt.name)
        
        if stmt.superclass is not None:
            if stmt.name.lexeme == stmt.superclass.name.lexeme:
                self.error_reporter.error(
                    stmt.superclass.name, "A class can't inherit from itself."
                )
            
            self.current_class = ClassType.SUBCLASS
            self.resolve_expression(stmt.superclass)
            
            self.begin_scope()
            self.scopes[-1]["super"] = True
        
        self.begin_scope()
        self.scopes[-1]["this"] = True
        
        for method in stmt.methods:
            declaration = FunctionType.METHOD
            if method.name.lexeme == "init":
                declaration = FunctionType.INITIALIZER
            self.resolve_function(method, declaration)
        
        self.end_scope()
        
        if stmt.superclass is not None:
            self.end_scope()
        
        self.current_class = enclosing_class

    def visit_expression_stmt(self, stmt: 'Expression') -> None:
        self.resolve_expression(stmt.expression)

    def visit_function_stmt(self, stmt: 'Function') -> None:
        self.declare(stmt.name)
        self.define(stmt.name)
        self.resolve_function(stmt, FunctionType.FUNCTION)

    def visit_if_stmt(self, stmt: 'If') -> None:
        self.resolve_expression(stmt.condition)
        self.resolve_statement(stmt.then_branch)
        if stmt.else_branch is not None:
            self.resolve_statement(stmt.else_branch)

    def visit_print_stmt(self, stmt: 'Print') -> None:
        self.resolve_expression(stmt.expression)

    def visit_return_stmt(self, stmt: 'Return') -> None:
        if self.current_function == FunctionType.NONE:
            self.error_reporter.error(
                stmt.keyword, "Can't return from top-level code."
            )
        
        if stmt.value is not None:
            if self.current_function == FunctionType.INITIALIZER:
                self.error_reporter.error(
                    stmt.keyword, "Can't return a value from an initializer."
                )
            self.resolve_expression(stmt.value)

    def visit_var_stmt(self, stmt: 'Var') -> None:
        self.declare(stmt.name)
        if stmt.initializer is not None:
            self.resolve_expression(stmt.initializer)
        self.define(stmt.name)

    def visit_while_stmt(self, stmt: 'While') -> None:
        self.resolve_expression(stmt.condition)
        self.resolve_statement(stmt.body)

    # Expression visitor methods
    def visit_assign_expr(self, expr: Assign) -> None:
        self.resolve_expression(expr.value)
        self.resolve_local(expr, expr.name)

    def visit_binary_expr(self, expr: 'Binary') -> None:
        self.resolve_expression(expr.left)
        self.resolve_expression(expr.right)

    def visit_call_expr(self, expr: 'Call') -> None:
        self.resolve_expression(expr.callee)
        for argument in expr.arguments:
            self.resolve_expression(argument)

    def visit_get_expr(self, expr: Get) -> None:
        self.resolve_expression(expr.obj)

    def visit_grouping_expr(self, expr: 'Grouping') -> None:
        self.resolve_expression(expr.expression)

    def visit_literal_expr(self, expr: 'Literal') -> None:
        pass

    def visit_logical_expr(self, expr: 'Logical') -> None:
        self.resolve_expression(expr.left)
        self.resolve_expression(expr.right)

    def visit_set_expr(self, expr: SetExpr) -> None:
        self.resolve_expression(expr.value)
        self.resolve_expression(expr.obj)

    def visit_super_expr(self, expr: Super) -> None:
        if self.current_class == ClassType.NONE:
            self.error_reporter.error(
                expr.keyword, "Can't use 'super' outside of a class."
            )
        elif self.current_class != ClassType.SUBCLASS:
            self.error_reporter.error(
                expr.keyword, "Can't use 'super' in a class with no superclass."
            )
        
        self.resolve_local(expr, expr.keyword)

    def visit_this_expr(self, expr: This) -> None:
        if self.current_class == ClassType.NONE:
            self.error_reporter.error(
                expr.keyword, "Can't use 'this' outside of a class."
            )
            return
        
        self.resolve_local(expr, expr.keyword)

    def visit_unary_expr(self, expr: 'Unary') -> None:
        self.resolve_expression(expr.right)

    def visit_variable_expr(self, expr: Variable) -> None:
        if self.scopes and self.scopes[-1].get(expr.name.lexeme) is False:
            self.error_reporter.error(
                expr.name, "Can't read local variable in its own initializer."
            )
        
        self.resolve_local(expr, expr.name)
