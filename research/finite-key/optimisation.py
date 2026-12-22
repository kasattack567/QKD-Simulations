"""Bounded deterministic search with a retained grid incumbent.

Only design settings are searched. No security bound or physical model changes.
The raw (unclipped) key objective avoids the final zero-key plateau; integer
steps remain. A successful local solver is not evidence of global optimality.
"""

import copy
import itertools
from dataclasses import dataclass

import numpy as np
from block_models import BlockResult, bb84_block, gg02_block
from run_workflow import candidates
from scipy.optimize import minimize

AXES = {
    "BB84": (
        "signal_intensities",
        "decoy_intensities",
        "basis_x",
        "signal_probabilities",
    ),
    "GG02": ("modulation_snu", "pe_fractions"),
}


def search_key(protocol: str) -> str:
    if protocol not in AXES:
        raise ValueError(f"Unknown protocol: {protocol}")
    return "bb84_search" if protocol == "BB84" else "cv_search"


def refined_config(config: dict, protocol: str, level: int) -> dict:
    """Nested midpoints, logarithmic for modulation only; preserve endpoints."""
    if type(level) is not int or not 0 <= level <= 4:
        raise ValueError("grid level must be an integer in [0,4]")
    cfg = copy.deepcopy(config)
    section = cfg[search_key(protocol)]
    for name in AXES[protocol]:
        values = section[name]
        for _ in range(level):
            mids = [
                float(np.sqrt(a * b) if name == "modulation_snu" else (a + b) / 2)
                for a, b in itertools.pairwise(values)
            ]
            values = sorted([*values, *mids])
        section[name] = values
    return cfg


def vector(protocol: str, settings: dict) -> np.ndarray:
    if protocol == "BB84":
        return np.array(
            [
                *settings["intensities"][:2],
                settings["basis_x"],
                settings["probabilities"][0],
            ]
        )
    return np.array([settings["modulation_snu"], settings["pe_fraction"]])


@dataclass
class Selection:
    result: BlockResult
    settings: dict
    normalised: list[float]
    calls: int
    solver_success: bool
    solver_message: str


