"""Reviewable provisional phonology and lexical mapping."""

from __future__ import annotations

from dataclasses import dataclass
import re

from ..language.tokens import KEYWORDS, TokenKind

PHONEMES = frozenset("aeioukqtpdgnmsrlvhz")


@dataclass(frozen=True, slots=True)
class Lexeme:
    source: str
    word: str
    role: str
    notes: str

    def __post_init__(self) -> None:
        if not self.word or not set(self.word) <= PHONEMES:
            raise ValueError(f"invalid provisional phonetic word: {self.word!r}")
        if "-" in self.word or self.word != self.word.lower():
            raise ValueError("phonetic words must be lowercase")


PROVISIONAL_LEXICON = (
    Lexeme("LET", "tek", "binding", "fix an immutable local binding"),
    Lexeme("DELIMIT", "dor", "domain", "establish a local boundary"),
    Lexeme("WITNESS", "kel", "observation", "read current modeled state"),
    Lexeme("RECALL", "kar", "reference", "recover immutable archived state"),
    Lexeme("INSPECT", "sek", "output", "publish a typed observation"),
    Lexeme("CHANNEL", "tan", "flow", "route bounded available energy"),
    Lexeme("TO", "en", "direction", "terminate a directed request"),
    Lexeme("ATTUNE", "var", "calibration", "adjust synchronization"),
    Lexeme("RECONCILE", "nok", "intent", "seek a modeled state target"),
    Lexeme("SUSTAIN", "ven", "persistence", "repeat a bounded expression"),
    Lexeme("EVERY", "tir", "period", "schedule an interval"),
    Lexeme("FOR", "dem", "duration", "bound total persistence"),
    Lexeme("WHEN", "rak", "condition", "admit conditionally"),
    Lexeme("WITH", "tok", "guard", "attach a projected constraint"),
    Lexeme("AND", "es", "conjunction", "combine conditions"),
    Lexeme("RELEASE", "met", "termination", "end without reversal"),
    Lexeme("true", "tha", "boolean", "affirmed value"),
    Lexeme("false", "nuz", "boolean", "negated value"),
)

_WORDS = {entry.source: entry.word for entry in PROVISIONAL_LEXICON}
_SOURCE_KINDS = {source: kind for source, kind in KEYWORDS.items()}


def _identifier_word(identifier: str) -> str:
    """Provide a reversible, deliberately noncanonical identifier spelling."""
    return " ".join(f"lit-{ord(char):02x}" for char in identifier)


def phonetic_word(source: str) -> str:
    word = _WORDS.get(source)
    if word is not None:
        return word
    if re.fullmatch(r"[a-z][a-z0-9_]*", source):
        return _identifier_word(source)
    raise ValueError(f"no provisional phonetic form for {source!r}")


def romanize_statement(source: str) -> str:
    """Render a conservative keyword-only pronunciation guide."""
    pattern = "|".join(
        re.escape(word) for word in sorted(_WORDS, key=len, reverse=True)
    )
    return re.sub(
        rf"\b({pattern})\b",
        lambda match: phonetic_word(match.group(1)),
        source,
    )


def covered_keyword_kinds() -> frozenset[TokenKind]:
    return frozenset(_SOURCE_KINDS[source] for source in _WORDS)
