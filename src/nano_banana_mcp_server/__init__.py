"""Nano Banana MCP Server - Gemini image generation via MCP."""

import argparse
import logging
import sys

from .server import main as serve

__version__ = "0.1.0"


def main() -> None:
    """CLI entry point for the MCP server."""
    parser = argparse.ArgumentParser(
        description="Nano Banana MCP Server - Gemini image generation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Environment variables:
  GEMINI_API_KEY          Required. Your Google Gemini API key.
  NANO_BANANA_OUTPUT_DIR  Optional. Directory for generated images (default: current directory).

Examples:
  nano-banana-mcp-server              # Start the server
  nano-banana-mcp-server -v           # Start with info logging
  nano-banana-mcp-server -vv          # Start with debug logging
        """,
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="count",
        default=0,
        help="Increase logging verbosity (use -v for INFO, -vv for DEBUG)",
    )
    args = parser.parse_args()

    level = logging.WARNING
    if args.verbose == 1:
        level = logging.INFO
    elif args.verbose >= 2:
        level = logging.DEBUG

    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        stream=sys.stderr,
    )

    serve()
