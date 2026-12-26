from decimal import Decimal
from pathlib import Path
import unittest

from logos import compile_and_execute, create_world
from logos.diagnostics import DiagnosticError
from logos.language import ast
from logos.language.checker import check
from logos.language.lexer import tokenize
from logos.language.parser import parse
from logos.language.tokens import TokenKind


ROOT = Path(__file__).resolve().parents[1]


class LexerTests(unittest.TestCase):
    def test_longest_match_comparators_units_paths_comments_and_eof(self) -> None:
        source = (
            "# heading\n"
            "INSPECT WITNESS(domain.001.firmament.pressure) >= 101 kPa;"
        )
        tokens = tokenize(source)
        self.assertEqual(tokens[-1].kind, TokenKind.EOF)
        self.assertEqual(
            [token.text for token in tokens if token.kind is TokenKind.GREATER_EQUAL],
            [">="],
        )
        self.assertIn("001", [token.text for token in tokens])
        self.assertIn("kPa", [token.text for token in tokens])
        self.assertEqual(tokens[0].span.start_line, 2)

    def test_eu_tick_is_one_unit_token(self) -> None:
        tokens = tokenize("CHANNEL 20 EU/tick TO domain.001.deep.allocation;")
        units = [token for token in tokens if token.kind is TokenKind.UNIT]
        self.assertEqual([unit.text for unit in units], ["EU/tick"])

    def test_numeric_path_segment_preserves_leading_zeros(self) -> None:
        tokens = tokenize("WITNESS(domain.001.deep.stress)")
        self.assertIn(
            "001",
            [token.text for token in tokens if token.kind is TokenKind.NUMBER],
        )

    def test_illegal_character_and_keyword_case_are_stable_errors(self) -> None:
        for source, text in (
            ("INSPECT @;", "illegal character"),
            ("INSPECT FOO;", "invalid uppercase identifier"),
        ):
            with self.subTest(source=source):
                with self.assertRaises(DiagnosticError) as caught:
                    tokenize(source)
                self.assertEqual(caught.exception.diagnostics[0].code, "E_LEX")
                self.assertIn(text, caught.exception.diagnostics[0].message)


class ParserTests(unittest.TestCase):
    def test_a06_golden_readonly_ast_and_typed_ir(self) -> None:
        source = (
            "LET region = DELIMIT(domain.001);\n"
            "INSPECT WITNESS(domain.001.firmament.pressure);"
        )
        syntax = parse(tokenize(source))
        lowered = check(syntax, create_world())

        self.assertIsInstance(syntax.statements[0], ast.Let)
        self.assertIsInstance(syntax.statements[0].value, ast.Delimit)
        self.assertIsInstance(syntax.statements[1], ast.Inspect)
        self.assertEqual(
            syntax.statements[1].span.start_line,
            2,
        )
        self.assertEqual(lowered.version, 1)
        self.assertEqual(
            [item.__class__.__name__ for item in lowered.instructions],
            ["Let", "Inspect"],
        )
        self.assertEqual(
            lowered.instructions[0].value.result_type.display(),
            "Domain",
        )
        self.assertEqual(
            lowered.instructions[1].value.result_type.unit,
            "kPa",
        )

    def test_precedence_and_left_associativity(self) -> None:
        syntax = parse(
            tokenize("INSPECT 20 + 6 * 2 / 4 - 1;")
        )
        lowered = check(syntax, create_world())
        result = compile_and_execute(
            "INSPECT 20 + 6 * 2 / 4 - 1;", create_world()
        )
        self.assertEqual(result.observations[0].value, Decimal("22.000000"))
        self.assertEqual(lowered.instructions[0].value.operator, "-")

    def test_parentheses_override_precedence(self) -> None:
        result = compile_and_execute("INSPECT (20 + 6) * 2;", create_world())
        self.assertEqual(result.observations[0].value, Decimal("52.000000"))

    def test_all_example_programs_parse_and_check_except_invalid_units(self) -> None:
        for path in sorted((ROOT / "examples").glob("*.logos")):
            with self.subTest(path=path.name):
                if path.name == "07_invalid_units.logos":
                    with self.assertRaises(DiagnosticError):
                        check(parse(tokenize(path.read_text())), create_world())
                else:
                    check(parse(tokenize(path.read_text())), create_world())

    def test_a07_missing_semicolon_invalid_token_and_mismatched_brace(self) -> None:
        cases = (
            ("INSPECT 1", "E_PARSE"),
            ("INSPECT @;", "E_LEX"),
            (
                "SUSTAIN demo EVERY 1 tick FOR 2 tick { INSPECT 1; ",
                "E_PARSE",
            ),
        )
        world = create_world()
        before = world.canonical_bytes()
        for source, code in cases:
            with self.subTest(source=source):
                result = compile_and_execute(source, world)
                self.assertFalse(result.success)
                self.assertEqual(result.diagnostics[0].code, code)
                self.assertEqual(world.canonical_bytes(), before)
                self.assertIsNotNone(result.diagnostics[0].span)

    def test_rejects_trailing_garbage_and_nonpositive_schedule(self) -> None:
        for source in ("INSPECT 1;;", "SUSTAIN x EVERY 0 tick FOR 1 tick { INSPECT 1; };"):
            with self.subTest(source=source):
                result = compile_and_execute(source, create_world())
                self.assertFalse(result.success)

    def test_expression_nesting_limit(self) -> None:
        source = "INSPECT " + "(" * 33 + "1" + ")" * 33 + ";"
        with self.assertRaises(DiagnosticError) as caught:
            parse(tokenize(source))
        self.assertEqual(caught.exception.diagnostics[0].code, "E_LIMIT")


