# CONTEXT — wine-run-exe

# Version: 0.2.1 (DRAFT)
# Status: APPROVED
# Feature: wine-run-exe
# Ngày tạo: 2026-12-04 · Cập nhật: 2026-12-05

---

## Intent Packet

- WHAT: Người dùng macOS đưa file chương trình Windows (`.exe`) của mình, hoặc thư mục chứa chương trình, vào WinNest bằng nút chọn hoặc kéo thả. Với thư mục, WinNest tìm các file `.exe` bên trong và hiện danh sách để người dùng chọn file cần chạy. WinNest chạy file đã chọn bằng thành phần tương thích mà `embed-wine` đã cài. Người dùng chỉ thấy WinNest hỗ trợ họ; ứng dụng Windows giữ tên và icon gốc. Khi đang chuẩn bị, người dùng biết WinNest đang làm việc; khi không khởi chạy được, người dùng biết bước tiếp theo.
- WHY: Giá trị với người dùng cuối nằm ở việc chạy được phần mềm Windows của chính họ mà không gõ lệnh và không phải biết lớp tương thích bên dưới là gì.
- Definition of Done:
  - Người dùng chạy được một file `.exe` bằng nút chọn file hoặc kéo thả, không gõ lệnh terminal, không phải nhập đối số hay chọn thư mục làm việc (thư mục làm việc là thư mục chứa file `.exe`).
  - Chỉ chạy `.exe`, gồm cả bộ cài dạng `.exe`.
  - Người dùng được chọn hoặc kéo thả một thư mục. WinNest tìm các file `.exe` trong thư mục (tối đa 4 cấp thư mục con, giá trị tạm) và hiện danh sách gồm tên file và đường dẫn tương đối; file có vẻ là chương trình chính được gợi ý ở đầu, file gỡ cài đặt hoặc file phụ xếp dưới. WinNest không tự chạy khi người dùng chưa chọn, kể cả khi chỉ có một file. Thư mục làm việc là thư mục chứa file được chọn.
  - Thư mục không có file `.exe` thì báo rõ. Không đọc được thư mục được chọn, hoặc người dùng từ chối quyền truy cập khi macOS hỏi, thì báo đúng lý do đó, không hiện như "không có file `.exe`".
  - Trong giai đoạn chuẩn bị có một trạng thái "đang chuẩn bị" cho tới khi chương trình được khởi chạy; câu chữ không dùng chữ "Wine".
  - Chương trình kết thúc với mã khác 0 được hiện trung tính là "đã kết thúc", kèm mã thoát và đường tới log (phiên bị bỏ output theo `embed-wine` REQ-018 thì không có đường tới log), không gọi là lỗi.
  - Khi không khởi chạy được, người dùng nhận thông báo, mô tả sự cố và bước tiếp theo (theo `embed-wine` REQ-017).
  - Chạy được nhiều chương trình cùng lúc, mỗi lần chạy một phiên và một log.
  - Thoát WinNest thì chương trình Windows đang chạy tiếp tục chạy, WinNest không can thiệp, và log của phiên đó vẫn được ghi đầy đủ, trừ phiên bị bỏ output theo `embed-wine` REQ-018 và phần output không ghi được do lỗi ghi.
  - Nơi nào `embed-wine` hiện "Wine không khởi động được", người dùng thấy "WinNest chưa khởi chạy được phần mềm Windows" (đã sửa ở SPEC `embed-wine` v1.2.2).
  - Trước lần chạy đầu, người dùng thấy một lần thông báo rằng chương trình Windows đọc và ghi được file trên máy; câu chữ không dùng chữ "Wine".
  - Khi dùng bình thường, người dùng cuối không thấy tên hay logo Wine trên giao diện của WinNest và trên các hộp thoại do lớp tương thích tự hiện (ví dụ chuẩn bị môi trường, chương trình bị sập). Màn hình xem log không thuộc phạm vi này: log giữ nguyên nội dung kỹ thuật (việc che secret theo `embed-wine` SPEC mục 5 giữ nguyên). Wine chỉ được nêu ở trang Giấy phép kèm thông tin theo LGPL; trang đó thuộc một feature riêng, làm trước phát hành.
  - Ứng dụng Windows giữ tên và icon gốc của nó. Mức đạt được trên Dock và thanh menu: Q12.
  - Nghiệm thu: chạy được Notepad++ bản portable trên máy thử M1 Pro.
