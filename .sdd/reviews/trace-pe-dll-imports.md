# SDD Trace — pe-dll-imports

- Ngày: 2026-12-14
- Phạm vi: `--feature=pe-dll-imports --diff` (so với `3cdb36f`); `SPEC.md` v0.1.0 (APPROVED & LOCKED) → `PLAN.md` v0.1.0 (APPROVED) → `TASKS.md` v0.1.0 (APPROVED) → code/test → shared contract; kèm tác động sang `pe-header-analysis` PLAN, TASKS v0.2.0 (D-1)
- Kết quả: **PASS / COVERED (mức đặc tả và kế hoạch)**. 21/21 REQ, 6/6 NFR, 23/23 AC truy vết tới PLAN và TASKS; 0 `STALE`, 0 untraced requirement, 0 orphan code; 1 `WARNING`. Code và test là `N/A`: chưa có mã nguồn, Human quyết chỉ làm tài liệu (CONTEXT Q7).
- Cách kiểm: script đọc trường `Intent reference` của 6 task và bảng độ phủ AC (TASKS mục 5); đối chiếu với PLAN mục 4.

---

## 1. Requirement Traceability Matrix

Cột “Code / Test” là `N/A (chưa triển khai)` cho mọi dòng.

| Requirement | Plan component | Task | AC | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| REQ-001 Đầu vào | `PEImportInput`, `ByteSourcePort` | T001 | Mọi AC (dựng đầu vào); `@ears` ở test AC-01 | COVERED (lint W-01 đã chấp nhận) |
| REQ-002 Chỉ đọc tĩnh | `DLLImportListReader` | T006 | AC-01, 22 | COVERED |
| REQ-003 Lấy danh sách | `DLLImportListReader` | T006 | AC-04, 16 | COVERED |
| REQ-004 Nguồn không có | `DLLImportListReader` | T006 | AC-03 | COVERED |
| REQ-005 Quy tắc chuyển RVA | `RVAMapper` | T002 | AC-07 | COVERED |
| REQ-006 RVA không thuộc section | `RVAMapper` | T002 | AC-04 | COVERED |
| REQ-007 RVA vượt dữ liệu thô, ngoài file, tràn số | `RVAMapper`, `BoundedReader` | T002 | AC-05, 06 | COVERED |
| REQ-008 Đọc descriptor Import | `ImportTableReader` | T004 | AC-01, 08 | COVERED |
| REQ-009 Mỗi DLL của Import | `ImportTableReader` | T004 | AC-10 | COVERED |
| REQ-010 Đếm hàm | `ThunkCounter` | T003 | AC-01, 02, 09 | COVERED |
| REQ-011 Descriptor Import không đọc được | `ImportTableReader` | T004 | AC-13 | COVERED |
| REQ-012 Danh sách hàm đọc dở | `ThunkCounter` | T003 | AC-12 | COVERED |
| REQ-013, 014 Đọc tên, tên không hợp lệ | `DLLNameReader` | T003 | AC-05, 11, 19 | COVERED |
| REQ-015 Đọc descriptor Delay Import | `DelayImportTableReader` | T005 | AC-14 | COVERED |
| REQ-016 Delay Import kiểu cũ | `DelayImportTableReader` | T005 | AC-15 | COVERED |
| REQ-017 Descriptor Delay Import không đọc được | `DelayImportTableReader` | T005 | AC-16 | COVERED |
| REQ-018 Giới hạn đọc | `ReadBudget`, `ThunkCounter`, readers | T003 | AC-17, 18 | COVERED |
| REQ-019 Thứ tự và trùng tên | `DLLImportList`, `DLLImportListReader` | T001, T006 | AC-14, 19 | COVERED |
| REQ-020 Lỗi đọc từ nguồn byte | `BoundedReader` | T002 | AC-20 | COVERED |
| REQ-021 Hủy | `BoundedReader`, `DLLImportListReader` | T002, T006 | AC-21 | COVERED (W-01) |

