"""Tests for Pydantic models."""

import pytest
from pydantic import ValidationError

from nano_banana_mcp_server.models import (
    AspectRatio,
    EditImageInput,
    GeminiModel,
    GenerateImageInput,
    ImageOutput,
    ImageSize,
)


class TestAspectRatio:
    """Tests for AspectRatio enum."""

    def test_valid_aspect_ratios(self) -> None:
        """Test all valid aspect ratio values."""
        assert AspectRatio.SQUARE.value == "1:1"
        assert AspectRatio.PORTRAIT_2_3.value == "2:3"
        assert AspectRatio.LANDSCAPE_16_9.value == "16:9"

    def test_aspect_ratio_from_string(self) -> None:
        """Test creating aspect ratio from string value."""
        assert AspectRatio("1:1") == AspectRatio.SQUARE
        assert AspectRatio("16:9") == AspectRatio.LANDSCAPE_16_9


class TestImageSize:
    """Tests for ImageSize enum."""

    def test_valid_image_sizes(self) -> None:
        """Test all valid image size values."""
        assert ImageSize.ONE_K.value == "1K"
        assert ImageSize.TWO_K.value == "2K"
        assert ImageSize.FOUR_K.value == "4K"


class TestGeminiModel:
    """Tests for GeminiModel enum."""

    def test_valid_models(self) -> None:
        """Test all valid model values."""
        assert GeminiModel.FLASH.value == "gemini-2.5-flash-image"
        assert GeminiModel.PRO.value == "gemini-3-pro-image-preview"


class TestGenerateImageInput:
    """Tests for GenerateImageInput model."""

    def test_valid_input(self) -> None:
        """Test creating valid input."""
        input_data = GenerateImageInput(prompt="A beautiful sunset")
        assert input_data.prompt == "A beautiful sunset"
        assert input_data.model == GeminiModel.FLASH
        assert input_data.aspect_ratio == AspectRatio.SQUARE
        assert input_data.image_size is None

    def test_with_all_options(self) -> None:
        """Test input with all options specified."""
        input_data = GenerateImageInput(
            prompt="A mountain landscape",
            model=GeminiModel.PRO,
            aspect_ratio=AspectRatio.LANDSCAPE_16_9,
            image_size=ImageSize.FOUR_K,
        )
        assert input_data.model == GeminiModel.PRO
        assert input_data.aspect_ratio == AspectRatio.LANDSCAPE_16_9
        assert input_data.image_size == ImageSize.FOUR_K

    def test_empty_prompt_fails(self) -> None:
        """Test that empty prompt fails validation."""
        with pytest.raises(ValidationError):
            GenerateImageInput(prompt="")


class TestEditImageInput:
    """Tests for EditImageInput model."""

    def test_valid_input(self) -> None:
        """Test creating valid edit input."""
        input_data = EditImageInput(
            prompt="Add a rainbow",
            image_path="/path/to/image.png",
        )
        assert input_data.prompt == "Add a rainbow"
        assert input_data.image_path == "/path/to/image.png"

    def test_empty_image_path_fails(self) -> None:
        """Test that empty image path fails validation."""
        with pytest.raises(ValidationError):
            EditImageInput(prompt="Add a rainbow", image_path="")


class TestImageOutput:
    """Tests for ImageOutput model."""

    def test_valid_output(self) -> None:
        """Test creating valid output."""
        output = ImageOutput(
            image_path="/path/to/output.png",
            model_used="gemini-2.5-flash-image",
        )
        assert output.image_path == "/path/to/output.png"
        assert output.text_response is None
        assert output.model_used == "gemini-2.5-flash-image"

    def test_output_with_text(self) -> None:
        """Test output with text response."""
        output = ImageOutput(
            image_path="/path/to/output.png",
            text_response="Here's your image!",
            model_used="gemini-3-pro-image-preview",
        )
        assert output.text_response == "Here's your image!"
