# SPEC — log-viewer-diagnostics

# Version: 1.0.0
# Status: APPROVED & LOCKED
# Feature: log-viewer-diagnostics
# Owner: Người 3 (hyy04)
# Depth: DETAILED
# Risk posture: elevated
# Architecture Profile: .sdd/architecture-profile.md v2.0.0 (APPROVED)
# Constitution: CONSTITUTION.md v2.1.0 (LOCKED & APPROVED)
# Ngày tạo: 2026-12-07

---

## 1. Context & Goal

Chức năng D7 (`log-viewer-diagnostics`) cung cấp màn hình xem nhật ký phiên chạy ở chế độ **chỉ đọc (`DATA-01`)** và hiển thị kết quả chẩn đoán lỗi thường gặp cục bộ (offline) qua ranh giới trừu tượng tới `F3`, theo [CONTEXT.md](./CONTEXT.md) v0.1.0 (`APPROVED`, `hyy04`, `2026-12-07T15:15:27+07:00`).

- **Methodology Profile:** `Depth: DETAILED` · `Risk posture: elevated` · `High-risk review route`: `Human Final Review` bắt buộc qua `/sdd-review`, kiểm soát chế độ chỉ đọc (`DATA-01`), chặn symlink & TOCTOU (`SEC-01`), ranh giới hai lớp giữa ngoại lệ hiển thị nguyên văn (`wine-run-exe#REQ-011`) và che PII mặc định khi sao chép, cùng Human checkpoint trước kiểm thử tay trên macOS · `Decision owner`: Người 3 (`hyy04`).
- **Ranh giới đã khoá & phụ thuộc:** Swift 6 + SwiftUI, Clean Architecture 6 SPM target + 3 test target (`ARCH-01`), chỉ đọc kho nhật ký do `embed-wine` (`REQ-018`, `REQ-025`, `NFR-06`) tạo ra và tiếp nhận điểm mở qua mã định danh phiên (`sessionID`) từ `run-stop-app` (D2 `REQ-013`) / `wine-run-exe` (`REQ-006`, `REQ-011`); giao tiếp cục bộ 100% offline với `F3` qua ranh giới trừu tượng (`DiagnosisUnavailable` khi không khả dụng). Chi tiết kỹ thuật mở tệp nguyên tử chống symlink, port `F3`, đọc đuôi 512 KiB và adapter clipboard (`Q6`) chuyển sang `PLAN.md`.

---

## 2. Actors & Roles

| Actor | Vai trò & giới hạn quyền |
| :--- | :--- |
| Người dùng cuối | Mở nhật ký từ `sessionID` cụ thể (D2/`wine-run-exe`) hoặc duyệt danh sách phiên gần đây, xem nguyên văn, làm mới thủ công, tìm kiếm trong phần đang hiển thị, sao chép ra ngoài (che PII mặc định), xem kết quả chẩn đoán và bấm "Thử lại" chẩn đoán khi lỗi. |
| WinNest (`log-viewer-diagnostics` / D7) | Quản lý hai trục trạng thái độc lập (5 trạng thái đọc + 6 trạng thái chẩn đoán), phân giải `sessionID` trong kho log (chỉ đọc nguyên tử, không theo symlink, giới hạn đuôi 512 KiB), giải mã chịu lỗi, tìm kiếm/sao chép che PII tuyến tính best-effort, hiển thị kết quả `F3` và giữ sạch khung UI WinNest. |
| Kho nhật ký nền tảng (`embed-wine`) | Phân giải `sessionID` sang tệp trong kho log và cung cấp danh sách phiên (`REQ-018`), xoay vòng 50 MiB và khoá tệp đang ghi (`NFR-06`). D7 chỉ đọc, không sửa/xoá. |
| Dịch vụ chẩn đoán lỗi cục bộ (`F3`) | Phân tích 100% cục bộ offline (không gửi mạng) `snapshot.verbatimText` và trả về phát hiện lỗi thường gặp tuân thủ `wine-run-exe#REQ-011` kèm gợi ý thủ công, hoặc báo không khả dụng/lỗi. |

---

## 3. Functional Requirements

### REQ-001: Hai điểm vào qua `sessionID` & danh sách tối đa 50 phiên gần nhất
The WinNest log-viewer-diagnostics system SHALL hỗ trợ cả mở thẳng một phiên nhật ký cụ thể và hiển thị danh sách tối đa **50 phiên nhật ký gần nhất** sắp theo thời điểm cập nhật gần nhất giảm dần (`Q1`, `BL-01`). `D2` / `wine-run-exe` SHALL chỉ truyền mã định danh phiên (`sessionID`) để kho nhật ký phân giải trong ranh giới kho log, tuyệt đối không nhận đường dẫn tệp thô từ bên ngoài. WHEN mở với một `sessionID` chỉ định hợp lệ (kể cả khi phiên nằm ngoài top 50 gần nhất), hệ thống SHALL mở và hiển thị phiên đó như mục đang chọn tạm thời trong danh sách; WHEN mở chung không chỉ định `sessionID` và kho có ≥ 1 phiên, hệ thống SHALL tự chọn và tải phiên mới nhất.

### REQ-002: Phân biệt kho rỗng và phiên có tệp 0 byte (`Empty`)
IF kho nhật ký chưa có phiên nào, THEN the WinNest log-viewer-diagnostics system SHALL hiển thị trạng thái `Empty` ("Chưa có nhật ký phiên chạy nào") và giữ trục chẩn đoán ở `Idle`. IF phiên được chọn tồn tại hợp lệ nhưng tệp nhật ký có kích thước `0 byte`, THEN hệ thống SHALL hiển thị `Empty` ("Phiên chạy này chưa có nội dung nhật ký"), giữ danh sách phiên cùng nút **"Làm mới"** (đặc biệt khi phiên đang ghi) và giữ trục chẩn đoán ở `Idle` mà không gọi `F3` (`EC-04`).

