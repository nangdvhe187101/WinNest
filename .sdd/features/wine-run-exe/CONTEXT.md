# CONTEXT — wine-run-exe

# Version: 0.1.0 (DRAFT)
# Status: APPROVED
# Feature: wine-run-exe
# Ngày tạo: 2026-12-04

---

## Intent Packet

- WHAT: Người dùng macOS đưa file chương trình Windows (`.exe`) của mình vào WinNest bằng nút chọn file hoặc kéo thả, và WinNest chạy nó bằng thành phần tương thích mà `embed-wine` đã cài. Người dùng chỉ thấy WinNest hỗ trợ họ; ứng dụng Windows giữ tên và icon gốc. Khi đang chuẩn bị, người dùng biết WinNest đang làm việc; khi không khởi chạy được, người dùng biết bước tiếp theo.
- WHY: Giá trị với người dùng cuối nằm ở việc chạy được phần mềm Windows của chính họ mà không gõ lệnh và không phải biết lớp tương thích bên dưới là gì.
- Definition of Done:
  - Người dùng chạy được một file `.exe` bằng nút chọn file hoặc kéo thả, không gõ lệnh terminal, không phải nhập đối số hay chọn thư mục làm việc (thư mục làm việc là thư mục chứa file `.exe`).
  - Chỉ nhận `.exe`, gồm cả bộ cài dạng `.exe`.
  - Trong giai đoạn chuẩn bị có một trạng thái "đang chuẩn bị" cho tới khi chương trình được khởi chạy; câu chữ không dùng chữ "Wine".
  - Chương trình kết thúc với mã khác 0 được hiện trung tính là "đã kết thúc", kèm mã thoát và đường tới log, không gọi là lỗi.
  - Khi không khởi chạy được, người dùng nhận thông báo và bước tiếp theo (theo `embed-wine` REQ-017).
  - Chạy được nhiều chương trình cùng lúc, mỗi lần chạy một phiên và một log.
  - Thoát WinNest thì chương trình Windows đang chạy tiếp tục chạy, WinNest không can thiệp, và log của phiên đó vẫn được ghi đầy đủ.
  - Nơi nào `embed-wine` hiện "Wine không khởi động được", người dùng thấy "WinNest chưa khởi chạy được phần mềm Windows" (sửa ở SPEC `embed-wine`).
  - Trước lần chạy đầu, người dùng thấy một lần thông báo rằng chương trình Windows đọc và ghi được file trên máy; câu chữ không dùng chữ "Wine".
  - Khi dùng bình thường, người dùng cuối không thấy tên hay logo Wine trên giao diện của WinNest và trên các hộp thoại do lớp tương thích tự hiện (ví dụ chuẩn bị môi trường, chương trình bị sập). Màn hình xem log không thuộc phạm vi này: log giữ nguyên nội dung kỹ thuật. Wine chỉ được nêu ở trang Giấy phép kèm thông tin theo LGPL; trang đó thuộc một feature riêng, làm trước phát hành.
  - Ứng dụng Windows giữ tên và icon gốc của nó. Mức đạt được trên Dock và thanh menu: Q12.
  - Nghiệm thu: chạy được Notepad++ bản portable trên máy thử M1 Pro.
- Boundaries (bao gồm): chức năng A2 — chạy file `.exe` bằng Wine runtime đã cài; ẩn tên và logo Wine trên giao diện và hộp thoại tự hiện liên quan tới những gì feature này làm. Yêu cầu ẩn tên cũng áp dụng cho `embed-wine`, được thực hiện bằng cách cập nhật SPEC của feature đó.
- Exclusions: A3, A4 (môi trường ứng dụng); A5 (thư viện runtime); A6 (đồ họa); A7; A8 (dừng và log). Không làm lại việc tải, kiểm chứng, cài, rollback Wine của `embed-wine`. Đổi tên và icon mà Wine hiện trên Dock hoặc thanh menu thuộc phần đóng gói app, chưa nằm trong A1–A8. Không nhận `.msi`, `.bat`, `.lnk`; không mở trực tiếp từ Finder; không giới hạn quyền truy cập file. Trang Giấy phép (feature riêng). Ẩn tên Wine trong nội dung log. Tự build hoặc sửa Wine.
- Decision owner: Human project owner (nang).

