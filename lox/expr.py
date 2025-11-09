from abc import ABC, abstractmethod
from typing import Any, List, Optional
from dataclasses import dataclass
from .token_type import Token


class Expr(ABC):
    @abstractmethod
    def accept(self, visitor: 'ExprVisitor'):
        pass


class ExprVisitor(ABC):
    @abstractmethod
    def visit_assign_expr(self, expr: 'Assign'):
        pass

    @abstractmethod
    def visit_binary_expr(self, expr: 'Binary'):
        pass

    @abstractmethod
    def visit_call_expr(self, expr: 'Call'):
        pass

    @abstractmethod
    def visit_get_expr(self, expr: 'Get'):
        pass

    @abstractmethod
    def visit_grouping_expr(self, expr: 'Grouping'):
        pass

    @abstractmethod
    def visit_literal_expr(self, expr: 'Literal'):
        pass

    @abstractmethod
    def visit_logical_expr(self, expr: 'Logical'):
        pass

    @abstractmethod
    def visit_set_expr(self, expr: 'Set'):
        pass

    @abstractmethod
    def visit_super_expr(self, expr: 'Super'):
        pass

    @abstractmethod
    def visit_this_expr(self, expr: 'This'):
        pass

    @abstractmethod
    def visit_unary_expr(self, expr: 'Unary'):
        pass

    @abstractmethod
    def visit_variable_expr(self, expr: 'Variable'):
        pass


@dataclass
class Assign(Expr):
    def __init__(self, name: Token, value: Expr):
        self.name = name
        self.value = value

    def __eq__(self, other):
        return self is other

    def __hash__(self):
        # Use object identity so nodes can be used as keys in locals map
        return id(self)

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_assign_expr(self)


@dataclass
class Binary(Expr):
    left: Expr
    operator: Token
    right: Expr

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_binary_expr(self)


@dataclass
class Call(Expr):
    callee: Expr
    paren: Token
    arguments: List[Expr]

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_call_expr(self)


@dataclass
class Get(Expr):
    obj: Expr
    name: Token

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_get_expr(self)


@dataclass
class Grouping(Expr):
    expression: Expr

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_grouping_expr(self)


@dataclass
class Literal(Expr):
    value: Any

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_literal_expr(self)


@dataclass
class Logical(Expr):
    left: Expr
    operator: Token
    right: Expr

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_logical_expr(self)


@dataclass
class Set(Expr):
    obj: Expr
    name: Token
    value: Expr

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_set_expr(self)


@dataclass
class Super(Expr):
    keyword: Token
    method: Token

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_super_expr(self)

    # Ensure Super nodes are hashable by identity for resolver lookups
    def __eq__(self, other):
        return self is other

    def __hash__(self):
        return id(self)


@dataclass
class This(Expr):
    def __init__(self, keyword: Token):
        self.keyword = keyword

    def __eq__(self, other):
        if not isinstance(other, This):
            return False
        return self.keyword == other.keyword

    def __hash__(self):
        return hash(self.keyword)

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_this_expr(self)


@dataclass
class Unary(Expr):
    operator: Token
    right: Expr

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_unary_expr(self)


@dataclass
class Variable(Expr):
    def __eq__(self, other):
        return isinstance(other, Variable) and self.name == other.name

    def __hash__(self):
        return hash(self.name)
    name: Token

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_variable_expr(self)
