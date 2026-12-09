# SDD Audit — đợt sửa embed-wine

- Ngày: 2026-12-05
- Phạm vi: `/sdd-audit` cho `embed-wine` và `wine-run-exe` trên nhánh `fix/embed-wine`, trước commit "docs(sdd): update embed-wine to hide wine name and close adapter gaps"
- Lý do: `/git-validate` yêu cầu khi `PLAN.md`, `TASKS.md` của feature thay đổi
- Profile: `Status: APPROVED`; 3 lệnh swift `APPROVED`
- Kết quả: **Không có `FAIL`**. 9 `WARNING`, không chặn commit tài liệu. Check về code là `N/A` vì chưa có source.

## Kết quả theo rule

| Rule | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret và PII | PASS | Quét dòng thêm của diff với mẫu `sk-ant-`, `sk-proj-`, private key PEM, `ghp_`, `AKIA`, địa chỉ email, đường dẫn riêng, đuôi `.sql`: không có kết quả. |
| `SEC-02` access control | N/A | Ứng dụng desktop một người dùng. |
| `DATA-01` dữ liệu cốt lõi | PASS (mức Plan) | Xóa runtime không đi theo symlink; `Prefixes/` không bị xóa; log đang bị giữ không bị xóa hay cắt. Quyền truy cập file thật của chương trình Windows vẫn là rủi ro chấp nhận tạm. |
| `ARCH-01` chiều phụ thuộc | PASS (mức Plan) | Câu chữ ở Shared; Usecase chỉ qua port; adapter mới ở Infrastructure; App nối. |
| `ARCH-02` async/reliability | PASS (mức Plan) | Tải lại có giới hạn; cài nguyên tử; khóa log trước khi tạo tiến trình. |
| `ENG-01` `@ears` trace | PASS (mức governance) | Quy ước `embed-wine` TASKS mục 1; `wine-run-exe` T005 gắn `@ears` sang `embed-wine` REQ-018. Chưa có business method. |
| `ENG-02` error contract | PASS (mức Plan) | Lỗi theo loại, không lấy câu chữ của hệ thống. |
| `ENG-03` lệnh xác minh | PASS (mức governance) | Task code chỉ dùng 3 lệnh swift `APPROVED`. `xcodegen generate` vẫn chỉ được chạy ở T001. Audit không chạy build hay test. |
| Độ phủ requirement | PASS | `embed-wine`: 25 REQ trong PLAN và TASKS (`trace-embed-wine.md`); AC-40 giao `wine-run-exe` T005. |
| Cấu trúc TASKS | PASS | 28 task và 13 task đủ 13 mục; đồ thị phụ thuộc chung 41 task không vòng, không trỏ task lạ; không task `embed-wine` nào quá 4 giờ. |
| Spec lint | PASS | Lint lượt 8 cho SPEC v1.2.2; sau đó chỉ đổi header và review block; REQ-001–025, AC-01–40 liên tục. |

## Phát hiện (WARNING)

| ID | Vị trí | Phát hiện | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- |
| W-01 | `wine-run-exe` SPEC v0.2.0 (đầu file, mục ghi chú Q7, rủi ro) | Còn dẫn `embed-wine` SPEC v1.1.0, task T009, T016, và rủi ro "REQ-020, AC-28 còn chữ Wine" đã được sửa. | `/sdd-update` SPEC `wine-run-exe` (`patch`) |
| W-02 | `wine-run-exe` SPEC, bảng Error Handling và REQ-009 | Dòng "Ghi log thất bại khi WinNest đang mở: tiếp tục chạy, cảnh báo" đọc rộng hơn `embed-wine` REQ-018 mới (chỉ cảnh báo khi không tạo được file, không ghi được phần đầu, hoặc sắp hết đĩa). REQ-009 đòi log ghi đầy đủ sau khi thoát, trong khi `embed-wine` cho phép bỏ output nếu không tạo được log. | Làm rõ cùng lượt W-01, trước khi thực thi T005 |
| W-03 | `wine-run-exe` PLAN v0.1.0 mục 2.1, 9 | Còn tên task `embed-wine` cũ và câu "chưa sửa `embed-wine`". TASKS v1.1.0 thay các tham chiếu đó. | `/sdd-update` PLAN `wine-run-exe` |
| W-04 | profile mục 3 | `flock`, AppKit, CoreGraphics chưa được nêu. | Quyết khi duyệt lại profile sau T001 |
| W-05 | `embed-wine` SPEC | 444 dòng, quá giới hạn 300. Human chấp nhận ngoại lệ cho v1.2.2. | `embed-wine-pending-changes.md` mục 9 |
| W-06 | `embed-wine` TASKS T003b | Không nêu đích danh câu cảnh báo log và dung lượng; quyết định Q5 chỉ ghi ở TASKS `wine-run-exe`. | Khi thực thi T003b, đối chiếu Q5 |
| W-07 | `embed-wine` TASKS TQ3 (REQ-015) | Thư viện phụ thiếu chỉ được ghi log khi có phiên chạy. Human đã chấp nhận. | Xem lại khi thử tay |
| W-08 | `AGENTS.md`; `agents-edit.md` | Chưa sửa, đề xuất còn `PENDING`; XcodeGen chưa cài. `embed-wine` T001 sẽ `BLOCKED`. | Duyệt có peer review rồi áp dụng |
| W-09 | `embed-wine` TASKS mục 5 | AC-13, AC-14, AC-40 phụ thuộc `wine-run-exe`; `.app` và `xcodegen generate` còn `UNVERIFIED`. | Theo điều kiện hoàn tất; duyệt lại profile (TQ1) |

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: audit đợt sửa tài liệu `embed-wine` và TASKS `wine-run-exe`
- Recommendation: Không có `FAIL` nên commit tài liệu được tiếp tục. Xử lý W-01 đến W-03 trước khi thực thi task của `wine-run-exe`; W-08 trước T001.
- Evidence: quét diff; kiểm đồ thị phụ thuộc và trường bắt buộc bằng script; đọc các dòng dẫn chiếu `embed-wine` trong `wine-run-exe` SPEC, PLAN.
- Risks and assumptions: Audit chỉ đọc file. `PASS` về kiến trúc chỉ ở mức Plan. Quét secret dùng mẫu phổ biến.
- Alternatives considered: Coi W-01 đến W-03 là `STALE` chặn commit; không chọn vì các file đó không đổi trong commit này và chưa task nào chạy.
- Required human decision: Chấp nhận kết quả audit; quyết định thời điểm sửa W-01 đến W-03.

## Human Final Review

- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
