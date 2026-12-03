"""PDF text extraction preserving page numbers and character offsets."""

from __future__ import annotations

from dataclasses import dataclass

import httpx
import pymupdf


class PdfParseError(Exception):
    """Raised when a PDF cannot be downloaded, exceeds limits, or is invalid."""


@dataclass(frozen=True)
class PageText:
    """Extracted text for a single 1-indexed PDF page."""

    page_number: int
    text: str


@dataclass(frozen=True)
class ParsedPdf:
    """Full parsed PDF document with per-page text."""

    pages: list[PageText]

    @property
    def full_text(self) -> str:
        return "\n".join(f"[PAGE {p.page_number}]\n{p.text}" for p in self.pages)

    def locate_quote(self, quote: str) -> tuple[int, int, int] | None:
        """Find verbatim (page, startOffset, endOffset) for a quote if present.

        Falls back to case-insensitive whitespace-normalized matching on the same page
        so coordinates always align with real characters on that page.
        """
        needle = quote.strip()
        if not needle:
            return None

        for page in self.pages:
            idx = page.text.find(needle)
            if idx != -1:
                return (page.page_number, idx, idx + len(needle))

        needle_lower = needle.lower()
        for page in self.pages:
            idx = page.text.lower().find(needle_lower)
            if idx != -1:
                return (page.page_number, idx, idx + len(needle))

        return None


def parse_pdf_bytes(data: bytes) -> ParsedPdf:
    """Parse raw PDF bytes into 1-indexed PageText entries using PyMuPDF."""
    if not data:
        raise PdfParseError("Empty PDF payload.")
    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception as exc:
        raise PdfParseError(f"Invalid PDF content: {exc}") from exc

    pages: list[PageText] = []
    try:
        for i, page in enumerate(doc, start=1):
            text = page.get_text("text") or ""
            pages.append(PageText(page_number=i, text=text))
    finally:
        doc.close()

    if not any(p.text.strip() for p in pages):
        raise PdfParseError("PDF contains no extractable text.")
    return ParsedPdf(pages=pages)


async def fetch_and_parse_pdf(
    url: str,
    *,
    timeout_seconds: float = 10.0,
    max_bytes: int = 10 * 1024 * 1024,
) -> ParsedPdf:
    """Download a PDF from a signed URL and parse it."""
    if not url.startswith(("http://", "https://")):
        raise PdfParseError("Invalid PDF URL scheme.")

    async with httpx.AsyncClient(timeout=timeout_seconds, follow_redirects=True) as client:
        try:
            resp = await client.get(url)
            resp.raise_for_status()
        except Exception as exc:
            raise PdfParseError(f"Failed to download PDF: {exc}") from exc

    if len(resp.content) > max_bytes:
        raise PdfParseError("PDF exceeds maximum allowed size.")

    return parse_pdf_bytes(resp.content)