- Boundaries (bao gồm): chức năng A2 — chạy file `.exe` bằng Wine runtime đã cài; ẩn tên và logo Wine trên giao diện và hộp thoại tự hiện liên quan tới những gì feature này làm. Yêu cầu ẩn tên cũng áp dụng cho `embed-wine`, được thực hiện bằng cách cập nhật SPEC của feature đó (đã làm, v1.2.2).
- Exclusions: A3, A4 (môi trường ứng dụng); A5 (thư viện runtime); A6 (đồ họa); A7; A8 (dừng và log). Không làm lại việc tải, kiểm chứng, cài, rollback Wine của `embed-wine`. Đổi tên và icon mà Wine hiện trên Dock hoặc thanh menu thuộc phần đóng gói app, chưa nằm trong A1–A8. Không nhận `.msi`, `.bat`, `.lnk`; không mở file nén; không có danh sách ứng dụng đã cài qua trình cài đặt (đề xuất A3/A4); icon của từng file trong danh sách chọn là cải tiến để sau; không mở trực tiếp từ Finder; không giới hạn quyền truy cập file. Trang Giấy phép (feature riêng). Ẩn tên Wine trong nội dung log. Tự build hoặc sửa Wine.
- Decision owner: Human project owner (nang).

## Quan hệ với embed-wine (đã duyệt, không được mâu thuẫn)

| Đã có trong `embed-wine` | Nội dung | Ảnh hưởng tới `wine-run-exe` |
| :--- | :--- | :--- |
| REQ-016 | Chạy Wine từ bản đã cài, không cần mạng | Kế thừa |
| REQ-017 | Chạy phần mềm Windows qua Wine; Wine không khởi động được → thông báo và bước tiếp theo | **Trùng phần lõi của A2** — cần quyết định Q1 |
| REQ-018, NFR-06 | Ghi log mỗi phiên chạy, xoay vòng log (tổng 50 MiB, PLAN Q6) | Áp dụng cho mọi lần chạy; A2 không thêm tính năng log (A8 ngoài phạm vi) |
| REQ-001, 003, 014, 015, 020 | Điều kiện trước khi Wine chạy được | Tiền điều kiện, không viết lại |
| PLAN Q8 | Lỗi khởi động ở REQ-017 là không tạo được process `wine`; không dùng exit code của phần mềm Windows | Khớp với ghi chú exit=1 |
| PLAN mục 3, TASKS T009a, T009b, T014b, T016a, T016b | `LaunchUseCase`, giao diện runtime, thử tay Notepad và Notepad++ | Đã được lập task; A2 không được lập task trùng. Màn hình chọn `.exe` đã chuyển hẳn sang feature này |
| PLAN Q1, audit W-01 | `Z:` → `/` và thư mục cá nhân nối vào prefix: rủi ro chấp nhận tạm cho `embed-wine`; quyết định lại ở CONTEXT `app-environment` và trước phát hành | Kế thừa, thêm thông báo một lần (Q10) |
| REQ-018 | WinNest ghi toàn bộ stdout, stderr của mỗi phiên chạy | Phải giữ đúng cả khi chương trình chạy tiếp sau khi thoát WinNest (Q14); cách làm chờ PLAN chứng minh. Ngoại lệ theo REQ-018 hiện hành: phiên bị bỏ output và lỗi ghi (Q14 bổ sung). Nội dung log không bị che tên (Q13); che secret vẫn áp dụng |
| REQ-020, AC-28 | Thông báo nguyên văn "Wine không khởi động được" | Đổi thành "WinNest chưa khởi chạy được phần mềm Windows" qua `/sdd-update` SPEC `embed-wine` (D1, D2); đã thực hiện ở v1.2.2 |

Trạng thái phụ thuộc (2026-12-04): `embed-wine` có SPEC, PLAN, TASKS `APPROVED`; chưa task nào chạy, repository chưa có code Swift.

