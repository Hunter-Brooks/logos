"""Provisional in-world language design tools.

This package describes fictional media only. The executable English scaffold is
unchanged.
"""

from .geometry import (
    EdgeKind,
    GlyphEdge,
    GlyphKind,
    GlyphNode,
    Inscription,
    operation_glyph,
    validate_inscription,
)
from .lexicon import (
    Lexeme,
    PHONEMES,
    PROVISIONAL_LEXICON,
    phonetic_word,
    romanize_statement,
)

__all__ = [
    "EdgeKind",
    "GlyphEdge",
    "GlyphKind",
    "GlyphNode",
    "Inscription",
    "Lexeme",
    "PHONEMES",
    "PROVISIONAL_LEXICON",
    "phonetic_word",
    "romanize_statement",
    "validate_inscription",
    "operation_glyph",
]
