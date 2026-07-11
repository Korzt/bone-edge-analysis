"""Tests for core types and exceptions."""

import numpy as np

from src.core.types import AlgorithmParam, AlgorithmInfo, AnalysisResult
from src.core.exceptions import (
    BoneEdgeError,
    InvalidImageError,
    AlgorithmError,
    AlgorithmNotFoundError,
    InvalidParameterError,
)


class TestAnalysisResult:
    def test_creates_with_image(self):
        img = np.zeros((10, 10), dtype=np.uint8)
        result = AnalysisResult(output_image=img)
        assert result.output_image.shape == (10, 10)
        assert result.measurements == {}
        assert result.metadata == {}

    def test_creates_with_all_fields(self):
        img = np.zeros((10, 10), dtype=np.uint8)
        result = AnalysisResult(
            output_image=img,
            measurements={"count": 5.0},
            metadata={"algorithm": "test"},
        )
        assert result.measurements["count"] == 5.0
        assert result.metadata["algorithm"] == "test"


class TestAlgorithmParam:
    def test_creates_int_param(self):
        param = AlgorithmParam(
            name="threshold",
            param_type="int",
            default=100,
            min_value=0,
            max_value=255,
            description="Test threshold",
        )
        assert param.name == "threshold"
        assert param.param_type == "int"
        assert param.default == 100

    def test_creates_choice_param(self):
        param = AlgorithmParam(
            name="direction",
            param_type="choice",
            default="both",
            choices=["x", "y", "both"],
        )
        assert param.choices == ["x", "y", "both"]


class TestExceptions:
    def test_all_inherit_from_base(self):
        assert issubclass(InvalidImageError, BoneEdgeError)
        assert issubclass(AlgorithmError, BoneEdgeError)
        assert issubclass(AlgorithmNotFoundError, BoneEdgeError)
        assert issubclass(InvalidParameterError, BoneEdgeError)

    def test_exception_message(self):
        e = InvalidImageError("bad image")
        assert str(e) == "bad image"
