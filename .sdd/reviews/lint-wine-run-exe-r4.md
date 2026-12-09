# SDD Lint lượt 4 — wine-run-exe

- Ngày: 2026-12-04
- Target: `.sdd/features/wine-run-exe/SPEC.md` v0.2.0, `Status: DRAFT`, sau khi sửa theo `.sdd/reviews/lint-wine-run-exe-r3.md` (APPROVED, nang, 2026-12-04T21:52:57+07:00)
- Kết quả: **Không có lỗi (ERROR), không có cảnh báo (WARNING).** Không có hành vi mới cần Human quyết định. Agent không tự duyệt SPEC.

## Đối chiếu quyết định lượt 3

| ID | Sửa trong SPEC |
| :--- | :--- |
| L3-02 | REQ-013, NFR-05: 10.000 mục tính cả file và thư mục; AC-45 |
| L3-03 | Quy tắc gợi ý mục 5, bậc 2 rồi bậc 3: tên trùng tên thư mục được chọn (không phân biệt hoa thường) đứng trước, rồi tới cấp nông hơn |
| L3-04 | Quy tắc gợi ý bậc 1 xét tên file và tên thư mục trên đường dẫn tương đối, không tính chính thư mục được chọn và các thư mục bên trên; AC-26 (`updater/GUP.exe` ở nhóm dưới), AC-41 |
| L3-05 | REQ-013 bỏ qua file, thư mục ẩn (tên bắt đầu bằng dấu chấm); AC-42 |
| L3-06 | Thêm REQ-017: mục mới được chấp nhận thì hủy lượt cũ; mục mới bị từ chối theo REQ-001, REQ-002, REQ-003 hoặc REQ-016 thì giữ lượt cũ và hiện lý do; AC-43, AC-44; thêm vào Data Model và Error Handling |
| N-01 | REQ-009 viết lại ở thì hiện tại, WinNest làm chủ ngữ, không đổi ý |

Sửa câu chữ không đổi hành vi: AC-45 nêu ví dụ số cụ thể.

## Kiểm tra lượt 4

| Mục | Kết quả |
| :--- | :--- |
| Metadata | Version `0.2.0`, `Status: DRAFT`; một review block, `PENDING` |
| Đánh số | REQ-001 đến REQ-017, NFR-01 đến NFR-05, AC-01 đến AC-45: duy nhất, liên tục |
| Mẫu EARS | 17/17 REQ đúng mẫu; không còn mệnh đề có chủ ngữ ngoài WinNest |
| Unwanted coverage | Mọi `WHEN`/`WHILE` có `IF ... THEN`; nhánh `IF` của REQ-017 có AC-44 |
| Từ mơ hồ | "giống" đã thay bằng "trùng"; không thấy từ mơ hồ khác |

## Ghi chú

- Trong REQ-017, "bị từ chối" gồm cả REQ-016 (không đọc được thư mục mới). Agent hiểu đây là một trường hợp "từ chối" theo quyết định L3-06; Human xem lại khi duyệt SPEC.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: lint lượt 4 `.sdd/features/wine-run-exe/SPEC.md` v0.2.0 DRAFT
- Recommendation: SPEC sẵn sàng để Human duyệt bằng `/sdd-review --feature=wine-run-exe --artifact=spec`.
- Evidence: từ khóa EARS từng REQ, đánh số REQ/NFR/AC, đối chiếu nhánh `IF` với AC, đối chiếu từng quyết định lượt 3 với nội dung SPEC.
- Risks and assumptions: Lint không kiểm tính khả thi. REQ-009, REQ-012, hành vi alias, hỏi quyền của macOS, quy tắc gợi ý và giới hạn quét vẫn chưa kiểm trên máy thật.
- Alternatives considered: Không tính REQ-016 là "từ chối" trong REQ-017; không chọn vì thư mục không đọc được thì không có gì để thay lượt cũ.
- Required human decision: Chấp nhận kết quả lint lượt 4.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan lint luot 4
- Reviewer: nang
- Reviewed at: 2026-12-04T21:55:20+07:00
- Follow-up: Duyet SPEC