## Quan hệ với embed-wine (đã duyệt, không được mâu thuẫn)

| Đã có trong `embed-wine` | Nội dung | Ảnh hưởng tới `wine-run-exe` |
| :--- | :--- | :--- |
| REQ-016 | Chạy Wine từ bản đã cài, không cần mạng | Kế thừa |
| REQ-017 | Chạy phần mềm Windows qua Wine; Wine không khởi động được → thông báo và bước tiếp theo | **Trùng phần lõi của A2** — cần quyết định Q1 |
| REQ-018, NFR-06 | Ghi log mỗi phiên chạy, xoay vòng log (tổng 50 MiB, PLAN Q6) | Áp dụng cho mọi lần chạy; A2 không thêm tính năng log (A8 ngoài phạm vi) |
| REQ-001, 003, 014, 015, 020 | Điều kiện trước khi Wine chạy được | Tiền điều kiện, không viết lại |
| PLAN Q8 | Lỗi khởi động ở REQ-017 là không tạo được process `wine`; không dùng exit code của phần mềm Windows | Khớp với ghi chú exit=1 |
| PLAN mục 3, TASKS T009, T014b, T016 | `LaunchUseCase`, màn hình chọn `.exe`, thử tay Notepad và Notepad++ | Đã được lập task; A2 không được lập task trùng |
| PLAN Q1, audit W-01 | `Z:` → `/` và thư mục cá nhân nối vào prefix: rủi ro chấp nhận tạm cho `embed-wine`; quyết định lại ở CONTEXT `app-environment` và trước phát hành | Kế thừa, thêm thông báo một lần (Q10) |
| REQ-018 | WinNest ghi toàn bộ stdout, stderr của mỗi phiên chạy | Phải giữ đúng cả khi chương trình chạy tiếp sau khi thoát WinNest (Q14); cách làm chờ PLAN chứng minh. Nội dung log không bị che tên (Q13) |
| REQ-020, AC-28 | Thông báo nguyên văn "Wine không khởi động được" | Đổi thành "WinNest chưa khởi chạy được phần mềm Windows" qua `/sdd-update` SPEC `embed-wine` (D1, D2); chưa thực hiện |

Trạng thái phụ thuộc (2026-12-04): `embed-wine` có SPEC, PLAN, TASKS `APPROVED`; chưa task nào chạy, repository chưa có code Swift.

## Bằng chứng từ thử nghiệm

