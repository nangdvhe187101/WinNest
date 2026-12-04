# SDD Audit — wine-run-exe (TASKS)

- Ngày: 2026-12-04
- Phạm vi: nhánh `feature/wine-run-exe-tasks`: `.sdd/features/wine-run-exe/TASKS.md`, `.sdd/README.md`, `.sdd/reviews/sync-wine-run-exe.md`, `.sdd/reviews/embed-wine-pending-changes.md`
- Lý do: `/git-validate` yêu cầu `/sdd-audit` khi `TASKS.md` của feature thay đổi
- Kết quả: **Không có `FAIL`**. 4 `WARNING`, không chặn commit tài liệu. Check về code là `N/A` vì chưa có source.

## Kết quả theo rule

| Rule | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret và PII | PASS | Quét 4 file với mẫu khóa, token, private key, đường dẫn `/Users/…`, địa chỉ email: không có kết quả. |
| `SEC-02` access control | N/A | Ứng dụng desktop một người dùng. |
| `DATA-01` dữ liệu cốt lõi | PASS (mức TASKS) | Task ghi `preferences.json` và dấu trong prefix có checkpoint; không task nào xóa prefix. |
| `ARCH-01` chiều phụ thuộc | PASS (mức TASKS) | File boundary theo đúng target; giao diện chỉ gọi Usecase. |
| `ARCH-02` async/reliability | PASS (mức TASKS) | T003 giới hạn và hủy quét; T008 xử lý bị ngắt và chờ chung. |
| `ENG-01` `@ears` trace | PASS (mức TASKS) | Quy ước ở mục 1; đóng audit trước (W-02). |
| `ENG-02` error contract | PASS (mức TASKS) | T002 gom câu chữ vào `RunMessages` có test. |
| `ENG-03` lệnh xác minh | PASS | 11 task code dùng 3 lệnh swift `APPROVED`; T012, T013 là thử tay, không có lệnh tự động. |
| Cấu trúc | PASS | 13 task đủ 13 mục, mỗi task không quá 4 giờ, tổng 45,5 giờ; AC-01 đến AC-45 và REQ-001 đến REQ-017 có task; task `embed-wine` được dẫn đều tồn tại. |

## Phát hiện (WARNING)

| ID | Vị trí | Phát hiện | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- |
| W-01 | TASKS T005; TASKS `embed-wine` | T005 ghi phụ thuộc `embed-wine`/T006a (`DiskSpacePort`), nhưng boundary của T006a chỉ có file Usecase. Không thấy task `embed-wine` nào viết adapter cho `DiskSpacePort`; `ClockPort` cũng vậy. Cùng loại thiếu với `LogStorePort` (Q3). | Human quyết có thêm hai adapter này vào lần sửa `embed-wine` không. |
| W-02 | `.sdd/reviews/agents-edit.md`, `AGENTS.md` | Đề xuất còn `PENDING`, `AGENTS.md` còn `2.0.0`. | Ghi peer review và áp dụng trước `embed-wine`/T001. |
| W-03 | Profile mục 3 | AppKit, CoreGraphics chưa nêu trong profile (còn từ audit trước, W-03). | Quyết khi duyệt lại profile. |
| W-04 | Header `TASKS.md` | Còn `Version: 1.0.0 (DRAFT)`, `Status: DRAFT` trong khi Human Final Review `APPROVED`. | Chỉ gây nhầm khi đọc; `/sdd-review` không sửa header. |

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: audit trước commit "docs(sdd): add wine-run-exe tasks"
- Recommendation: Không có `FAIL` nên commit tài liệu được tiếp tục. W-01 nên quyết trước khi sửa `embed-wine`; W-02 trước khi viết code.
- Evidence: quét 4 file; đối chiếu số task, giờ, lệnh, AC, REQ và task `embed-wine` được dẫn; đọc boundary của các task adapter trong TASKS `embed-wine`.
- Risks and assumptions: Audit chỉ đọc file. `PASS` của các rule kiến trúc phải audit lại khi có code. W-01 dựa trên nội dung TASKS, chưa có code để xác nhận adapter đặt ở đâu.
- Alternatives considered: Sửa luôn TASKS hoặc danh sách `embed-wine` theo W-01; không làm vì ngoài quyết định Human vừa ghi.
- Required human decision: Chấp nhận kết quả audit; quyết định W-01.

## Human Final Review

- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
