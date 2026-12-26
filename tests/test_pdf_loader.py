"""Unit tests for Step 2: PDF loading and text chunking."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.ingestion.pdf_loader import (
    clean_text,
    load_and_chunk_pdf,
    load_pdf_pages,
    save_chunks_json,
    split_text,
)


def _escape_pdf_text(text: str) -> str:
    """Escape characters that have special meaning inside a PDF string literal."""
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _make_sample_pdf(path: Path, page_texts: list[str]) -> Path:
    """Create a small, valid multi-page PDF without any extra libraries."""
    objects: list[bytes] = []

    def add_obj(body: str | bytes) -> int:
        raw = body.encode("latin-1") if isinstance(body, str) else body
        objects.append(raw)
        return len(objects)

    catalog_id = add_obj("")  # placeholder, filled below
    pages_id = add_obj("")  # placeholder, filled below
    font_id = add_obj("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    page_ids: list[int] = []
    for text in page_texts:
        lines = text.splitlines() or [""]
        stream_parts = ["BT", "/F1 11 Tf", "50 750 Td", "14 TL"]
        for i, line in enumerate(lines):
            escaped = _escape_pdf_text(line)
            if i == 0:
                stream_parts.append(f"({escaped}) Tj")
            else:
                stream_parts.append(f"T* ({escaped}) Tj")
        stream_parts.append("ET")
        stream = "\n".join(stream_parts).encode("latin-1")
        content_id = add_obj(
            f"<< /Length {len(stream)} >>\nstream\n".encode("latin-1")
            + stream
            + b"\nendstream"
        )
        page_id = add_obj(
            f"<< /Type /Page /Parent {pages_id} 0 R "
            f"/MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 {font_id} 0 R >> >> "
            f"/Contents {content_id} 0 R >>"
        )
        page_ids.append(page_id)

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[pages_id - 1] = (
        f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>"
    ).encode("latin-1")
    objects[catalog_id - 1] = (
        f"<< /Type /Catalog /Pages {pages_id} 0 R >>"
    ).encode("latin-1")

    buf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj_num, body in enumerate(objects, start=1):
        offsets.append(len(buf))
        buf.extend(f"{obj_num} 0 obj\n".encode("latin-1"))
        buf.extend(body)
        buf.extend(b"\nendobj\n")

    xref_pos = len(buf)
    buf.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    buf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        buf.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))

    buf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
        f"startxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    )
    path.write_bytes(bytes(buf))
    return path


class TestPdfLoader(unittest.TestCase):
    def test_clean_text_normalizes_whitespace(self) -> None:
        raw = "  Hello   world \r\n\r\n\r\nSecond\t\tline  \r\n"
        self.assertEqual(clean_text(raw), "Hello world\n\nSecond line")

    def test_split_text_respects_size_and_overlap(self) -> None:
        sentence = "Neural networks learn patterns from labeled training examples. "
        text = sentence * 6
        chunks = split_text(text, chunk_size=120, chunk_overlap=25)

        self.assertGreater(len(chunks), 2)
        for chunk in chunks:
            self.assertLessEqual(len(chunk), 120)
            self.assertTrue(chunk.strip())

        # Adjacent chunks should share some overlapping words.
        for first, second in zip(chunks, chunks[1:]):
            first_words = set(first.split()[-8:])
            second_words = set(second.split()[:8])
            self.assertTrue(
                first_words & second_words,
                f"Expected overlap between {first!r} and {second!r}",
            )

    def test_split_text_handles_empty_and_long_token(self) -> None:
        self.assertEqual(split_text("   \n\n  "), [])
        long_token = "a" * 130
        chunks = split_text(long_token, chunk_size=50, chunk_overlap=10)
        self.assertGreaterEqual(len(chunks), 3)
        for chunk in chunks:
            self.assertLessEqual(len(chunk), 50)

    def test_split_text_rejects_invalid_params(self) -> None:
        with self.assertRaises(ValueError):
            split_text("abc", chunk_size=0, chunk_overlap=0)
        with self.assertRaises(ValueError):
            split_text("abc", chunk_size=50, chunk_overlap=50)
        with self.assertRaises(ValueError):
            split_text("abc", chunk_size=50, chunk_overlap=-1)

    def test_load_pdf_pages_skips_blank_pages(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = _make_sample_pdf(
                Path(tmp) / "sample.pdf",
                ["Page one introduces binary search.", "", "Page three covers trees."],
            )
            pages = load_pdf_pages(pdf_path)

        self.assertEqual(len(pages), 2)
        self.assertEqual(pages[0][0], 1)
        self.assertIn("binary search", pages[0][1])
        self.assertEqual(pages[1][0], 3)
        self.assertIn("trees", pages[1][1])

    def test_load_pdf_pages_validates_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.pdf"
            with self.assertRaises(FileNotFoundError):
                load_pdf_pages(missing)

            not_pdf = Path(tmp) / "notes.txt"
            not_pdf.write_text("hello", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_pdf_pages(not_pdf)

    def test_load_and_chunk_pdf_and_save_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            page1 = " ".join(
                [f"Concept {i}: graphs connect vertices with edges." for i in range(1, 10)]
            )
            page2 = "Breadth-first search visits nodes level by level using a queue."
            pdf_path = _make_sample_pdf(tmp_path / "graphs.pdf", [page1, page2])

            chunks = load_and_chunk_pdf(pdf_path, chunk_size=180, chunk_overlap=30)
            self.assertGreaterEqual(len(chunks), 3)
            self.assertEqual(chunks[0].source, "graphs.pdf")
            self.assertEqual(chunks[0].page, 1)
            self.assertEqual(chunks[0].chunk_id, "graphs_p1_c0")
            self.assertEqual(chunks[-1].page, 2)
            self.assertIn("Breadth-first search", chunks[-1].text)

            out_json = tmp_path / "graphs_chunks.json"
            save_chunks_json(chunks, out_json)
            loaded = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(len(loaded), len(chunks))
            self.assertEqual(loaded[0]["chunk_id"], chunks[0].chunk_id)


if __name__ == "__main__":
    unittest.main()
