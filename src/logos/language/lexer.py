"""Lexer for the provisional textual LOGOS grammar."""

from __future__ import annotations

from .tokens import KEYWORDS, UNITS, SourceSpan, Token, TokenKind
from ..diagnostics import Diagnostic, DiagnosticError

MAX_SOURCE_BYTES = 64 * 1024

_DOUBLE = {
    ">=": TokenKind.GREATER_EQUAL,
    "<=": TokenKind.LESS_EQUAL,
    "==": TokenKind.EQUAL_EQUAL,
    "!=": TokenKind.NOT_EQUAL,
}
_SINGLE = {
    "+": TokenKind.PLUS,
    "-": TokenKind.MINUS,
    "*": TokenKind.STAR,
    "/": TokenKind.SLASH,
    "=": TokenKind.EQUAL,
    "<": TokenKind.LESS,
    ">": TokenKind.GREATER,
    "(": TokenKind.LPAREN,
    ")": TokenKind.RPAREN,
    "{": TokenKind.LBRACE,
    "}": TokenKind.RBRACE,
    ".": TokenKind.DOT,
    ",": TokenKind.COMMA,
    ";": TokenKind.SEMICOLON,
}


def tokenize(source: str) -> tuple[Token, ...]:
    if not isinstance(source, str):
        raise TypeError("source must be str")
    if len(source.encode("utf-8")) > MAX_SOURCE_BYTES:
        raise DiagnosticError(
            [Diagnostic("E_LIMIT", f"source exceeds {MAX_SOURCE_BYTES} bytes")]
        )

    tokens: list[Token] = []
    index = 0
    line = 1
    column = 1

    def span(start: int, start_line: int, start_column: int) -> SourceSpan:
        return SourceSpan(
            start, index, start_line, start_column, line, column
        )

    while index < len(source):
        char = source[index]
        if char in " \t\r\n":
            if char == "\r":
                index += 1
                if index < len(source) and source[index] == "\n":
                    index += 1
                line += 1
                column = 1
            elif char == "\n":
                index += 1
                line += 1
                column = 1
            else:
                index += 1
                column += 1
            continue
        if char == "#":
            while index < len(source) and source[index] not in "\r\n":
                index += 1
                column += 1
            continue

        start, start_line, start_column = index, line, column
        pair = source[index : index + 2]
        if pair in _DOUBLE:
            index += 2
            column += 2
            tokens.append(
                Token(_DOUBLE[pair], pair, span(start, start_line, start_column))
            )
            continue
        if char in _SINGLE:
            index += 1
            column += 1
            tokens.append(
                Token(_SINGLE[char], char, span(start, start_line, start_column))
            )
            continue

        if char.isdigit() and char.isascii():
            while index < len(source) and source[index].isdigit() and source[index].isascii():
                index += 1
                column += 1
            if (
                index + 1 < len(source)
                and source[index] == "."
                and source[index + 1].isdigit()
                and source[index + 1].isascii()
            ):
                index += 2
                column += 2
                while index < len(source) and source[index].isdigit() and source[index].isascii():
                    index += 1
                    column += 1
            text = source[start:index]
            tokens.append(
                Token(TokenKind.NUMBER, text, span(start, start_line, start_column))
            )
            continue

        if char.isalpha() and char.isascii():
            while index < len(source) and (
                source[index].isalnum() and source[index].isascii()
                or source[index] == "_"
            ):
                index += 1
                column += 1
            text = source[start:index]
            unit = next(
                (
                    candidate
                    for candidate in sorted(UNITS, key=len, reverse=True)
                    if candidate == text
                ),
                None,
            )
            if (
                text in {"EU", "WU", "GU"}
                and source[index:].startswith("/tick")
            ):
                index += 5
                column += 5
                text = f"{text}/tick"
                tokens.append(
                    Token(TokenKind.UNIT, text, span(start, start_line, start_column))
                )
            elif text in KEYWORDS:
                tokens.append(
                    Token(KEYWORDS[text], text, span(start, start_line, start_column))
                )
            elif unit is not None:
                tokens.append(
                    Token(TokenKind.UNIT, unit, span(start, start_line, start_column))
                )
            elif text[0].islower():
                tokens.append(
                    Token(
                        TokenKind.IDENTIFIER,
                        text,
                        span(start, start_line, start_column),
                    )
                )
            else:
                location = span(start, start_line, start_column)
                raise DiagnosticError(
                    [Diagnostic("E_LEX", f"invalid uppercase identifier {text!r}", location)]
                )
            continue

        location = span(start + 1, start_line, start_column + 1)
        raise DiagnosticError(
            [Diagnostic("E_LEX", f"illegal character {char!r}", location)]
        )

    eof_span = SourceSpan(index, index, line, column, line, column)
    return tuple((*tokens, Token(TokenKind.EOF, "", eof_span)))
