"""Semantic checks and lowering into typed IR."""

from __future__ import annotations

from decimal import Decimal

from . import ast, ir
from .types import BOOLEAN, DOMAIN, SCALAR, LogosType, TypeKind
from ..diagnostics import Diagnostic, DiagnosticError
from ..simulation.model import WorldState

MAX_JOB_LIFETIME = 10_000

_PATH_TYPES = {
    ("lattice", "capacity"): LogosType(TypeKind.MEASURE, "EU/tick"),
    ("lattice", "integrity"): SCALAR,
    ("lattice", "available"): LogosType(TypeKind.MEASURE, "EU/tick"),
    ("lattice", "online"): BOOLEAN,
    ("firmament", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
    ("firmament", "pressure"): LogosType(TypeKind.MEASURE, "kPa"),
    ("firmament", "temperature"): LogosType(TypeKind.MEASURE, "K"),
    ("firmament", "online"): BOOLEAN,
    ("deep", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
    ("deep", "stress"): LogosType(TypeKind.MEASURE, "SU"),
    ("deep", "online"): BOOLEAN,
    ("meridian", "calibration"): SCALAR,
    ("meridian", "online"): BOOLEAN,
    ("wellspring", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
    ("wellspring", "reserve"): LogosType(TypeKind.MEASURE, "WU"),
    ("wellspring", "demand"): LogosType(TypeKind.MEASURE, "WU/tick"),
    ("wellspring", "recharge"): LogosType(TypeKind.MEASURE, "WU/tick"),
    ("wellspring", "flow"): LogosType(TypeKind.MEASURE, "WU/tick"),
    ("wellspring", "online"): BOOLEAN,
    ("anchor", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
    ("anchor", "displacement"): LogosType(TypeKind.MEASURE, "GU"),
    ("anchor", "load"): LogosType(TypeKind.MEASURE, "GU/tick"),
    ("anchor", "correction"): LogosType(TypeKind.MEASURE, "GU/tick"),
    ("anchor", "online"): BOOLEAN,
    ("veil", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
    ("veil", "interference"): SCALAR,
    ("veil", "clarity"): SCALAR,
    ("veil", "online"): BOOLEAN,
    ("choir", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
    ("choir", "phase"): SCALAR,
    ("choir", "drift"): SCALAR,
    ("choir", "coherence"): SCALAR,
    ("choir", "online"): BOOLEAN,
    ("archive", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
    ("archive", "integrity"): SCALAR,
    ("archive", "capacity"): SCALAR,
    ("archive", "available"): SCALAR,
    ("archive", "online"): BOOLEAN,
    ("loom", "allocation"): LogosType(TypeKind.MEASURE, "EU/tick"),
    ("loom", "tension"): SCALAR,
    ("loom", "integrity"): SCALAR,
    ("loom", "link_count"): SCALAR,
    ("loom", "online"): BOOLEAN,
}


class _Checker:
    def __init__(self, world: WorldState | None):
        self.domain_ids = (
            {domain.domain_id for domain in world.domains}
            if world is not None
            else {"domain.001", "domain.002", "domain.003"}
        )
        self.bindings: dict[str, LogosType] = {}
        self.job_names: set[str] = set()
        self.diagnostics: list[Diagnostic] = []

    def error(
        self,
        code: str,
        message: str,
        node: ast.Node,
        path: str | None = None,
    ) -> None:
        self.diagnostics.append(Diagnostic(code, message, node.span, path))

    def type_path(self, node: ast.Path, allow_domain: bool = False) -> LogosType | None:
        if len(node.segments) == 2 and node.segments[0] == "domain":
            if node.text not in self.domain_ids:
                self.error("E_NAME", "unknown domain", node, node.text)
                return None
            if allow_domain:
                return DOMAIN
            self.error("E_TYPE", "domain value is only valid with DELIMIT or INSPECT", node, node.text)
            return None
        if (
            len(node.segments) != 4
            or node.segments[0] != "domain"
            or ".".join(node.segments[:2]) not in self.domain_ids
        ):
            self.error("E_NAME", "unknown state path", node, node.text)
            return None
        result = _PATH_TYPES.get(tuple(node.segments[2:]))
        if result is None:
            self.error("E_NAME", "unknown state path", node, node.text)
        return result

    def expression(self, node: ast.Expression) -> tuple[ir.Expression | None, LogosType | None]:
        if isinstance(node, ast.Literal):
            literal_type = (
                SCALAR
                if node.unit is None
                else LogosType(TypeKind.MEASURE, node.unit)
            )
            value = Decimal(node.text)
            if not value.is_finite():
                self.error("E_TYPE", "invalid numeric literal", node)
                return None, None
            return ir.Number(node.span, literal_type, value, node.unit), literal_type
        if isinstance(node, ast.BooleanLiteral):
            return ir.Bool(node.span, BOOLEAN, node.value), BOOLEAN
        if isinstance(node, ast.Name):
            result_type = self.bindings.get(node.name)
            if result_type is None:
                self.error("E_NAME", f"unknown binding {node.name!r}", node)
                return None, None
            return ir.Name(node.span, result_type, node.name), result_type
        if isinstance(node, ast.Unary):
            operand, operand_type = self.expression(node.operand)
            if operand_type is None or operand is None:
                return None, None
            if not operand_type.numeric:
                self.error("E_TYPE", "unary '-' requires a numeric value", node)
                return None, None
            return ir.Unary(node.span, operand_type, operand), operand_type
        if isinstance(node, ast.Binary):
            left, left_type = self.expression(node.left)
            right, right_type = self.expression(node.right)
            if left is None or right is None or left_type is None or right_type is None:
                return None, None
            result_type = self.binary_type(node, left_type, right_type)
            if result_type is None:
                return None, None
            return (
                ir.Binary(node.span, result_type, node.operator, left, right),
                result_type,
            )
        if isinstance(node, ast.Witness):
            result_type = self.type_path(node.path)
            if result_type is None:
                return None, None
            return ir.Witness(node.span, result_type, node.path.text), result_type
        if isinstance(node, ast.Recall):
            if not (
                len(node.epoch.segments) == 2
                and node.epoch.segments[0] == "epoch"
                and len(node.epoch.segments[1]) == 3
                and node.epoch.segments[1].isdigit()
            ):
                self.error("E_NAME", "epoch path must have the form epoch.NNN", node.epoch, node.epoch.text)
                return None, None
            result_type = self.type_path(node.path)
            if result_type is None:
                return None, None
            if tuple(node.path.segments[2:]) not in {
                ("firmament", "pressure"),
                ("firmament", "temperature"),
                ("deep", "stress"),
            }:
                self.error(
                    "E_REFERENCE",
                    "epoch records only contain pressure, temperature, and stress",
                    node.path,
                    node.path.text,
                )
                return None, None
            return (
                ir.Recall(node.span, result_type, node.epoch.text, node.path.text),
                result_type,
            )
        if isinstance(node, ast.Delimit):
            result_type = self.type_path(node.path, allow_domain=True)
            if result_type is None:
                return None, None
            return ir.Domain(node.span, DOMAIN, node.path.text), DOMAIN
        raise TypeError(f"unsupported AST expression {type(node).__name__}")

    def binary_type(
        self, node: ast.Binary, left: LogosType, right: LogosType
    ) -> LogosType | None:
        if node.operator in ("+", "-"):
            if left.numeric and right == left:
                return left
            self.error(
                "E_UNIT",
                f"cannot {node.operator} {left.display()} and {right.display()}",
                node,
            )
            return None
        if not left.numeric or not right.numeric:
            self.error("E_TYPE", "arithmetic requires numeric operands", node)
            return None
        if node.operator == "*":
            if left.kind is TypeKind.SCALAR and right.kind is TypeKind.SCALAR:
                return SCALAR
            if left.kind is TypeKind.SCALAR and right.kind is TypeKind.MEASURE:
                return right
            if left.kind is TypeKind.MEASURE and right.kind is TypeKind.SCALAR:
                return left
            self.error("E_UNIT", "measure multiplication is not supported", node)
            return None
        if node.operator == "/":
            if right != SCALAR:
                self.error("E_UNIT", "division requires a scalar divisor", node)
                return None
            return left
        self.error("E_TYPE", f"unknown arithmetic operator {node.operator!r}", node)
        return None

    def condition(self, node: ast.Condition) -> ir.Condition | None:
        lowered: list[ir.Comparison] = []
        for comparison in node.comparisons:
            left, left_type = self.expression(comparison.left)
            right, right_type = self.expression(comparison.right)
            if left is None or right is None or left_type is None or right_type is None:
                continue
            if comparison.operator in ("==", "!=") and (
                left_type == right_type
                and left_type.kind in (TypeKind.BOOLEAN, TypeKind.DOMAIN, TypeKind.SCALAR, TypeKind.MEASURE)
            ):
                lowered.append(
                    ir.Comparison(comparison.span, comparison.operator, left, right)
                )
                continue
            if (
                comparison.operator not in ("==", "!=")
                and left_type.numeric
                and left_type == right_type
            ):
                lowered.append(
                    ir.Comparison(comparison.span, comparison.operator, left, right)
                )
                continue
            self.error(
                "E_TYPE",
                f"invalid comparison between {left_type.display()} and {right_type.display()}",
                comparison,
            )
        if self.diagnostics:
            return None
        return ir.Condition(node.span, tuple(lowered))

    def expect_type(
        self, value: ast.Expression, expected: LogosType
    ) -> ir.Expression | None:
        lowered, actual = self.expression(value)
        if lowered is None or actual is None:
            return None
        if actual != expected:
            self.error(
                "E_UNIT" if expected.numeric or actual.numeric else "E_TYPE",
                f"expected {expected.display()}, found {actual.display()}",
                value,
            )
            return None
        return lowered

    def statement(self, node: ast.Statement) -> ir.Instruction | None:
        if isinstance(node, ast.Let):
            if node.name in self.bindings:
                self.error("E_NAME", f"duplicate binding {node.name!r}", node)
                return None
            value, value_type = self.expression(node.value)
            if value is None or value_type is None:
                return None
            self.bindings[node.name] = value_type
            return ir.Let(node.span, node.name, value)
        if isinstance(node, ast.Inspect):
            value, value_type = self.expression(node.value)
            if value is None or value_type is None:
                return None
            return ir.Inspect(node.span, value)
        if isinstance(node, ast.Channel):
            value_type = LogosType(TypeKind.MEASURE, "EU/tick")
            target_type = self.type_path(node.target)
            if target_type is None:
                return None
            if tuple(node.target.segments[2:]) not in {
                ("firmament", "allocation"),
                ("deep", "allocation"),
                ("wellspring", "allocation"),
                ("anchor", "allocation"),
                ("veil", "allocation"),
                ("choir", "allocation"),
                ("archive", "allocation"),
                ("loom", "allocation"),
            }:
                self.error(
                    "E_TYPE",
                    "CHANNEL target must be a Firmament, Deep, or Wellspring allocation",
                    node.target,
                    node.target.text,
                )
                return None
            value = self.expect_type(node.value, value_type)
            if value is None:
                return None
            return ir.Channel(node.span, value, node.target.text)
        if isinstance(node, ast.Attune):
            target_type = self.type_path(node.target)
            if target_type is None:
                return None
            if node.target.segments[2:] != ("meridian", "calibration"):
                self.error("E_TYPE", "ATTUNE target must be Meridian calibration", node.target, node.target.text)
                return None
            value = self.expect_type(node.value, SCALAR)
            if value is None:
                return None
            return ir.Attune(node.span, node.target.text, value)
        if isinstance(node, ast.Reconcile):
            target_type = self.type_path(node.target)
            if target_type is None:
                return None
            value = self.expect_type(node.value, target_type)
            if value is None:
                return None
            return ir.Reconcile(node.span, node.target.text, value)
        if isinstance(node, ast.Release):
            return ir.Release(node.span, node.name)
        if isinstance(node, ast.Sustain):
            if node.name in self.job_names:
                self.error("E_JOB", f"duplicate job {node.name!r}", node)
                return None
            self.job_names.add(node.name)
            if node.every > node.duration or node.duration > MAX_JOB_LIFETIME:
                self.error("E_JOB", "schedule requires EVERY <= FOR <= 10000 ticks", node)
                return None
            body: list[ir.Instruction | ir.When] = []
            for item in node.body:
                if isinstance(item, ast.When):
                    condition = self.condition(item.condition)
                    actions = tuple(self.statement(action) for action in item.actions)
                    if condition is None or any(action is None for action in actions):
                        return None
                    body.append(ir.When(item.span, condition, tuple(action for action in actions if action is not None)))
                else:
                    lowered = self.statement(item)
                    if lowered is None:
                        return None
                    body.append(lowered)
            guard = self.condition(node.guard) if node.guard is not None else None
            if node.guard is not None and guard is None:
                return None
            return ir.Sustain(
                node.span,
                node.name,
                node.every,
                node.duration,
                tuple(body),
                guard,
            )
        raise TypeError(f"unsupported AST statement {type(node).__name__}")

    def program(self, node: ast.Program) -> ir.Program:
        lowered = []
        for statement in node.statements:
            instruction = self.statement(statement)
            if instruction is not None:
                lowered.append(instruction)
        return ir.Program(node.span, tuple(lowered))


def check(program: ast.Program, world: WorldState | None = None) -> ir.Program:
    checker = _Checker(world)
    result = checker.program(program)
    if checker.diagnostics:
        raise DiagnosticError(checker.diagnostics)
    return result