| Quan sát | Nguồn | Mức chắc chắn |
| :--- | :--- | :--- |
| `wineboot --init` chạy trước ứng dụng ở **mỗi phiên Wine mới**, kể cả khi prefix đã có; mất khoảng 8–10 giây | Báo cáo kiểm chứng 9.5 | Đã quan sát, một máy |
| Lần đầu tạo prefix: prefix khoảng 333 MiB; thời gian tạo mới chưa đo riêng trong báo cáo | Báo cáo kiểm chứng 9.2 | Dung lượng đã đo; thời gian chưa đo |
| Prefix mặc định ánh xạ `Z:` → `/` và liên kết Desktop, Documents, Downloads, Music, Pictures, Videos tới thư mục cá nhân | Báo cáo kiểm chứng 9.4 | Đã quan sát |
| Human tự chạy Notepad trong Terminal: cửa sổ hiện, gõ tiếng Việt được, lệnh trả `exit=1`; nguyên nhân chưa rõ | Human cung cấp ngày 2026-12-04 khi tạo Context này | Chưa có trong báo cáo kiểm chứng (mục 9.6 ghi exit code "không ghi lại"); xem Q7 |
| Lần Agent dừng Notepad bằng `wineserver -k` cũng nhận exit code 1 | Báo cáo kiểm chứng 9.5 | Đã quan sát; không suy ra được nguyên nhân lần của Human |
| Font trong Notepad khó đọc | Báo cáo kiểm chứng 9.6 | Thuộc `embed-wine` T019, ngoài phạm vi A2 |
| Gói runtime có chuỗi "Wine" trong thành phần giao diện (ví dụ hộp thoại cập nhật cấu hình, hộp thoại lỗi khi chương trình sập, hộp thoại About) | Quét chuỗi tĩnh các file trong gói ngày 2026-12-04, không chạy | Chuỗi có tồn tại; khi nào hiện ra: **chưa kiểm chứng** |
| Tên và icon trên Dock, thanh menu khi chạy một ứng dụng Windows | — | **Chưa kiểm chứng** |
| Chạy `.exe` ngoài các chương trình có sẵn trong Wine (kể cả chương trình 32-bit) | — | **Chưa kiểm chứng** |
| macOS có hỏi quyền khi WinNest hoặc Wine đọc file trong thư mục cá nhân | — | **Chưa kiểm chứng** |

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Chương trình Windows | File `.exe` do người dùng cung cấp, gồm cả bộ cài đặt dạng `.exe`. |
| Wine runtime | Bản Wine đã cài và còn dùng được, do `embed-wine` quản lý. Từ dùng trong tài liệu nội bộ; không hiển thị cho người dùng cuối. |
| Dùng bình thường | Giao diện của WinNest và các hộp thoại do lớp tương thích tự hiện trong lúc người dùng cuối cài và chạy phần mềm. Không gồm màn hình xem log. |
| Trang Giấy phép | Nơi duy nhất trong sản phẩm nêu Wine cho người dùng cuối, kèm thông tin theo LGPL. Thuộc feature riêng, làm trước phát hành. |
| Prefix | Môi trường Windows của Wine (ổ C ảo và cấu hình). `embed-wine` dùng một prefix mặc định; quản lý nhiều môi trường là A3/A4. |
| Giai đoạn chuẩn bị | Khoảng Wine khởi tạo trước khi chương trình của người dùng bắt đầu (`wineboot`). |
| Phiên chạy | Một lần người dùng yêu cầu chạy một chương trình; có một log riêng (REQ-018). |
| Khởi chạy thất bại | WinNest không bắt đầu được Wine. Khác với việc chương trình tự kết thúc với mã khác 0. |

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- Yêu cầu chạy: chương trình được chọn, thời điểm.
- Phiên chạy: đang chuẩn bị → đã khởi chạy → đã kết thúc (kèm mã thoát); hoặc khởi chạy thất bại. Nhiều phiên có thể cùng tồn tại.
- Xác nhận đã xem thông báo truy cập file: ghi nhớ để chỉ hiện một lần.

## Stakeholder và decision maker

- Người dùng cuối: không biết kỹ thuật, muốn chạy phần mềm Windows của mình.
- nang: decision owner; người duy nhất có Mac.
- Ba thành viên không có Mac: peer review và thiết kế ca thử tay.

## Business/technical constraint

- Dự án không giới hạn thời gian (quyết định Human tại TASKS `embed-wine`, 2026-12-04; thay ghi chú "dưới 1 tháng" ở CONTEXT `embed-wine`).
- Chỉ một máy Mac M1 Pro; Mac Intel deferred.
- Không đưa file Wine hoặc phần mềm thử vào repository.
- Chạy file thật trên máy của Human chỉ khi Human cho phép.

## Architecture Profile preflight

- Profile: `.sdd/architecture-profile.md` v2.0.0 `Status: APPROVED`.
- Context này giữ core-only baseline, không chọn thêm binding.
- Unknown liên quan: T001 của `embed-wine` sẽ đưa profile về `PENDING HUMAN REVIEW` để ghi kết quả lệnh thật.
- Không thấy evidence mâu thuẫn profile.

## Open questions và disposition

Human trả lời Q1–Q11 và Q13–Q15 ngày 2026-12-04.

Quyết định kèm theo: D1 — yêu cầu ẩn tên Wine áp dụng cả cho `embed-wine`, sửa SPEC bằng `/sdd-update` (chưa sửa); D2 — câu thay thế là "WinNest chưa khởi chạy được phần mềm Windows"; D3 — kiểm chứng Q12 trước `/sdd-spec`.