### REQ-003: Phiên bị bỏ đầu ra hoặc vừa bị xoay vòng xoá mất
IF `sessionID` yêu cầu không có tệp nhật ký (do bị bỏ đầu ra theo `wine-run-exe#REQ-006`) hoặc tệp vừa bị xoay vòng 50 MiB xoá mất, THEN the WinNest log-viewer-diagnostics system SHALL không làm sập ứng dụng, chuyển trục đọc sang `ReadFailed` kèm lý do an toàn (**không hiển thị nút "Thử tải lại"**), tự đồng bộ lại danh sách phiên hiện có, đặt trục chẩn đoán về `Idle` và vẫn cho phép chọn phiên khác (`Q1`, `BL-01`).

### REQ-004: Mở tệp chỉ đọc nguyên tử (`DATA-01`) & chặn symlink / ngoài kho (`SEC-01`)
The WinNest log-viewer-diagnostics system SHALL chỉ mở tệp nhật ký ở chế độ chỉ đọc và tuyệt đối không sửa, cắt, đổi tên hay xoá tệp gốc hoặc can thiệp xoay vòng 50 MiB; việc xác thực tệp thường, không theo symlink, nằm trong ranh giới kho log và quyết định `Empty`/`Loaded`/`Truncated` SHALL thực hiện trên **cùng một lượt mở tệp chỉ đọc nguyên tử** (tránh TOCTOU và race kích thước khi tệp đang ghi tăng vượt 512 KiB). IF đường dẫn không phải tệp thường, **chính tệp nhật ký là symlink**, hoặc đường dẫn thực (`realpath`) nằm ngoài ranh giới kho log (hoặc thiếu quyền đọc), THEN hệ thống SHALL từ chối đọc, chuyển `ReadFailed` kèm lý do an toàn (**không hiển thị nút "Thử tải lại"** cho lỗi symlink/ngoài kho), giữ danh sách chọn phiên khác và đặt trục chẩn đoán về `Idle` (`EC-02`).

### REQ-005: Đọc bất đồng bộ tệp nhỏ (`≤ 512 KiB`) sang `Loaded`
WHEN mở một phiên hợp lệ mà lượt mở tệp chỉ đọc nguyên tử (`REQ-004`) xác định kích thước từ `1 byte` đến `512 KiB` (`524.288 byte`), the WinNest log-viewer-diagnostics system SHALL chuyển trục đọc sang `Loading` trong `≤ 200 ms` (`NFR-02`) mà không khoá UI, đọc toàn bộ trên cùng lượt mở đó và chuyển sang `Loaded` khi hoàn tất (`BL-02`).

### REQ-006: Đọc phần đuôi an toàn cho tệp lớn (`> 512 KiB`) sang `Truncated`
WHEN mở một phiên hợp lệ mà lượt mở tệp chỉ đọc nguyên tử (`REQ-004`) xác định kích thước lớn hơn `512 KiB`, the WinNest log-viewer-diagnostics system SHALL chỉ đọc tối đa **512 KiB cuối cùng** trên cùng lượt mở đó, dịch tiến tới **đầu ký tự UTF-8 hợp lệ rồi ưu tiên tới đầu dòng (`\n`) gần nhất** (bỏ qua tối đa `4 KiB` nếu dòng cuối quá dài để không bỏ trống), chuyển sang `Truncated` và hiển thị tổng dung lượng gốc cùng thông báo rõ đã rút gọn (`Q2`, `BL-02`, `NFR-03`).

### REQ-007: Giải mã chịu lỗi UTF-8, ký tự điều khiển & chuẩn `verbatimText`
WHEN tệp nhật ký chứa byte không phải UTF-8 hợp lệ hoặc ký tự điều khiển không in được (trừ `\t`, `\n`, `\r`, gồm cả `\0` và ký tự điều hướng bidi như `U+202E`), the WinNest log-viewer-diagnostics system SHALL giải mã thành chuỗi `verbatimText` đã thay byte lỗi bằng `U+FFFD` và vô hiệu hoá ký tự điều khiển không in được (kèm ghi chú nhẹ nếu có byte lỗi đã thay thế), và SHALL dùng thống nhất chuỗi `verbatimText` này cho hiển thị, tìm kiếm, sao chép (sau lọc PII) và gửi sang `F3` (`NFR-03`).

### REQ-008: Lỗi đọc I/O, quá hạn tổng 5 giây & giới hạn tác vụ đọc đồng thời
IF tổng thời gian một lượt mở/làm mới (danh sách + đọc nội dung) vượt quá **5 giây** (`NFR-01`) hoặc gặp lỗi đọc I/O (kể cả tệp bị xoay vòng xoá giữa chừng), THEN the WinNest log-viewer-diagnostics system SHALL huỷ lượt đọc nền, bỏ kết quả về muộn, chuyển trục đọc sang `ReadFailed` kèm lý do an toàn và nút **"Thử tải lại"** (chỉ hiện nút này cho lỗi I/O hoặc quá hạn 5 giây), đồng bộ lại danh sách nếu tệp mất, và đặt trục chẩn đoán về `Idle`. Hệ thống SHALL giới hạn tối đa **1 lượt đọc hiện hành**; IF luồng I/O cũ bị treo quá 5 giây chưa thoát, THEN hệ thống SHALL không sinh vô hạn tác vụ đọc nền mới và báo `ReadFailed` an toàn.

### REQ-009: Nút "Làm mới" thủ công (bỏ qua khi `Loading`)
WHEN người dùng bấm nút **"Làm mới"** tại trạng thái khác `Loading` (`Empty`, `Loaded`, `Truncated`, `ReadFailed`), the WinNest log-viewer-diagnostics system SHALL phản hồi `≤ 200 ms`, tải lại danh sách phiên gần nhất và đọc lại nội dung mới nhất của phiên đang chọn theo `REQ-004`–`REQ-006` (không chạy auto-tail liên tục); khi làm mới xong ở `Loaded`/`Truncated`, hệ thống SHALL giữ nguyên `searchQuery` để tìm lại trên nội dung mới, đặt lại `activeMatchIndex` và mặc định cuộn về cuối nhật ký (`Q2`). WHILE trục đọc đang ở `Loading`, hệ thống SHALL vô hiệu/bỏ qua mọi lượt bấm **"Làm mới"**.

