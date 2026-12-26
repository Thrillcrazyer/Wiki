#!/usr/bin/env python3
"""Render a PDF page or crop a specific region (Figure/Table) to a PNG image.

Designed for the Obsidian Wiki skill Mode A fallback when direct web image
download is unavailable (e.g., local or Zotero PDFs).

Requires: pymupdf (pip install pymupdf)
Optional: Pillow (pip install pillow) for --auto-trim white margin removal.

Examples:
  # Check page count and sizes
  python extract_figure.py --pdf paper.pdf --info

  # Render full page 3 at 200 DPI
  python extract_figure.py --pdf paper.pdf --page 3 --output page3.png

  # Crop normalized bbox (x0 y0 x1 y1 in [0, 1]) on page 2 with auto-trim
  python extract_figure.py --pdf paper.pdf --page 2 --bbox 0.05 0.08 0.95 0.52 --auto-trim --output fig1.png
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render a PDF page or crop a normalized bounding box to PNG."
    )
    parser.add_argument("--pdf", required=True, help="Path to input PDF file.")
    parser.add_argument("--info", action="store_true", help="Print PDF page info and exit.")
    parser.add_argument("--page", type=int, help="1-indexed page number to render.")
    parser.add_argument("--output", help="Output PNG file path.")
    parser.add_argument(
        "--bbox",
        nargs=4,
        type=float,
        metavar=("X0", "Y0", "X1", "Y1"),
        help="Normalized crop box in [0, 1] fractions of page width/height.",
    )
    parser.add_argument(
        "--pad",
        type=float,
        default=0.01,
        help="Padding fraction added around --bbox (default: 0.01).",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=200,
        help="Render resolution in DPI (default: 200).",
    )
    parser.add_argument(
        "--auto-trim",
        action="store_true",
        help="Trim uniform white margins using Pillow (if installed).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite output file if it already exists.",
    )
    return parser.parse_args()


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def trim_white_margins(image_path: Path, margin: int = 8) -> None:
    try:
        from PIL import Image, ImageChops
    except ImportError:
        print("Warning: Pillow not installed; skipping --auto-trim.", file=sys.stderr)
        return

    with Image.open(image_path) as img:
        rgb = img.convert("RGB")
        bg = Image.new("RGB", rgb.size, (255, 255, 255))
        diff = ImageChops.difference(rgb, bg)
        bbox = diff.getbbox()
        if not bbox:
            return
        left = max(0, bbox[0] - margin)
        top = max(0, bbox[1] - margin)
        right = min(rgb.width, bbox[2] + margin)
        bottom = min(rgb.height, bbox[3] + margin)
        cropped = img.crop((left, top, right, bottom))
        cropped.save(image_path)


def main() -> int:
    args = parse_args()
    pdf_path = Path(args.pdf).expanduser().resolve()
    if not pdf_path.is_file():
        print(f"Error: PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    try:
        import fitz  # PyMuPDF
    except ImportError:
        print(
            "Error: pymupdf is required. Install with: pip install pymupdf",
            file=sys.stderr,
        )
        return 1

    doc = fitz.open(pdf_path)
    try:
        if args.info:
            print(f"PDF: {pdf_path}")
            print(f"Pages: {len(doc)}")
            for i, page in enumerate(doc, start=1):
                rect = page.rect
                print(f"  Page {i}: {rect.width:.1f} x {rect.height:.1f} pt")
            return 0

        if args.page is None or args.output is None:
            print("Error: --page and --output are required unless --info is used.", file=sys.stderr)
            return 1

        if args.page < 1 or args.page > len(doc):
            print(
                f"Error: --page {args.page} out of range (1..{len(doc)}).",
                file=sys.stderr,
            )
            return 1

        output_path = Path(args.output).expanduser().resolve()
        if output_path.exists() and not args.overwrite:
            print(f"Reusing existing file (use --overwrite to replace): {output_path}")
            return 0

        page = doc[args.page - 1]
        rect = page.rect
        clip = None

        if args.bbox is not None:
            x0, y0, x1, y1 = args.bbox
            if not (0.0 <= x0 < x1 <= 1.0 and 0.0 <= y0 < y1 <= 1.0):
                print(
                    "Error: --bbox values must satisfy 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1.",
                    file=sys.stderr,
                )
                return 1
            pad = max(0.0, args.pad)
            cx0 = clamp(x0 - pad) * rect.width
            cy0 = clamp(y0 - pad) * rect.height
            cx1 = clamp(x1 + pad) * rect.width
            cy1 = clamp(y1 + pad) * rect.height
            clip = fitz.Rect(cx0, cy0, cx1, cy1)

        zoom = args.dpi / 72.0
        matrix = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=matrix, clip=clip, alpha=False)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        pix.save(output_path)

        if args.auto_trim:
            trim_white_margins(output_path)

        print(f"Saved: {output_path} ({pix.width}x{pix.height}px, page {args.page}, {args.dpi} DPI)")
        return 0
    finally:
        doc.close()


if __name__ == "__main__":
    raise SystemExit(main())
