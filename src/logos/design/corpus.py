"""Executable Phase 6 design corpus."""

from __future__ import annotations

from .geometry import (
    EdgeKind,
    GlyphEdge,
    GlyphKind,
    GlyphNode,
    Inscription,
)

CORPUS = (
    Inscription(
        "complete-restore",
        "v1",
        (
            GlyphNode("root", GlyphKind.SEQUENCE),
            GlyphNode("reference", GlyphKind.REFERENCE, "epoch.714"),
            GlyphNode("observe", GlyphKind.OBSERVATION, "pressure"),
            GlyphNode("intent", GlyphKind.INTENT, "pressure"),
            GlyphNode("output", GlyphKind.OUTPUT),
        ),
        (
            GlyphEdge("root", "reference", EdgeKind.CONTAINS),
            GlyphEdge("root", "observe", EdgeKind.CONTAINS),
            GlyphEdge("reference", "intent", EdgeKind.FEEDS),
            GlyphEdge("observe", "intent", EdgeKind.FEEDS),
            GlyphEdge("intent", "output", EdgeKind.PUBLISHES),
            GlyphEdge("reference", "observe", EdgeKind.PRECEDES),
            GlyphEdge("observe", "intent", EdgeKind.PRECEDES),
        ),
        "complete",
    ),
    Inscription(
        "partial-ward",
        "v1",
        (
            GlyphNode("guard", GlyphKind.GUARD, "integrity"),
            GlyphNode("persist", GlyphKind.PERSISTENCE, "2 tick"),
            GlyphNode("missing-action", GlyphKind.INTENT, erased=True),
        ),
        (
            GlyphEdge("guard", "persist", EdgeKind.CONSTRAINS),
            GlyphEdge("persist", "missing-action", EdgeKind.CONTAINS, ambiguous=True),
        ),
        "partial",
    ),
    Inscription(
        "corrupt-reconcile",
        "v1",
        (
            GlyphNode("observe", GlyphKind.OBSERVATION, "pressure"),
            GlyphNode("intent", GlyphKind.INTENT, "temperature", erased=True),
        ),
        (
            GlyphEdge("observe", "intent", EdgeKind.FEEDS, ambiguous=True),
            GlyphEdge("intent", "missing", EdgeKind.PUBLISHES),
        ),
        "corrupt",
    ),
    Inscription(
        "obsolete-flow",
        "pre-v1/draft-kinetic",
        (
            GlyphNode("old-flow", GlyphKind.FLOW, "legacy kinetic"),
            GlyphNode("old-boundary", GlyphKind.BOUNDARY, "domain"),
        ),
        (
            GlyphEdge("old-boundary", "old-flow", EdgeKind.CONTAINS),
        ),
        "obsolete",
    ),
)
