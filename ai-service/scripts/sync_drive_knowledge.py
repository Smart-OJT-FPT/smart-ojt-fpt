"""Sync all OJT Drive documents (50+ enterprise JDs, FAQ_OJT.xlsx, Guide PDF, Forms, Timeline, Gmail)
into SQL Server (dbo.KnowledgeDocument) and Qdrant (smartojt_knowledge).

Usage:
    python -m scripts.sync_drive_knowledge
    python -m scripts.sync_drive_knowledge --force
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path

import pymupdf
from qdrant_client import models

from app.clients.llm import GeminiClient
from app.clients.vector_store import QdrantVectorStore
from app.core.config import get_settings
from app.modules.knowledge_base.service import ingest_knowledge
from app.schemas.chat import KnowledgeIngestRequest


@dataclass
class DriveDoc:
    key: str  # Stable lookup key (Vector_Point_ID in seed or sha1 key for org JDs)
    title: str
    source_name: str
    document_type: str  # REGULATION | FAQ | ANNOUNCEMENT | ORGANIZATION
    applicable_term_code: str | None
    storage_path: str
    content_text: str


def _extract_pdf_text(path: Path) -> str:
    doc = pymupdf.open(path)
    parts: list[str] = []
    for i, page in enumerate(doc, start=1):
        t = (page.get_text() or "").strip()
        if t:
            parts.append(f"[Trang {i}]\n{t}")
    return "\n\n".join(parts).strip()


def _extract_docx_text(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    paras: list[str] = []
    for p in root.iter():
        if p.tag.endswith("}p"):
            txt = "".join(t.text or "" for t in p.iter() if t.tag.endswith("}t")).strip()
            if txt:
                paras.append(txt)
    return "\n".join(paras).strip()


def _extract_xlsx_rows(path: Path) -> list[list[str]]:
    with zipfile.ZipFile(path) as z:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            sroot = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in sroot:
                if si.tag.endswith("}si"):
                    shared.append("".join(t.text or "" for t in si.iter() if t.tag.endswith("}t")))
        sheet_xml = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))

    rows: list[list[str]] = []
    for row in sheet_xml.iter():
        if not row.tag.endswith("}row"):
            continue
        cells: dict[int, str] = {}
        for c in row:
            if not c.tag.endswith("}c"):
                continue
            ref = c.attrib.get("r", "")
            col_letters = "".join(ch for ch in ref if ch.isalpha())
            col_idx = 0
            for ch in col_letters:
                col_idx = col_idx * 26 + (ord(ch.upper()) - ord("A") + 1)
            ctype = c.attrib.get("t", "")
            val = ""
            if ctype == "s":
                v_el = next((x for x in c if x.tag.endswith("}v")), None)
                if v_el is not None and v_el.text is not None:
                    val = shared[int(v_el.text)]
            elif ctype == "inlineStr":
                val = "".join(t.text or "" for t in c.iter() if t.tag.endswith("}t"))
            else:
                v_el = next((x for x in c if x.tag.endswith("}v")), None)
                if v_el is not None and v_el.text is not None:
                    val = v_el.text
            if col_idx > 0:
                cells[col_idx] = val.strip()
        if cells:
            max_c = max(cells.keys())
            rows.append([cells.get(i, "") for i in range(1, max_c + 1)])
    return rows


def _parse_faq_xlsx(path: Path) -> list[DriveDoc]:
    rows = _extract_xlsx_rows(path)
    docs: list[DriveDoc] = []
    for row in rows:
        if len(row) < 3:
            continue
        stt_raw = row[0].strip()
        if not re.fullmatch(r"\d+(?:\.0+)?", stt_raw):
            continue
        stt = int(float(stt_raw))
        question = row[1].strip()
        answer = row[2].strip()
        note = row[3].strip() if len(row) > 3 else ""
        if not question or not answer:
            continue
        key = f"vec-kdoc-faq-{stt:02d}"
        title = f"FAQ #{stt:02d}: {question}"
        if len(title) > 295:
            title = title[:295] + "..."
        content = (
            f"FAQ #{stt:02d} (Nguồn chính thức: FAQ_OJT.xlsx - Phòng QHDN FPTU HCM)\n"
            f"Câu hỏi thường gặp: {question}\n"
            f"Trả lời chính thức: {answer}\n"
        )
        if note:
            content += f"Ghi chú / Link tham khảo: {note}\n"
        docs.append(
            DriveDoc(
                key=key,
                title=title,
                source_name="FAQ_OJT.xlsx - Phòng QHDN FPTU HCM",
                document_type="FAQ",
                applicable_term_code=None,
                storage_path="knowledge/faq_ojt.xlsx",
                content_text=content,
            )
        )
    return docs


def _sql_escape(val: str) -> str:
    return val.replace("'", "''")


def _run_sql_script(proto_root: Path, sql_text: str) -> str:
    env_file = proto_root / ".env"
    sa_pwd = os.environ.get("SA_PASSWORD", "")
    if not sa_pwd and env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.startswith("SA_PASSWORD="):
                sa_pwd = line.split("=", 1)[1].strip().strip('"').strip("'")
                break
    if not sa_pwd:
        raise RuntimeError("SA_PASSWORD not found in environment or prototype/.env")

    with tempfile.NamedTemporaryFile("w", suffix=".sql", encoding="utf-8", delete=False) as tf:
        tf.write(sql_text)
        tmp_path = Path(tf.name)

    try:
        cmd = [
            "docker",
            "compose",
            "exec",
            "-T",
            "sqlserver",
            "/opt/mssql-tools18/bin/sqlcmd",
            "-S",
            "localhost",
            "-U",
            "sa",
            "-P",
            sa_pwd,
            "-C",
            "-d",
            "SmartOjt",
            "-h",
            "-1",
            "-W",
            "-s",
            "\t",
        ]
        proc = subprocess.run(
            cmd,
            cwd=str(proto_root),
            input=tmp_path.read_bytes(),
            capture_output=True,
            check=True,
        )
        return proc.stdout.decode("utf-8", errors="replace")
    finally:
        tmp_path.unlink(missing_ok=True)


def _sync_sql_documents(proto_root: Path, docs: list[DriveDoc]) -> dict[str, int]:
    """Upsert documents into dbo.KnowledgeDocument and return {key: Knowledge_Document_ID}."""
    stmts: list[str] = ["SET NOCOUNT ON;"]
    for d in docs:
        key_sql = _sql_escape(d.key)
        title_sql = _sql_escape(d.title[:300])
        src_sql = _sql_escape(d.source_name[:200])
        type_sql = _sql_escape(d.document_type)
        term_sql = f"'{_sql_escape(d.applicable_term_code)}'" if d.applicable_term_code else "NULL"
        path_sql = _sql_escape(d.storage_path[:500])

        stmts.append(f"""
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = N'{key_sql}' AND Deleted_At IS NULL)
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'{title_sql}', N'{src_sql}', '{type_sql}', {term_sql}, '2026-09-01T00:00:00', 'HIGH', N'{path_sql}', N'{key_sql}', 1);
END
ELSE
BEGIN
    UPDATE dbo.KnowledgeDocument
    SET Document_Title = N'{title_sql}',
        Source_Name = N'{src_sql}',
        Document_Type = '{type_sql}',
        Applicable_Term_Code = {term_sql},
        Storage_Path = N'{path_sql}',
        Is_Active = 1,
        Updated_At = SYSUTCDATETIME()
    WHERE Vector_Point_ID = N'{key_sql}' AND Deleted_At IS NULL;