### REQ-010: Chống race đổi phiên nhanh & chống bấm trùng lặp
The WinNest log-viewer-diagnostics system SHALL gắn `readRequestID` cho mỗi lượt đọc: WHEN người dùng đổi sang phiên khác trong lúc lượt đọc trước đang chạy (`Loading`), hệ thống SHALL huỷ lượt đọc cũ, tăng `readRequestID` và bỏ hoàn toàn mọi kết quả trả về muộn không khớp `readRequestID` hiện hành. WHILE thao tác **"Làm mới"**, **"Sao chép"** hoặc **"Thử lại"** chẩn đoán đang thực thi, hệ thống SHALL bỏ qua các lượt bấm trùng lặp của thao tác tương ứng (`EC-01`).

### REQ-011: Ngoại lệ hiển thị nguyên văn nội dung nhật ký
WHILE trục đọc ở `Loaded` hoặc `Truncated`, the WinNest log-viewer-diagnostics system SHALL hiển thị **nguyên văn** chuỗi `verbatimText` đã giải mã theo `REQ-007` (không che hay đổi tên thành phần kỹ thuật bên trong nội dung nhật ký, tuân thủ ngoại lệ của `wine-run-exe#REQ-011` và `embed-wine#REQ-025`).

### REQ-012: Tìm kiếm từ khoá tương đương Unicode NFC/NFD trong phần đang hiển thị
WHILE trục đọc ở `Loaded` hoặc `Truncated`, WHEN người dùng nhập từ khoá tìm kiếm, the WinNest log-viewer-diagnostics system SHALL huỷ lượt tìm cũ nếu người dùng gõ tiếp, tìm trong RAM (`≤ 150 ms`, `NFR-02`) trên `verbatimText` không phân biệt hoa/thường theo chuẩn tương đương Unicode NFC/NFD (có phân biệt dấu tiếng Việt), xoá đánh dấu nếu từ khoá rỗng/chỉ khoảng trắng, hiển thị bộ đếm kết quả cùng nút Trước/Sau; nếu vượt **1.000 kết quả** thì hiển thị bộ đếm `"1.000+"` và điều hướng Trước/Sau trong 1.000 kết quả đầu; khi ở `Truncated` ghi chú rõ chỉ tìm trong phần đuôi đã nạp (`Q3`, `BL-03`).

### REQ-013: Nút "Sao chép" che PII tuyến tính best-effort chỉ cho clipboard
WHILE trục đọc ở `Loaded` hoặc `Truncated`, the WinNest log-viewer-diagnostics system SHALL bật nút **"Sao chép"** (vô hiệu ở `Empty`/`Loading`/`ReadFailed`) để sao chép **toàn bộ `verbatimText` đang hiển thị** (phần đuôi `≤ 512 KiB` khi `Truncated`). WHEN người dùng bấm **"Sao chép"**, hệ thống SHALL áp dụng bộ lọc che PII thuần RAM dùng khớp tuyến tính (không catastrophic backtracking, hoàn tất `≤ 200 ms`, best-effort theo `.sdd/constraints/business.md` §2) **chỉ trên bản sao đưa ra clipboard** (không sửa tệp gốc hay đổi màn hình nguyên văn): đường dẫn cá nhân macOS `/Users/<tên>/` → `/Users/<user>/` và Windows `C:\Users\<tên>\` / `C:/Users/<tên>/` → `C:\Users\<user>\` (hỗ trợ tên có khoảng trắng/Unicode), email → `usr_***@domain.com`, Bearer/JWT → `[TOKEN]`, API key dạng `sk-...` → `sk-***...{last4}` và khoá bí mật khác → `[REDACTED_KEY]`, giá trị sau `password=`/`token=`/`secret=`/`api_key=` → `[REDACTED]`; giữ nguyên tên thành phần kỹ thuật trong log (`Q4`, `BL-04`). *(Giới hạn đã biết: thao tác người dùng tự bôi đen bấm `Cmd+C` lấy nguyên văn sẽ bỏ qua lớp che của nút này.)*

### REQ-014: Xác nhận sao chép (nhắc best-effort & `Truncated`) & lỗi clipboard
WHEN thao tác sao chép (`REQ-013`) thành công, the WinNest log-viewer-diagnostics system SHALL phản hồi `≤ 200 ms` xác nhận đã sao chép với lớp che PII mặc định, **nhắc ngắn người dùng kiểm tra lại trước khi chia sẻ công khai** (do lọc theo mẫu best-effort không bảo đảm 100% với thông tin tự do), và **nhắc thêm khi đang ở `Truncated` rằng bản sao chỉ gồm phần đuôi đã nạp**. IF ghi clipboard thất bại, THEN hệ thống SHALL hiện thông báo lỗi an toàn và giữ nguyên nội dung đang xem (`BL-04`).

### REQ-015: Tự kích hoạt chẩn đoán cục bộ offline (`F3`) trên `snapshot.verbatimText`
WHEN trục đọc chuyển sang `Loaded` hoặc `Truncated` với nội dung hợp lệ, the WinNest log-viewer-diagnostics system SHALL chuyển trục chẩn đoán sang `Diagnosing` và gửi bất đồng bộ `snapshot.verbatimText` (đã giải mã an toàn theo `REQ-007`, chưa che PII để `F3` nhận diện chính xác mẫu lỗi, kèm cờ `isTruncated` và `diagnosisRequestID`) tới dịch vụ `F3` chạy **100% cục bộ không gửi mạng**, trong khi người dùng vẫn đọc, tìm kiếm và sao chép bình thường (`Q5`).

### REQ-016: Trạng thái dịch vụ `F3` không khả dụng (`DiagnosisUnavailable`)
IF năng lực `F3` không khả dụng lúc chạy (chưa được cung cấp hoặc báo chưa sẵn sàng), THEN the WinNest log-viewer-diagnostics system SHALL chuyển trục chẩn đoán sang `DiagnosisUnavailable` kèm thông báo an toàn (không hiển thị nút "Thử lại") và SHALL giữ nguyên toàn bộ chức năng xem, tìm kiếm và sao chép nhật ký (`Q5`, `EC-03`).

### REQ-017: Hiển thị kết quả chẩn đoán (`Diagnosed` / `NoIssueDetected`) & ghi chú `Truncated`
WHEN dịch vụ `F3` hoàn tất hợp lệ cho `diagnosisRequestID` hiện hành: IF có ≥ 1 phát hiện lỗi, THEN hệ thống SHALL chuyển trục chẩn đoán sang `Diagnosed` chỉ hiển thị mức độ, nguyên nhân và gợi ý bước kiểm tra thủ công (không tự sửa `F4`, tuân thủ `wine-run-exe#REQ-011` và không trích PII/stack trace thô; bản đầu không có nút sao chép riêng cho khung chẩn đoán); IF có 0 phát hiện lỗi, THEN chuyển `NoIssueDetected`. WHERE trục đọc đang ở `Truncated`, cả `Diagnosed` và `NoIssueDetected` SHALL hiển thị ghi chú rõ kết quả chỉ dựa trên phần đuôi đã nạp (có thể chưa gồm dòng lỗi ở đầu tệp) (`Q5`, `EC-03`).