| NFR | Task | Evidence dự kiến | Trạng thái |
| :--- | :--- | :--- | :--- |
| NFR-01 Thời gian | T006 | AC-23 trên Mac dev, trong ngân sách B1 NFR-01 | COVERED |
| NFR-02 Bộ nhớ | T006 | AC-23 (nguồn giả 1 GiB, đếm byte đọc) | COVERED |
| NFR-03 Giới hạn | T003 | AC-17; hằng số trong `ReadBudget`, `DLLNameReader` | COVERED |
| NFR-04 Số học (kiểm tràn) | T002 | AC-06 | COVERED |
| NFR-05 Xác định | T006 | AC-22 (chạy hai lần so sánh) | COVERED |
| NFR-06 Offline, tĩnh | T006 | AC-22 | COVERED |

## 2. Requirement Impact Analysis (`--diff`)

| Thay đổi | Tác động | Trạng thái |
| :--- | :--- | :--- |
| Thêm `pe-dll-imports` (CONTEXT, SPEC, PLAN, TASKS v0.1.0) | Feature mới, 21 REQ; chưa có code nên không có `@ears` cũ bị ảnh hưởng | COVERED |
| `.sdd/shared_context.md`: record `dll-import-list`, `byte-source-port` v0.1.0 DRAFT | Producer B2 (T001 tạo, T006 FROZEN); Consumer `pe-header-analysis` | COVERED (`sync-pe-dll-imports.md` lượt 1, 2 APPROVED) |
| `pe-header-analysis` PLAN, TASKS 0.1.0 → 0.2.0 (D-1) | REQ-007, 008, 016, 017 của B1 nay đi qua B2: F4 = entry `import`, F5 = entry `delay-import`; B1 T003 `ImportFactsReader` chờ B2 T006; B1 T001 chờ B2 T001. SPEC B1 v0.2.0 không đổi; B1 vẫn phủ 48/48 AC | COVERED |
| Giới hạn B1 NFR-03 ↔ B2 NFR-03 | Cùng giá trị (4.096 descriptor gộp, 65.536 hàm, tên ≤ 256 byte) | Khớp |
| Quy tắc RVA B1 O-6 ↔ B2 REQ-006 | Cùng hành vi: RVA không thuộc section nào → “chưa đủ dữ liệu” | Khớp |

## 3. Phát hiện

| ID | Mức | Phát hiện | Cách gỡ |
| :--- | :--- | :--- | :--- |
| W-01 | `WARNING` | REQ-021 (Hủy) không có câu `IF` riêng (lint W-02, đã chấp nhận); AC-21 kiểm ở hai task (T002 từng lần đọc, T006 cả danh sách). | Không sửa SPEC; khi code, `/sdd-trace --diff` kiểm `@ears` REQ-021 có ở cả `BoundedReader` và `DLLImportListReader`. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/trace-pe-dll-imports.md` — truy vết SPEC → PLAN → TASKS → contract của `pe-dll-imports` và tác động D-1 sang `pe-header-analysis`.
- Recommendation: Chấp nhận **PASS / COVERED** (21/21 REQ, 6/6 NFR, 23/23 AC; 1 `WARNING` không chặn PR tài liệu).
- Evidence: TASKS `Intent reference` 6 task, TASKS mục 5, PLAN mục 4; `.sdd/shared_context.md` mục 3; `pe-header-analysis` PLAN, TASKS v0.2.0 APPROVED.
- Risks and assumptions: Chưa có code; mọi `COVERED` là mức kế hoạch và cần trace lại bằng `--diff` khi có `@ears`.
- Alternatives considered: Thêm câu `IF` cho REQ-021 qua `/sdd-update` (không chọn: Human đã chấp nhận lint W-02).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED`.

## Human Final Review

- Status: APPROVED
- Decision: Chấp nhận trace PASS / COVERED (21/21 REQ, 6/6 NFR, 23/23 AC; 1 WARNING về REQ-021 không chặn PR tài liệu)
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-14T13:47:25+07:00
- Follow-up: /git-validate --scope=commit --feature=pe-dll-imports, rồi commit khi Human yêu cầu; /git-pr sau khi Human push
