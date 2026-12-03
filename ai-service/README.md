# SmartOJT AI-Service (FastAPI)

Dịch vụ AI tách riêng bằng **Python 3.11 + FastAPI + Pydantic + Gemini SDK + Qdrant**.  
Không ghi SQL Server; Backend `.NET 8` gọi qua HTTP kèm header `X-Internal-Key` (`BR-AUTH-006`).

## Cấu trúc chính
- `app/core/`: cấu hình env (`config.py`), xác thực `X-Internal-Key` (`security.py`), JSON logging có `CorrelationId`.
- `app/clients/`: `llm.py` (chỉ một nơi gọi Gemini SDK), `vector_store.py` (Qdrant).
- `app/pipelines/`: `pdf_parser.py` (giữ tọa độ trang & char offset), `pii_masking.py` (`BR-AI-PII-001`), `evidence.py`, `chunker.py`.
- `app/modules/`:
  - **Must:** `cv_coach` (`SV-AI1`), `evidence_matching` (`DN-AI1`), `nl_reschedule` (`SV-AI2`)
  - **Should:** `rag_chat` (`SV-AI3`), `knowledge_base` (`FN-ADM-22/23`), `interview_assistant` (`DN-AI4/5`), `jd_review` (`DN-AI2`, `AD-05`)

## Chạy local
```bash
cd ai-service
cp .env.example .env
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Chạy kiểm thử (không cần gọi Gemini/Qdrant thật)
```bash
pytest -q
```
