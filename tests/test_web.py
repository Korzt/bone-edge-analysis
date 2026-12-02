"""Tests for the Flask web application."""

import json

import cv2
import numpy as np
import pytest

from src.web.app import create_app


@pytest.fixture
def app():
    """Create test Flask application."""
    app = create_app()
    app.config["TESTING"] = True
    return app


@pytest.fixture
def client(app):
    """Flask test client."""
    return app.test_client()


@pytest.fixture
def sample_png():
    """Small PNG image as bytes."""
    img = np.zeros((50, 50), dtype=np.uint8)
    img[15:35, 15:35] = 255
    _, buf = cv2.imencode(".png", img)
    return buf.tobytes()


class TestHealthEndpoint:
    def test_health_returns_200(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "ok"


class TestAlgorithmsEndpoint:
    def test_returns_list(self, client):
        response = client.get("/api/algorithms")
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_algorithms_have_required_fields(self, client):
        response = client.get("/api/algorithms")
        data = response.get_json()
        for algo in data:
            assert "identifier" in algo
            assert "display_name" in algo
            assert "category" in algo
            assert "description" in algo
            assert "parameters" in algo


class TestProcessEndpoint:
    def test_process_canny(self, client, sample_png):
        from io import BytesIO

        data = {
            "image": (BytesIO(sample_png), "test.png"),
            "algorithm": "canny_edge",
            "parameters": json.dumps({"threshold1": 50, "threshold2": 150}),
        }
        response = client.post(
            "/api/process",
            data=data,
            content_type="multipart/form-data",
        )
        assert response.status_code == 200
        result = response.get_json()
        assert "image_base64" in result
        assert "measurements" in result
        assert "metadata" in result
        assert len(result["image_base64"]) > 0

    def test_no_image_returns_400(self, client):
        data = {"algorithm": "canny_edge", "parameters": "{}"}
        response = client.post("/api/process", data=data)
        assert response.status_code == 400
        result = response.get_json()
        assert result["code"] == "INVALID_IMAGE"

    def test_invalid_algorithm_returns_400(self, client, sample_png):
        from io import BytesIO

        data = {
            "image": (BytesIO(sample_png), "test.png"),
            "algorithm": "nonexistent_algo",
            "parameters": "{}",
        }
        response = client.post(
            "/api/process",
            data=data,
            content_type="multipart/form-data",
        )
        assert response.status_code == 400
        result = response.get_json()
        assert result["code"] == "ALGORITHM_NOT_FOUND"

    def test_invalid_extension_returns_400(self, client, sample_png):
        from io import BytesIO

        data = {
            "image": (BytesIO(sample_png), "test.bmp"),
            "algorithm": "canny_edge",
            "parameters": "{}",
        }
        response = client.post(
            "/api/process",
            data=data,
            content_type="multipart/form-data",
        )
        assert response.status_code == 400

    def test_invalid_parameters_json_returns_400(self, client, sample_png):
        from io import BytesIO

        data = {
            "image": (BytesIO(sample_png), "test.png"),
            "algorithm": "canny_edge",
            "parameters": "not json",
        }
        response = client.post(
            "/api/process",
            data=data,
            content_type="multipart/form-data",
        )
        assert response.status_code == 400


class TestHomepage:
    def test_homepage_loads(self, client):
        response = client.get("/")
        assert response.status_code == 200
        assert b"Bone Edge Analysis" in response.data