### REQ-018: Lỗi hoặc quá hạn chẩn đoán 10 giây (`DiagnosisFailed`) & nút "Thử lại"
IF dịch vụ `F3` báo lỗi hoặc vượt quá **10 giây** (`NFR-01`), THEN the WinNest log-viewer-diagnostics system SHALL huỷ lượt chẩn đoán nền, bỏ kết quả muộn, chuyển trục chẩn đoán sang `DiagnosisFailed` kèm lý do an toàn và nút **"Thử lại"** mà tuyệt đối không ảnh hưởng nhật ký đang xem. WHEN người dùng bấm **"Thử lại"** tại `DiagnosisFailed` (không đang `Diagnosing`), hệ thống SHALL khởi chạy lại `REQ-015` trên `verbatimText` hiện tại với `diagnosisRequestID` mới (`Q5`).

### REQ-019: Huỷ chẩn đoán cũ khi đổi phiên, làm mới hoặc mất nội dung
WHEN người dùng đổi phiên, bấm **"Làm mới"** (từ trạng thái khác `Loading`), hoặc trục đọc chuyển sang `Empty` hay `ReadFailed`, the WinNest log-viewer-diagnostics system SHALL huỷ lượt chẩn đoán đang chạy (nếu có), tăng `diagnosisRequestID` để bỏ hoàn toàn kết quả `F3` trả về muộn, và chuyển trục chẩn đoán về `Idle` cho tới khi lượt đọc mới hoàn tất ở `Loaded`/`Truncated` (`EC-01`).

### REQ-020: Khung giao diện WinNest không chứa tên/logo lớp tương thích & hợp đồng `F3`
The WinNest log-viewer-diagnostics system SHALL bảo đảm toàn bộ tiêu đề cửa sổ, thanh công cụ, danh sách phiên, nút bấm, nhãn trạng thái, ghi chú, thông báo lỗi cố định, **tooltip, menu và nhãn trợ năng (accessibility label)** của D7 **tuyệt đối không chứa chữ "Wine" hay logo Wine** (ngoại lệ duy nhất: nội dung log nguyên văn theo `REQ-011` và **không sửa tên ứng dụng/tệp `.exe` do người dùng tự đặt trong danh sách phiên**, đồng bộ `wine-run-exe#REQ-011`). Văn bản chẩn đoán trả về từ `F3` tuân thủ `wine-run-exe#REQ-011` là yêu cầu hợp đồng phía `F3` (`EC-03`).

### REQ-021: Thông báo lỗi an toàn & bảo vệ dữ liệu (`SEC-01`, `ENG-02`)
The WinNest log-viewer-diagnostics system SHALL không để lộ stack trace, chi tiết ngoại lệ hệ thống thô hay tên người dùng/đường dẫn cá nhân nhạy cảm trong các thông báo lỗi cố định của D7, và SHALL mask đường dẫn nhạy cảm nếu có ghi log nội bộ.

### REQ-022: Đóng màn hình sạch & hỗ trợ tiếng Việt Unicode
WHEN người dùng đóng màn hình D7, the WinNest log-viewer-diagnostics system SHALL huỷ sạch mọi lượt đọc tệp và chẩn đoán nền đang chạy và bỏ toàn bộ kết quả về muộn. Hệ thống SHALL xử lý đúng tên ứng dụng, đường dẫn nhật ký và từ khoá tìm kiếm chứa khoảng trắng và tiếng Việt có dấu (NFD/NFC) (`NFR-04`).

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Timeout bất đồng bộ | Tổng thời gian cho 1 lượt mở/làm mới (danh sách + đọc nội dung tệp) tối đa **5 giây** (`ReadFailed`, không sinh vô hạn tác vụ đọc nền khi I/O treo); gọi chẩn đoán cục bộ `F3` tối đa **10 giây** (`DiagnosisFailed`, huỷ nền & bỏ kết quả muộn). |
| NFR-02 | Phản hồi thao tác & tìm kiếm | Đổi phiên / bấm "Làm mới" / bấm "Sao chép" (kể cả bộ lọc che PII tuyến tính) phản hồi **≤ 200 ms**; tìm kiếm từ khoá trên tối đa 512 KiB trong RAM **≤ 150 ms** (giá trị ban đầu, đo lại trên máy Mac thật). |
| NFR-03 | Giới hạn bộ nhớ & hiển thị an toàn | Đọc vào RAM tối đa **512 KiB/phiên** (bỏ qua tối đa 4 KiB tìm ranh giới UTF-8/`\n`); không sập/treo UI với byte lỗi UTF-8 (`U+FFFD`), ký tự điều khiển (`\0`, bidi `U+202E`) hay **dòng đơn dài không có `\n` trong suốt 512 KiB**. |
| NFR-04 | Tương thích Unicode & an toàn | Hỗ trợ tên ứng dụng, đường dẫn và tìm kiếm tiếng Việt (NFC/NFD) & khoảng trắng; 0 thao tác ghi/xoá lên kho nhật ký (`DATA-01`). |

---

## 5. Data Model & Bảng chuyển 2 trục trạng thái độc lập

*Mô tả nghiệp vụ technology-neutral; chi tiết mở tệp nguyên tử, port đọc kho nhật ký, port `F3` và adapter clipboard (`Q6`) chốt ở `PLAN.md`.*

