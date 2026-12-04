# SDD Audit — wine-run-exe

- Ngày: 2026-12-04
- Phạm vi: nhánh `feature/wine-run-exe`, các file sắp commit: `.sdd/features/wine-run-exe/PLAN.md`, `.sdd/README.md`, `.sdd/reviews/sync-wine-run-exe.md`
- Lý do: `/git-validate` yêu cầu `/sdd-audit` khi `PLAN.md` của feature thay đổi
- Profile: Human Final Review `APPROVED` (nang, 2026-12-04T04:10:57+07:00); 3 lệnh swift `APPROVED`
- Kết quả: **Không có `FAIL`**. 4 `WARNING`, không chặn commit tài liệu. Check về code là `N/A` vì chưa có source.

## Kết quả theo rule

| Rule | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret và PII | PASS | Quét 3 file với mẫu `sk-ant-`, `sk-proj-`, private key PEM, `ghp_`, `AKIA`, địa chỉ email, đường dẫn `/Users/…`, tên dự án và file riêng đã gặp khi thử: không có kết quả. |
| `SEC-02` access control | N/A | Ứng dụng desktop một người dùng (SPEC mục 2). |
| `DATA-01` dữ liệu cốt lõi | PASS (mức Plan) | `preferences.json` ghi theo cách ghi nguyên tử của `embed-wine`; prefix không bị xóa (PLAN mục 8). Chương trình người dùng chạy sửa được file thật: xem W-01. |
| `ARCH-01` chiều phụ thuộc | PASS (mức Plan) | PLAN mục 3: quyết định ở Usecase qua port; Infrastructure hiện thực port; Interface gọi Usecase. |
| `ARCH-02` async/reliability | PASS (mức Plan) | Quét hủy được và có giới hạn; một lần chuẩn bị prefix cho mọi phiên đang chờ; bị ngắt thì chạy lại. |
| `ENG-01` `@ears` trace | WARNING | Xem W-02. Chưa có business method. |
| `ENG-02` error contract | PASS (mức Plan) | Câu chữ tập trung ở `RunMessages`, có test; không lộ stack trace (NFR-03). |
| `ENG-03` lệnh xác minh | PASS (mức governance) | PLAN chỉ dùng 3 lệnh swift `APPROVED`. Thử nghiệm mục 7 chạy trong thư mục tạm theo đồng ý riêng của Human, không phải lệnh xác minh của dự án. |
| Độ phủ requirement | PASS | REQ-001 đến REQ-017 có trong PLAN mục 4; AC-01 đến AC-45 có trong Consistency Map. |

## Phát hiện (WARNING)

| ID | Vị trí | Phát hiện | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- |
| W-01 | PLAN mục 8, 11 | Chương trình Windows đọc, ghi được file thật; chấp nhận tạm. | A3/A4 quyết lại trước phát hành. |
| W-02 | PLAN | Không nhắc `@ears` cho business method. | Ghi vào quy ước chung của TASKS và từng task Usecase. |
| W-03 | PLAN mục 1, 3 | Dùng AppKit (`NSOpenPanel`), CoreGraphics, `getpgid`, `flock`; profile chỉ liệt kê SwiftUI và một số framework, không nêu các mục này (không có package bên thứ ba). | Human quyết có thêm vào profile mục 3 khi duyệt lại sau `embed-wine` T001. |
| W-04 | PLAN mục 2.1; `embed-wine` PLAN, TASKS | PLAN này cần `LaunchUseCase`, `ProcessRunner`, T014b khác với bản `embed-wine` đang duyệt. | Sửa `embed-wine` một lần trên nhánh riêng (đã quyết) trước khi thực thi task phụ thuộc. |

Ghi chú: header `PLAN.md` còn `Version: 0.1.0 (DRAFT)` trong khi `Status: APPROVED`, giống `embed-wine`.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: audit feature `wine-run-exe` trước commit "docs(sdd): add wine-run-exe plan"
- Recommendation: Không có `FAIL` nên commit tài liệu được tiếp tục. W-02 xử lý ở TASKS; W-04 trước khi thực thi; W-01 trước phát hành.
- Evidence: kết quả quét secret, email, đường dẫn riêng; đối chiếu REQ và AC giữa SPEC và PLAN; đọc profile và header governance.
- Risks and assumptions: Audit chỉ đọc file. `PASS` của các rule kiến trúc chỉ ở mức Plan; phải audit lại khi có code.
- Alternatives considered: Coi W-03 là `CONFIGURATION GAP` chặn commit; không chọn vì đều là API của macOS, không phải package hay lệnh mới.
- Required human decision: Chấp nhận kết quả audit; quyết định W-03.

## Human Final Review

- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
