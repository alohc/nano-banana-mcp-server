"""MCP server for Gemini image generation."""

import os
from pathlib import Path

from google import genai
from mcp.server.fastmcp import FastMCP

from .core import (
    decode_base64_image,
    edit_image_content,
    generate_image_content,
    generate_unique_filename,
    load_image_from_path,
)
from .models import AspectRatio, GeminiModel, ImageSize

mcp = FastMCP("nano-banana-mcp-server")


# ============================================================================
# I/O and Environment - Keep at the edges
# ============================================================================


def get_gemini_client() -> genai.Client:
    """Create a Gemini API client from environment variable.

    Reads GEMINI_API_KEY from environment.

    Returns:
        Configured Gemini client

    Raises:
        ValueError: If GEMINI_API_KEY is not set
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is required")
    return genai.Client(api_key=api_key)


def get_output_directory() -> Path:
    """Get the output directory for generated images.

    Defaults to ./output directory. Can be overridden with NANO_BANANA_OUTPUT_DIR.
    Creates the directory if it doesn't exist.

    Returns:
        Path to output directory
    """
    output_dir = os.environ.get("NANO_BANANA_OUTPUT_DIR", "./output")
    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_image_bytes(image_bytes: bytes, output_dir: Path, filename: str) -> str:
    """Save image bytes to a file.

    Args:
        image_bytes: PNG image data
        output_dir: Directory to save the image
        filename: Name of the output file

    Returns:
        Full path to the saved image
    """
    output_path = output_dir / filename
    output_path.write_bytes(image_bytes)
    return str(output_path)


# ============================================================================
# MCP Tools - Thin wrappers that handle I/O and call core functions
# ============================================================================


@mcp.tool()
async def generate_image_from_text(
    prompt: str,
    model: str = "gemini-2.5-flash-image",
    aspect_ratio: str = "1:1",
    image_size: str | None = None,
) -> str:
    """Generate an image from a text prompt using Gemini.

    This tool creates high-quality images from text descriptions using Google's
    Gemini image generation models. It supports various aspect ratios and
    resolutions.

    Args:
        prompt: Text description of the image to generate. Be descriptive and
            specific for best results. For photorealistic images, include
            photography terms like camera angles, lens types, and lighting.
        model: Gemini model to use. Options:
            - "gemini-2.5-flash-image" (default): Fast generation
            - "gemini-3-pro-image-preview": Advanced with 4K support and reasoning
        aspect_ratio: Aspect ratio for the image. Options:
            "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"
        image_size: Resolution for the output image. Options: "1K", "2K", "4K".
            Only available with gemini-3-pro-image-preview model.

    Returns:
        A message with the path to the generated image and any model response.
    """
    try:
        gemini_model = GeminiModel(model)
    except ValueError:
        valid_models = ", ".join([m.value for m in GeminiModel])
        return f"Error: Invalid model '{model}'. Valid options: {valid_models}"

    try:
        ratio = AspectRatio(aspect_ratio)
    except ValueError:
        valid_ratios = ", ".join([r.value for r in AspectRatio])
        return f"Error: Invalid aspect_ratio '{aspect_ratio}'. Valid: {valid_ratios}"

    size: ImageSize | None = None
    if image_size is not None:
        try:
            size = ImageSize(image_size)
        except ValueError:
            valid_sizes = ", ".join([s.value for s in ImageSize])
            return f"Error: Invalid image_size '{image_size}'. Valid: {valid_sizes}"

    try:
        client = get_gemini_client()
        output_dir = get_output_directory()
    except ValueError as e:
        return f"Error: {e}"

    try:
        image_bytes, text_response, model_used = await generate_image_content(
            client=client,
            prompt=prompt,
            model=gemini_model,
            aspect_ratio=ratio,
            image_size=size,
        )
    except ValueError as e:
        return f"Error: {e}"
    except RuntimeError as e:
        return f"Error: {e}"

    filename = generate_unique_filename("generated")
    image_path = save_image_bytes(image_bytes, output_dir, filename)

    response_parts = [f"Image generated successfully: {image_path}"]
    if text_response:
        response_parts.append(f"Model response: {text_response}")
    response_parts.append(f"Model used: {model_used}")

    return "\n".join(response_parts)


@mcp.tool()
async def edit_existing_image(
    prompt: str,
    image_path: str,
    model: str = "gemini-2.5-flash-image",
    aspect_ratio: str = "1:1",
    image_size: str | None = None,
) -> str:
    """Edit an existing image using a text prompt.

    This tool takes an input image and modifies it based on your text prompt.
    You can add, remove, or modify elements, change the style, adjust colors,
    or apply various transformations.

    Args:
        prompt: Text description of the edits to make. Be specific about what
            you want to add, remove, or change in the image.
        image_path: Path to the input image file to edit.
        model: Gemini model to use. Options:
            - "gemini-2.5-flash-image" (default): Fast editing
            - "gemini-3-pro-image-preview": Advanced with 4K support and reasoning
        aspect_ratio: Aspect ratio for the output image. Options:
            "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"
        image_size: Resolution for the output image. Options: "1K", "2K", "4K".
            Only available with gemini-3-pro-image-preview model.

    Returns:
        A message with the path to the edited image and any model response.
    """
    try:
        gemini_model = GeminiModel(model)
    except ValueError:
        valid_models = ", ".join([m.value for m in GeminiModel])
        return f"Error: Invalid model '{model}'. Valid options: {valid_models}"

    try:
        ratio = AspectRatio(aspect_ratio)
    except ValueError:
        valid_ratios = ", ".join([r.value for r in AspectRatio])
        return f"Error: Invalid aspect_ratio '{aspect_ratio}'. Valid: {valid_ratios}"

    size: ImageSize | None = None
    if image_size is not None:
        try:
            size = ImageSize(image_size)
        except ValueError:
            valid_sizes = ", ".join([s.value for s in ImageSize])
            return f"Error: Invalid image_size '{image_size}'. Valid: {valid_sizes}"

    try:
        input_image = load_image_from_path(image_path)
    except FileNotFoundError as e:
        return f"Error: {e}"

    try:
        client = get_gemini_client()
        output_dir = get_output_directory()
    except ValueError as e:
        return f"Error: {e}"

    try:
        image_bytes, text_response, model_used = await edit_image_content(
            client=client,
            prompt=prompt,
            image_data=input_image,
            model=gemini_model,
            aspect_ratio=ratio,
            image_size=size,
        )
    except ValueError as e:
        return f"Error: {e}"
    except RuntimeError as e:
        return f"Error: {e}"

    filename = generate_unique_filename("edited")
    output_path = save_image_bytes(image_bytes, output_dir, filename)

    response_parts = [f"Image edited successfully: {output_path}"]
    if text_response:
        response_parts.append(f"Model response: {text_response}")
    response_parts.append(f"Model used: {model_used}")

    return "\n".join(response_parts)


@mcp.tool()
async def edit_image_base64(
    prompt: str,
    image_base64: str,
    mime_type: str = "image/png",
    model: str = "gemini-2.5-flash-image",
    aspect_ratio: str = "1:1",
    image_size: str | None = None,
) -> str:
    """Edit an image provided as base64-encoded data.

    This tool takes an image as base64 data and modifies it based on your text
    prompt. Useful when you have image data in memory or from another source.

    Args:
        prompt: Text description of the edits to make.
        image_base64: Base64-encoded image data (without data URI prefix).
        mime_type: MIME type of the image. Common options:
            "image/png", "image/jpeg", "image/webp", "image/gif"
        model: Gemini model to use. Options:
            - "gemini-2.5-flash-image" (default): Fast editing
            - "gemini-3-pro-image-preview": Advanced with 4K support and reasoning
        aspect_ratio: Aspect ratio for the output image. Options:
            "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"
        image_size: Resolution for the output image. Options: "1K", "2K", "4K".
            Only available with gemini-3-pro-image-preview model.

    Returns:
        A message with the path to the edited image and any model response.
    """
    try:
        gemini_model = GeminiModel(model)
    except ValueError:
        valid_models = ", ".join([m.value for m in GeminiModel])
        return f"Error: Invalid model '{model}'. Valid options: {valid_models}"

    try:
        ratio = AspectRatio(aspect_ratio)
    except ValueError:
        valid_ratios = ", ".join([r.value for r in AspectRatio])
        return f"Error: Invalid aspect_ratio '{aspect_ratio}'. Valid: {valid_ratios}"

    size: ImageSize | None = None
    if image_size is not None:
        try:
            size = ImageSize(image_size)
        except ValueError:
            valid_sizes = ", ".join([s.value for s in ImageSize])
            return f"Error: Invalid image_size '{image_size}'. Valid: {valid_sizes}"

    try:
        image_part = decode_base64_image(image_base64, mime_type)
    except Exception as e:
        return f"Error decoding base64 image: {e}"

    try:
        client = get_gemini_client()
        output_dir = get_output_directory()
    except ValueError as e:
        return f"Error: {e}"

    try:
        image_bytes, text_response, model_used = await edit_image_content(
            client=client,
            prompt=prompt,
            image_data=image_part,
            model=gemini_model,
            aspect_ratio=ratio,
            image_size=size,
        )
    except ValueError as e:
        return f"Error: {e}"
    except RuntimeError as e:
        return f"Error: {e}"

    filename = generate_unique_filename("edited")
    output_path = save_image_bytes(image_bytes, output_dir, filename)

    response_parts = [f"Image edited successfully: {output_path}"]
    if text_response:
        response_parts.append(f"Model response: {text_response}")
    response_parts.append(f"Model used: {model_used}")

    return "\n".join(response_parts)


def main() -> None:
    """Run the MCP server."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
