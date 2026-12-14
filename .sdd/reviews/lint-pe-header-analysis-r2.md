# Lint Report — pe-header-analysis (lần 2, SPEC v0.2.0)

- Target: `.sdd/features/pe-header-analysis/SPEC.md` v0.2.0 (`Status: DRAFT`)
- Ngày lint: 2026-12-10
- Công cụ: `/sdd-lint --feature=pe-header-analysis` (read-only, không sửa SPEC)
- Báo cáo trước: `.sdd/reviews/lint-pe-header-analysis.md` (v0.1.0, APPROVED; hết hiệu lực cho v0.2.0)
- Kết quả: **PASS** — 0 error, 0 warning cần sửa; 3 ghi chú thông tin (không đổi SPEC)

---

## 1. Metadata và REQ

| Kiểm tra | Kết quả |
| :--- | :--- |
| Header `Version` SemVer hợp lệ | PASS (`0.2.0`, bump minor từ `0.1.0`) |
| Header `Status` | PASS (`DRAFT`) |
| `REQ-XXX` duy nhất, liên tục | PASS (REQ-001 đến REQ-043) |
| `AC-XX` duy nhất, liên tục | PASS (AC-01 đến AC-48) |
| Mọi REQ có `SHALL` và thuộc mẫu EARS | PASS (43/43) |
| Không còn `The WinNest SHALL` thiếu danh từ hệ thống (quy ước W-10 của lần lint trước) | PASS |
| Mọi REQ và NFR có ít nhất một AC tham chiếu | PASS (43/43 REQ, 8/8 NFR) |
| NFR có giá trị đo được | PASS (NFR không đổi so với v0.1.0) |
| Cụm mơ hồ (“nhanh chóng”, “linh hoạt”, “nếu cần thiết”) trong REQ | PASS (không có) |

## 2. Kiểm tra phần thay đổi

| Phần | Kiểm tra | Kết quả |
| :--- | :--- | :--- |
| REQ-001 | `WHEN` (mọi lối vào) có nhánh lỗi tương ứng: file không đọc được → REQ-002; không phải `.exe` → REQ-042; `WHILE` runtime chưa sẵn sàng | PASS |
| REQ-003 | Ràng buộc E-1 viết dạng `SHALL không`, có AC-48 | PASS |
| REQ-004 | Nhánh alias có AC (AC-16) | PASS, ghi chú I-01 |
| REQ-038 | `WHEN` thông báo truy cập file có `IF … THEN` khi người dùng chọn “Hủy”; thứ tự trước bước 1 có AC-46 | PASS |
| REQ-039 | Đổi bên nhận từ `embed-wine` sang `wine-run-exe`, khớp REQ-038 bước 4, AC-27, AC-28, AC-34 | PASS |
| REQ-042 | `WHEN` + `IF … THEN` dẫn chiếu `wine-run-exe` REQ-001; AC-36, AC-47 | PASS |
| REQ-043 | Ubiquitous + `IF … THEN` cho nguồn câu chữ chứa “Wine”; ngoại lệ (File Path, log, tài liệu) nêu rõ; AC-45 | PASS |
| Tham chiếu chéo | `embed-wine` SPEC v1.2.2, TASKS v1.1.0 (T009a); `wine-run-exe` SPEC v0.2.1, TASKS v1.1.1 (T002, T004, T009, T011) khớp file trên nhánh sau merge `f6e9a62`. Không còn tham chiếu `embed-wine` v1.1.0, T009 hay T014b ngoài phần ghi lịch sử (mục 10 T-1, Changelog, Change Impact Record) | PASS |
| Câu chữ hiển thị | Không còn nhận định R1–R3 hiển thị chữ “Wine”; chữ “Wine” trong REQ chỉ còn ở REQ-043 (nêu quy tắc) và ở phần nội bộ (evidence, REQ-011, REQ-035, REQ-038 ghi chú) | PASS |

## 3. Ghi chú thông tin (không đổi SPEC)

| ID | Ghi chú | Disposition đề xuất |
| :--- | :--- | :--- |
| I-01 | REQ-004 nhánh alias không có `IF … THEN` riêng; alias hỏng bị `wine-run-exe` REQ-001 từ chối trước khi tới bước phân tích. | Giữ nguyên: lỗi thuộc bên nhận file, đã dẫn chiếu. |
| I-02 | REQ-038 có hai `WHEN` và một `IF` trong cùng REQ, giống quy ước W-09 lần trước. | Giữ nguyên theo W-09. |
| I-03 | Mâu thuẫn với `wine-run-exe` REQ-001 (bắt đầu phiên ngay khi chọn file) là dependency D-5, không phải lỗi EARS của SPEC này. | Theo dõi ở D-5; chủ feature `wine-run-exe` quyết. |

## 4. Residual risk

- Lint không kiểm được SPEC của feature khác: tới khi `wine-run-exe` sửa REQ-001, hai SPEC đã khóa vẫn mâu thuẫn (D-5).
- Kiểm tra số thứ tự và trace REQ/NFR → AC chạy bằng script đọc file; kiểm tra EARS và nội dung là đọc thủ công.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: Lint `.sdd/features/pe-header-analysis/SPEC.md` v0.2.0 DRAFT — EARS, REQ/AC metadata, unwanted-behavior coverage, trace REQ/NFR → AC, tham chiếu chéo sau khi đồng bộ với `main`.
- Recommendation: Duyệt báo cáo lint này; sau đó Human review SPEC v0.2.0 bằng `/sdd-review --feature=pe-header-analysis --artifact=spec ...`.
- Evidence: SPEC v0.2.0 (mục 3, 4, 6, 7, 10); script kiểm tra trên file: 43 REQ liên tục, 48 AC liên tục, mọi REQ có `SHALL`, mọi REQ và NFR có AC; `wine-run-exe` SPEC v0.2.1 và `embed-wine` SPEC v1.2.2 trên nhánh sau merge `f6e9a62`.
- Risks and assumptions: Lint không kiểm tính đúng nghiệp vụ ngoài EARS/trace; D-5 phụ thuộc chủ feature khác.
- Alternatives considered: Sửa tiếp báo cáo lint v0.1.0 (không chọn vì báo cáo đó đã APPROVED cho phiên bản cũ); tách REQ-038 thành nhiều REQ (không chọn, trái quy ước W-09).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED` cho báo cáo lint này.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt báo cáo lint lần 2 cho SPEC v0.2.0: PASS, 0 error, 0 warning; giữ nguyên SPEC với ghi chú I-01 đến I-03
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-10T06:27:18+07:00
- Follow-up: /sdd-review --feature=pe-header-analysis --artifact=spec
