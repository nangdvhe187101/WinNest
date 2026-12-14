# SDD Lint — pe-dll-imports

- Ngày: 2026-12-14
- Đối tượng: `.sdd/features/pe-dll-imports/SPEC.md` v0.1.0 (DRAFT, 250 dòng)
- Kết quả: **PASS — 0 error, 2 warning, 1 ghi chú**

## 1. Kiểm tra

| Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| Cú pháp EARS | PASS | 21/21 REQ thuộc một mẫu: Ubiquitous (001, 002, 019), Event-driven `WHEN` (003, 004, 005, 008, 009, 010, 013, 015, 021), Unwanted `IF ... THEN` (006, 007, 011, 012, 014, 016, 017, 018, 020). |
| Cặp happy path / lỗi | PASS (1 warning) | 003 ↔ 011, 017; 004 ↔ 006; 005 ↔ 006, 007; 008 ↔ 011, 018; 009, 010 ↔ 012; 013 ↔ 014; 015 ↔ 016, 017. REQ-021: W-02. |
| REQ ID và metadata | PASS | REQ-001 đến REQ-021 liên tục, không trùng; header có Version 0.1.0 (SemVer), Status DRAFT, Depth DETAILED. |
| Từ mơ hồ | PASS | Không có “nhanh”, “linh hoạt”, “nếu cần”, “phù hợp”, “hợp lý”. NFR-01 đến NFR-06 có giá trị đo hoặc điều kiện kiểm được. |
| Độ phủ AC | PASS (1 warning) | 20/21 REQ có AC trực tiếp; REQ-001: W-01. |
| Độ dài | PASS | 250 dòng ≤ 300 (`.sdd/constraints/global.md` §3). |
| Khớp B1 | PASS | Giới hạn, lý do “chưa đủ dữ liệu”, F4/F5 khớp `pe-header-analysis` SPEC v0.2.0 REQ-007, 008, 016, 017, NFR-03, NFR-04. |

## 2. Phát hiện

| ID | Mức | Vị trí | Phát hiện | Đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | WARNING | REQ-001 | Không AC nào ghi trực tiếp REQ-001 (đầu vào). Mọi AC đều dựng đầu vào theo REQ-001 nên đã được kiểm gián tiếp. | Chấp nhận, không sửa SPEC. Khi lập TASKS, test của AC-01 ghi `@ears` cho cả REQ-001. |
| W-02 | WARNING | REQ-021 | Hủy là `WHEN` nhưng không có `IF` đi kèm. Hủy là hành động của bên gọi, không phải lỗi; trạng thái “đã hủy” đã là kết quả an toàn. | Chấp nhận, không sửa SPEC. |
| I-01 | Ghi chú | REQ-004, REQ-006, REQ-008 | Data Directory chỉ có một trong hai giá trị bằng 0 không được nêu riêng, nhưng đã xác định qua quy tắc khác: RVA = 0, size ≠ 0 → RVA nằm trong vùng header → “chưa đủ dữ liệu — khong-anh-xa” (REQ-006); RVA ≠ 0, size = 0 → vẫn đọc từ RVA vì không dùng size làm điểm dừng (REQ-008). | Không cần sửa; PLAN ghi test cho hai trường hợp này. |

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/lint-pe-dll-imports.md` — lint SPEC v0.1.0 của `pe-dll-imports`.
- Recommendation: Chấp nhận PASS; chấp nhận W-01, W-02 và I-01 không sửa SPEC; sau đó ghi duyệt và khóa SPEC (APPROVED & LOCKED).
- Evidence: Script đọc 21 REQ (từ khóa EARS đầu câu) và cột REQ của 23 AC; tìm từ mơ hồ; `wc -l`; đối chiếu SPEC B1 v0.2.0.
- Risks and assumptions: W-01, W-02 chỉ ảnh hưởng hình thức, không thiếu hành vi.
- Alternatives considered: Thêm AC-24 cho REQ-001 và một REQ `IF` cho hủy (phải viết lại SPEC và duyệt lại, không thêm hành vi mới).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED`.

## Human Final Review

- Status: APPROVED
- Decision: Chấp nhận lint PASS (0 error); chấp nhận W-01, W-02, I-01 không sửa SPEC
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-14T00:56:17+07:00
- Follow-up: /sdd-plan --feature=pe-dll-imports
