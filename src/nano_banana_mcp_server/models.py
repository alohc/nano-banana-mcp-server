"""Pydantic models for Gemini image generation."""

from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field


class AspectRatio(str, Enum):
    """Supported aspect ratios for image generation."""

    SQUARE = "1:1"
    PORTRAIT_2_3 = "2:3"
    LANDSCAPE_3_2 = "3:2"
    PORTRAIT_3_4 = "3:4"
    LANDSCAPE_4_3 = "4:3"
    PORTRAIT_4_5 = "4:5"
    LANDSCAPE_5_4 = "5:4"
    PORTRAIT_9_16 = "9:16"
    LANDSCAPE_16_9 = "16:9"
    ULTRAWIDE_21_9 = "21:9"


class ImageSize(str, Enum):
    """Supported image resolutions."""

    ONE_K = "1K"
    TWO_K = "2K"
    FOUR_K = "4K"


class GeminiModel(str, Enum):
    """Available Gemini image generation models."""

    FLASH = "gemini-2.5-flash-image"
    PRO = "gemini-3-pro-image-preview"


class GenerateImageInput(BaseModel):
    """Input parameters for text-to-image generation."""

    prompt: Annotated[
        str,
        Field(
            min_length=1,
            max_length=10000,
            description="Text prompt describing the image to generate",
        ),
    ]
    model: Annotated[
        GeminiModel,
        Field(
            default=GeminiModel.FLASH,
            description="Gemini model: 'gemini-2.5-flash-image' or 'gemini-3-pro-image-preview'",
        ),
    ] = GeminiModel.FLASH
    aspect_ratio: Annotated[
        AspectRatio,
        Field(
            default=AspectRatio.SQUARE,
            description="Aspect ratio for the generated image",
        ),
    ] = AspectRatio.SQUARE
    image_size: Annotated[
        ImageSize | None,
        Field(
            default=None,
            description="Resolution: '1K', '2K', or '4K'. Pro model only.",
        ),
    ] = None


class EditImageInput(BaseModel):
    """Input parameters for image editing."""

    prompt: Annotated[
        str,
        Field(
            min_length=1,
            max_length=10000,
            description="Text prompt describing the edits to make",
        ),
    ]
    image_path: Annotated[
        str,
        Field(
            min_length=1,
            description="Path to the input image file to edit",
        ),
    ]
    model: Annotated[
        GeminiModel,
        Field(
            default=GeminiModel.FLASH,
            description="Gemini model to use",
        ),
    ] = GeminiModel.FLASH
    aspect_ratio: Annotated[
        AspectRatio,
        Field(
            default=AspectRatio.SQUARE,
            description="Aspect ratio for the output image",
        ),
    ] = AspectRatio.SQUARE
    image_size: Annotated[
        ImageSize | None,
        Field(
            default=None,
            description="Resolution: '1K', '2K', or '4K'. Pro model only.",
        ),
    ] = None


class ImageOutput(BaseModel):
    """Output from image generation or editing."""

    image_path: Annotated[
        str,
        Field(description="Path where the generated image was saved"),
    ]
    text_response: Annotated[
        str | None,
        Field(
            default=None,
            description="Optional text response from the model",
        ),
    ] = None
    model_used: Annotated[
        str,
        Field(description="The model that was used for generation"),
    ]
