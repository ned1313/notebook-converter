# SMART Notebook to PDF Converter

Batch-converts SMART Notebook (`.notebook`) files to PDF without requiring SMART Notebook software.

## Requirements

- Python 3.10+
- [svglib](https://pypi.org/project/svglib/)
- [reportlab](https://pypi.org/project/reportlab/)

Install dependencies:

```bash
pip install svglib reportlab
```

## Usage

**Convert all `.notebook` files in the current directory:**

```bash
python convert.py
```

**Convert all `.notebook` files in a specific folder:**

```bash
python convert.py "C:/path/to/notebooks"
```

Each `.notebook` file produces a `.pdf` file saved in the same folder alongside the original.

## Example output

```
Found 2 notebook(s) in '.'
Converting: Day 1 - Volume of Prisms Cylinders Cones.notebook
  Saved: Day 1 - Volume of Prisms Cylinders Cones.pdf (4 pages)
Converting: Day 2 - Volume of Spheres.notebook
  Saved: Day 2 - Volume of Spheres.pdf (5 pages)
Done.
```

## How it works

`.notebook` files are ZIP archives containing SVG files (one per page) and embedded images. The converter:

1. Extracts the archive to a temporary directory
2. Reads `imsmanifest.xml` to determine the correct page display order
3. Renders each page's SVG to a PDF page using `svglib` and `reportlab`
4. Saves the resulting multi-page PDF

Preserved content includes background colors, text, freehand drawings, and embedded images.

## Limitations

- Embedded Flash (`.swf`) and video content is not rendered
- Complex or non-standard SVG features may not render perfectly
- Fonts not available on your system will fall back to a default font
