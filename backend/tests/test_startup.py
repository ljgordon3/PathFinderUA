"""Startup must reject invalid reference data before serving traffic."""
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app


def test_startup_rejects_invalid_data():
    with patch("app.main.load_data_store", side_effect=ValueError("invalid catalog")):
        with pytest.raises(ValueError, match="invalid catalog"):
            with TestClient(app):
                pytest.fail("Invalid data must prevent application startup")


def test_startup_serves_health_with_valid_data():
    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "ok"}