END
""")
    stmts.append(
        "SELECT Vector_Point_ID, Knowledge_Document_ID FROM dbo.KnowledgeDocument WHERE Deleted_At IS NULL AND Vector_Point_ID IS NOT NULL;"
    )
    out = _run_sql_script(proto_root, "\n".join(stmts))
    mapping: dict[str, int] = {}
    for line in out.splitlines():
        parts = line.strip().split("\t")
        if len(parts) == 2 and parts[1].strip().isdigit():
            mapping[parts[0].strip()] = int(parts[1].strip())
    return mapping


def _build_drive_documents(drive_dir: Path, knowledge_dir: Path) -> list[DriveDoc]:
    docs: list[DriveDoc] = []
    ojt_update = drive_dir / "OJT UPDATE"

    # 1. FAQ_OJT.xlsx (24 FAQs)
    faq_xlsx = ojt_update / "TÀI LIỆU VÀ FORM ĐÁNH GIÁ OJT" / "FAQ_OJT.xlsx"
    if faq_xlsx.exists():
        docs.extend(_parse_faq_xlsx(faq_xlsx))

    # 2. TÀI LIỆU HƯỚNG DẪN SV OJT.pdf (vec-kdoc-reg-01)
    guide_pdf = ojt_update / "TÀI LIỆU VÀ FORM ĐÁNH GIÁ OJT" / "TÀI LIỆU HƯỚNG DẪN SV OJT.pdf"
    if guide_pdf.exists():
        docs.append(
            DriveDoc(
                key="vec-kdoc-reg-01",
                title="Tài liệu hướng dẫn sinh viên tham gia OJT (Chương trình trong nước)",
                source_name="TÀI LIỆU HƯỚNG DẪN SV OJT.pdf",
                document_type="REGULATION",
                applicable_term_code=None,
                storage_path="drive/TÀI LIỆU HƯỚNG DẪN SV OJT.pdf",
                content_text=_extract_pdf_text(guide_pdf),
            )
        )

    # 3. FORM ĐƠN ĐỀ XUẤT DOANH NGHIỆP & MOU (vec-kdoc-reg-02)
    form_dir = ojt_update / "FORM ĐƠN ĐỀ XUẤT DOANH NGHIỆP"
    if form_dir.exists():
        form_parts: list[str] = []
        for docx_p in sorted(form_dir.glob("*.docx")):
            form_parts.append(f"## {docx_p.name}\n\n{_extract_docx_text(docx_p)}")
        extracted_mou = form_dir / "EXTRACTED_PROPOSAL_MOU.md"
        if extracted_mou.exists():
            form_parts.append(extracted_mou.read_text(encoding="utf-8", errors="ignore"))
        if form_parts:
            docs.append(
                DriveDoc(
                    key="vec-kdoc-reg-02",
                    title="Quy trình đề xuất doanh nghiệp ngoài danh sách & mẫu MOU",
                    source_name="Tài liệu OJT Mục 5 & MOU mẫu",
                    document_type="REGULATION",
                    applicable_term_code=None,
                    storage_path="drive/FORM_DE_XUAT_DN_MOU",
                    content_text="\n\n---\n\n".join(form_parts),
                )
            )

    # 4. ĐÁNH GIÁ CUỐI KỲ SV OJT.xlsx (vec-kdoc-reg-03)
    eval_xlsx = ojt_update / "TÀI LIỆU VÀ FORM ĐÁNH GIÁ OJT" / "ĐÁNH GIÁ CUỐI KỲ SV OJT.xlsx"
    if eval_xlsx.exists():
        rows = _extract_xlsx_rows(eval_xlsx)
        eval_text = "\n".join(" | ".join(c for c in r if c) for r in rows if any(r))
        docs.append(
            DriveDoc(
                key="vec-kdoc-reg-03",
                title="Tiêu chí đánh giá cuối kỳ OJT (40% Chuyên môn, 30% Kỹ năng mềm, 30% Thái độ)",
                source_name="ĐÁNH GIÁ CUỐI KỲ SV OJT.xlsx",
                document_type="REGULATION",
                applicable_term_code=None,
                storage_path="drive/ĐÁNH GIÁ CUỐI KỲ SV OJT.xlsx",
                content_text=eval_text,
            )
        )

    # 5. Timeline SP2027 (vec-kdoc-ann-01)
    timeline_md = ojt_update / "EXTRACTED_TIMELINE.md"
    if not timeline_md.exists():
        timeline_md = knowledge_dir / "EXTRACTED_TIMELINE.md"
    if timeline_md.exists():
        docs.append(
            DriveDoc(
                key="vec-kdoc-ann-01",
                title="Timeline dự kiến học kỳ OJT Spring 2027 (04/01/2027 - 12/04/2027)",
                source_name="Timeline OJT.jpg - P. QHDN",
                document_type="ANNOUNCEMENT",
                applicable_term_code="SP2027",
                storage_path="drive/EXTRACTED_TIMELINE.md",
                content_text=timeline_md.read_text(encoding="utf-8", errors="ignore"),
            )
        )

    # 6. Gmail Announcements (vec-kdoc-ann-02, vec-kdoc-ann-03)
    gmail_md = knowledge_dir / "EXTRACTED_GMAIL.md"
    if gmail_md.exists():
        gmail_text = gmail_md.read_text(encoding="utf-8", errors="ignore")
        sections = re.split(r"(?=^## \d+\.)", gmail_text, flags=re.MULTILINE)
        orient_chunks = [s for s in sections if "Orientation" in s or "Định hướng" in s]
        reg_chunks = [s for s in sections if "ĐĂNG KÝ DOANH NGHIỆP" in s or "mở cổng" in s.lower()]
        docs.append(
            DriveDoc(
                key="vec-kdoc-ann-02",
                title="Thông báo tham dự Orientation OJT Spring 2027",
                source_name="Email P. QHDN",
                document_type="ANNOUNCEMENT",
                applicable_term_code="SP2027",
                storage_path="drive/EXTRACTED_GMAIL.md#orientation",
                content_text="\n\n".join(orient_chunks) if orient_chunks else gmail_text[:4000],
            )
        )
        docs.append(
            DriveDoc(
                key="vec-kdoc-ann-03",
                title="Thông báo mở cổng đăng ký doanh nghiệp OJT kỳ Spring 2027",
                source_name="Email P. QHDN 18/11/2026",
                document_type="ANNOUNCEMENT",
                applicable_term_code="SP2027",
                storage_path="drive/EXTRACTED_GMAIL.md#registration",
                content_text="\n\n".join(reg_chunks) if reg_chunks else gmail_text,
            )
        )
        docs.append(
            DriveDoc(
                key="vec-kdoc-ann-gmail-all",
                title="Tổng hợp 7 Email thông báo OJT Spring 2027 từ Phòng QHDN",
                source_name="EXTRACTED_GMAIL.md - P. QHDN",
                document_type="ANNOUNCEMENT",
                applicable_term_code="SP2027",
                storage_path="drive/EXTRACTED_GMAIL.md",
                content_text=gmail_text,
            )
        )

    # 7. All Enterprise JD PDFs in DN TIẾP NHẬN OJT ( DS NÀY CÒN CẬP NHẬT LIÊN TỤC )
    dn_dir = ojt_update / "DN TIẾP NHẬN OJT ( DS NÀY CÒN CẬP NHẬT LIÊN TỤC )"
    if dn_dir.exists():
        for pdf_p in sorted(dn_dir.glob("*.pdf")):
            text = _extract_pdf_text(pdf_p)
            if not text:
                continue
            digest = hashlib.sha1(pdf_p.name.encode("utf-8")).hexdigest()[:12]
            key = f"vec-kdoc-org-{digest}"
            clean_title = f"JD Doanh nghiệp OJT: {pdf_p.stem}"
            enriched_text = (
                f"Hồ sơ doanh nghiệp tiếp nhận OJT: {pdf_p.stem}\n"
                f"Nguồn: Danh sách doanh nghiệp tiếp nhận OJT - Phòng QHDN FPTU HCM\n\n"
                f"{text}"
            )
            docs.append(
                DriveDoc(
                    key=key,
                    title=clean_title[:300],
                    source_name="DN TIẾP NHẬN OJT - P. QHDN FPTU HCM",
                    document_type="ORGANIZATION",
                    applicable_term_code="SP2027",
                    storage_path=f"drive/dn_ojt/{pdf_p.name}",
                    content_text=enriched_text,
                )
            )

    return docs


def _existing_qdrant_doc_ids(vs: QdrantVectorStore, collection: str) -> set[int]:
    existing = {c.name for c in vs._client.get_collections().collections}
    if collection not in existing:
        return set()
    doc_ids: set[int] = set()
    offset = None
    while True:
        pts, offset = vs._client.scroll(
            collection_name=collection,
            limit=256,
            offset=offset,
            with_payload=["knowledgeDocumentId"],
            with_vectors=False,
        )
        for p in pts:
            did = (p.payload or {}).get("knowledgeDocumentId")
            if isinstance(did, int):
                doc_ids.add(did)
        if offset is None:
            break
    return doc_ids


async def main() -> None:
    parser = argparse.ArgumentParser(description="Sync Drive OJT docs to SQL Server & Qdrant.")
    parser.add_argument(
        "--drive-dir",
        default="../../plan/0. Current Bussiness/2. Drive",
        help="Path to 2. Drive folder",
    )
    parser.add_argument(
        "--knowledge-dir",
        default="data/knowledge",
        help="Path to extracted knowledge markdowns",
    )
    parser.add_argument("--force", action="store_true", help="Re-embed all documents even if already in Qdrant.")
    parser.add_argument(
        "--export-bundle",
        default="data/knowledge_bundle.json",
        help="Export parsed documents to a JSON bundle for Docker/offline auto-bootstrap.",
    )
    parser.add_argument(
        "--bundle-only",
        action="store_true",
        help="Only export knowledge_bundle.json without syncing SQL Server or Qdrant.",
    )
    args = parser.parse_args()

    drive_dir = Path(args.drive_dir).resolve()
    knowledge_dir = Path(args.knowledge_dir).resolve()
    proto_root = Path(__file__).resolve().parents[2]  # prototype/

    if not drive_dir.exists():
        raise SystemExit(f"Drive directory not found: {drive_dir}")

    docs = _build_drive_documents(drive_dir, knowledge_dir)
    print(f"Parsed {len(docs)} documents from Drive & Knowledge folder.")

    if args.export_bundle:
        bundle_path = Path(args.export_bundle)
        bundle_path.parent.mkdir(parents=True, exist_ok=True)
        # Assign deterministic doc_id 1..N matching 03_seed_workflow_and_ai.sql order
        # Seed order: 24 FAQs (1..24), 3 REG (25..27), 3 ANN (28..30), then ann-gmail-all (31) + 50 ORGs (32..81)
        ordered = sorted(
            docs,
            key=lambda d: (
                0 if d.key.startswith("vec-kdoc-faq-")
                else 1 if d.key.startswith("vec-kdoc-reg-")
                else 2 if d.key in {"vec-kdoc-ann-01", "vec-kdoc-ann-02", "vec-kdoc-ann-03"}
                else 3 if d.key == "vec-kdoc-ann-gmail-all"
                else 4,
                d.key if not d.key.startswith("vec-kdoc-org-") else d.storage_path,
            ),
        )
        bundle_items = [
            {
                "knowledgeDocumentId": idx,
                "key": d.key,
                "documentTitle": d.title[:300],
                "sourceName": d.source_name[:200],
                "documentType": d.document_type,
                "applicableTermCode": d.applicable_term_code,
                "storagePath": d.storage_path[:500],
                "contentText": d.content_text,
            }
            for idx, d in enumerate(ordered, start=1)
        ]
        bundle_path.write_text(json.dumps(bundle_items, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Exported {len(bundle_items)} documents to {bundle_path}")

    if args.bundle_only:
        return

    id_map = _sync_sql_documents(proto_root, docs)
    print(f"Synced {len(id_map)} active KnowledgeDocument rows in SQL Server.")

    settings = get_settings()
    llm = GeminiClient(settings)
    vs = QdrantVectorStore(settings)
    vs.ensure_collection(settings.qdrant_collection)
    already_indexed = set() if args.force else _existing_qdrant_doc_ids(vs, settings.qdrant_collection)

    ingested = 0
    skipped = 0
    total_chunks = 0
    for d in docs:
        doc_id = id_map.get(d.key)
        if doc_id is None:
            print(f"[WARN] Missing SQL Knowledge_Document_ID for key={d.key}")
            continue
        if doc_id in already_indexed:
            skipped += 1
            continue
        req = KnowledgeIngestRequest(
            knowledgeDocumentId=doc_id,
            documentTitle=d.title,
            sourceName=d.source_name,
            contentText=d.content_text,
            isActive=True,
        )
        res = await ingest_knowledge(req, llm=llm, vector_store=vs, settings=settings)
        ingested += 1
        total_chunks += res.chunkCount
        print(f"[OK] doc_id={doc_id:3d} | {d.document_type:12s} | chunks={res.chunkCount:2d} | {d.title[:70]}")

    print(f"\nDone! Ingested={ingested} docs ({total_chunks} chunks), Skipped={skipped} docs.")


if __name__ == "__main__":
    asyncio.run(main())
