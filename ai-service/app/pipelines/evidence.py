"""Shared evidence grounding helper to align LLM quotes with exact PDF coordinates."""

from __future__ import annotations

from app.pipelines.pdf_parser import ParsedPdf
from app.schemas.common import EvidenceItem


def ground_evidences(
    parsed_pdf: ParsedPdf,
    raw_quotes: list[str],
) -> list[EvidenceItem]:
    """Verify each quote against the parsed PDF and attach exact page/offset coordinates.

    Quotes that cannot be located verbatim in the PDF are dropped (BR-AI-EVD-001).
    """
    verified: list[EvidenceItem] = []
    seen: set[tuple[int, int, int]] = set()
    order = 1

    for quote in raw_quotes:
        loc = parsed_pdf.locate_quote(quote)
        if loc is None:
            continue
        if loc in seen:
            continue
        seen.add(loc)
        page, start_offset, end_offset = loc
        verified.append(
            EvidenceItem(
                itemOrder=order,
                quote=quote.strip(),
                page=page,
                startOffset=start_offset,
                endOffset=end_offset,
            )
        )
        order += 1

    return verified
