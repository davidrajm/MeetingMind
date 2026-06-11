"""Module 1 — document conversion (.docx/.pdf/.pptx → enriched Markdown).

PDFs are extracted per-page (pdfminer, same engine MarkItDown uses) so we can
inject the `<!-- page N -->` markers the PRD requires; docx/pptx go through
MarkItDown, with pptx slide comments normalised to `## Slide N — <title>`.
"""
import hashlib
import re
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

import frontmatter

from core import paths
from core.logging import get_logger, log_event

log = get_logger("ingestion")

SUPPORTED_EXTENSIONS = {".docx", ".pdf", ".pptx"}
SCHEMA_VERSION = 1


class UnsupportedFileType(ValueError):
    pass


@dataclass
class ConversionResult:
    md_path: Path
    file_hash: str
    file_type: str
    warnings: List[str] = field(default_factory=list)
    needs_ocr: bool = False
    page_count: Optional[int] = None
    slide_count: Optional[int] = None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _office_core_props(path: Path) -> dict:
    """Author / modified date from OOXML docProps/core.xml (docx & pptx)."""
    out = {}
    try:
        with zipfile.ZipFile(path) as z:
            xml = z.read("docProps/core.xml").decode("utf-8", "ignore")
        m = re.search(r"<dc:creator>([^<]*)</dc:creator>", xml)
        if m:
            out["doc_author"] = m.group(1)
        m = re.search(r"<dcterms:modified[^>]*>([^<]*)</dcterms:modified>", xml)
        if m:
            out["doc_last_modified"] = m.group(1)
    except Exception:
        pass
    return out


def _pptx_slide_count(path: Path) -> Optional[int]:
    try:
        with zipfile.ZipFile(path) as z:
            return len([n for n in z.namelist()
                        if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)])
    except Exception:
        return None


def _markitdown_version() -> str:
    try:
        from importlib.metadata import version
        return version("markitdown")
    except Exception:
        return "unknown"


def _convert_pdf(src: Path, warnings: List[str]) -> tuple[str, int]:
    from pdfminer.high_level import extract_text
    from pdfminer.pdfpage import PDFPage

    with open(src, "rb") as fh:
        n_pages = sum(1 for _ in PDFPage.get_pages(fh))
    parts = []
    for i in range(n_pages):
        text = (extract_text(str(src), page_numbers=[i]) or "").strip()
        parts.append(f"<!-- page {i + 1} -->\n\n{text}")
    body = "\n\n".join(parts)
    return body, n_pages


def _convert_pptx(src: Path, warnings: List[str]) -> str:
    from markitdown import MarkItDown
    result = MarkItDown().convert(str(src))
    body = result.text_content or ""
    # MarkItDown emits "<!-- Slide number: N -->" followed (usually) by a
    # "# Title" line. Fold both into the PRD heading form.
    slides = re.split(r"<!--\s*Slide number:\s*(\d+)\s*-->", body)
    if len(slides) > 1:
        out = [slides[0].strip()] if slides[0].strip() else []
        for num, content in zip(slides[1::2], slides[2::2]):
            content = content.strip()
            title = "Untitled"
            m = re.match(r"#{1,3}\s+(.+)", content)
            if m:
                title = m.group(1).strip()
                content = content[m.end():].strip()
            out.append(f"## Slide {num} — {title}\n\n{content}")
        body = "\n\n".join(out)
    return body


def _convert_docx(src: Path, warnings: List[str]) -> str:
    from markitdown import MarkItDown
    return MarkItDown().convert(str(src)).text_content or ""


def convert_file(src_path: Path, folder_slug: str) -> ConversionResult:
    src_path = Path(src_path)
    ext = src_path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise UnsupportedFileType(
            f"Unsupported file type '{ext}'. Supported: .docx, .pdf, .pptx")

    warnings: List[str] = []
    file_hash = sha256_file(src_path)
    page_count = slide_count = None

    if ext == ".pdf":
        body, page_count = _convert_pdf(src_path, warnings)
    elif ext == ".pptx":
        body = _convert_pptx(src_path, warnings)
        slide_count = _pptx_slide_count(src_path)
    else:
        body = _convert_docx(src_path, warnings)

    needs_ocr = False
    if not re.search(r"\w", re.sub(r"<!--.*?-->", "", body)):
        needs_ocr = ext == ".pdf"
        warnings.append("Conversion produced no text"
                        + (" — scanned PDF? OCR required." if needs_ocr else "."))

    meta = {
        "schema_version": SCHEMA_VERSION,
        "original_file": src_path.name,
        "original_path": str(src_path.relative_to(paths.RAW_DATA_DIR))
        if src_path.is_relative_to(paths.RAW_DATA_DIR) else src_path.name,
        "knowledge_folder": folder_slug,
        "converted_at": datetime.now(timezone.utc).isoformat(),
        "file_hash": file_hash,
        "file_type": ext.lstrip("."),
        "markitdown_version": _markitdown_version(),
        "conversion_warnings": warnings,
        "needs_ocr": needs_ocr,
        **_office_core_props(src_path),
    }
    if page_count is not None:
        meta["page_count"] = page_count
    if slide_count is not None:
        meta["slide_count"] = slide_count

    out_dir = paths.MARKDOWN_DIR / folder_slug
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / (src_path.stem + ".md")
    md_path.write_text(frontmatter.dumps(frontmatter.Post(body, **meta)) + "\n")

    log_event(log, "converted", file=src_path.name, folder=folder_slug,
              type=meta["file_type"], hash=file_hash[:12], warnings=warnings)
    return ConversionResult(md_path=md_path, file_hash=file_hash,
                            file_type=meta["file_type"], warnings=warnings,
                            needs_ocr=needs_ocr, page_count=page_count,
                            slide_count=slide_count)
