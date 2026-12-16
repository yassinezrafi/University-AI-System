"""Extract text with exact page/slide citations from course PDF, PPTX, and DOCX files."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any


def extract_pdf(path: pathlib.Path, pages: list[int] | None = None) -> dict[str, Any]:
    """Extract text page-by-page (1-indexed) from a PDF using PyMuPDF."""
    import pymupdf

    doc = pymupdf.open(str(path))
    total = len(doc)
    selected = pages if pages else list(range(1, total + 1))
    items = []
    for pno in selected:
        if 1 <= pno <= total:
            page = doc[pno - 1]
            items.append({
                "unit": "page",
                "number": pno,
                "citation": f"[{path.name}, p. {pno}]",
                "text": page.get_text("text").strip(),
            })
    doc.close()
    return {"file": str(path), "type": "pdf", "total_pages": total, "items": items}


def extract_pptx(path: pathlib.Path, slides: list[int] | None = None) -> dict[str, Any]:
    """Extract text and speaker notes slide-by-slide (1-indexed) from a PPTX file."""
    from pptx import Presentation

    prs = Presentation(str(path))
    total = len(prs.slides)
    selected = set(slides) if slides else None
    items = []
    for idx, slide in enumerate(prs.slides, start=1):
        if selected and idx not in selected:
            continue
        texts: list[str] = []
        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False) and shape.text_frame:
                t = shape.text_frame.text.strip()
                if t:
                    texts.append(t)
            if getattr(shape, "has_table", False) and shape.table:
                for row in shape.table.rows:
                    row_txt = " | ".join(c.text.strip() for c in row.cells)
                    if row_txt.strip(" |"):
                        texts.append(row_txt)
        notes = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes = slide.notes_slide.notes_text_frame.text.strip()
        items.append({
            "unit": "slide",
            "number": idx,
            "citation": f"[{path.name}, slide {idx}]",
            "text": "\n".join(texts),
            "notes": notes,
        })
    return {"file": str(path), "type": "pptx", "total_slides": total, "items": items}


def extract_docx(path: pathlib.Path) -> dict[str, Any]:
    """Extract paragraphs and tables from a DOCX file."""
    from docx import Document

    doc = Document(str(path))
    blocks: list[str] = []
    for para in doc.paragraphs:
        t = para.text.strip()
        if t:
            blocks.append(t)
    for table in doc.tables:
        for row in table.rows:
            row_txt = " | ".join(c.text.strip().replace("\n", " ") for c in row.cells)
            if row_txt.strip(" |"):
                blocks.append(row_txt)
    return {
        "file": str(path),
        "type": "docx",
        "items": [
            {
                "unit": "document",
                "number": 1,
                "citation": f"[{path.name}]",
                "text": "\n".join(blocks),
            }
        ],
    }


def extract_file(path: pathlib.Path, units: list[int] | None = None) -> dict[str, Any]:
    """Dispatch extraction based on file extension."""
    ext = path.suffix.lower()
    if ext == ".pdf":
        return extract_pdf(path, units)
    if ext == ".pptx":
        return extract_pptx(path, units)
    if ext == ".docx":
        return extract_docx(path)
    raise ValueError(f"Unsupported file type: {ext} (supported: .pdf, .pptx, .docx)")


def parse_range(spec: str | None) -> list[int] | None:
    """Parse '1-3,5' into sorted unique 1-indexed integers."""
    if not spec:
        return None
    nums: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            nums.update(range(int(a), int(b) + 1))
        elif part:
            nums.add(int(part))
    return sorted(nums)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Extract cited text from PDF, PPTX, or DOCX.")
    parser.add_argument("file", help="Path to PDF, PPTX, or DOCX file")
    parser.add_argument("--pages", "--slides", dest="pages", help="1-indexed page/slide range, e.g. 1-5,8")
    parser.add_argument("--search", help="Case-insensitive keyword filter across pages/slides")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    target = pathlib.Path(args.file)
    if not target.is_file():
        print(f"Error: file not found: {target}", file=sys.stderr)
        return 1

    data = extract_file(target, parse_range(args.pages))
    if args.search:
        q = args.search.lower()
        data["items"] = [
            item for item in data["items"]
            if q in item.get("text", "").lower() or q in item.get("notes", "").lower()
        ]

    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(f"File: {data['file']} ({data['type']})")
        for item in data["items"]:
            print(f"\n--- {item['citation']} ---")
            print(item["text"])
            if item.get("notes"):
                print(f"[Speaker Notes] {item['notes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
