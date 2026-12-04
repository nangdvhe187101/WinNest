# SDD Lint — wine-run-exe

- Ngày: 2026-12-04
- Target: `.sdd/features/wine-run-exe/SPEC.md` v0.1.0, `Status: DRAFT`
- Kết quả: **Không có lỗi (ERROR).** 8 cảnh báo (WARNING), không chặn review. Agent không sửa SPEC.

## Kiểm tra đạt

| Mục | Kết quả |
| :--- | :--- |
| Metadata | Header có Version `0.1.0` (SemVer hợp lệ), `Status: DRAFT`, Depth, Risk posture |
| `REQ-XXX` | REQ-001 đến REQ-012, duy nhất và liên tục; NFR-01 đến NFR-04; AC-01 đến AC-17 |
| Mẫu EARS | 12/12 REQ thuộc mẫu EARS: Event-driven (001, 004, 005, 006, 009), State-driven (003, 008), Optional (trong 005), Unwanted (002, 007), Ubiquitous (010, 011, 012) |
| Unwanted coverage | Mọi `WHEN` (REQ-001, 004, 005, 006, 009) và `WHILE` (REQ-003, 008) có `IF ... THEN` tương ứng |
| Từ mơ hồ | Không thấy "nhanh chóng", "linh hoạt", "nếu cần thiết", "phù hợp" |
| NFR đo được | NFR-02, NFR-03, NFR-04 kiểm được bằng AC. NFR-01 không có chỉ tiêu theo quyết định Human S8a (đã ghi lý do) |

## Cảnh báo

| ID | Vị trí | Phát hiện | Đề xuất (chờ Human quyết) |
| :--- | :--- | :--- | :--- |
| L-01 | REQ-009 (dòng 79) | Mệnh đề `IF ... THEN` có chủ ngữ là "chương trình của phiên đó", không phải WinNest; mệnh đề chính có chủ ngữ là "log". EARS yêu cầu chủ ngữ là hệ thống. | "WHEN người dùng thoát WinNest trong khi còn phiên đang chạy, WinNest SHALL không dừng và không can thiệp vào các chương trình đó, và SHALL bảo đảm log của các phiên đó tiếp tục được ghi đầy đủ tới khi chương trình kết thúc. IF việc ghi log của một phiên thất bại sau khi WinNest đã thoát, THEN WinNest SHALL đã khởi chạy phiên theo cách lỗi ghi log không làm dừng chương trình." Hoặc chuyển ý sau vào mục 9 cho PLAN. |
| L-02 | REQ-011 (dòng 87) | Vế "nội dung log SHALL giữ nguyên" có chủ ngữ là log. | "... trừ màn hình xem log; WinNest SHALL ghi và hiện nội dung log nguyên văn, không che hay sửa tên." |
| L-03 | REQ-012 (dòng 91) | "Dùng bình thường" chỉ được định nghĩa ở glossary của CONTEXT, không có trong SPEC. | Thêm câu dẫn chiếu: "dùng bình thường" theo CONTEXT glossary (giao diện WinNest và hộp thoại tự hiện khi cài và chạy phần mềm, không gồm màn hình xem log). |
| L-04 | REQ-005 | "Nhận biết chương trình đã bắt đầu" chưa có định nghĩa kiểm được; đã chuyển cho PLAN ở mục 9. AC-08 vì vậy chưa có điểm kết thúc rõ. | Giữ, nhưng PLAN phải ghi định nghĩa đo được và cập nhật AC-08 bằng `/sdd-update` nếu đổi nghĩa. |
| L-05 | REQ-005 và mục 5 | Bảng chuyển trạng thái có "đang chuẩn bị → đã kết thúc" (chương trình kết thúc trước khi được nhận biết), nhưng REQ-005, REQ-006 không nêu trường hợp này. | Thêm vào REQ-006: "kể cả khi phiên còn ở trạng thái Đang chuẩn bị". |
| L-06 | REQ-001, REQ-002 | Thiếu edge case: thả một thư mục hoặc gói có tên kết thúc bằng `.exe`; alias macOS trỏ tới file `.exe`. | Thêm vào REQ-001: "IF mục được chọn không phải file thường (thư mục, gói, alias), THEN WinNest SHALL không chạy và hiện lý do." Hoặc ghi là approved assumption. |
| L-07 | Mục 7 | Một số nhánh `IF` không có AC: REQ-004 đóng thông báo mà không bấm nút và không ghi nhớ được xác nhận; REQ-006 không lấy được mã thoát; REQ-009 ghi log thất bại sau khi thoát. | Thêm AC tương ứng hoặc ghi lý do không kiểm. |
| L-08 | AC-15 | Chưa nêu cách làm một chương trình bị sập để kiểm REQ-012; báo cáo Q12 bước 6 cũng chưa chắc lệnh thử gây sập. | PLAN hoặc thiết kế ca thử tay nêu chương trình hoặc cách gây sập cụ thể. |

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: lint `.sdd/features/wine-run-exe/SPEC.md` v0.1.0 DRAFT
- Recommendation: Không có lỗi chặn. Đề xuất sửa L-01, L-02, L-03, L-05, L-06, L-07 trong SPEC trước khi duyệt (đang `DRAFT`, sửa trực tiếp, không cần `/sdd-update`); L-04 và L-08 để PLAN xử lý.
- Evidence: đối chiếu từ khóa EARS từng REQ (dòng 47–91), đánh số REQ/NFR/AC, header metadata, quét từ mơ hồ, đối chiếu nhánh `IF` với bảng AC.
- Risks and assumptions: Lint chỉ kiểm hình thức và độ phủ, không kiểm tính khả thi (REQ-009, REQ-012 vẫn chờ PLAN chứng minh). L-06 nếu sửa sẽ thêm hành vi mới, cần Human đồng ý.
- Alternatives considered: Coi L-01 là ERROR; không chọn vì ý nghĩa rõ, chỉ lệch chủ ngữ.
- Required human decision: Chọn cảnh báo nào sửa trong SPEC, cảnh báo nào chấp nhận.

## Human Final Review

- Status: APPROVED
- Decision: Sua L-01, L-02, L-03, L-05, L-06, L-07 ngay trong SPEC. L-04 va L-08 chap nhan, xu ly o PLAN. Hanh vi tu de xuat o REQ-004 duoc giu.
- Reviewer: nang
- Reviewed at: 2026-12-04T21:36:26+07:00
- Follow-up: Sua SPEC DRAFT, chay lai sdd-lint, roi cho duyet SPEC