Cập nhật 2026-12-05: `embed-wine` SPEC v1.2.2, PLAN v1.1.0, TASKS v1.1.0 `APPROVED`; vẫn chưa có code Swift.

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
| Thư mục chương trình | Thư mục người dùng chọn hoặc kéo thả để WinNest tìm file `.exe` bên trong. |
| Danh sách chọn | Danh sách file `.exe` tìm được trong thư mục chương trình, chỉ dùng cho lần chọn đó. |
| Gợi ý | Mục đầu danh sách theo quy tắc xếp hạng đơn giản; không bảo đảm đúng. |

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- Yêu cầu chạy: chương trình được chọn, thời điểm.
- Lượt quét thư mục: thư mục được chọn → đang quét (hủy được) → danh sách chọn (đủ hoặc "chưa quét hết") / không có file `.exe` / không đọc được. Người dùng chọn một file → yêu cầu chạy; hủy → không chạy gì.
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

Quyết định kèm theo: D1 — yêu cầu ẩn tên Wine áp dụng cả cho `embed-wine`, sửa SPEC bằng `/sdd-update` (đã sửa ở v1.2.2); D2 — câu thay thế là "WinNest chưa khởi chạy được phần mềm Windows"; D3 — kiểm chứng Q12 trước `/sdd-spec`.

| # | Vấn đề | Quyết định | Disposition |
| :--- | :--- | :--- | :--- |
| Q1 | Quan hệ với REQ-017, REQ-018 | (a) `embed-wine` làm lần chạy cơ bản; `wine-run-exe` chỉ đặc tả phần bổ sung và dẫn chiếu | RESOLVED |
| Q2 | Cách đưa file vào | (b) Nút chọn file và kéo thả | RESOLVED |
| Q3 | Loại file | (a) Chỉ `.exe`, gồm bộ cài `.exe` | RESOLVED |
| Q4 | Đối số, thư mục làm việc | (a) Không nhập đối số; thư mục làm việc là thư mục chứa file | RESOLVED |
| Q5 | Trạng thái chuẩn bị | (a) Một trạng thái "đang chuẩn bị", không dùng chữ "Wine" | RESOLVED; cách nhận biết chuẩn bị đã xong kiểm chứng ở PLAN |
| Q6 | Mã thoát khác 0 | (a) "Đã kết thúc", kèm mã thoát và đường tới log, không gọi là lỗi | RESOLVED |
| Q7 | Cách đóng Notepad ở lần `exit=1` | (c) Không nhớ | DEFERRED — đo lại ở `embed-wine` T016b, ghi vào báo cáo thử tay |
| Q8 | Chạy đồng thời | (a) Cho chạy nhiều chương trình, mỗi lần một phiên và một log | RESOLVED |
| Q9 | Thoát WinNest khi còn chương trình chạy | (a) Chương trình tiếp tục chạy | RESOLVED; hệ quả với log ở Q14 |
| Q10 | Rủi ro truy cập file | (b) Kế thừa rủi ro chấp nhận tạm; thông báo một lần trước lần chạy đầu, không dùng chữ "Wine" | RESOLVED; quyết định lại ở `app-environment` và trước phát hành |
| Q11 | Phần mềm nghiệm thu | (a) Notepad++ bản portable | RESOLVED |
| Q12 | Dock và thanh menu có hiện tên hoặc logo Wine khi chạy ứng dụng Windows không; tên và icon gốc của ứng dụng có hiện không | Chưa biết. Đổi tên và icon thuộc phần đóng gói app, chưa nằm trong A1–A8. Kiểm chứng bằng chạy thật **trước `/sdd-spec`** (D3), gồm cả các hộp thoại tự hiện ở Q13; mỗi lần chạy cần Human cho phép | DEFERRED — bắt buộc xong trước `/sdd-spec` |
| Q13 | "Dùng bình thường" gồm những gì | (b) Giao diện WinNest và hộp thoại do lớp tương thích tự hiện; log giữ nguyên | RESOLVED; che được hộp thoại hay không chờ kiểm chứng Q12 |
| Q14 | Log khi chương trình chạy tiếp sau khi thoát WinNest | (b) Log vẫn được ghi đầy đủ. Nếu PLAN không chứng minh được một cách đơn giản thì **phải hỏi lại Human**; Agent không tự đổi sang phương án chấp nhận log dừng | RESOLVED, có điều kiện dừng ở PLAN. Bổ sung 2026-12-05: Human đồng ý hai ngoại lệ theo `embed-wine` REQ-018 (phiên bị bỏ output, không có đường tới log; phần output không ghi được do lỗi ghi) |
| Q15 | Trang Giấy phép thuộc đâu | (a) Feature riêng, làm trước phát hành; gắn với `embed-wine` CONTEXT Q3 | RESOLVED |
| Q16 | Độ sâu quét thư mục | (a) Tối đa 4 cấp thư mục con (giá trị tạm, chỉnh sau khi thử) | RESOLVED (v0.2.0) |
| Q17 | Thư mục quá lớn | (a) Giới hạn tạm 10.000 mục hoặc 10 giây; vượt thì dừng, hiện file đã tìm được kèm "Chưa quét hết thư mục"; có nút hủy khi quét | RESOLVED (v0.2.0); giá trị chỉnh sau khi đo |
| Q18 | Xếp hạng gợi ý | (a) Nông hơn và tên giống tên thư mục lên đầu; tên chứa `uninstall`, `unins`, `update`, `updater`, `crash`, `helper`, `redist`, `vcredist`, `dxsetup` xếp dưới; không hạ `setup`, `install`; còn lại theo tên; mục đầu có nhãn "Gợi ý" | RESOLVED (v0.2.0); không cam kết luôn đúng |
| Q19 | Thông tin mỗi dòng | (a) Tên file và đường dẫn tương đối. Icon từng file là cải tiến để sau, chưa kiểm | RESOLVED (v0.2.0) |
| Q20 | Thư mục đặc biệt khi quét | (a) Bỏ qua thư mục con không đọc được và ghi chú số lượng; không đi theo alias, symlink bên trong; bỏ qua gói (bundle). Không đọc được thư mục được chọn hoặc người dùng từ chối quyền khi macOS hỏi: báo đúng lý do, không hiện như "không có file `.exe`". macOS có hỏi quyền hay không: chưa kiểm | RESOLVED (v0.2.0) |
| Q21 | Thư mục có tên đuôi `.exe`, alias trỏ tới thư mục | (a) Coi là thư mục và quét; gói vẫn bị từ chối. Thay luật L-06 trong SPEC DRAFT | RESOLVED (v0.2.0) |
| Q22 | Thả nhiều mục một lần | (a) Giữ từ chối, mỗi lần một mục | RESOLVED (v0.2.0) |

