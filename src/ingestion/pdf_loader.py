"""PDF loading and text chunking helpers for Agentic Classroom."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from pypdf import PdfReader

from src.config import load_config, resolve_path


@dataclass(frozen=True)
class Chunk:
    """A small piece of text extracted from a single PDF page."""

    chunk_id: str
    text: str
    source: str
    page: int
    chunk_index: int

    def to_dict(self) -> dict[str, Any]:
        """Convert this chunk into a plain dictionary (easy to save as JSON)."""
        return asdict(self)


def clean_text(text: str) -> str:
    """Normalize line breaks and extra spaces while keeping paragraph breaks."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def load_pdf_pages(pdf_path: str | Path) -> list[tuple[int, str]]:
    """Read a PDF and return (page_number, cleaned_text) for non-empty pages."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a .pdf file, got: {path.name}")

    reader = PdfReader(str(path))
    pages: list[tuple[int, str]] = []
    for page_num, page in enumerate(reader.pages, start=1):
        raw_text = page.extract_text() or ""
        text = clean_text(raw_text)
        if text:
            pages.append((page_num, text))
    return pages


def _find_split_end(text: str, start: int, max_end: int) -> int:
    """Pick a clean break point near max_end (paragraph > line > sentence > word)."""
    window = text[start:max_end]
    min_pos = len(window) // 2

    # 1. Paragraph break
    idx = window.rfind("\n\n")
    if idx >= min_pos:
        return start + idx

    # 2. Single line break
    idx = window.rfind("\n")
    if idx >= min_pos:
        return start + idx

    # 3. Sentence ending followed by whitespace
    best_sentence = -1
    for sep in (". ", "? ", "! "):
        pos = window.rfind(sep)
        if pos > best_sentence:
            best_sentence = pos
    if best_sentence >= min_pos:
        return start + best_sentence + 1

    # 4. Word boundary
    idx = window.rfind(" ")
    if idx >= min_pos:
        return start + idx

    # 5. Fallback hard cut (e.g., one very long word or URL)
    return max_end


def split_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> list[str]:
    """Split text into overlapping chunks of at most chunk_size characters."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be >= 0 and smaller than chunk_size")

    cleaned = clean_text(text)
    if not cleaned:
        return []

    chunks: list[str] = []
    start = 0
    total_len = len(cleaned)

    while start < total_len:
        max_end = start + chunk_size
        if max_end >= total_len:
            piece = cleaned[start:].strip()
            if piece:
                chunks.append(piece)
            break

        end = _find_split_end(cleaned, start, max_end)
        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)

        if chunk_overlap == 0:
            next_start = end
        else:
            next_start = end - chunk_overlap
            # Snap forward to the start of the next word so chunks stay readable.
            if next_start > start and not cleaned[next_start - 1].isspace():
                space_pos = cleaned.find(" ", next_start, end)
                if space_pos != -1:
                    next_start = space_pos + 1

        # Guarantee forward progress even on edge cases with tiny windows.
        while next_start < total_len and cleaned[next_start].isspace():
            next_start += 1
        if next_start <= start:
            next_start = end
            while next_start < total_len and cleaned[next_start].isspace():
                next_start += 1

        start = next_start

    return chunks


def load_and_chunk_pdf(
    pdf_path: str | Path,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> list[Chunk]:
    """Load a PDF and split each page into Chunk objects using config.toml defaults."""
    cfg = load_config()
    rag_cfg = cfg["rag"]
    size = rag_cfg["chunk_size"] if chunk_size is None else chunk_size
    overlap = rag_cfg["chunk_overlap"] if chunk_overlap is None else chunk_overlap

    path = Path(pdf_path)
    pages = load_pdf_pages(path)
    source = path.name
    stem = path.stem

    chunks: list[Chunk] = []
    chunk_index = 0
    for page_num, page_text in pages:
        for text_piece in split_text(page_text, chunk_size=size, chunk_overlap=overlap):
            chunks.append(
                Chunk(
                    chunk_id=f"{stem}_p{page_num}_c{chunk_index}",
                    text=text_piece,
                    source=source,
                    page=page_num,
                    chunk_index=chunk_index,
                )
            )
            chunk_index += 1

    return chunks


def save_chunks_json(chunks: list[Chunk], output_path: str | Path) -> Path:
    """Save chunks to a JSON file so you can inspect them easily."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [chunk.to_dict() for chunk in chunks]
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Load a PDF and split it into overlapping text chunks."
    )
    parser.add_argument("pdf_path", help="Path to the PDF file to load.")
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=None,
        help="Maximum characters per chunk (defaults to config.toml [rag].chunk_size).",
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=None,
        help="Overlapping characters between chunks (defaults to config.toml [rag].chunk_overlap).",
    )
    parser.add_argument(
        "--save",
        action="store_true",
        help="Save the chunks as JSON inside data/processed/.",
    )
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    cfg = load_config()
    size = cfg["rag"]["chunk_size"] if args.chunk_size is None else args.chunk_size
    overlap = (
        cfg["rag"]["chunk_overlap"]
        if args.chunk_overlap is None
        else args.chunk_overlap
    )

    chunks = load_and_chunk_pdf(
        args.pdf_path,
        chunk_size=size,
        chunk_overlap=overlap,
    )
    pages_seen = sorted({c.page for c in chunks})

    print(f"PDF          : {Path(args.pdf_path).name}")
    print(f"Pages w/text : {len(pages_seen)} {pages_seen}")
    print(f"Chunk config : size={size}, overlap={overlap}")
    print(f"Total chunks : {len(chunks)}")

    for chunk in chunks[:3]:
        preview = chunk.text.replace("\n", " ")[:120]
        print(f"  - [{chunk.chunk_id}] page {chunk.page} ({len(chunk.text)} chars): {preview}...")

    if args.save:
        stem = Path(args.pdf_path).stem
        out_path = resolve_path(cfg["paths"]["processed_dir"]) / f"{stem}_chunks.json"
        save_chunks_json(chunks, out_path)
        print(f"Saved JSON   : {out_path}")


if __name__ == "__main__":
    main()