class Search:
    """Per-link cache shared by standard/tight searches and independent starts."""

    def __init__(
        self,
        protocol: str,
        n: int,
        distance: float,
        epsilon: float,
        config: dict,
        bounds: list | None = None,
    ):
        self.protocol = protocol
        self.n, self.distance, self.epsilon = n, distance, epsilon
        self.config = config
        section = config[search_key(protocol)]
        self.bounds = np.array(
            bounds
            if bounds is not None
            else [[min(section[k]), max(section[k])] for k in AXES[protocol]],
            dtype=float,
        )
        if (
            self.bounds.shape != (len(AXES[protocol]), 2)
            or not np.isfinite(self.bounds).all()
        ):
            raise ValueError("invalid optimisation bounds")
        if np.any(self.bounds[:, 0] >= self.bounds[:, 1]):
            raise ValueError("each search interval must have positive width")
        if protocol == "BB84" and not (
            0 < self.bounds[1, 0] < self.bounds[1, 1] < self.bounds[0, 0]
            and 0 < self.bounds[2:, 0].min()
            and self.bounds[2:, 1].max() < 1
        ):
            raise ValueError(
                "BB84 bounds must preserve ordered intensities and probabilities"
            )
        if protocol == "GG02" and not (
            0 < self.bounds[0, 0] < self.bounds[0, 1] <= 100
            and 0 < self.bounds[1, 0] < self.bounds[1, 1] < 1
        ):
            raise ValueError("invalid GG02 domain")
        self.transformed = self.bounds.copy()
        if protocol == "GG02":
            self.transformed[0] = np.log(self.transformed[0])
        self.cache: dict[tuple, tuple[BlockResult, dict]] = {}
        self.best_x = None
        self.best_raw = -np.inf
        self.model = bb84_block if protocol == "BB84" else gg02_block

    def encode(self, settings: dict) -> np.ndarray:
        x = vector(self.protocol, settings)
        if self.protocol == "GG02":
            x[0] = np.log(x[0])
        return (x - self.transformed[:, 0]) / np.diff(self.transformed, axis=1).ravel()

    def decode(self, x: np.ndarray) -> dict:
        v = self.transformed[:, 0] + x * np.diff(self.transformed, axis=1).ravel()
        sec = self.config[search_key(self.protocol)]
        if self.protocol == "BB84":
            pv = (1 - v[3]) * sec["vacuum_share_of_non_signal"]
            return {
                "intensities": [v[0], v[1], 0.0],
                "probabilities": [v[3], 1 - v[3] - pv, pv],
                "basis_x": v[2],
                "success_probability": sec["success_probability"],
            }
        return {
            "modulation_snu": float(np.exp(v[0])),
            "pe_fraction": v[1],
            "success_probability": sec["success_probability"],
            "alphabet_size": sec["alphabet_size"],
        }

    def objective(self, x: np.ndarray) -> float:
        x = np.asarray(x, dtype=float)
        if (
            x.shape != (len(AXES[self.protocol]),)
            or not np.isfinite(x).all()
            or np.any(x < -1e-12)
            or np.any(x > 1 + 1e-12)
        ):
            raise ValueError("search evaluated outside its declared domain")
        x = np.clip(x, 0, 1)
        key = tuple(x)
        if key not in self.cache:
            settings = self.decode(x)
            r = self.model(
                self.n, self.distance, self.config["physical"], settings, self.epsilon
            )
            self.cache[key] = r, settings
        r, _ = self.cache[key]
        raw = r.diagnostics["raw_key_bits"] / self.n
        if not np.isfinite(raw):
            raise ArithmeticError("nonfinite optimisation objective")
        if raw > self.best_raw:
            self.best_raw, self.best_x = raw, x.copy()
        return -raw

    def seed(self) -> None:
        for settings in candidates(self.protocol, self.config):
            x = self.encode(settings)
            if np.all(x >= -1e-12) and np.all(x <= 1 + 1e-12):
                x = np.clip(x, 0, 1)
                # Evaluate the original literal settings, avoiding a log/exp
                # round trip that could move an integer key by one bit.
                self.cache[tuple(x)] = (
                    self.model(
                        self.n,
                        self.distance,
                        self.config["physical"],
                        settings,
                        self.epsilon,
                    ),
                    settings,
                )
                self.objective(x)
        # Include exact faces/corners: bounded line minimisation may approach,
        # but never evaluate, a physically permitted endpoint.
        for corner in itertools.product((0.0, 1.0), repeat=len(AXES[self.protocol])):
            self.objective(np.array(corner))

    def solve(self, options: dict, start: np.ndarray | None = None) -> Selection:
        if self.best_x is None:
            self.seed()
        result = minimize(
            self.objective,
            self.best_x if start is None else start,
            method="Powell",
            bounds=[(0.0, 1.0)] * len(AXES[self.protocol]),
            options=options,
        )
        # Preserve the best actual evaluation, even on solver failure.
        r, settings = self.cache[tuple(self.best_x)]
        return Selection(
            r,
            settings,
            self.best_x.tolist(),
            len(self.cache),
            bool(result.success),
            str(result.message),
        )


def paired_search(
    protocol: str, n: int, distance: float, epsilon: float, config: dict, audit: dict
) -> tuple[Selection, Selection]:
    search = Search(protocol, n, distance, epsilon, config)
    standard = search.solve(audit["solver"]["standard"])
    tight = search.solve(audit["solver"]["tight"])
    return standard, tight


def validate_audit(audit: dict) -> None:
    """Reject misleading or nonterminating numerical configurations."""
    if audit["solver"]["method"] != "Powell":
        raise ValueError("only the recorded Powell method is implemented")
    for method in ("standard", "tight"):
        options = audit["solver"][method]
        if type(options["maxfev"]) is not int or options["maxfev"] < 1:
            raise ValueError("maxfev must be a positive integer")
        if not all(
            np.isfinite(options[k]) and options[k] > 0 for k in ("xtol", "ftol")
        ):
            raise ValueError("solver tolerances must be finite and positive")
    if any(
        audit["solver"]["tight"][k] > audit["solver"]["standard"][k]
        for k in ("xtol", "ftol")
    ):
        raise ValueError(
            "tight settings must be at least as strict as standard settings"
        )
    values = [
        *audit["tolerances"].values(),
        audit["reach_bisection_km"],
        audit["curve_step_km"],
    ]
    if not all(np.isfinite(v) and v > 0 for v in values):
        raise ValueError(
            "numerical tolerances and distance steps must be positive and finite"
        )
    if audit["grid_levels"] != [0, 1, 2]:
        raise ValueError("this audit requires nested levels 0, 1 and 2")