- **LogViewerSessionState:** `sessions` (tối đa 50 `LogSessionItem` + mục tạm thời nếu `sessionID` chỉ định ngoài top 50), `selectedSessionId?`, `readRequestID`, `readState`, `snapshot?` (`verbatimText`, `isTruncated`, `originalByteSize`, `replacedInvalidByteCount`), `searchQuery`, `matchCount`, `activeMatchIndex?`, `copyFeedback?`, `diagnosisRequestID`, `diagnosisState`, `diagnosticSummary?` (`findings[]`, `basedOnTruncatedLog`), `canRetryRead`, `lastSafeError?`.
- **Trục 1 — `LogReadState` (5 trạng thái):** `Empty` | `Loading` | `Loaded` | `Truncated` | `ReadFailed`.
- **Trục 2 — `DiagnosticsState` (6 trạng thái):** `Idle` | `Diagnosing` | `Diagnosed` | `NoIssueDetected` | `DiagnosisUnavailable` | `DiagnosisFailed`.

### Bảng chuyển Trục 1 — Đọc nhật ký (5 trạng thái)

| Từ | Sự kiện | Điều kiện | Tới | Tác động Trục 2 & UI |
| :--- | :--- | :--- | :--- | :--- |
| Bất kỳ | Mở màn hình / Làm mới (khác `Loading`) | Kho nhật ký rỗng (0 phiên) | `Empty` (kho rỗng) | Trục 2 → `Idle`; vô hiệu "Sao chép" & tìm kiếm |
| Bất kỳ | Mở `sessionID` / Đổi phiên (kể cả từ `Loading`) | Phiên hợp lệ (huỷ lượt cũ, tăng `readRequestID`) | `Loading` | Huỷ chẩn đoán cũ → `Idle`; phản hồi ≤ 200 ms |
| `Empty`/`Loaded`/`Truncated`/`ReadFailed` | Bấm **"Làm mới"** hoặc **"Thử tải lại"** (khi `canRetryRead=true`) | Không đang `Loading` (tăng `readRequestID`) | `Loading` | Huỷ chẩn đoán cũ → `Idle`; tại `Loading` bấm "Làm mới" bị bỏ qua (`REQ-009`/`010`) |
| `Loading` | Lượt mở nguyên tử hoàn tất (`readRequestID` khớp) | Tệp không có (`REQ-003`), symlink/ngoài kho/thiếu quyền (`REQ-004`) | `ReadFailed` (`canRetryRead=false`) | Không hiện "Thử tải lại"; đồng bộ danh sách chọn phiên khác; Trục 2 → `Idle` |
| `Loading` | Lượt mở nguyên tử hoàn tất (`readRequestID` khớp) | Kích thước = `0 byte` (`REQ-002`) | `Empty` (phiên 0 byte) | Giữ nút "Làm mới"; Trục 2 → `Idle` |
| `Loading` | Lượt mở nguyên tử hoàn tất (`readRequestID` khớp) | `1 byte` ≤ kích thước ≤ `512 KiB` (`REQ-005`) | `Loaded` | Hiển thị `verbatimText`; nếu làm mới thì giữ `searchQuery`/reset `activeMatchIndex`/cuộn cuối; kích hoạt `REQ-015` |
| `Loading` | Lượt mở nguyên tử hoàn tất (`readRequestID` khớp) | Kích thước > `512 KiB` (`REQ-006`) | `Truncated` | Cắt đuôi 512 KiB ranh giới UTF-8/`\n`; hiện ghi chú rút gọn; giữ `searchQuery`/cuộn cuối khi làm mới; kích hoạt `REQ-015` |
| `Loading` | Lỗi I/O / xoay vòng mất tệp / quá tổng 5s / I/O cũ treo (`readRequestID` khớp) | `REQ-008` | `ReadFailed` (`canRetryRead=true`) | Huỷ đọc nền; hiện **"Thử tải lại"** & đồng bộ danh sách; Trục 2 → `Idle` |

### Bảng chuyển Trục 2 — Chẩn đoán cục bộ `F3` (6 trạng thái)

| Từ | Sự kiện | Điều kiện | Tới | Hành vi |
| :--- | :--- | :--- | :--- | :--- |
| Bất kỳ | Trục 1 sang `Empty`/`Loading`/`ReadFailed`, đổi phiên, Làm mới hoặc đóng D7 | `REQ-019`, `REQ-022` | `Idle` | Huỷ chẩn đoán nền, tăng `diagnosisRequestID`, bỏ kết quả muộn |
| `Idle` / bất kỳ | Trục 1 sang `Loaded` hoặc `Truncated` | `F3` không khả dụng lúc chạy (`REQ-016`) | `DiagnosisUnavailable` | Hiện thông báo an toàn (không có "Thử lại"); giữ nguyên xem/tìm/sao chép |
| `Idle` / `DiagnosisFailed` | Trục 1 sang `Loaded`/`Truncated` hoặc bấm "Thử lại" tại `DiagnosisFailed` | `F3` khả dụng (`REQ-015`, `REQ-018`) | `Diagnosing` | Gọi `F3` offline (≤ 10s) trên `snapshot.verbatimText` với `diagnosisRequestID`; không chặn xem log |
| `Diagnosing` | `F3` trả ≥ 1 phát hiện (`diagnosisRequestID` khớp) | `REQ-017` | `Diagnosed` | Hiện mức độ, nguyên nhân, gợi ý thủ công (không có nút sao chép riêng; + ghi chú nếu `Truncated`) |
| `Diagnosing` | `F3` trả 0 phát hiện (`diagnosisRequestID` khớp) | `REQ-017` | `NoIssueDetected` | Hiện không phát hiện lỗi thường gặp (+ ghi chú nếu `Truncated`) |
| `Diagnosing` | `F3` lỗi hoặc quá 10 giây (`diagnosisRequestID` khớp) | `REQ-018` | `DiagnosisFailed` | Huỷ nền, bỏ kết quả muộn; hiện **"Thử lại"**; không ảnh hưởng nhật ký |

---

## 6. Error Handling