Assumption được Human đồng ý (v0.2.0): B1 — sau khi chọn trong danh sách, luồng chạy như chọn một file (kiểm tra runtime, thông báo truy cập file, khởi chạy); B2 — runtime chưa sẵn sàng thì chọn và thả thư mục cũng bị tắt; B3 — danh sách không được lưu lại; B4 — người dùng hủy danh sách thì không chạy, không báo lỗi.

## Methodology Profile

- Depth: DETAILED
- Rationale: Chạy chương trình do người dùng cung cấp, với quyền đọc ghi file trên máy; phụ thuộc hành vi Wine mới kiểm chứng một phần.
- Risk posture: elevated
- High-risk review route: Human Final Review qua `/sdd-review`; quyết định về truy cập file (Q10) phải được xét lại trước phát hành.
- Unresolved-decision owner: nang.

## Describe-back record

- WHAT understood: Người dùng chọn hoặc kéo thả một `.exe`, hoặc một thư mục rồi chọn file `.exe` từ danh sách WinNest tìm được, WinNest chạy nó bằng thành phần đã cài, cho biết đang chuẩn bị, báo "đã kết thúc" kèm mã thoát, và chỉ báo thất bại khi không khởi chạy được. Người dùng chỉ biết WinNest; ứng dụng Windows giữ tên và icon gốc.
- WHY understood: Biến lớp tương thích đã cài thành thứ người dùng dùng được mà không cần biết nó là gì.
- Definition of Done understood: như Intent Packet, nghiệm thu bằng Notepad++ portable trên M1 Pro.
- Boundaries and exclusions understood: chỉ A2; không làm môi trường ứng dụng, thư viện runtime, đồ họa, A7, dừng và log, đóng gói tên/icon; không sửa `embed-wine` trong bước này.
- Assumptions and unknowns: Không có assumption được coi là đã duyệt. Chưa kiểm chứng: tên và icon trên Dock/thanh menu, khi nào hộp thoại có chữ "Wine" hiện ra và có che được không, chạy `.exe` bên ngoài và chương trình 32-bit, hộp thoại quyền của macOS, nguyên nhân `exit=1`, thời gian tạo prefix mới, cách ghi log đầy đủ sau khi thoát WinNest.
- Material questions and disposition: Q1–Q6, Q8–Q11, Q13–Q22 RESOLVED; Q7 DEFERRED (T016b); Q12 đã kiểm chứng (`.sdd/reviews/verify-q12-wine-run-exe-2026-12-04.md` APPROVED).
- Consistency check: Intent Packet không chứa solution kỹ thuật. REQ-020/AC-28 của `embed-wine` đã đổi câu ở v1.2.2. Q14(b) giữ, với hai ngoại lệ theo `embed-wine` REQ-018. Phạm vi trùng REQ-017 đã xử lý bằng Q1(a). Yêu cầu ẩn tên ở hộp thoại tự hiện và giữ tên, icon gốc **chưa biết có đạt được** nếu không đóng gói thêm hoặc sửa Wine (ngoài phạm vi); Q12 phải trả lời trước khi viết SPEC.

