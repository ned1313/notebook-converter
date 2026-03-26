#!/usr/bin/env python3
"""
Convert SMART Notebook (.notebook) files to PDF.
Usage: python convert.py [folder]
  folder: directory containing .notebook files (defaults to current directory)
Output PDFs are saved alongside the source files.
"""

import sys
import os
import zipfile
import tempfile
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from svglib.svglib import svg2rlg
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Drawing
from reportlab.pdfgen import canvas


def get_page_order(manifest_xml: str) -> list[str]:
    """Parse imsmanifest.xml and return page SVG filenames in display order."""
    root = ET.fromstring(manifest_xml)
    ns = {"ims": "http://www.imsglobal.org/xsd/imscp_v1p1"}

    # The 'pages' resource lists all pages in display order
    for res in root.findall(".//ims:resource", ns):
        if res.get("identifier") == "pages":
            return [f.get("href") for f in res.findall("ims:file", ns) if f.get("href", "").endswith(".svg")]

    # Fallback: collect all SVG files mentioned in any resource
    svgs = []
    seen = set()
    for res in root.findall(".//ims:resource", ns):
        for f in res.findall("ims:file", ns):
            href = f.get("href", "")
            if href.endswith(".svg") and href not in seen:
                svgs.append(href)
                seen.add(href)
    return svgs


def convert_notebook(nb_path: Path, output_path: Path) -> None:
    """Convert a single .notebook file to a PDF."""
    tmpdir = tempfile.mkdtemp(prefix="nb_convert_")
    try:
        # Extract the notebook ZIP archive
        with zipfile.ZipFile(nb_path, "r") as z:
            z.extractall(tmpdir)

        # Determine page order from manifest
        manifest_file = os.path.join(tmpdir, "imsmanifest.xml")
        if os.path.exists(manifest_file):
            with open(manifest_file, "r", encoding="utf-8") as f:
                pages = get_page_order(f.read())
        else:
            # No manifest: sort page SVGs numerically
            pages = sorted(
                [f for f in os.listdir(tmpdir) if f.startswith("page") and f.endswith(".svg")],
                key=lambda x: int("".join(filter(str.isdigit, x)) or 0),
            )

        if not pages:
            print(f"  WARNING: No pages found in {nb_path.name}")
            return

        # Render each page SVG and write to PDF
        c = canvas.Canvas(str(output_path))
        for page_href in pages:
            # Normalize path separators (manifest may use backslashes)
            page_file = os.path.join(tmpdir, page_href.replace("\\", os.sep))
            if not os.path.exists(page_file):
                print(f"  WARNING: Page file not found: {page_href}")
                continue

            drawing = svg2rlg(page_file)
            if drawing is None:
                print(f"  WARNING: Could not render {page_href}")
                continue

            w, h = drawing.width, drawing.height
            c.setPageSize((w, h))
            renderPDF.draw(drawing, c, 0, 0)
            c.showPage()

        c.save()
        print(f"  Saved: {output_path.name} ({len(pages)} pages)")

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    if not folder.is_dir():
        print(f"Error: '{folder}' is not a directory.")
        sys.exit(1)

    notebooks = sorted(folder.glob("*.notebook"))
    if not notebooks:
        print(f"No .notebook files found in '{folder}'.")
        sys.exit(0)

    print(f"Found {len(notebooks)} notebook(s) in '{folder}'")
    for nb in notebooks:
        out = nb.with_suffix(".pdf")
        print(f"Converting: {nb.name}")
        try:
            convert_notebook(nb, out)
        except Exception as e:
            print(f"  ERROR: {e}")

    print("Done.")


if __name__ == "__main__":
    main()
