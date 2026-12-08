"""Multi-format document parser (PDF, DOCX, TXT, MD) with PDF multi-column ATS trap detection."""

from __future__ import annotations

from pathlib import Path

import docx
try:
    import pymupdf as fitz
except ImportError:
    import fitz  # type: ignore[no-redef]

from src.models.ats_models import ParsedDocument
from src.utils.logger import get_logger

logger = get_logger("document_parser")


def _detect_multi_column_blocks(blocks: list[tuple], page_width: float) -> bool:
    """Detect side-by-side multi-column text blocks on the same vertical band.

    A PDF page is flagged as multi-column when at least two pairs of substantial
    text blocks (or blocks spanning significant height) sit side-by-side in
    distinct non-overlapping horizontal columns with vertical overlap.
    """
    if page_width <= 0:
        return False

    # Filter to text blocks (block_type == 0) with meaningful content
    text_blocks: list[tuple[float, float, float, float, str]] = []
    for blk in blocks:
        if len(blk) < 7:
            continue
        x0, y0, x1, y1, text, _blk_no, blk_type = blk[:7]
        if blk_type != 0:
            continue
        cleaned = (text or "").strip()
        if len(cleaned) < 12:
            continue
        # Ignore full-width headers/footers spanning > 72% of page width
        if (x1 - x0) > page_width * 0.72:
            continue
        text_blocks.append((float(x0), float(y0), float(x1), float(y1), cleaned))

    side_by_side_pairs = 0
    min_gap = max(12.0, page_width * 0.03)
    midpoint = page_width * 0.50

    for i in range(len(text_blocks)):
        ax0, ay0, ax1, ay1, _ = text_blocks[i]
        a_center = (ax0 + ax1) / 2.0
        for j in range(i + 1, len(text_blocks)):
            bx0, by0, bx1, by1, _ = text_blocks[j]
            b_center = (bx0 + bx1) / 2.0

            # Check vertical overlap
            v_overlap = min(ay1, by1) - max(ay0, by0)
            min_height = min(ay1 - ay0, by1 - by0)
            if v_overlap <= 0 or (min_height > 0 and v_overlap < min_height * 0.25):
                continue

            # Check horizontal non-overlap with clear column separation across page halves
            horizontal_gap = max(bx0 - ax1, ax0 - bx1)
            different_halves = (a_center < midpoint < b_center) or (b_center < midpoint < a_center)
            if horizontal_gap >= min_gap and different_halves:
                side_by_side_pairs += 1
                if side_by_side_pairs >= 2:
                    return True

    return False


def _parse_pdf(path: Path) -> ParsedDocument:
    """Parse a PDF document using PyMuPDF and inspect block geometry for multi-column layouts."""
    doc = fitz.open(str(path))
    pages_text: list[str] = []
    warnings: list[str] = []
    has_multi_column = False

    try:
        page_count = len(doc)
        for page_index in range(page_count):
            page = doc[page_index]
            page_width = float(page.rect.width)
            blocks = page.get_text("blocks")

            if _detect_multi_column_blocks(blocks, page_width):
                has_multi_column = True
                warnings.append(
                    f"Page {page_index + 1}: Side-by-side multi-column layout detected. "
                    "Legacy ATS parsers often merge adjacent columns into garbled lines; "
                    "convert to a single-column layout."
                )

            text = page.get_text("text", sort=True)
            if text.strip():
                pages_text.append(text.strip())
    finally:
        doc.close()

    raw_text = "\n\n".join(pages_text).strip()
    if not raw_text:
        warnings.append(
            "No extractable text layer found in PDF. It may be a scanned image; "
            "ATS systems cannot read image-only PDFs without OCR."
        )

    return ParsedDocument(
        file_path=str(path),
        file_name=path.name,
        file_type="PDF",
        raw_text=raw_text,
        word_count=len(raw_text.split()),
        page_count=max(1, page_count),
        has_multi_column_layout=has_multi_column,
        layout_warnings=warnings,
    )


def _parse_docx(path: Path) -> ParsedDocument:
    """Parse a DOCX file, extracting paragraphs and table cells in document order."""
    document = docx.Document(str(path))
    chunks: list[str] = []
    warnings: list[str] = []

    for para in document.paragraphs:
        txt = para.text.strip()
        if txt:
            chunks.append(txt)

    if document.tables:
        table_lines: list[str] = []
        for table in document.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                # Deduplicate merged cells that repeat identical adjacent text
                deduped: list[str] = []
                for c in cells:
                    if not deduped or deduped[-1] != c:
                        deduped.append(c)
                if deduped:
                    table_lines.append(" | ".join(deduped))
        if table_lines:
            chunks.extend(table_lines)
            if len(document.tables) >= 2:
                warnings.append(
                    f"Detected {len(document.tables)} tables in DOCX. "
                    "Avoid complex nested layout tables for maximum ATS compatibility."
                )

    raw_text = "\n".join(chunks).strip()
    estimated_pages = max(1, (len(raw_text.split()) // 450) + 1)

    return ParsedDocument(
        file_path=str(path),
        file_name=path.name,
        file_type="DOCX",
        raw_text=raw_text,
        word_count=len(raw_text.split()),
        page_count=estimated_pages,
        has_multi_column_layout=False,
        layout_warnings=warnings,
    )


def _parse_text_file(path: Path) -> ParsedDocument:
    """Parse a plain text or Markdown file with UTF-8 and fallback encodings."""
    raw_bytes = path.read_bytes()
    raw_text = ""
    for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            raw_text = raw_bytes.decode(encoding)
            break
        except UnicodeDecodeError:
            continue

    raw_text = raw_text.strip()
    estimated_pages = max(1, (len(raw_text.split()) // 450) + 1)

    return ParsedDocument(
        file_path=str(path),
        file_name=path.name,
        file_type="TXT",
        raw_text=raw_text,
        word_count=len(raw_text.split()),
        page_count=estimated_pages,
        has_multi_column_layout=False,
        layout_warnings=[],
    )


def parse_document(file_path: str) -> ParsedDocument:
    """Parse a local PDF, DOCX, TXT, or MD file into a ParsedDocument."""
    path = Path(file_path).resolve()
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Document not found: {file_path}")

    suffix = path.suffix.lower()
    logger.info("Parsing document: %s (%s)", path.name, suffix)

    if suffix == ".pdf":
        return _parse_pdf(path)
    if suffix == ".docx":
        return _parse_docx(path)
    if suffix in (".txt", ".md", ".markdown", ".rst"):
        return _parse_text_file(path)

    raise ValueError(
        f"Unsupported file format '{suffix}'. Supported formats: .pdf, .docx, .txt, .md"
    )


def parse_raw_text(text: str, label: str = "Pasted Text") -> ParsedDocument:
    """Wrap directly pasted resume or job description text into a ParsedDocument."""
    cleaned = (text or "").strip()
    words = len(cleaned.split())
    return ParsedDocument(
        file_path="",
        file_name=label,
        file_type="RAW_TEXT",
        raw_text=cleaned,
        word_count=words,
        page_count=max(1, (words // 450) + 1),
        has_multi_column_layout=False,
        layout_warnings=[],
    )