| Điều kiện | Trạng thái | Hành vi & bảo toàn | REQ |
| :--- | :--- | :--- | :--- |
| Kho chưa có nhật ký / tệp phiên 0 byte | `Empty` / `Idle` | Thông điệp phân biệt 2 ca; không gọi `F3`; giữ "Làm mới" | REQ-002 |
| Phiên bị bỏ output (`wine-run-exe#REQ-006`) hoặc bị xoay vòng xoá mất | `ReadFailed` (`canRetryRead=false`) / `Idle` | Không sập; không hiện "Thử tải lại"; làm mới danh sách chọn phiên khác | REQ-003 |
| Chính tệp log là symlink, thoát kho log hoặc thiếu quyền đọc | `ReadFailed` (`canRetryRead=false`) / `Idle` | Từ chối mở trên lượt mở nguyên tử; không hiện "Thử tải lại"; thông báo an toàn | REQ-004, REQ-021 |
| Tổng thời gian đọc > 5 giây, lỗi I/O hoặc luồng I/O cũ treo | `ReadFailed` (`canRetryRead=true`) / `Idle` | Huỷ đọc nền, không sinh vô hạn tác vụ đọc, hiện **"Thử tải lại"** | REQ-008 |
| Byte lỗi UTF-8, `\0`, bidi `U+202E`, dòng đơn dài 512 KiB không có `\n` | `Loaded` / `Truncated` | Thay bằng `U+FFFD` / vô hiệu ký tự điều khiển kèm ghi chú nhẹ, không treo UI | REQ-007, NFR-03 |
| Lỗi ghi clipboard lúc bấm "Sao chép" | Giữ `Loaded`/`Truncated` | Báo lỗi an toàn; không ảnh hưởng nội dung đang xem | REQ-014 |
| `F3` không khả dụng lúc chạy / `F3` lỗi hoặc quá 10 giây | `DiagnosisUnavailable` / `DiagnosisFailed` | Tách riêng khu vực chẩn đoán; giữ trọn vẹn xem/tìm/sao chép; hiện "Thử lại" chỉ khi `DiagnosisFailed` | REQ-016, REQ-018 |

---

## 7. Acceptance Criteria

