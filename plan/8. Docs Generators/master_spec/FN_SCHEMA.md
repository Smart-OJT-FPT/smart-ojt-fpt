# Schema dữ liệu chi tiết hàm backend (dùng chung cho 03, 07, 08, 10)

Mỗi file `master_spec/data_fn_<module>.py` khai báo `FN_DETAILS = { "FN-XXX-NN": {...}, ... }` cho đúng các FN của module trong `master_spec.catalog.FUNCTIONS`. Thông tin định danh (route, method, roles, controller, service, use_cases, tables, priority, phase) **không lặp lại**, generator lấy từ catalog. Chỉ thêm:

```python
"FN-APP-01": {
  "created_by": "Nguyễn Văn Minh Tâm",          # một trong 4 thành viên: Nguyễn Văn Minh Tâm, Nguyễn Lê Kỳ Thư, Nguyễn Ngọc Anh, Quách Thế Dương
  "description_vi": "...", "description_en": "...",
  "preconditions": ["PRE-1. ...", "PRE-2. ..."],     # tiếng Việt
  "postconditions": ["POST-1. ..."],
  "request": {                                     # None nếu không có body
     "content_type": "application/json" | "multipart/form-data",
     "params": [ {"name":"postingId","in":"path","type":"integer","required":True,"rule":"> 0","desc":"..."} ],  # path/query/header
     "body": [ {"name":"cvId","type":"integer","required":True,"rule":"CV của chính SV, chưa xóa","desc":"..."} ],
     "example": {...}                              # JSON ví dụ
  },
  "steps_vi": ["1. ...", "2. ..."], "steps_en": ["1. ...", ...],   # nêu BR chi tiết (BR-STU-APP-001...), tham số APPX_A, bảng/cột thật, khóa Redis nếu có
  "success": {"status": 201, "message_vi": "...", "message_en": "...", "data_example": {...},
              "data_fields": [ {"name":"applicationId","type":"integer","desc":"..."} ]},
  "errors": [ {"code":"ERR_POS_EXPIRED_OR_NO_QUOTA","when_vi":"...","when_en":"..."} ],   # code phải có trong master_spec.errors (HTTP status lấy từ đó)
  "db": [ "SELECT JobPosting (Posting_Status, Quota_Count) WITH (UPDLOCK)", "INSERT Application", "INSERT ApplicationStatusHistory" ],
  "ai_call": None | {"endpoint": "POST /internal/cv-coach", "timeout_s": 30, "fallback_vi": "..."}   # chỉ module AI/khi gọi AI-service
}
```

Quy tắc:
- Response bọc envelope thống nhất `{statusCode, message, data}`; lỗi `{statusCode, errorCode, message, details[], correlationId}`; danh sách có phân trang `data: {items, page, pageSize, totalItems, totalPages}`.
- Tên trường JSON camelCase; ID là integer.
- Mọi bảng/cột trong `steps`/`db` phải có trong `model_data.py`; mọi BR phải có trong 01 (`shared.detailed_br_ids()`); mọi tham số có trong APPX_A.
- `brs_detailed` đã có ở catalog; không lặp lại.
- Kiểm tra cuối: `python3 -c "import sys; sys.path.insert(0,'plan/8. Docs Generators'); from master_spec import data_fn_<module> as m; print(len(m.FN_DETAILS))"` và tự viết script nhỏ đối chiếu bảng/cột/BR/mã lỗi.
