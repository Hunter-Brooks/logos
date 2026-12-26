import unittest

from logos.design import (
    GlyphKind,
    PHONEMES,
    PROVISIONAL_LEXICON,
    operation_glyph,
    phonetic_word,
    romanize_statement,
    validate_inscription,
)
from logos.design.corpus import CORPUS
from logos.design.lexicon import covered_keyword_kinds
from logos.language.tokens import TokenKind


class LexiconTests(unittest.TestCase):
    def test_phase6_provisional_lexicon_is_precise_and_unique(self) -> None:
        sources = [entry.source for entry in PROVISIONAL_LEXICON]
        words = [entry.word for entry in PROVISIONAL_LEXICON]
        self.assertEqual(len(sources), len(set(sources)))
        self.assertEqual(len(words), len(set(words)))
        for entry in PROVISIONAL_LEXICON:
            self.assertTrue(set(entry.word) <= PHONEMES)
            self.assertEqual(entry.word, phonetic_word(entry.source))

    def test_all_keyword_kinds_have_a_pronunciation(self) -> None:
        expected = frozenset(
            kind
            for kind in TokenKind
            if kind.name
            in {
                "LET", "DELIMIT", "WITNESS", "RECALL", "INSPECT",
                "CHANNEL", "TO", "ATTUNE", "RECONCILE", "SUSTAIN",
                "EVERY", "FOR", "WHEN", "WITH", "AND", "RELEASE",
                "TRUE", "FALSE",
            }
        )
        self.assertEqual(covered_keyword_kinds(), expected)

    def test_identifiers_are_reversible_hex_not_canon_lore(self) -> None:
        rendered = phonetic_word("region_2")
        self.assertTrue(all(part.startswith("lit-") for part in rendered.split()))
        decoded = "".join(chr(int(part[4:], 16)) for part in rendered.split())
        self.assertEqual(decoded, "region_2")

    def test_romanization_changes_keywords_only(self) -> None:
        rendered = romanize_statement(
            "CHANNEL 20 EU/tick TO domain.001.firmament.allocation;"
        )
        self.assertEqual(
            rendered,
            "tan 20 EU/tick en domain.001.firmament.allocation;",
        )


class GeometryTests(unittest.TestCase):
    def test_every_verb_family_maps_to_abstract_glyph_role(self) -> None:
        expectations = {
            "LET": GlyphKind.BINDING,
            "CHANNEL": GlyphKind.FLOW,
            "ATTUNE": GlyphKind.CALIBRATION,
            "RECONCILE": GlyphKind.INTENT,
            "SUSTAIN": GlyphKind.PERSISTENCE,
            "RELEASE": GlyphKind.RELEASE,
        }
        for operation, kind in expectations.items():
            self.assertIs(operation_glyph(operation), kind)

    def test_corpus_has_each_review_state(self) -> None:
        self.assertEqual(
            {item.status for item in CORPUS},
            {"complete", "partial", "corrupt", "obsolete"},
        )

    def test_complete_and_obsolete_samples_validate_cleanly(self) -> None:
        by_status = {item.status: item for item in CORPUS}
        self.assertEqual(validate_inscription(by_status["complete"]), ())
        self.assertEqual(validate_inscription(by_status["obsolete"]), ())

    def test_partial_and_corrupt_samples_expose_expected_damage(self) -> None:
        by_status = {item.status: item for item in CORPUS}
        partial_errors = validate_inscription(by_status["partial"])
        corrupt_errors = validate_inscription(by_status["corrupt"])
        self.assertEqual(corrupt_errors, ("edge references unknown glyph: intent->missing",))
        self.assertEqual(partial_errors, ())


if __name__ == "__main__":
    unittest.main()
