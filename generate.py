#!/usr/bin/env python3
"""
Generates personalized business cards from a CSV data source and an SVG template.
Outputs individual SVG and PNG files per employee record.
"""

import argparse
import csv
import os
import re
import sys

import cairosvg

DEPT_COLORS = {
    "Engineering": "#2563eb",
    "Sales": "#16a34a",
    "Marketing": "#9333ea",
    "HR": "#ea580c",
    "Finance": "#0d9488",
}

DEFAULT_COLOR = "#6b7280"

# Seniority level (1-5) mapped to x-position along the indicator track.
# Track runs from x=24 to x=176 (152px range).
SENIORITY_X_MIN = 24
SENIORITY_X_MAX = 176


def seniority_to_x(level: int) -> int:
    clamped = max(1, min(5, level))
    return SENIORITY_X_MIN + int((clamped - 1) / 4 * (SENIORITY_X_MAX - SENIORITY_X_MIN))


def slugify(text: str) -> str:
    slug = text.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    return slug


def render_card(template: str, row: dict) -> str:
    department = row.get("department", "").strip()
    dept_color = DEPT_COLORS.get(department, DEFAULT_COLOR)

    try:
        seniority = int(row.get("seniority_level", 1))
    except (ValueError, TypeError):
        seniority = 1

    marker_x = seniority_to_x(seniority)

    svg = template
    svg = svg.replace("{{name}}", row.get("name", ""))
    svg = svg.replace("{{title}}", row.get("title", ""))
    svg = svg.replace("{{email}}", row.get("email", ""))
    svg = svg.replace("{{phone}}", row.get("phone", ""))
    svg = svg.replace("{{department}}", department)
    svg = svg.replace("{{dept_color}}", dept_color)
    svg = svg.replace("{{marker_x}}", str(marker_x))

    return svg


def main():
    parser = argparse.ArgumentParser(description="Generate business cards from CSV data and an SVG template.")
    parser.add_argument("--csv", required=True, help="Path to the CSV file with employee records.")
    parser.add_argument("--template", required=True, help="Path to the SVG template file.")
    parser.add_argument("--outdir", default="output", help="Directory for generated files.")
    parser.add_argument("--scale", type=float, default=3.0, help="PNG scale factor (default: 3x).")
    args = parser.parse_args()

    if not os.path.isfile(args.csv):
        sys.exit(f"Error: CSV file not found: {args.csv}")
    if not os.path.isfile(args.template):
        sys.exit(f"Error: Template file not found: {args.template}")

    os.makedirs(args.outdir, exist_ok=True)

    with open(args.template, "r", encoding="utf-8") as f:
        template = f.read()

    with open(args.csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        sys.exit("Error: CSV file contains no data rows.")

    print(f"Processing {len(rows)} records...")

    for i, row in enumerate(rows, start=1):
        name = row.get("name", f"record-{i}").strip()
        slug = slugify(name)
        svg_content = render_card(template, row)

        svg_path = os.path.join(args.outdir, f"{slug}.svg")
        png_path = os.path.join(args.outdir, f"{slug}.png")

        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(svg_content)

        cairosvg.svg2png(
            bytestring=svg_content.encode("utf-8"),
            write_to=png_path,
            scale=args.scale,
        )

        dept = row.get("department", "")
        print(f"  [{i}/{len(rows)}] {name} ({dept}) -> {svg_path}, {png_path}")

    print(f"Done. {len(rows)} cards written to {args.outdir}/")


if __name__ == "__main__":
    main()
