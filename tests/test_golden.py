"""Golden-image regression tests: every registered algorithm against a stored output.

Regenerate after an intended output change:

    pytest tests/test_golden.py --update-golden

A changed golden PNG must be reviewed as an image diff in the PR before it is merged.
"""

from pathlib import Path

import cv2
import numpy as np
import pytest

from src.core.algorithms import register_all
from src.core.registry import clear, get_algorithm, list_algorithms

GOLDEN_DIR = Path(__file__).parent / "golden"
INPUT_PATH = GOLDEN_DIR / "input.png"

# A pixel "differs" when any channel moves by more than this many grey levels.
PIXEL_TOLERANCE = 32
# Share of differing pixels allowed, to absorb OpenCV/platform rounding differences.
MAX_DIFFERING_SHARE = 0.01


def _registered_ids() -> list[str]:
    clear()
    register_all()
    ids = [algo.identifier for algo in list_algorithms()]
    clear()
    return ids


ALGORITHM_IDS = _registered_ids()


@pytest.fixture(autouse=True)
def setup_registry():
    """Ensure algorithms are registered."""
    clear()
    register_all()
    yield
    clear()


def make_input_image() -> np.ndarray:
    """Synthetic long-bone phantom (256x256, grayscale): cortex, cavity, joint head, noise."""
    rng = np.random.default_rng(seed=0)
    img = np.full((256, 256), 50, dtype=np.float64)
    img += np.linspace(0, 20, 256)[np.newaxis, :]  # soft-tissue gradient

    shaft = np.zeros((256, 256), dtype=np.uint8)
    cv2.ellipse(shaft, (128, 150), (34, 100), 8, 0, 360, 255, -1)
    cavity = np.zeros((256, 256), dtype=np.uint8)
    cv2.ellipse(cavity, (128, 150), (18, 80), 8, 0, 360, 255, -1)
    head = np.zeros((256, 256), dtype=np.uint8)
    cv2.circle(head, (118, 52), 42, 255, -1)

    img[shaft > 0] = 215
    img[head > 0] = 200
    img[cavity > 0] = 135
    img += rng.normal(0, 6, img.shape)

    img = cv2.GaussianBlur(np.clip(img, 0, 255).astype(np.uint8), (5, 5), 0)
    return img


def _load_input() -> np.ndarray:
    # IMREAD_COLOR matches the web path (decode_image always returns BGR).
    return cv2.imread(str(INPUT_PATH), cv2.IMREAD_COLOR)


def _run_at_defaults(identifier: str, image: np.ndarray) -> np.ndarray:
    algo = get_algorithm(identifier)
    params = {p.name: p.default for p in algo.parameters}
    return algo.callable(image, **params).output_image


@pytest.mark.parametrize("identifier", ALGORITHM_IDS)
def test_matches_golden(identifier, update_golden):
    if update_golden and not INPUT_PATH.exists():
        GOLDEN_DIR.mkdir(exist_ok=True)
        cv2.imwrite(str(INPUT_PATH), make_input_image())
    assert INPUT_PATH.exists(), (
        "tests/golden/input.png is missing; run with --update-golden"
    )

    output = _run_at_defaults(identifier, _load_input())
    golden_path = GOLDEN_DIR / f"{identifier}.png"

    if update_golden:
        cv2.imwrite(str(golden_path), output)
        return

    if not golden_path.exists():
        pytest.fail(
            f"No golden image for '{identifier}'. Every registered algorithm needs one: "
            f"run `pytest tests/test_golden.py --update-golden` and review the new PNG."
        )

    expected = cv2.imread(str(golden_path), cv2.IMREAD_UNCHANGED)
    assert output.shape == expected.shape, (
        f"Output shape {output.shape} != golden shape {expected.shape}"
    )

    diff = np.abs(output.astype(np.int16) - expected.astype(np.int16))
    if diff.ndim == 3:
        diff = diff.max(axis=2)
    differing_share = float(np.mean(diff > PIXEL_TOLERANCE))
    assert differing_share <= MAX_DIFFERING_SHARE, (
        f"{differing_share:.2%} of pixels differ from {golden_path.name} by more than "
        f"{PIXEL_TOLERANCE} grey levels (allowed {MAX_DIFFERING_SHARE:.0%})"
    )


def test_no_orphan_golden_files():
    """A golden PNG without a registered algorithm means a rename or removal was missed."""
    stored = {p.stem for p in GOLDEN_DIR.glob("*.png")} - {"input"}
    orphans = sorted(stored - set(ALGORITHM_IDS))
    assert not orphans, f"Golden files without a registered algorithm: {orphans}"


def test_input_image_is_reproducible():
    """The stored input matches the generator, so it can be rebuilt if ever lost."""
    if not INPUT_PATH.exists():
        pytest.skip("input.png not generated yet")
    stored = cv2.imread(str(INPUT_PATH), cv2.IMREAD_GRAYSCALE)
    assert np.array_equal(stored, make_input_image())
