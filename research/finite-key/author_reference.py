"""Execute selected, unmodified mathematical functions from pinned hetCVQKD.

The source is not vendored or patched. Hash checks precede execution. Selecting
function definitions avoids importing the unrelated decoder/FFT/JIT dependency
stack. This benchmarks the theoretical rate path, not the full data pipeline.
"""

import ast
import hashlib
import warnings
from pathlib import Path
from types import SimpleNamespace

import numpy as np


def _functions(path: Path, names: set[str], namespace: dict) -> SimpleNamespace:
    tree = ast.parse(path.read_text())
    selected = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in names
    ]
    if {node.name for node in selected} != names or any(
        node.decorator_list for node in selected
    ):
        raise ValueError("Reference function set or decorators changed")
    exec(  # noqa: S102 — only inspected definitions from SHA256-pinned source
        compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"),
        namespace,
    )
    return SimpleNamespace(**{name: namespace[name] for name in names})


def load_reference(directory: Path, config: dict) -> SimpleNamespace:
    for name, expected in config["reference_source_sha256"].items():
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Reference source fingerprint mismatch: {name}")
    maths = _functions(
        directory / "maths.py",
        {"von_neumann_entropy", "symplectic_eigenvalue_calculation"},
        {"np": np},
    )
    info = _functions(
        directory / "gg02.py", {"key_rate_calculation"}, {"np": np, "maths": maths}
    )
    finite = _functions(
        directory / "generic.py",
        {"composable_key_rate"},
        {"np": np, "warnings": warnings},
    )
    return SimpleNamespace(
        information=info.key_rate_calculation, finite=finite.composable_key_rate
    )


def theoretical_rate(
    reference,
    *,
    emitted: int,
    retained: int,
    quadrature_bits: int,
    pe_rate: float,
    success: float,
    epsilon: float,
) -> tuple[float, float]:
    """Select r_theo and epsilon; practical-only arguments are explicit placeholders.

    No entropy sample, LDPC code or actual key is supplied or claimed. Those
    arguments affect other returns only. The benchmark verifies that independence.
    """
    with warnings.catch_warnings(record=True):
        result = reference.finite(
            1,
            emitted,
            retained,
            quadrature_bits,
            0,
            0.0,
            pe_rate,
            0.0,
            0.0,
            success,
            0.0,
            epsilon,
            epsilon,
            epsilon,
            epsilon,
            0.0,
        )
    return float(result[1]), float(result[4])
