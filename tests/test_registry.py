"""Tests for the algorithm registry."""

import numpy as np
import pytest

from src.core.exceptions import AlgorithmNotFoundError
from src.core.registry import (
    clear,
    get_algorithm,
    list_algorithms,
    list_categories,
    register,
)
from src.core.types import AnalysisResult


@pytest.fixture(autouse=True)
def clean_registry():
    """Clear registry before each test."""
    clear()
    yield
    clear()


def _dummy_algorithm(image: np.ndarray, **kwargs) -> AnalysisResult:
    return AnalysisResult(output_image=image)


class TestRegister:
    def test_register_valid_algorithm(self):
        register(
            identifier="test_algo",
            display_name="Test Algorithm",
            category="test",
            description="A test algorithm.",
            parameters=[],
            callable=_dummy_algorithm,
        )
        algo = get_algorithm("test_algo")
        assert algo.display_name == "Test Algorithm"

    def test_register_duplicate_raises(self):
        register("test_algo", "Test", "test", "Desc", [], _dummy_algorithm)
        with pytest.raises(ValueError, match="already registered"):
            register("test_algo", "Test2", "test", "Desc2", [], _dummy_algorithm)

    def test_register_invalid_identifier_raises(self):
        with pytest.raises(ValueError, match="Invalid identifier"):
            register("", "Test", "test", "Desc", [], _dummy_algorithm)

    def test_register_identifier_with_uppercase_raises(self):
        with pytest.raises(ValueError, match="Invalid identifier"):
            register("TestAlgo", "Test", "test", "Desc", [], _dummy_algorithm)

    def test_register_identifier_starting_with_number_raises(self):
        with pytest.raises(ValueError, match="Invalid identifier"):
            register("1algo", "Test", "test", "Desc", [], _dummy_algorithm)


class TestGetAlgorithm:
    def test_get_existing(self):
        register("my_algo", "My Algo", "cat", "Desc", [], _dummy_algorithm)
        algo = get_algorithm("my_algo")
        assert algo.identifier == "my_algo"

    def test_get_nonexistent_raises(self):
        with pytest.raises(AlgorithmNotFoundError, match="not found"):
            get_algorithm("nonexistent")


class TestListAlgorithms:
    def test_empty_registry(self):
        assert list_algorithms() == []

    def test_sorted_by_category_then_name(self):
        register("b_algo", "B Algo", "z_cat", "Desc", [], _dummy_algorithm)
        register("a_algo", "A Algo", "a_cat", "Desc", [], _dummy_algorithm)
        register("c_algo", "C Algo", "a_cat", "Desc", [], _dummy_algorithm)
        result = list_algorithms()
        assert result[0].identifier == "a_algo"
        assert result[1].identifier == "c_algo"
        assert result[2].identifier == "b_algo"


class TestListCategories:
    def test_empty_registry(self):
        assert list_categories() == []

    def test_returns_unique_sorted(self):
        register("a1", "A1", "beta", "Desc", [], _dummy_algorithm)
        register("a2", "A2", "alpha", "Desc", [], _dummy_algorithm)
        register("a3", "A3", "beta", "Desc", [], _dummy_algorithm)
        assert list_categories() == ["alpha", "beta"]