class TypeCheckerTests(unittest.TestCase):
    def test_a08_dimension_mismatch_has_e_unit(self) -> None:
        result = compile_and_execute(
            "LET impossible = WITNESS(domain.001.firmament.pressure) + 1 SU;",
            create_world(),
        )
        self.assertFalse(result.success)
        self.assertEqual(result.diagnostics[0].code, "E_UNIT")

    def test_a08_unknown_path_and_duplicate_binding_are_names_errors(self) -> None:
        for source in (
            "INSPECT WITNESS(domain.001.firmament.missing);",
            "LET x = 1; LET x = 2;",
        ):
            with self.subTest(source=source):
                result = compile_and_execute(source, create_world())
                self.assertEqual(result.diagnostics[0].code, "E_NAME")

    def test_a08_division_by_zero_is_rejected_at_runtime(self) -> None:
        result = compile_and_execute("INSPECT 1 / 0;", create_world())
        self.assertFalse(result.success)
        self.assertEqual(result.diagnostics[0].code, "E_TYPE")
        self.assertIn("zero", result.diagnostics[0].message)

    def test_scalar_and_measure_arithmetic_rules(self) -> None:
        valid = compile_and_execute(
            "INSPECT 2 * WITNESS(domain.001.deep.stress);"
            "INSPECT WITNESS(domain.001.deep.stress) / 2;",
            create_world(),
        )
        self.assertTrue(valid.success)
        self.assertEqual(
            [item.value for item in valid.observations],
            [Decimal("60.000000"), Decimal("15.000000")],
        )
        invalid = (
            "INSPECT 1 kPa * 1 kPa;",
            "INSPECT 1 / 1 kPa;",
            "INSPECT true + 1;",
        )
        for source in invalid:
            with self.subTest(source=source):
                self.assertFalse(compile_and_execute(source, create_world()).success)

    def test_boolean_comparison_limits(self) -> None:
        valid = compile_and_execute(
            "SUSTAIN x EVERY 1 tick FOR 1 tick { "
            "WHEN true == false { INSPECT 1; }; };",
            create_world(),
        )
        self.assertTrue(valid.success)
        invalid = compile_and_execute(
            "SUSTAIN x EVERY 1 tick FOR 1 tick { "
            "WHEN true > false { INSPECT 1; }; };",
            create_world(),
        )
        self.assertEqual(invalid.diagnostics[0].code, "E_TYPE")


class ReadOnlyExecutionTests(unittest.TestCase):
    def test_a09_current_and_epoch_observations_are_exact(self) -> None:
        world = create_world()
        before = world.canonical_bytes()
        result = compile_and_execute(
            (ROOT / "examples/01_witness.logos").read_text(), world
        )

        self.assertTrue(result.success)
        self.assertIs(result.world, world)
        self.assertEqual(world.canonical_bytes(), before)
        self.assertEqual(len(result.observations), 3)
        self.assertEqual(result.observations[0].value, "domain.001")
        self.assertEqual(result.observations[1].value, Decimal("106.000000"))
        self.assertEqual(result.observations[1].unit, "kPa")
        self.assertEqual(result.observations[2].value, Decimal("101.000000"))

    def test_a10_missing_epoch_fails_without_fallback(self) -> None:
        result = compile_and_execute(
            "INSPECT RECALL(epoch.714, domain.001.firmament.pressure);",
            create_world("missing-epoch"),
        )
        self.assertFalse(result.success)
        self.assertEqual(result.diagnostics[0].code, "E_REFERENCE")
        self.assertEqual(result.observations, ())

    def test_offline_witness_is_explicit_runtime_failure(self) -> None:
        result = compile_and_execute(
            "INSPECT WITNESS(domain.002.firmament.pressure);",
            create_world("disconnected"),
            "administrator",
        )
        self.assertEqual(result.diagnostics[0].code, "E_OFFLINE")

    def test_jobs_are_registered_and_release_requires_existing_job(self) -> None:
        world = create_world()
        result = compile_and_execute(
            "SUSTAIN x EVERY 1 tick FOR 2 tick { INSPECT 1; };", world
        )
        self.assertTrue(result.success)
        self.assertEqual([job.job_id for job in result.jobs], ["x"])
        self.assertEqual(world.canonical_bytes(), result.world.canonical_bytes())

        released = compile_and_execute("RELEASE x;", world)
        self.assertEqual(released.diagnostics[0].code, "E_JOB")

    def test_static_errors_are_reported_before_prior_observation_executes(self) -> None:
        result = compile_and_execute(
            "INSPECT 106; INSPECT WITNESS(domain.999.firmament.pressure);",
            create_world(),
        )
        self.assertEqual(result.diagnostics[0].code, "E_NAME")
        self.assertEqual(result.observations, ())


if __name__ == "__main__":
    unittest.main()
