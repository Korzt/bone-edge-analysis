"""Performance budget gate: every registered algorithm within its budget in perf_budgets.toml.

Runs as part of the default test run. Run on its own with `pytest -m perf --durations=0`.
"""

import time
import tomllib
from pathlib import Path

import cv2
import numpy as np
import pytest

from src.core.algorithms import register_all
from src.core.registry import clear, get_algorithm, list_algorithms

BUDGETS = tomllib.loads(
    (Path(__file__).parent / "perf_budgets.toml").read_text(encoding="utf-8")
)["budgets"]
IMAGE_SIZE = 1024
RUNS = 3


def _registered_ids() -> list[str]:
    clear()
    register_all()
    ids = [algo.identifier for algo in list_algorithms()]
    clear()
    return ids


ALGORITHM_IDS = _registered_ids()

pytestmark = pytest.mark.perf


@pytest.fixture(autouse=True)
def setup_registry():
    """Ensure algorithms are registered."""
    clear()
    register_all()
    yield
    clear()


@pytest.fixture(scope="module")
def large_image():
    """1024x1024 BGR image with structure for every algorithm to work on."""
    rng = np.random.default_rng(seed=0)
    img = rng.normal(90, 12, (IMAGE_SIZE, IMAGE_SIZE))
    img = np.clip(img, 0, 255).astype(np.uint8)
    cv2.ellipse(img, (512, 560), (140, 400), 8, 0, 360, 210, -1)
    cv2.ellipse(img, (512, 560), (70, 320), 8, 0, 360, 130, -1)
    cv2.circle(img, (480, 200), 160, 200, -1)
    return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)


@pytest.mark.parametrize("identifier", ALGORITHM_IDS)
def test_within_budget(identifier, large_image):
    assert identifier in BUDGETS, (
        f"No budget for '{identifier}' in tests/perf_budgets.toml. Measure it and add one."
    )

    algo = get_algorithm(identifier)
    params = {p.name: p.default for p in algo.parameters}

    timings = []
    for _ in range(RUNS):
        start = time.perf_counter()
        algo.callable(large_image, **params)
        timings.append(time.perf_counter() - start)
    best = min(timings)

    assert best <= BUDGETS[identifier], (
        f"'{identifier}' took {best:.3f}s (best of {RUNS}), budget {BUDGETS[identifier]}s"
    )


def test_no_budget_without_algorithm():
    """A budget without a registered algorithm means a rename or removal was missed."""
    orphans = sorted(set(BUDGETS) - set(ALGORITHM_IDS))
    assert not orphans, f"Budgets without a registered algorithm: {orphans}"