---

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: khớp `embed-wine` v1.2.2 (Human đồng ý Q1–Q4 ngày 2026-12-05): ngoại lệ log và đường tới log; mô tả sự cố khi không khởi chạy được; che secret trong log; dẫn chiếu và tên task mới. Bản v0.2.0 (thêm chọn thư mục, Q16–Q22) đã duyệt.
- Feature Lock boundary affected: không thêm phạm vi; Definition of Done về log hẹp hơn theo ngoại lệ.
- Material state-change classification: none.
- Spec revision required: yes — evidence: REQ-007, REQ-011; SPEC v0.2.1 sửa cùng đợt.
- Downstream artifacts invalidated: review CONTEXT v0.2.0; SPEC, PLAN, TASKS sửa cùng đợt, cần duyệt lại. Chưa có code.
- Required trace, test, and sync actions: `/sdd-lint`, `/sdd-sync`; `/sdd-trace` N/A (chưa có code).
- Review follow-up: Human duyệt CONTEXT v0.2.1, rồi SPEC, PLAN, TASKS.

## Rủi ro bổ sung (v0.2.0)

- Gợi ý xếp hạng có thể sai, người dùng chạy nhầm file (ví dụ file gỡ cài đặt); giảm bằng việc không tự chạy và xếp file gỡ cài đặt xuống dưới.
- Ứng dụng đã cài vào prefix qua trình cài đặt không có cách mở lại từ WinNest trong feature này; người dùng phải tự tìm thư mục trong ổ C ảo. Đề xuất giao A3/A4.
- Quét thư mục lớn tốn thời gian; giới hạn Q17 là giá trị tạm.
- macOS có thể hỏi quyền khi đọc thư mục cá nhân; chưa kiểm.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/wine-run-exe/CONTEXT.md` v0.2.1 (patch qua `/sdd-update --artifact=context`)
- Recommendation: Duyệt CONTEXT v0.2.1, rồi SPEC v0.2.1.
- Evidence: câu trả lời "Đồng ý cả 5" ngày 2026-12-05; `embed-wine` SPEC v1.2.2 REQ-017, REQ-018, REQ-025, mục 5; `audit-sdd-fix-embed-wine.md`.
- Risks and assumptions: Như "Rủi ro bổ sung (v0.2.0)". Lỗi ghi log giữa chừng không được phát hiện; phải xem lại trước phát hành.
- Alternatives considered: Giữ CONTEXT cũ và chỉ sửa SPEC (SPEC lệch CONTEXT Q14).
- Required human decision: Approve, REVISE hoặc REJECT CONTEXT v0.2.1.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt CONTEXT wine-run-exe v0.2.1: khớp embed-wine v1.2.2, đồng ý hai ngoại lệ về log ở Q14, mô tả sự cố, che secret
- Reviewer: nang
- Reviewed at: 2026-12-05T09:35:21+07:00
- Follow-up: Duyệt SPEC wine-run-exe v0.2.1

Lần duyệt trước (v0.2.0): APPROVED, nang, 2026-12-04T21:48:26+07:00, "Duyet CONTEXT v0.2.0, them chon va keo tha thu muc"; hết hiệu lực do cập nhật v0.2.1.

Lần duyệt trước (v0.1.0): APPROVED, nang, 2026-12-04T13:52:22+07:00, "Duyet CONTEXT wine-run-exe; Q13b Q14b Q15a D1a D2a D3a; an ten va logo Wine khi dung binh thuong"; hết hiệu lực do cập nhật v0.2.0.
