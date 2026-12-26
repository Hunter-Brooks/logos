"""Abstract geometric inscription grammar.

GlyphKind names semantic roles, not final drawn shapes.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from .lexicon import PROVISIONAL_LEXICON


class GlyphKind(Enum):
    BOUNDARY = "boundary"
    SEQUENCE = "sequence"
    BINDING = "binding"
    OBSERVATION = "observation"
    REFERENCE = "reference"
    FLOW = "flow"
    CALIBRATION = "calibration"
    INTENT = "intent"
    PERSISTENCE = "persistence"
    CONDITION = "condition"
    GUARD = "guard"
    RELEASE = "release"
    VALUE = "value"
    PATH = "path"
    OUTPUT = "output"


class EdgeKind(Enum):
    CONTAINS = "contains"
    PRECEDES = "precedes"
    READS = "reads"
    WRITES = "writes"
    FEEDS = "feeds"
    CONSTRAINS = "constrains"
    REPEATS = "repeats"
    REFERENCES = "references"
    PUBLISHES = "publishes"


@dataclass(frozen=True, slots=True)
class GlyphNode:
    glyph_id: str
    kind: GlyphKind
    label: str = ""
    erased: bool = False


@dataclass(frozen=True, slots=True)
class GlyphEdge:
    source: str
    target: str
    kind: EdgeKind
    ambiguous: bool = False


@dataclass(frozen=True, slots=True)
class Inscription:
    inscription_id: str
    version: str
    nodes: tuple[GlyphNode, ...]
    edges: tuple[GlyphEdge, ...]
    status: str

    def __post_init__(self) -> None:
        if self.status not in {
            "complete",
            "partial",
            "corrupt",
            "obsolete",
        }:
            raise ValueError(f"unknown inscription status {self.status!r}")


_OPERATION_GLYPHS = {
    "LET": GlyphKind.BINDING,
    "DELIMIT": GlyphKind.BOUNDARY,
    "WITNESS": GlyphKind.OBSERVATION,
    "RECALL": GlyphKind.REFERENCE,
    "INSPECT": GlyphKind.OUTPUT,
    "CHANNEL": GlyphKind.FLOW,
    "ATTUNE": GlyphKind.CALIBRATION,
    "RECONCILE": GlyphKind.INTENT,
    "SUSTAIN": GlyphKind.PERSISTENCE,
    "WHEN": GlyphKind.CONDITION,
    "WITH": GlyphKind.GUARD,
    "RELEASE": GlyphKind.RELEASE,
}


def operation_glyph(operation: str) -> GlyphKind:
    try:
        return _OPERATION_GLYPHS[operation]
    except KeyError as exc:
        raise ValueError(f"unknown operation {operation!r}") from exc


def validate_inscription(inscription: Inscription) -> tuple[str, ...]:
    errors: list[str] = []
    ids = [node.glyph_id for node in inscription.nodes]
    if len(ids) != len(set(ids)):
        errors.append("glyph IDs must be unique")
    known = set(ids)
    for edge in inscription.edges:
        if edge.source not in known or edge.target not in known:
            errors.append(f"edge references unknown glyph: {edge.source}->{edge.target}")
    if inscription.status == "complete":
        if any(node.erased for node in inscription.nodes):
            errors.append("complete inscription contains erased glyph")
        if any(edge.ambiguous for edge in inscription.edges):
            errors.append("complete inscription contains ambiguous edge")
    if inscription.status == "obsolete":
        if inscription.version == "v1":
            errors.append("obsolete corpus must use a pre-v1 or withdrawn version")
    required_lexemes = {entry.source for entry in PROVISIONAL_LEXICON}
    for operation in _OPERATION_GLYPHS:
        if operation not in required_lexemes:
            errors.append(f"operation lacks provisional lexeme: {operation}")
    return tuple(errors)