| ID | Tiêu chí kiểm chứng | Liên kết |
| :--- | :--- | :--- |
| AC-01 | D2/`wine-run-exe` chỉ truyền `sessionID` (không nhận path thô); mở thẳng phiên chỉ định (kể cả ngoài top 50 → hiển thị mục chọn tạm thời); mở chung chọn phiên mới nhất trong tối đa 50 phiên gần nhất. | REQ-001 |
| AC-02 | Kho rỗng → `Empty` ("Chưa có nhật ký phiên chạy nào"), `Idle`; tệp 0 byte → `Empty` ("Phiên chạy này chưa có nội dung nhật ký", còn "Làm mới"), `Idle`, không gọi `F3`. | REQ-002 |
| AC-03 | Phiên bị bỏ output (`wine-run-exe#REQ-006`) hoặc xoay vòng xoá mất → `ReadFailed` (**không có "Thử tải lại"**), tự đồng bộ danh sách, không sập và chọn được phiên khác. | REQ-003 |
| AC-04 | Mở chỉ đọc nguyên tử (không sửa/xoá tệp gốc, chống TOCTOU/race kích thước); chính tệp log là symlink, đường dẫn thoát kho log hoặc không phải tệp thường/thiếu quyền → `ReadFailed` (**không có "Thử tải lại"**). | REQ-004 |
| AC-05 | Tệp `1 byte`..`512 KiB` trên lượt mở nguyên tử → `Loading` (≤ 200 ms) → `Loaded` hiển thị trọn vẹn `verbatimText`. | REQ-005, REQ-011, NFR-02 |
| AC-06 | Tệp `> 512 KiB` (gồm UTF-8 nhiều byte đúng biên cắt và dòng đơn dài 512 KiB không `\n`) → đọc 512 KiB cuối, dịch tới đầu UTF-8 hợp lệ ưu tiên `\n` (tối đa 4 KiB), chuyển `Truncated` kèm tổng dung lượng gốc, không treo UI. | REQ-006, NFR-03 |
| AC-07 | Byte UTF-8 hỏng, `\0` và ký tự điều hướng bidi (`U+202E`) → tạo `verbatimText` thay `U+FFFD`/vô hiệu ký tự điều khiển (dùng nhất quán cho xem/tìm/sao chép/`F3`), kèm ghi chú nhẹ. | REQ-007, NFR-03 |
| AC-08 | Tổng đọc > **5 giây** hoặc lỗi I/O → huỷ đọc nền, bỏ kết quả muộn, `ReadFailed` (**có "Thử tải lại"**); luồng I/O cũ treo quá 5s không sinh vô hạn tác vụ đọc nền mới. | REQ-008, NFR-01 |
| AC-09 | Bấm "Làm mới" (khác `Loading`) → phản hồi ≤ 200 ms, đọc lại phần mới nhất, giữ `searchQuery` tìm lại, reset `activeMatchIndex`, cuộn cuối nhật ký; bấm "Làm mới" lúc `Loading` bị bỏ qua (không auto-tail). | REQ-009, REQ-010, NFR-02 |
| AC-10 | Đổi phiên liên tiếp A → B khi A đang `Loading` hoặc `F3` đang chạy → huỷ lượt cũ, `readRequestID`/`diagnosisRequestID` bỏ hoàn toàn kết quả muộn của A; Làm mới/`Empty`/`ReadFailed` cũng huỷ `F3` về `Idle`. | REQ-010, REQ-019 |
| AC-11 | Log chứa chữ "Wine" vẫn hiển thị **nguyên văn** trong khung nội dung; toàn bộ tiêu đề, nút, nhãn, thông báo cố định, tooltip, menu, accessibility label có 0 chữ "Wine"/logo (giữ nguyên tên ứng dụng/`.exe` do người dùng đặt trong danh sách phiên). | REQ-011, REQ-020 |
| AC-12 | Tìm kiếm tương đương Unicode NFC/NFD (không phân biệt hoa/thường, phân biệt dấu tiếng Việt) trong RAM ≤ 150 ms, huỷ lượt tìm cũ khi gõ tiếp; vượt 1.000 hiện `"1.000+"` và điều hướng trong 1.000 kết quả đầu; ghi chú phạm vi khi `Truncated`. | REQ-012, NFR-02 |
| AC-13 | Bấm "Sao chép" (`Loaded`/`Truncated`) → sao chép toàn bộ `verbatimText` đang hiển thị qua bộ lọc tuyến tính ≤ 200 ms (che `/Users/<tên>/`, `C:\Users\<tên>\` kể cả khoảng trắng/Unicode, email, Bearer/JWT, `sk-...` → `sk-***...{last4}`, khoá khác `[REDACTED_KEY]`, `password=`/`token=`/`secret=`/`api_key=`, giữ nguyên tên kỹ thuật); màn hình giữ nguyên văn & tệp gốc không đổi; vô hiệu ở `Empty`/`Loading`/`ReadFailed`. | REQ-013, NFR-02 |
| AC-14 | Sao chép thành công phản hồi ≤ 200 ms nhắc kiểm tra lại trước khi chia sẻ công khai (best-effort) và nhắc thêm chỉ gồm phần đuôi khi `Truncated`; lỗi clipboard báo an toàn giữ nguyên log đang xem. | REQ-014, NFR-02 |
| AC-15 | `F3` không khả dụng lúc chạy → `DiagnosisUnavailable` (không có "Thử lại"), vẫn xem/tìm/sao chép bình thường. | REQ-015, REQ-016 |
| AC-16 | `F3` chạy 100% offline trên `snapshot.verbatimText` → `Diagnosed` (mức độ, nguyên nhân, gợi ý thủ công, không tự sửa `F4`, không nút sao chép riêng) / `NoIssueDetected`; khi `Truncated`, cả hai hiện ghi chú chỉ dựa trên phần đuôi đã nạp. | REQ-015, REQ-017 |
| AC-17 | `F3` lỗi hoặc quá **10 giây** → huỷ nền, bỏ kết quả muộn, `DiagnosisFailed` kèm "Thử lại" (chống bấm trùng), không ảnh hưởng nhật ký đang xem. | REQ-018, REQ-010, NFR-01 |
| AC-18 | Đóng màn hình D7 huỷ sạch tác vụ đọc & `F3`; thông báo lỗi cố định không lộ stack trace/PII; hỗ trợ tên ứng dụng, đường dẫn & tìm kiếm tiếng Việt (NFC/NFD) có khoảng trắng. | REQ-021, REQ-022, NFR-04 |

---

## 8. Out of Scope

- Cơ chế ghi log, che secret lúc ghi và xoay vòng 50 MiB (`embed-wine` `REQ-018`, `A8`).
- Bộ luật regex phân tích lỗi (`F3`), tự sửa/tự thử lại (`F4`), gửi báo cáo mạng (`F5`), phân tích AI (`F6`), nút sao chép riêng khung chẩn đoán.
- Auto-tail liên tục, tìm kiếm ngoài phần đuôi 512 KiB và kiểm soát bôi đen `Cmd+C` mức hệ điều hành.
- `D1`–`D6`, `C4`, `D8`/`D9`, `G1`–`G4`; chi tiết kỹ thuật mở tệp/port/API (`Q6`) chốt ở `PLAN.md`.

---

## Feature Lock

- Locked scope: Màn hình xem nhật ký & chẩn đoán D7 với hai trục trạng thái độc lập (5 trạng thái đọc `Empty`/`Loading`/`Loaded`/`Truncated`/`ReadFailed` có phân biệt `canRetryRead`, và 6 trạng thái chẩn đoán cục bộ offline `F3` `Idle`/`Diagnosing`/`Diagnosed`/`NoIssueDetected`/`DiagnosisUnavailable`/`DiagnosisFailed`); nhận `sessionID` (không path thô) + danh sách tối đa 50 phiên gần nhất (hỗ trợ mục chọn tạm thời nếu ngoài top 50); mở tệp chỉ đọc nguyên tử chống TOCTOU/race kích thước (`DATA-01`), từ chối cả chính tệp log là symlink & đường dẫn ngoài kho (`SEC-01`); ngưỡng 512 KiB cắt đuôi tại ranh giới UTF-8/`\n` (tối đa 4 KiB) tạo `verbatimText` (thay `U+FFFD`, vô hiệu `\0`/bidi `U+202E`, chịu dòng đơn dài 512 KiB); nút "Làm mới" thủ công bỏ qua khi `Loading` (giữ `searchQuery`, reset `activeMatchIndex`, cuộn cuối); tìm kiếm NFC/NFD ≤ 150 ms (`"1.000+"`); nút "Sao chép" lọc PII tuyến tính best-effort ≤ 200 ms chỉ trên bản sao clipboard kèm nhắc kiểm tra công khai & nhắc `Truncated` (ghi rõ giới hạn `Cmd+C`); gửi `snapshot.verbatimText` tới `F3` 100% offline hạn 10s, ghi chú khi `Truncated`; khung UI/tooltip/menu/accessibility 0 "Wine"/logo (giữ tên app người dùng đặt).
- Deferred work: `F3`–`F6`, auto-tail, tìm kiếm ngoài 512 KiB, nút sao chép khung chẩn đoán, chốt `Q6` ở `PLAN.md`, đồng bộ hợp đồng với Người 1 khi chốt SDD nhóm `F` qua `/sdd-sync`.
- Change path: `/sdd-update --feature=log-viewer-diagnostics --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature `log-viewer-diagnostics` only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| # | Kịch bản Pre-mortem / Domain walkthrough | Tác động | Disposition |
| :--- | :--- | :--- | :--- |
| 1 | Tệp log 45 MiB có UTF-8 nhiều byte đúng biên 512 KiB, dòng đơn dài 512 KiB không có `\n`, hoặc chứa byte hỏng/`\0`/bidi `U+202E`. | Cắt rách UTF-8, tràn RAM, treo UI hoặc giả mạo văn bản hiển thị. | **Clarified rule:** `REQ-006`, `REQ-007`, `NFR-03`, `AC-06`, `AC-07`. |
| 2 | Mâu thuẫn hiển thị nguyên văn (`wine-run-exe#REQ-011`) vs che PII (`SEC-01`), hoặc người dùng tưởng bộ lọc best-effort che 100% thông tin tự do. | Lộ thông tin cá nhân khi dán hỗ trợ hoặc che nhầm nội dung xem tại chỗ. | **Clarified rule:** `REQ-011`, `REQ-013`, `REQ-014`, `AC-11`, `AC-13`, `AC-14`. |
| 3 | Người dùng tự bôi đen văn bản trong khung log và bấm `Cmd+C` thay vì bấm nút "Sao chép". | Bỏ qua lớp che PII của nút "Sao chép" và lấy văn bản nguyên văn. | **Known limitation:** `REQ-013` ghi rõ giới hạn đã biết (không chặn `Cmd+C` nguyên văn theo `wine-run-exe#REQ-011`). |
| 4 | Chính tệp log là symlink thoát kho, TOCTOU/race tệp đang ghi tăng vượt 512 KiB, hoặc tệp bị xoay vòng 50 MiB xoá giữa lúc tải. | Đọc nhầm tệp nhạy cảm (`SEC-01`), sập hoặc hiện nút "Thử tải lại" vô nghĩa. | **Clarified rule:** `REQ-003`, `REQ-004`, `REQ-005`, `REQ-006`, `REQ-008`, `AC-03`, `AC-04`, `AC-08`. |
| 5 | Người dùng bấm "Làm mới" liên tiếp khi trục đọc đang ở `Loading`. | Gây mâu thuẫn huỷ vs chống bấm trùng hoặc sinh nhiều tác vụ I/O thừa. | **Clarified rule:** `REQ-009`, `REQ-010`, Bảng Trục 1, `AC-09` (bỏ qua "Làm mới" khi `Loading`; chỉ đổi phiên mới huỷ). |
| 6 | Đổi phiên A → B hoặc bấm Làm mới/`Empty`/`ReadFailed` khi đọc/`F3` của A đang chạy chậm. | Kết quả đọc hoặc `F3` của A ghi đè màn hình phiên B. | **Clarified rule:** `REQ-010`, `REQ-019`, `AC-10`. |
| 7 | `F3` không khả dụng/treo quá 10s; hoặc `F3` không thấy lỗi ở đầu tệp 20 MiB vì chỉ nhận đuôi `Truncated`. | Chặn xem log hoặc gây hiểu nhầm "cả phiên không có lỗi". | **Clarified rule:** `REQ-015`–`REQ-018`, `AC-15`–`AC-17`. |

---

## Changelog

### v1.0.0 (2026-12-07) — DRAFT
- Khởi tạo và tinh chỉnh vòng 1 đặc tả mức `DETAILED` (`Risk posture: elevated`) cho `log-viewer-diagnostics` (D7) từ `CONTEXT.md` v0.1.0 (`APPROVED`), xác nhận 11 assumption Clarification-First + 3 bổ sung và 6 nhóm vá nhất quán (thống nhất bỏ qua "Làm mới" lúc `Loading` & chỉ đổi phiên mới huỷ; ranh giới `snapshot.verbatimText` 100% offline gửi `F3`; che PII tuyến tính best-effort + giới hạn `Cmd+C` + nhắc `Truncated`; mở tệp chỉ đọc nguyên tử chống TOCTOU + phân tách `canRetryRead`; điểm vào `sessionID` không path thô + mục chọn tạm thời ngoài top 50; bidi `U+202E`, tìm kiếm NFC/NFD `"1.000+"`, tooltip/accessibility 0 "Wine"): 22 REQ theo các mẫu EARS, 4 NFR đo được, bảng chuyển đủ 2 trục trạng thái (5 + 6 trạng thái), 18 AC, Feature Lock và Adversarial Quality Pass (7 kịch bản).

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/log-viewer-diagnostics/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 22 REQ, 4 NFR, 2 trục trạng thái 5+6, 18 AC)
- Recommendation: Chấp nhận kết quả `/sdd-lint --feature=log-viewer-diagnostics` (`PASS`), sau đó Người 3 (`hyy04`) duyệt khoá `SPEC.md` v1.0.0 thành `APPROVED & LOCKED` bằng `/sdd-review --feature=log-viewer-diagnostics --artifact=spec --status=APPROVED ...` trước khi sang `/sdd-plan --feature=log-viewer-diagnostics`.
- Evidence: `.sdd/features/log-viewer-diagnostics/CONTEXT.md` v0.1.0 (`APPROVED`, `hyy04`, `2026-12-07T15:15:27+07:00`); xác nhận Clarification-First (11 assumption + 3 bổ sung) và 6 nhóm tinh chỉnh vòng 1 ngày 2026-12-07; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `.sdd/constraints/business.md` §2; `.sdd/features/embed-wine/{SPEC,PLAN}.md`; `.sdd/features/wine-run-exe/SPEC.md` v0.2.1; `.sdd/features/run-stop-app/SPEC.md` v1.0.0.
- Risks and assumptions: (1) Nhóm `F` (`F3`–`F6`) chưa có SDD nên D7 tách trạng thái `DiagnosisUnavailable` và ghi rõ yêu cầu hợp đồng `wine-run-exe#REQ-011` + không trích PII/stack trace phía `F3`; (2) Bộ lọc che PII khi sao chép là best-effort tuyến tính và `Cmd+C` bôi đen nguyên văn là giới hạn đã biết; (3) Ngưỡng 512 KiB, 5s/10s, 200 ms/150 ms là giá trị ban đầu cần đo lại trên máy Mac thật; (4) `Q6` chốt ở `PLAN.md`.
- Alternatives considered: (1) Cho phép bấm "Làm mới" huỷ lượt đang `Loading` — bị loại để thống nhất chống bấm trùng với `REQ-010`, chỉ đổi phiên mới huỷ lượt đọc đang chạy; (2) Chặn `Cmd+C` nguyên văn — bị loại để giữ đúng ngoại lệ xem log nguyên văn `wine-run-exe#REQ-011`.
- Required human decision: Chấp nhận báo cáo `/sdd-lint` và ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` của `.sdd/features/log-viewer-diagnostics/SPEC.md`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet khoa SPEC.md v1.0.0 (22 REQ, 4 NFR, 18 AC, da va du 6 nhom va dat sdd-lint PASS)
- Reviewer: hyy04
- Reviewed at: 2026-12-07T15:42:02+07:00
- Follow-up: Chay /sdd-plan --feature=log-viewer-diagnostics
