"""Shared test fixtures."""

from pathlib import Path
from unittest.mock import patch

import pytest


@pytest.fixture
def temp_output_dir(tmp_path: Path) -> Path:
    """Provide temporary directory for test outputs."""
    return tmp_path


@pytest.fixture
def mock_gemini_api_key(monkeypatch: pytest.MonkeyPatch) -> str:
    """Set a mock API key for testing."""
    key = "test-api-key"
    monkeypatch.setenv("GEMINI_API_KEY", key)
    return key


@pytest.fixture
def mock_output_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Set a mock output directory for testing."""
    monkeypatch.setenv("NANO_BANANA_OUTPUT_DIR", str(tmp_path))
    return tmp_path


@pytest.fixture
def mock_genai_client():
    """Mock the google.genai.Client."""
    with patch("nano_banana_mcp_server.core.genai.Client") as mock_client:
        yield mock_client


@pytest.fixture
def sample_image_path(tmp_path: Path) -> Path:
    """Create a sample image for testing."""
    from PIL import Image

    img = Image.new("RGB", (100, 100), color="red")
    path = tmp_path / "test_image.png"
    img.save(path)
    return path