| # | Vấn đề | Quyết định | Disposition |
| :--- | :--- | :--- | :--- |
| Q1 | Quan hệ với REQ-017, REQ-018 | (a) `embed-wine` làm lần chạy cơ bản; `wine-run-exe` chỉ đặc tả phần bổ sung và dẫn chiếu | RESOLVED |
| Q2 | Cách đưa file vào | (b) Nút chọn file và kéo thả | RESOLVED |
| Q3 | Loại file | (a) Chỉ `.exe`, gồm bộ cài `.exe` | RESOLVED |
| Q4 | Đối số, thư mục làm việc | (a) Không nhập đối số; thư mục làm việc là thư mục chứa file | RESOLVED |
| Q5 | Trạng thái chuẩn bị | (a) Một trạng thái "đang chuẩn bị", không dùng chữ "Wine" | RESOLVED; cách nhận biết chuẩn bị đã xong kiểm chứng ở PLAN |
| Q6 | Mã thoát khác 0 | (a) "Đã kết thúc", kèm mã thoát và đường tới log, không gọi là lỗi | RESOLVED |
| Q7 | Cách đóng Notepad ở lần `exit=1` | (c) Không nhớ | DEFERRED — đo lại ở `embed-wine` T016, ghi vào báo cáo thử tay |
| Q8 | Chạy đồng thời | (a) Cho chạy nhiều chương trình, mỗi lần một phiên và một log | RESOLVED |
| Q9 | Thoát WinNest khi còn chương trình chạy | (a) Chương trình tiếp tục chạy | RESOLVED; hệ quả với log ở Q14 |
| Q10 | Rủi ro truy cập file | (b) Kế thừa rủi ro chấp nhận tạm; thông báo một lần trước lần chạy đầu, không dùng chữ "Wine" | RESOLVED; quyết định lại ở `app-environment` và trước phát hành |
| Q11 | Phần mềm nghiệm thu | (a) Notepad++ bản portable | RESOLVED |
| Q12 | Dock và thanh menu có hiện tên hoặc logo Wine khi chạy ứng dụng Windows không; tên và icon gốc của ứng dụng có hiện không | Chưa biết. Đổi tên và icon thuộc phần đóng gói app, chưa nằm trong A1–A8. Kiểm chứng bằng chạy thật **trước `/sdd-spec`** (D3), gồm cả các hộp thoại tự hiện ở Q13; mỗi lần chạy cần Human cho phép | DEFERRED — bắt buộc xong trước `/sdd-spec` |
| Q13 | "Dùng bình thường" gồm những gì | (b) Giao diện WinNest và hộp thoại do lớp tương thích tự hiện; log giữ nguyên | RESOLVED; che được hộp thoại hay không chờ kiểm chứng Q12 |
| Q14 | Log khi chương trình chạy tiếp sau khi thoát WinNest | (b) Log vẫn được ghi đầy đủ. Nếu PLAN không chứng minh được một cách đơn giản thì **phải hỏi lại Human**; Agent không tự đổi sang phương án chấp nhận log dừng | RESOLVED, có điều kiện dừng ở PLAN |
| Q15 | Trang Giấy phép thuộc đâu | (a) Feature riêng, làm trước phát hành; gắn với `embed-wine` CONTEXT Q3 | RESOLVED |

## Methodology Profile

- Depth: DETAILED
- Rationale: Chạy chương trình do người dùng cung cấp, với quyền đọc ghi file trên máy; phụ thuộc hành vi Wine mới kiểm chứng một phần.
- Risk posture: elevated
- High-risk review route: Human Final Review qua `/sdd-review`; quyết định về truy cập file (Q10) phải được xét lại trước phát hành.
- Unresolved-decision owner: nang.

## Describe-back record

