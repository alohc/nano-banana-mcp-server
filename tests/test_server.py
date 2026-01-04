"""Tests for MCP server tools."""

from pathlib import Path
from unittest.mock import patch

import pytest

from nano_banana_mcp_server.server import (
    edit_existing_image,
    edit_image_base64,
    generate_image_from_text,
)


class TestGenerateImageFromText:
    """Tests for generate_image_from_text tool."""

    @pytest.mark.asyncio
    async def test_invalid_model(self) -> None:
        """Test error handling for invalid model."""
        result = await generate_image_from_text(
            prompt="A cat",
            model="invalid-model",
        )
        assert "Error: Invalid model" in result

    @pytest.mark.asyncio
    async def test_invalid_aspect_ratio(self) -> None:
        """Test error handling for invalid aspect ratio."""
        result = await generate_image_from_text(
            prompt="A cat",
            aspect_ratio="invalid",
        )
        assert "Error: Invalid aspect_ratio" in result

    @pytest.mark.asyncio
    async def test_invalid_image_size(self) -> None:
        """Test error handling for invalid image size."""
        result = await generate_image_from_text(
            prompt="A cat",
            image_size="invalid",
        )
        assert "Error: Invalid image_size" in result

    @pytest.mark.asyncio
    async def test_image_size_with_flash_model(
        self, mock_gemini_api_key: str, mock_output_dir: Path
    ) -> None:
        """Test error when using image_size with flash model."""
        with patch("nano_banana_mcp_server.core.genai.Client"):
            result = await generate_image_from_text(
                prompt="A cat",
                model="gemini-2.5-flash-image",
                image_size="4K",
            )
            assert "only supported with gemini-3-pro-image-preview" in result


class TestEditExistingImage:
    """Tests for edit_existing_image tool."""

    @pytest.mark.asyncio
    async def test_file_not_found(self, mock_gemini_api_key: str, mock_output_dir: Path) -> None:
        """Test error handling for non-existent file."""
        with patch("nano_banana_mcp_server.core.genai.Client"):
            result = await edit_existing_image(
                prompt="Add a hat",
                image_path="/nonexistent/path.png",
            )
            assert "Error:" in result

    @pytest.mark.asyncio
    async def test_invalid_model(self) -> None:
        """Test error handling for invalid model."""
        result = await edit_existing_image(
            prompt="Add a hat",
            image_path="/path/to/image.png",
            model="invalid-model",
        )
        assert "Error: Invalid model" in result


class TestEditImageBase64:
    """Tests for edit_image_base64 tool."""

    @pytest.mark.asyncio
    async def test_invalid_model(self) -> None:
        """Test error handling for invalid model."""
        result = await edit_image_base64(
            prompt="Add a hat",
            image_base64="dGVzdA==",
            model="invalid-model",
        )
        assert "Error: Invalid model" in result

    @pytest.mark.asyncio
    async def test_invalid_aspect_ratio(self) -> None:
        """Test error handling for invalid aspect ratio."""
        result = await edit_image_base64(
            prompt="Add a hat",
            image_base64="dGVzdA==",
            aspect_ratio="invalid",
        )
        assert "Error: Invalid aspect_ratio" in result
