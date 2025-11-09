from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, List, Optional

from .expr import Expr
from .token_type import Token


class Stmt(ABC):
    @abstractmethod
    def accept(self, visitor: 'StmtVisitor'):
        pass


class StmtVisitor(ABC):
    @abstractmethod
    def visit_block_stmt(self, stmt: 'Block'):
        pass

    @abstractmethod
    def visit_class_stmt(self, stmt: 'Class'):
        pass

    @abstractmethod
    def visit_expression_stmt(self, stmt: 'Expression'):
        pass

    @abstractmethod
    def visit_function_stmt(self, stmt: 'Function'):
        pass

    @abstractmethod
    def visit_if_stmt(self, stmt: 'If'):
        pass

    @abstractmethod
    def visit_print_stmt(self, stmt: 'Print'):
        pass

    @abstractmethod
    def visit_return_stmt(self, stmt: 'Return'):
        pass

    @abstractmethod
    def visit_var_stmt(self, stmt: 'Var'):
        pass

    @abstractmethod
    def visit_while_stmt(self, stmt: 'While'):
        pass


@dataclass
class Block(Stmt):
    statements: list[Stmt]

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_block_stmt(self)


@dataclass
class Class(Stmt):
    name: Token
    superclass: Optional[Expr]  # Variable expr for the superclass
    methods: list['Function']

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_class_stmt(self)


@dataclass
class Expression(Stmt):
    expression: Expr

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_expression_stmt(self)


@dataclass
class Function(Stmt):
    name: Token
    params: list[Token]
    body: list[Stmt]

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_function_stmt(self)


@dataclass
class If(Stmt):
    condition: Expr
    then_branch: Stmt
    else_branch: Optional[Stmt]

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_if_stmt(self)


@dataclass
class Print(Stmt):
    expression: Expr

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_print_stmt(self)


@dataclass
class Return(Stmt):
    keyword: Token
    value: Optional[Expr]

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_return_stmt(self)


@dataclass
class Var(Stmt):
    name: Token
    initializer: Optional[Expr]

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_var_stmt(self)


@dataclass
class While(Stmt):
    condition: Expr
    body: Stmt

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_while_stmt(self)
