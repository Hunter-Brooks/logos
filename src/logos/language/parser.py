"""Recursive-descent parser for the complete provisional v0.1 grammar."""

from __future__ import annotations

from . import ast
from .tokens import SourceSpan, Token, TokenKind
from ..diagnostics import Diagnostic, DiagnosticError

MAX_AST_NODES = 2000
MAX_NESTING = 32


class _Parser:
    def __init__(self, tokens: tuple[Token, ...]):
        self.tokens = tokens
        self.index = 0
        self.nodes = 0
        self.expression_depth = 0

    @property
    def current(self) -> Token:
        return self.tokens[self.index]

    def _error(self, message: str, token: Token | None = None) -> DiagnosticError:
        return DiagnosticError(
            [
                Diagnostic(
                    "E_PARSE", message, (token or self.current).span
                )
            ]
        )

    def _span(self, start: SourceSpan, end: SourceSpan | None = None) -> SourceSpan:
        end = end or self.current.span
        return SourceSpan(
            start.start_offset,
            end.end_offset,
            start.start_line,
            start.start_column,
            end.end_line,
            end.end_column,
        )

    def _node(self) -> None:
        self.nodes += 1
        if self.nodes > MAX_AST_NODES:
            raise DiagnosticError(
                [Diagnostic("E_LIMIT", f"AST exceeds {MAX_AST_NODES} nodes", self.current.span)]
            )

    def _accept(self, kind: TokenKind) -> Token | None:
        if self.current.kind is not kind:
            return None
        token = self.current
        self.index += 1
        return token

    def _expect(self, kind: TokenKind, description: str | None = None) -> Token:
        token = self._accept(kind)
        if token is None:
            expected = description or kind.name
            raise self._error(f"expected {expected}, found {self.current.text!r}")
        return token

    def program(self) -> ast.Program:
        start = self.current.span
        statements: list[ast.Statement] = []
        while self.current.kind is not TokenKind.EOF:
            statements.append(self.statement())
        self._node()
        return ast.Program(self._span(start, self.tokens[-2].span if len(self.tokens) > 1 else start), tuple(statements))

    def statement(self) -> ast.Statement:
        if self.current.kind is TokenKind.LET:
            return self.let()
        if self.current.kind is TokenKind.INSPECT:
            return self.inspect()
        if self.current.kind is TokenKind.CHANNEL:
            return self.channel()
        if self.current.kind is TokenKind.ATTUNE:
            return self.attune()
        if self.current.kind is TokenKind.RECONCILE:
            return self.reconcile()
        if self.current.kind is TokenKind.SUSTAIN:
            return self.sustain()
        if self.current.kind is TokenKind.RELEASE:
            return self.release()
        raise self._error(f"expected statement, found {self.current.text!r}")

    def let(self) -> ast.Let:
        start = self._expect(TokenKind.LET).span
        name = self._expect(TokenKind.IDENTIFIER, "binding identifier").text
        self._expect(TokenKind.EQUAL)
        value = self.value()
        end = self._expect(TokenKind.SEMICOLON).span
        self._node()
        return ast.Let(self._span(start, end), name, value)

    def value(self) -> ast.Expression:
        if self.current.kind is TokenKind.DELIMIT:
            start = self._expect(TokenKind.DELIMIT).span
            self._expect(TokenKind.LPAREN)
            path = self.path()
            end = self._expect(TokenKind.RPAREN).span
            self._node()
            return ast.Delimit(self._span(start, end), path)
        return self.expression()

    def inspect(self) -> ast.Inspect:
        start = self._expect(TokenKind.INSPECT).span
        value = self.expression()
        end = self._expect(TokenKind.SEMICOLON).span
        self._node()
        return ast.Inspect(self._span(start, end), value)

    def channel(self) -> ast.Channel:
        start = self._expect(TokenKind.CHANNEL).span
        value = self.expression()
        self._expect(TokenKind.TO)
        target = self.path()
        end = self._expect(TokenKind.SEMICOLON).span
        self._node()
        return ast.Channel(self._span(start, end), value, target)

    def attune(self) -> ast.Attune:
        start = self._expect(TokenKind.ATTUNE).span
        target = self.path()
        self._expect(TokenKind.TO)
        value = self.expression()
        end = self._expect(TokenKind.SEMICOLON).span
        self._node()
        return ast.Attune(self._span(start, end), target, value)

    def reconcile(self) -> ast.Reconcile:
        start = self._expect(TokenKind.RECONCILE).span
        target = self.path()
        self._expect(TokenKind.TO)
        value = self.expression()
        end = self._expect(TokenKind.SEMICOLON).span
        self._node()
        return ast.Reconcile(self._span(start, end), target, value)

    def release(self) -> ast.Release:
        start = self._expect(TokenKind.RELEASE).span
        name = self._expect(TokenKind.IDENTIFIER).text
        end = self._expect(TokenKind.SEMICOLON).span
        self._node()
        return ast.Release(self._span(start, end), name)

    def sustain(self) -> ast.Sustain:
        start = self._expect(TokenKind.SUSTAIN).span
        name = self._expect(TokenKind.IDENTIFIER).text
        self._expect(TokenKind.EVERY)
        every = self.tick_literal()
        self._expect(TokenKind.FOR)
        duration = self.tick_literal()
        self._expect(TokenKind.LBRACE)
        body: list[ast.Statement | ast.When] = []
        while self.current.kind is not TokenKind.RBRACE:
            if self.current.kind is TokenKind.EOF:
                raise self._error("unterminated SUSTAIN body")
            if self.current.kind is TokenKind.WHEN:
                body.append(self.when())
            else:
                item = self.statement()
                if isinstance(item, (ast.Sustain, ast.Release, ast.Let)):
                    raise self._error("SUSTAIN body permits actions and WHEN only", self.tokens[self.index - 1])
                body.append(item)
        self._expect(TokenKind.RBRACE)
        guard = None
        if self._accept(TokenKind.WITH):
            guard = self.condition()
        end = self._expect(TokenKind.SEMICOLON).span
        if not body:
            raise self._error(
                "SUSTAIN body cannot be empty", self.tokens[self.index - 1]
            )
        self._node()
        return ast.Sustain(self._span(start, end), name, every, duration, tuple(body), guard)

    def tick_literal(self) -> int:
        number = self._expect(TokenKind.NUMBER, "positive integer tick literal")
        if "." in number.text:
            raise self._error("tick literal must be an integer", number)
        unit = self._expect(TokenKind.UNIT, "'tick'")
        if unit.text != "tick":
            raise self._error("tick literal requires unit 'tick'", unit)
        value = int(number.text)
        if value <= 0:
            raise self._error("tick literal must be positive", number)
        return value

    def when(self) -> ast.When:
        start = self._expect(TokenKind.WHEN).span
        condition = self.condition()
        self._expect(TokenKind.LBRACE)
        actions: list[ast.Statement] = []
        while self.current.kind is not TokenKind.RBRACE:
            if self.current.kind is TokenKind.EOF:
                raise self._error("unterminated WHEN body")
            item = self.statement()
            if not isinstance(item, (ast.Channel, ast.Attune, ast.Reconcile, ast.Inspect)):
                raise self._error("WHEN body permits actions only")
            actions.append(item)
        end = self._expect(TokenKind.RBRACE).span
        if not actions:
            raise self._error("WHEN body cannot be empty")
        self._expect(TokenKind.SEMICOLON)
        self._node()
        return ast.When(self._span(start, end), condition, tuple(actions))

    def condition(self) -> ast.Condition:
        start = self.current.span
        comparisons = [self.comparison()]
        while self._accept(TokenKind.AND):
            comparisons.append(self.comparison())
        self._node()
        return ast.Condition(self._span(start, comparisons[-1].span), tuple(comparisons))

    def comparison(self) -> ast.Comparison:
        left = self.expression()
        operators = {
            TokenKind.EQUAL_EQUAL: "==",
            TokenKind.NOT_EQUAL: "!=",
            TokenKind.LESS: "<",
            TokenKind.LESS_EQUAL: "<=",
            TokenKind.GREATER: ">",
            TokenKind.GREATER_EQUAL: ">=",
        }
        token = self.current
        if token.kind not in operators:
            raise self._error("expected comparison operator")
        self.index += 1
        right = self.expression()
        self._node()
        return ast.Comparison(
            self._span(left.span, right.span), operators[token.kind], left, right
        )

    def expression(self) -> ast.Expression:
        return self.additive()

    def additive(self) -> ast.Expression:
        result = self.multiplicative()
        while self.current.kind in (TokenKind.PLUS, TokenKind.MINUS):
            operator = self.current.text
            self.index += 1
            right = self.multiplicative()
            self._node()
            result = ast.Binary(
                self._span(result.span, right.span), operator, result, right
            )
        return result

    def multiplicative(self) -> ast.Expression:
        result = self.unary()
        while self.current.kind in (TokenKind.STAR, TokenKind.SLASH):
            operator = self.current.text
            self.index += 1
            right = self.unary()
            self._node()
            result = ast.Binary(
                self._span(result.span, right.span), operator, result, right
            )
        return result

    def unary(self) -> ast.Expression:
        if self.current.kind is TokenKind.MINUS:
            self.expression_depth += 1
            self._check_expression_depth()
            token = self._expect(TokenKind.MINUS)
            operand = self.unary()
            self.expression_depth -= 1
            self._node()
            return ast.Unary(self._span(token.span, operand.span), operand)
        return self.atom()

    def atom(self) -> ast.Expression:
        token = self.current
        if self._accept(TokenKind.NUMBER):
            unit = self._accept(TokenKind.UNIT)
            self._node()
            return ast.Literal(
                self._span(token.span, unit.span if unit else token.span),
                token.text,
                unit.text if unit else None,
            )
        if self._accept(TokenKind.TRUE):
            self._node()
            return ast.BooleanLiteral(token.span, True)
        if self._accept(TokenKind.FALSE):
            self._node()
            return ast.BooleanLiteral(token.span, False)
        if self._accept(TokenKind.IDENTIFIER):
            self._node()
            return ast.Name(token.span, token.text)
        if self._accept(TokenKind.LPAREN):
            self.expression_depth += 1
            self._check_expression_depth()
            result = self.expression()
            self._expect(TokenKind.RPAREN)
            self.expression_depth -= 1
            return result
        if self._accept(TokenKind.WITNESS):
            start = token.span
            self._expect(TokenKind.LPAREN)
            path = self.path()
            end = self._expect(TokenKind.RPAREN).span
            self._node()
            return ast.Witness(self._span(start, end), path)
        if self._accept(TokenKind.RECALL):
            start = token.span
            self._expect(TokenKind.LPAREN)
            epoch = self.path()
            self._expect(TokenKind.COMMA)
            path = self.path()
            end = self._expect(TokenKind.RPAREN).span
            self._node()
            return ast.Recall(self._span(start, end), epoch, path)
        raise self._error(f"expected expression, found {token.text!r}", token)

    def path(self) -> ast.Path:
        first = self._expect(TokenKind.IDENTIFIER, "path identifier")
        segments = [first.text]
        while self._accept(TokenKind.DOT):
            segment = self.current
            if segment.kind not in (TokenKind.IDENTIFIER, TokenKind.NUMBER):
                raise self._error("path segment must be an identifier or digits")
            if segment.kind is TokenKind.NUMBER and "." in segment.text:
                raise self._error("path segment cannot be a decimal", segment)
            self.index += 1
            segments.append(segment.text)
        self._node()
        return ast.Path(self._span(first.span, self.tokens[self.index - 1].span), tuple(segments))

    def _check_expression_depth(self) -> None:
        if self.expression_depth > MAX_NESTING:
            raise DiagnosticError(
                [Diagnostic("E_LIMIT", f"expression nesting exceeds {MAX_NESTING}", self.current.span)]
            )


def parse(tokens: tuple[Token, ...]) -> ast.Program:
    if not tokens or tokens[-1].kind is not TokenKind.EOF:
        raise ValueError("parser requires tokens ending in EOF")
    parser = _Parser(tokens)
    program = parser.program()
    if parser.current.kind is not TokenKind.EOF:
        raise parser._error("trailing input")
    return program
