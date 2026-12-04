# SDD Lint lượt 3 — wine-run-exe

- Ngày: 2026-12-04
- Target: `.sdd/features/wine-run-exe/SPEC.md` v0.2.0, `Status: DRAFT` (sửa theo CONTEXT v0.2.0 APPROVED, nang, 2026-12-04T21:48:26+07:00)
- Kết quả: **Không có lỗi (ERROR).** Một cảnh báo đã sửa ngay (không thêm hành vi). 5 cảnh báo cần Human quyết định. Hai báo cáo lint trước áp dụng cho v0.1.0.

## Kiểm tra đạt

| Mục | Kết quả |
| :--- | :--- |
| Metadata | Version `0.2.0`, `Status: DRAFT`; một review block, `PENDING` |
| Đánh số | REQ-001 đến REQ-016, NFR-01 đến NFR-05, AC-01 đến AC-40: duy nhất, liên tục |
| Mẫu EARS | 16/16 REQ đúng mẫu |
| Unwanted coverage | Mọi `WHEN`/`WHILE` có `IF ... THEN`. Nhánh `IF` mới đều có AC: REQ-013 (AC-35, AC-36, AC-37), REQ-014 (AC-29, AC-30), REQ-015 (AC-36, AC-38), REQ-016 (AC-39, AC-40) |
| Phù hợp CONTEXT v0.2.0 | Q16–Q22, B1–B4, bổ sung C4, C5 và ngoài phạm vi (file nén, danh sách ứng dụng đã cài, icon trong danh sách) đều có trong SPEC |

## Đã sửa ngay

| ID | Vị trí | Sửa |
| :--- | :--- | :--- |
| L3-01 | REQ-001 | Câu "Mục được chọn là thư mục … được xử lý theo REQ-013" không theo mẫu EARS; chuyển thành ghi chú dưới REQ-001, nội dung giữ nguyên |

## Cần Human quyết định

| ID | Vị trí | Phát hiện | Đề xuất |
| :--- | :--- | :--- | :--- |
| L3-02 | REQ-013, NFR-05 | "10.000 mục" chưa nói rõ mục là gì | Đếm cả file và thư mục đã duyệt |
| L3-03 | Mục 5, quy tắc gợi ý | CONTEXT Q18 nói "nông hơn và tên giống tên thư mục lên đầu" nhưng không nói cái nào ưu tiên trước, và "giống" chưa đo được. SPEC đang viết: tên **trùng** (không phân biệt hoa thường) tên thư mục được chọn đứng trước, rồi mới tới cấp nông hơn | Giữ như SPEC đang viết |
| L3-04 | Mục 5, quy tắc gợi ý | Nhóm dưới chỉ xét tên file. File nằm trong thư mục con có tên như `updater`, `redist` (ví dụ `updater/GUP.exe`) vẫn ở nhóm trên, chỉ xếp sau nhờ cấp sâu hơn | Xét cả tên các thư mục trên đường dẫn tương đối |
| L3-05 | REQ-013 | Chưa nói file và thư mục ẩn (tên bắt đầu bằng dấu chấm) có được quét không | Bỏ qua file và thư mục ẩn |
| L3-06 | REQ-013, REQ-014 | Chưa nói khi đang quét hoặc đang hiện danh sách mà người dùng thả hay chọn mục mới thì sao | Hủy lượt quét hoặc danh sách cũ, xử lý mục mới |

Ghi chú từ lượt 2 còn để Human quyết: N-01 (thì quá khứ ở vế cuối REQ-009).

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: lint lượt 3 `.sdd/features/wine-run-exe/SPEC.md` v0.2.0 DRAFT
- Recommendation: Human quyết định L3-02 đến L3-06; Agent sửa SPEC theo quyết định rồi lint lại trước khi duyệt SPEC.
- Evidence: từ khóa EARS từng REQ, đánh số REQ/NFR/AC, đối chiếu nhánh `IF` với AC, đối chiếu với CONTEXT v0.2.0 (Q16–Q22, B1–B4).
- Risks and assumptions: Lint không kiểm tính khả thi; quy tắc gợi ý và giới hạn quét chưa thử trên thư mục thật. L3-02 đến L3-06 nếu sửa sẽ thêm hoặc chốt hành vi, nên cần Human.
- Alternatives considered: Agent tự chọn theo đề xuất và sửa luôn; không làm vì Human yêu cầu chỉ sửa cảnh báo không thêm hành vi.
- Required human decision: Chọn cho L3-02 đến L3-06 (và N-01 nếu muốn).

## Human Final Review

- Status: APPROVED
- Decision: L3-02 dem ca file va thu muc. L3-03 ten trung ten thu muc duoc chon dung truoc, roi toi cap nong hon. L3-04 xet ca ten thu muc tren duong dan, chi trong pham vi thu muc duoc chon. L3-05 bo qua file va thu muc an. L3-06 huy luot cu va xu ly muc moi, neu muc moi bi tu choi thi giu luot cu. N-01 sua cau, khong doi y
- Reviewer: nang
- Reviewed at: 2026-12-04T21:52:57+07:00
- Follow-up: Sua SPEC, chay lai sdd-lint, roi cho duyet SPEC