- WHAT understood: Người dùng chọn hoặc kéo thả một `.exe`, WinNest chạy nó bằng thành phần đã cài, cho biết đang chuẩn bị, báo "đã kết thúc" kèm mã thoát, và chỉ báo thất bại khi không khởi chạy được. Người dùng chỉ biết WinNest; ứng dụng Windows giữ tên và icon gốc.
- WHY understood: Biến lớp tương thích đã cài thành thứ người dùng dùng được mà không cần biết nó là gì.
- Definition of Done understood: như Intent Packet, nghiệm thu bằng Notepad++ portable trên M1 Pro.
- Boundaries and exclusions understood: chỉ A2; không làm môi trường ứng dụng, thư viện runtime, đồ họa, A7, dừng và log, đóng gói tên/icon; không sửa `embed-wine` trong bước này.
- Assumptions and unknowns: Không có assumption được coi là đã duyệt. Chưa kiểm chứng: tên và icon trên Dock/thanh menu, khi nào hộp thoại có chữ "Wine" hiện ra và có che được không, chạy `.exe` bên ngoài và chương trình 32-bit, hộp thoại quyền của macOS, nguyên nhân `exit=1`, thời gian tạo prefix mới, cách ghi log đầy đủ sau khi thoát WinNest.
- Material questions and disposition: Q1–Q6, Q8–Q11, Q13–Q15 RESOLVED; Q7 DEFERRED (T016); Q12 DEFERRED, phải xong trước `/sdd-spec`.
- Consistency check: Intent Packet không chứa solution kỹ thuật. Điểm chưa khớp với artifact đã duyệt: REQ-020/AC-28 của `embed-wine` còn nêu chữ "Wine" cho tới khi SPEC đó được cập nhật. REQ-018 giữ nguyên theo Q14(b). Phạm vi trùng REQ-017 đã xử lý bằng Q1(a). Yêu cầu ẩn tên ở hộp thoại tự hiện và giữ tên, icon gốc **chưa biết có đạt được** nếu không đóng gói thêm hoặc sửa Wine (ngoài phạm vi); Q12 phải trả lời trước khi viết SPEC.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/wine-run-exe/CONTEXT.md` v0.1.0 (tạo lần đầu)
- Recommendation: Duyệt Context này; sau đó kiểm chứng Q12 (Human cho phép từng lần chạy), rồi mới `/sdd-spec --feature=wine-run-exe`. Cập nhật SPEC `embed-wine` trên nhánh riêng.
- Evidence: yêu cầu và câu trả lời Q1–Q11, Q13–Q15, D1–D3 của Human ngày 2026-12-04; yêu cầu sản phẩm về ẩn tên Wine; quét chuỗi tĩnh gói runtime; `embed-wine` CONTEXT, SPEC v1.1.0 (REQ-016 đến REQ-020, mục 5, NFR-06, NFR-07), PLAN v1.0.0 (Q1, Q6, Q8), TASKS (T009, T014b, T016, T019); `.sdd/reviews/verify-embed-wine-2026-12-04.md` mục 9; `.sdd/architecture-profile.md` APPROVED.
- Risks and assumptions: Q12 có thể cho thấy yêu cầu ẩn tên hoặc giữ icon không đạt được nếu không mở thêm phạm vi; ghi log sau khi thoát WinNest chưa có cách được chứng minh; thông báo REQ-020 của `embed-wine` chưa sửa; chạy file bất kỳ với quyền truy cập toàn ổ đĩa; chưa có code `embed-wine` nên PLAN/TASKS của feature này phụ thuộc tiến độ T001–T015.
- Alternatives considered: Gộp A2 vào `embed-wine` (Human chọn Q1(a)); chấp nhận log dừng khi thoát (Human chọn Q14(b)); chỉ áp dụng ẩn tên cho `wine-run-exe` (Human chọn D1(a)).
- Required human decision: Duyệt hoặc REVISE Context.

## Human Final Review

- Status: APPROVED
- Decision: Duyet CONTEXT wine-run-exe; Q13b Q14b Q15a D1a D2a D3a; an ten va logo Wine khi dung binh thuong
- Reviewer: nang
- Reviewed at: 2026-12-04T13:52:22+07:00
- Follow-up: Kiem chung Q12 truoc sdd-spec
