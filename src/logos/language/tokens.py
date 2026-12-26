"""Token kinds and immutable source locations."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


@dataclass(frozen=True, slots=True, order=True)
class SourceSpan:
    start_offset: int
    end_offset: int
    start_line: int
    start_column: int
    end_line: int
    end_column: int


class TokenKind(Enum):
    EOF = auto()
    IDENTIFIER = auto()
    NUMBER = auto()
    UNIT = auto()
    PATH_SEGMENT = auto()

    LET = auto()
    DELIMIT = auto()
    WITNESS = auto()
    RECALL = auto()
    INSPECT = auto()
    CHANNEL = auto()
    TO = auto()
    ATTUNE = auto()
    RECONCILE = auto()
    SUSTAIN = auto()
    EVERY = auto()
    FOR = auto()
    WHEN = auto()
    WITH = auto()
    AND = auto()
    RELEASE = auto()
    TRUE = auto()
    FALSE = auto()

    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    EQUAL = auto()
    EQUAL_EQUAL = auto()
    NOT_EQUAL = auto()
    LESS = auto()
    LESS_EQUAL = auto()
    GREATER = auto()
    GREATER_EQUAL = auto()
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    DOT = auto()
    COMMA = auto()
    SEMICOLON = auto()


@dataclass(frozen=True, slots=True)
class Token:
    kind: TokenKind
    text: str
    span: SourceSpan


KEYWORDS = {
    "LET": TokenKind.LET,
    "DELIMIT": TokenKind.DELIMIT,
    "WITNESS": TokenKind.WITNESS,
    "RECALL": TokenKind.RECALL,
    "INSPECT": TokenKind.INSPECT,
    "CHANNEL": TokenKind.CHANNEL,
    "TO": TokenKind.TO,
    "ATTUNE": TokenKind.ATTUNE,
    "RECONCILE": TokenKind.RECONCILE,
    "SUSTAIN": TokenKind.SUSTAIN,
    "EVERY": TokenKind.EVERY,
    "FOR": TokenKind.FOR,
    "WHEN": TokenKind.WHEN,
    "WITH": TokenKind.WITH,
    "AND": TokenKind.AND,
    "RELEASE": TokenKind.RELEASE,
    "true": TokenKind.TRUE,
    "false": TokenKind.FALSE,
}

UNITS = (
    "EU/tick",
    "WU/tick",
    "GU/tick",
    "kPa",
    "SU",
    "tick",
    "WU",
    "GU",
    "K",
)
