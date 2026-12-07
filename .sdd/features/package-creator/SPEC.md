# SPEC — package-creator

# Version: 1.0.0
# Status: APPROVED & LOCKED
# Feature: package-creator
# Owner: Người 3 (hyy04)
# Depth: DETAILED
# Risk posture: elevated
# Architecture Profile: .sdd/architecture-profile.md v2.0.0 (APPROVED)
# Constitution: CONSTITUTION.md v2.1.0 (LOCKED & APPROVED)
# Ngày tạo: 2026-12-07

---

## 1. Context & Goal

Chức năng D4 (`package-creator`) cung cấp màn hình tạo gói cho phép tiếp nhận thư mục ứng dụng Windows hợp lệ từ `D3`, điều phối phân tích thư mục qua ranh giới trừu tượng (nhóm `B`), hiển thị biểu mẫu xem/chỉnh sửa thông tin gói có kiểm tra hợp lệ, rồi xuất tệp gói `.wapp` ra vị trí người dùng chọn qua ranh giới đóng gói trừu tượng (`C2`) với tiến trình, huỷ an toàn và bảo toàn tệp đích (`DATA-01`) theo [CONTEXT.md](./CONTEXT.md) (`APPROVED`, `hyy04`, `2026-12-07T14:07:42+07:00`).

- **Methodology Profile (kế thừa từ CONTEXT):** `Depth: DETAILED` · `Risk posture: elevated` · `High-risk review route`: `Human Final Review` bắt buộc qua `/sdd-review`, kiểm soát bảo toàn tệp đích khi huỷ/ghi đè (`DATA-01`) & an toàn biểu mẫu/đường dẫn (`SEC-01`), và Human checkpoint trước mọi kiểm thử tạo gói thật trên macOS · `Decision owner`: Người 3 (`hyy04`).
- **Profile binding & giới hạn đã biết:** Swift 6 + SwiftUI, Clean Architecture 6 SPM target + 3 test target (`ARCH-01`), không dùng third-party package. Giới hạn đã biết: (1) D4 xuất trạng thái `isBusy` và `activeResolvedPath` khớp trực tiếp với hợp đồng `FolderPackageIntakePort.currentStatus()` đã khoá ở `drag-drop-import` (D3), còn nhóm `B` (`B1`–`B8`) và `C1`–`C2` chưa có SDD nên D4 giao tiếp qua ranh giới trừu tượng kèm trạng thái `Unavailable` an toàn (kiểm chứng độc lập qua port giả); (2) bản đầu chỉ xuất tệp `.wapp` ra đĩa, **hoãn hẳn** tuỳ chọn "thêm vào thư viện sau khi tạo" (để không phụ thuộc ngược `C3`) và hoãn nút chọn ảnh biểu tượng từ đĩa (`Q1`, `Q4`); (3) nếu ứng dụng bị buộc thoát đột ngột chưa kịp dọn tệp tạm thì tệp `.wapp` đích gốc vẫn nguyên vẹn nhờ ghi tạm + thay thế nguyên tử; (4) chi tiết chữ ký port nhóm `B`/`C2`, adapter nối `FolderPackageIntakePort` với `D3`, `NSSavePanel` và ánh xạ schema `C1` (`Q6`) giữ `DEFERRED` đến `/sdd-plan`.

---

## 2. Actors & Roles

| Actor | Vai trò & giới hạn quyền |
| :--- | :--- |
| Người dùng cuối | Xem trạng thái phân tích (có thể Huỷ), hiệu chỉnh biểu mẫu thông tin gói, chọn vị trí lưu tệp `.wapp` qua hộp thoại lưu hệ điều hành, theo dõi tiến trình tạo gói (có thể Huỷ), và bấm "Xong" / "Đóng" khi hoàn tất. |
| WinNest (`package-creator` / D4) | Điều phối 7 trạng thái vòng đời (`Idle`, `Analyzing`, `Editing`, `Packaging`, `Completed`, `Failed`, `Unavailable`), xuất `isBusy` & `activeResolvedPath` khớp `FolderPackageIntakePort.currentStatus()` suốt lúc màn hình mở, lọc containment danh sách `.exe` qua adapter cục bộ (không tự quét sâu/đọc PE), xác thực biểu mẫu, chặn vị trí lưu cấm, gắn `sessionID` bảo vệ huỷ quá hạn và bảo toàn tệp đích. |
| Ranh giới bàn giao thư mục (`D3`) | Bàn giao thư mục ứng dụng hợp lệ vào D4 và đọc `isBusy` / `activeResolvedPath` qua `FolderPackageIntakePort.currentStatus()` để giữ vùng thả `Locked` và chống trùng lặp (`drag-drop-import#REQ-007`, `#REQ-009`). |
| Ranh giới phân tích (nhóm `B`) & đóng gói (`C2`) | Nhóm `B` phân tích thư mục nguồn (trả danh sách ứng viên `.exe`, kiến trúc, mức độ nhận diện installer, cảnh báo, biểu tượng, gợi ý trường) và hỗ trợ huỷ; `C2` tạo tệp `.wapp` bằng ghi tạm + thay thế nguyên tử, phát tiến trình, hỗ trợ huỷ và dọn tệp tạm. |

---

## 3. Functional Requirements

### REQ-001: Tiếp nhận thư mục ứng dụng từ `D3` và mở phiên tạo gói
WHEN D4 ở trạng thái `Idle` nhận yêu cầu bàn giao 1 thư mục ứng dụng hợp lệ từ `D3`, the WinNest package-creator system SHALL đánh dấu trạng thái bận, khởi tạo phiên tạo gói gắn định danh lượt (`sessionID`) mới, chuyển sang `Analyzing` trong ≤ 200 ms (`NFR-02`) và gọi ranh giới phân tích trừu tượng (nhóm `B`).

### REQ-002: Giữ trạng thái bận nhất quán với `D3` suốt thời gian màn hình mở
WHILE D4 ở bất kỳ trạng thái nào khác `Idle` (`Analyzing`, `Editing`, `Packaging`, `Completed`, `Failed`, `Unavailable`), the WinNest package-creator system SHALL xuất `isBusy = true` và `activeResolvedPath` (đường dẫn thư mục nguồn đang mở) khớp trực tiếp hợp đồng `FolderPackageIntakePort.currentStatus()` của `D3` (để `D3` giữ vùng thả `Locked` và chống trùng lặp `drag-drop-import#REQ-009`), và SHALL chỉ giải phóng về `Idle` (`isBusy = false`, `activeResolvedPath = nil`) khi người dùng bấm "Xong"/"Đóng" hoặc hoàn tất huỷ phiên.

### REQ-003: Từ chối nguyên tử yêu cầu bàn giao mới khi D4 đang bận
IF D4 nhận yêu cầu bàn giao thư mục mới từ `D3` trong lúc đang ở bất kỳ trạng thái nào khác `Idle` (`EC-02`), THEN the WinNest package-creator system SHALL từ chối nguyên tử với lý do đang bận mà không ngắt hay ghi đè phiên hiện tại.

### REQ-004: Chuyển `Unavailable` khi bộ phân tích (nhóm `B`) chưa sẵn sàng
IF ranh giới phân tích (nhóm `B`) chưa được kích hoạt trong bản dựng trung gian (`Q5`), THEN the WinNest package-creator system SHALL chuyển sang `Unavailable`, hiển thị thông báo an toàn nêu tính năng phân tích ứng dụng chưa sẵn sàng và cho phép bấm "Đóng" trở về `Idle` (không im lặng, không sập).

### REQ-005: Chuyển sang `Editing` khi phân tích hoàn tất hợp lệ trong hạn 30 giây
WHEN bộ phân tích (nhóm `B`) trả kết quả hợp lệ **trong hạn 30 giây** (`NFR-01`; quá 30 giây rơi vào `REQ-008` và bỏ qua kết quả đến muộn), không phải bộ cài đặt chắc chắn và còn ít nhất 1 ứng viên `.exe` hợp lệ sau khi lọc containment (`REQ-006`, `BL-02`), the WinNest package-creator system SHALL chuyển sang `Editing`, điền sẵn biểu mẫu với kết quả phân tích (tự chọn `.exe` mặc định gợi ý hoặc ứng viên hợp lệ đầu tiên) và hiển thị cảnh báo phân tích nếu có (kể cả mức **nghi ngờ** bộ cài đặt theo `Q3`).

### REQ-006: Xác minh containment danh sách ứng viên `.exe` qua adapter cục bộ (không tự quét thư mục)
The WinNest package-creator system SHALL không tự quét sâu thư mục hay đọc cấu trúc PE (`Q2`) mà chỉ tiêu thụ danh sách ứng viên `.exe` do bộ phân tích nhóm `B` trả về sau khi kiểm tra containment/chống symlink thoát khỏi thư mục nguồn qua adapter kiểm tra đường dẫn cục bộ (lọc bỏ đường dẫn tuyệt đối, đường dẫn chứa `..` và liên kết trỏ ra ngoài thư mục nguồn theo `BL-02`, nhất quán `run-stop-app#REQ-006`).

### REQ-007: Chặn khi không có `.exe` hợp lệ hoặc phát hiện chắc chắn bộ cài đặt (`B8`)
IF kết quả phân tích trong hạn 30 giây không có tệp thực thi `.exe` hợp lệ nào (kể cả sau lọc containment `REQ-006`), hoặc bộ phân tích xác định **chắc chắn** thư mục là bộ cài đặt installer (`B8`, `Q3`), THEN the WinNest package-creator system SHALL không mở `Editing`, chuyển sang `Failed` kèm giải thích rõ (nêu cần luồng tạo gói từ bộ cài đặt `C5` tách riêng nếu là bộ cài đặt) và chỉ hiển thị nút "Đóng" về `Idle`.

### REQ-008: Xử lý phân tích thất bại hoặc quá hạn 30 giây
IF bước `Analyzing` gặp lỗi từ bộ phân tích hoặc vượt quá **30 giây** (`NFR-01`, `Q3`), THEN the WinNest package-creator system SHALL gửi huỷ tác vụ phân tích nền, bỏ qua mọi kết quả trả về sau hạn, chuyển sang `Failed` kèm thông báo lỗi an toàn và hiển thị nút "Thử lại" (quay về `Analyzing`) cùng nút "Đóng" (về `Idle`).

### REQ-009: Hiển thị biểu mẫu `Editing` đúng quyền trường và biểu tượng trích xuất
WHILE ở trạng thái `Editing`, the WinNest package-creator system SHALL hiển thị biểu mẫu đúng phân loại quyền (`Q2`, `Q4`, `BL-01`): **bắt buộc & cho sửa** (Tên ứng dụng; Tệp thực thi chính chọn trong danh sách ứng viên hợp lệ), **tuỳ chọn & cho sửa** (Phiên bản; Nhà phát triển/công ty; Loại ứng dụng chọn trong tập `Unity`, `.NET`, `Electron`, `Win32`, `Khác`; Thư viện đề xuất chỉ bật/tắt trong danh sách gợi ý đã chuẩn hoá, không nhập tự do), và **chỉ đọc** (Kiến trúc `x86`/`x64`; Cảnh báo phân tích; Biểu tượng trích xuất tự rơi an toàn về ảnh mặc định WinNest nếu thiếu, hỏng hoặc > 5 MiB theo `NFR-03`).

### REQ-010: Kiểm tra hợp lệ biểu mẫu theo thời gian thực không phát sinh I/O
WHEN người dùng chỉnh sửa bất kỳ trường nào trong `Editing`, the WinNest package-creator system SHALL kiểm tra hợp lệ dữ liệu trong bộ nhớ (0 I/O đĩa, ≤ 100 ms theo `NFR-02`, `BL-01`) với giới hạn độ dài đếm theo **số ký tự hiển thị Unicode (grapheme clusters)** sau chuẩn hoá NFC và cắt khoảng trắng đầu/cuối (`trim`): Tên ứng dụng 1..120 ký tự không chứa ký tự điều khiển (`\0`, xuống dòng), Phiên bản ≤ 64 ký tự và Nhà phát triển ≤ 120 ký tự không chứa ký tự điều khiển, Tệp thực thi chính thuộc danh sách ứng viên hợp lệ; và SHALL chỉ mở khoá nút "Tạo gói" khi biểu mẫu hợp lệ.

### REQ-011: Báo `Unavailable` trước khi mở hộp thoại lưu nếu chỉ `C2` chưa sẵn sàng
IF người dùng bấm "Tạo gói" với biểu mẫu hợp lệ nhưng bộ nén tạo gói (`C2`) chưa được kích hoạt trong bản dựng trung gian (`Q5`, `BL-04`), THEN the WinNest package-creator system SHALL không mở hộp thoại lưu, chuyển sang `Unavailable` kèm thông báo an toàn nêu tính năng tạo gói chưa sẵn sàng, và cho phép "Quay lại biểu mẫu" (trở về `Editing` giữ nguyên toàn bộ dữ liệu đã sửa — bấm "Tạo gói" lại khi `C2` vẫn chưa sẵn sàng sẽ lại chuyển `Unavailable`) hoặc "Đóng" (`Idle`).

### REQ-012: Chọn vị trí lưu tệp `.wapp` qua hộp thoại lưu hệ điều hành
WHEN người dùng bấm "Tạo gói" với biểu mẫu hợp lệ và `C2` sẵn sàng (`Q1`), the WinNest package-creator system SHALL khoá chống bấm trùng (`EC-02`), mở hộp thoại lưu tệp hệ điều hành gợi ý tên `.wapp` an toàn từ tên ứng dụng (thay `/`, `:`, `\0` bằng `_`, fallback `"WinNestApp.wapp"`, luôn gắn đuôi `.wapp` theo `BL-01`), và SHALL chỉ ghi đè tệp đích đã tồn tại khi người dùng xác nhận rõ qua hộp thoại lưu (`Q5`).

### REQ-013: Giữ nguyên `Editing` khi huỷ hộp thoại lưu
WHEN người dùng bấm Huỷ hoặc Esc trên hộp thoại lưu tệp (`BL-03`), the WinNest package-creator system SHALL giải phóng khoá hộp thoại, giữ nguyên trạng thái `Editing` cùng toàn bộ dữ liệu biểu mẫu đã chỉnh sửa và không hiển thị thông báo lỗi.

### REQ-014: Từ chối vị trí lưu đích cấm (trong thư mục nguồn hoặc vùng lưu trữ WinNest)
IF đường dẫn tệp `.wapp` đích người dùng chọn (so sánh trên đường dẫn thực `realpath` không phân biệt hoa/thường có ranh giới dấu `/`) nằm bên trong thư mục nguồn hoặc nằm trong vùng lưu trữ nội bộ của WinNest (`DATA-01`, `EC-01`), THEN the WinNest package-creator system SHALL không gọi `C2`, giữ nguyên trạng thái `Editing` cùng toàn bộ dữ liệu đã sửa và hiển thị thông báo rõ yêu cầu chọn vị trí lưu khác.

### REQ-015: Từ chối trước lúc nén khi ổ đích thiếu dung lượng ước lượng
IF ngay trước lúc nén, dung lượng trống trên ổ đích rõ ràng nhỏ hơn ước lượng dung lượng nguồn (`EC-03`), THEN the WinNest package-creator system SHALL không gọi `C2`, giữ nguyên trạng thái `Editing` cùng toàn bộ dữ liệu đã sửa và hiển thị thông báo thiếu dung lượng để người dùng chọn ổ/vị trí lưu khác.

### REQ-016: Từ chối khi xảy ra TOCTOU thư mục nguồn hoặc tệp `.exe` chính ngay trước lúc nén
IF ngay trước lúc nén (sau khi chọn vị trí lưu), thư mục nguồn hoặc tệp `.exe` chính đã chọn không còn tồn tại, không đọc được hoặc vi phạm containment (`EC-01`), THEN the WinNest package-creator system SHALL không gọi `C2` và không tạo tệp đích: nếu thư mục nguồn đã mất/không đọc được thì chuyển `Failed` kèm nút "Đóng"; nếu chỉ tệp `.exe` đã chọn bị mất/vi phạm containment nhưng thư mục nguồn còn và còn ứng viên hợp lệ khác thì báo rõ và quay lại `Editing` để chọn ứng viên khác (chuyển `Failed` nếu không còn ứng viên hợp lệ nào).

### REQ-017: Chuyển `Packaging`, hiển thị tiến trình và ghi tạm + thay thế nguyên tử
WHEN toàn bộ kiểm tra `REQ-014`, `REQ-015` và `REQ-016` đạt hợp lệ, the WinNest package-creator system SHALL khoá chỉnh sửa biểu mẫu, chuyển sang `Packaging` gắn `sessionID` và gọi ranh giới đóng gói (`C2`) thực hiện ghi ra tệp tạm rồi thay thế nguyên tử sang tệp `.wapp` đích (`Q5`, `DATA-01`), đồng thời cập nhật tiến trình bất đồng bộ (hỗ trợ cả `0%..100%` lẫn trạng thái không xác định theo `NFR-02`).

### REQ-018: Chuyển `Completed` khi tạo gói `.wapp` thành công
WHEN ranh giới đóng gói (`C2`) hoàn tất thay thế tệp đích nguyên tử cho đúng `sessionID` đang hoạt động, the WinNest package-creator system SHALL chuyển sang `Completed`, hiển thị kết quả thành công an toàn (tên tệp `.wapp` đã lưu; không tự thêm vào thư viện theo `Q1`) và giữ màn hình mở cho tới khi người dùng bấm "Xong" / "Đóng" về `Idle`.

### REQ-019: Xử lý lỗi đóng gói và bảo toàn tệp đích (`DATA-01`)
IF quá trình `Packaging` thất bại (thiếu dung lượng đĩa, ổ đích chỉ đọc/bị rút, lỗi nén `C2`, `EC-03`), THEN the WinNest package-creator system SHALL yêu cầu dọn sạch tệp tạm (giữ nguyên vẹn tệp đích cũ nếu có, không để lại tệp `.wapp` cắt cụt), chuyển sang `Failed` kèm lý do an toàn và hiển thị nút "Quay lại chỉnh sửa" (`Editing`, giữ nguyên dữ liệu biểu mẫu) cùng nút "Đóng" (`Idle`).

### REQ-020: Huỷ hoặc đóng màn hình / thoát WinNest an toàn khi đang `Analyzing`, `Editing` hoặc `Packaging`
WHEN người dùng bấm Huỷ, đóng màn hình hoặc thoát WinNest trong lúc `Analyzing`, `Editing` hoặc `Packaging` (`EC-04`, `NFR-Q1`), the WinNest package-creator system SHALL phản hồi "Đang huỷ..." trong ≤ 200 ms (khi đang tác vụ nền), vô hiệu bấm lặp, gửi tín hiệu huỷ tới tác vụ nền (`B` hoặc `C2`) kèm yêu cầu dọn tệp tạm và giải phóng về `Idle` trong ≤ 5 giây; tuy nhiên, nếu bước thay thế tệp đích nguyên tử của `C2` đã kịp xảy ra trước khi tín hiệu huỷ có hiệu lực, hệ thống SHALL chuyển sang `Completed` và thông báo trung thực gói đã kịp hoàn tất tại vị trí đích (tuyệt đối không khẳng định "tệp đích không đổi").

### REQ-021: Bảo vệ bằng `sessionID` khi tác vụ nền `C2` kết thúc muộn sau huỷ quá 5 giây
IF quá 5 giây sau khi huỷ `Packaging` mà tác vụ nền `C2` chưa dừng hẳn (`REQ-020`, `NFR-Q1`), THEN the WinNest package-creator system SHALL vẫn giải phóng giao diện về `Idle` để không treo người dùng và SHALL dùng `sessionID` đã huỷ bảo đảm tác vụ `C2` kết thúc muộn chỉ được dọn tệp tạm, tuyệt đối không thay thế tệp `.wapp` đích và không ghi đè trạng thái phiên D4 mới.

### REQ-022: Đóng màn hình sạch từ `Completed`, `Failed` hoặc `Unavailable`
WHEN người dùng bấm "Xong" hoặc "Đóng" từ `Completed`, `Failed` hoặc `Unavailable`, the WinNest package-creator system SHALL xoá trạng thái phiên tạm trong bộ nhớ và chuyển ngay về `Idle`, giải phóng trạng thái bận với `D3` (`REQ-002`).

### REQ-023: Chống bấm trùng trên các nút hành động
IF người dùng bấm liên tiếp vào nút "Tạo gói", "Huỷ", "Thử lại" hoặc "Đóng" trong lúc hộp thoại lưu đang mở, đang `Analyzing`, đang `Packaging` hoặc đang huỷ (`EC-02`), THEN the WinNest package-creator system SHALL bỏ qua các lần bấm trùng lặp để không mở hai hộp thoại lưu hay kích hoạt hai tác vụ nền song song.

### REQ-024: Không hiển thị tên hoặc logo lớp tương thích trên giao diện WinNest
The WinNest package-creator system SHALL không hiển thị chữ "Wine" hay logo Wine trong nhãn trường, biểu mẫu, trạng thái, hộp thoại và thông báo thuộc feature này (`wine-run-exe#REQ-011`).

### REQ-025: Bảo vệ thông tin lỗi và log
The WinNest package-creator system SHALL không để lộ stack trace, username/PII, đường dẫn tuyệt đối nhạy cảm hay chi tiết kỹ thuật thô trong mọi thông báo của D4, và SHALL mask PII nếu có ghi log theo `SEC-01` và `ENG-02`.

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Giới hạn chờ phân tích & thời gian huỷ | Bước `Analyzing` chạy bất đồng bộ giới hạn tối đa **30 giây** (`REQ-008`); bấm Huỷ phản hồi "Đang huỷ..." **≤ 200 ms** và hoàn tất huỷ + dọn tệp tạm **≤ 5 giây** (quá 5s giải phóng UI về `Idle` với `sessionID` chặn thay thế muộn, `REQ-020`, `REQ-021`). |
| NFR-02 | Độ trễ chuyển màn hình & xác thực biểu mẫu | Nhận thư mục từ `D3` sang `Analyzing` **≤ 200 ms** (`REQ-001`); kiểm tra hợp lệ biểu mẫu trong RAM (0 I/O đĩa, đếm grapheme clusters sau NFC + trim) **≤ 100 ms** (`REQ-010`); tiến trình `Packaging` cập nhật bất đồng bộ không đơ UI (`REQ-017`). |
| NFR-03 | An toàn dữ liệu biểu tượng trích xuất | Dữ liệu ảnh biểu tượng thiếu, hỏng hoặc vượt **5 MiB** tự rơi an toàn về ảnh mặc định WinNest mà không làm sập UI (`REQ-009`, `Q4`). |
| NFR-04 | Tương thích đường dẫn macOS | Hỗ trợ đầy đủ đường dẫn thư mục nguồn và đường dẫn tệp `.wapp` đích có khoảng trắng và ký tự Unicode/tiếng Việt có dấu (`wine-run-exe#NFR-04`). |

---

## 5. Data Model & Bảng chuyển 7 trạng thái

*Mô tả nghiệp vụ technology-neutral; thiết kế các port nhóm `B`/`C2`, adapter `FolderPackageIntakePort`, `NSSavePanel` và ánh xạ schema `C1` (`Q6`) chốt ở `PLAN.md`.*

- **AppCategory (tập cố định, `BL-01`):** `Unity` | `.NET` | `Electron` | `Win32` | `Khác`.
- **InstallerDetectionLevel:** `none` | `suspected(warning)` | `confirmed`.
- **PackageFormDraft:** `appName` (1..120 grapheme clusters sau NFC+trim), `selectedExecutableRelativePath` (bắt buộc, nằm trong danh sách ứng viên đã kiểm containment), `version?` (≤ 64), `publisher?` (≤ 120), `category` (`AppCategory`), `selectedLibraries` (tập con bật/tắt từ danh sách gợi ý chuẩn hoá), `architecture` (`x86` | `x64`, chỉ đọc), `warnings` (chỉ đọc), `iconData?` (≤ 5 MiB, chỉ đọc).
- **PackageCreatorState (7 trạng thái) & hợp đồng `D3`:** `Idle` | `Analyzing(sessionID, sourcePath)` | `Editing(sessionID, sourcePath, draft)` | `Packaging(sessionID, sourcePath, draft, destinationPath, progress)` | `Completed(sessionID, outputFileName)` | `Failed(sessionID, stage, reason, canRetry, canBackToEdit)` | `Unavailable(sessionID, stage, canBackToEdit)`. Mọi trạng thái khác `Idle` xuất `isBusy = true` và `activeResolvedPath = sourcePath` khớp trực tiếp `FolderPackageIntakePort.currentStatus()` của `D3`.

### Bảng chuyển 7 trạng thái vòng đời

| Từ | Sự kiện | Điều kiện | Tới | Hành vi |
| :--- | :--- | :--- | :--- | :--- |
| `Idle` | Nhận bàn giao thư mục từ `D3` | `REQ-001` | `Analyzing` | Đánh dấu bận (`isBusy=true`, `activeResolvedPath`), tạo `sessionID`, gọi nhóm `B` (≤ 200 ms) |
| Khác `Idle` | Nhận bàn giao thư mục mới từ `D3` | `REQ-003` | Giữ nguyên trạng thái | Từ chối nguyên tử `.busy`, không ngắt phiên hiện tại |
| `Analyzing` | Nhóm `B` chưa sẵn sàng | `REQ-004` | `Unavailable` | Báo chưa sẵn sàng, cho "Đóng" về `Idle` |
| `Analyzing` | Nhóm `B` đạt trong hạn 30s (≥ 1 `.exe` sau containment, không chắc chắn installer) | `REQ-005`, `006` | `Editing` | Điền sẵn biểu mẫu (+ cảnh báo nếu nghi ngờ installer) |
| `Analyzing` | Không có `.exe` hợp lệ hoặc chắc chắn installer (`B8`) | `REQ-007` | `Failed` (`canRetry=false`) | Báo rõ (nêu luồng `C5` nếu installer), chỉ cho "Đóng" |
| `Analyzing` | Lỗi phân tích hoặc quá 30 giây | `REQ-008` | `Failed` (`canRetry=true`) | Gửi huỷ nền, bỏ kết quả muộn, hiện "Thử lại" (`Analyzing`) và "Đóng" |
| `Analyzing` / `Editing` | Huỷ / Đóng màn hình / Thoát WinNest | `REQ-020` | `Idle` (≤ 5s) | Phản hồi "Đang huỷ..." ≤ 200 ms (nếu `Analyzing`), huỷ nền, giải phóng bận `D3` |
| `Editing` | Bấm "Tạo gói" nhưng `C2` chưa sẵn sàng | `REQ-011` | `Unavailable` (`canBackToEdit=true`) | Không mở hộp thoại lưu; "Quay lại biểu mẫu" giữ dữ liệu (bấm lại vẫn về `Unavailable`) |
| `Editing` | Bấm "Tạo gói" → Huỷ hộp thoại lưu, hoặc vị trí lưu cấm (`REQ-014`), hoặc thiếu dung lượng (`REQ-015`), hoặc chỉ `.exe` chọn mất nhưng còn ứng viên (`REQ-016`) | `REQ-012`–`016` | Giữ nguyên `Editing` | Giữ dữ liệu đã sửa; báo lý do cụ thể nếu bị chặn |
| `Editing` | Bấm "Tạo gói" → TOCTOU thư mục nguồn mất hoặc hết ứng viên `.exe` | `REQ-016` | `Failed` (`canBackToEdit=false`) | Không gọi `C2`, báo rõ, chỉ cho "Đóng" |
| `Editing` | Bấm "Tạo gói" → đích hợp lệ & qua `REQ-014`–`016` | `REQ-017` | `Packaging` | Khoá biểu mẫu, ghi tạm + thay thế nguyên tử, cập nhật tiến trình |
| `Packaging` | `C2` hoàn tất thay thế đích nguyên tử (kể cả vừa kịp xong trước lúc tín hiệu huỷ có hiệu lực) | `REQ-018`, `020` | `Completed` | Thông báo trung thực gói đã hoàn tất; giữ bận `D3` tới khi "Xong"/"Đóng" |
| `Packaging` | `C2` lỗi đĩa / hết chỗ / ổ bị rút | `REQ-019` | `Failed` (`canBackToEdit=true`) | Dọn tệp tạm (giữ tệp đích cũ), cho "Quay lại chỉnh sửa" hoặc "Đóng" |
| `Packaging` | Huỷ / Đóng / Thoát trước khi thay thế đích | `REQ-020`, `021` | `Idle` (≤ 5s) | Gửi huỷ `C2` + dọn tệp tạm; quá 5s về `Idle`, `sessionID` chặn thay thế muộn & không đè phiên mới |
| `Failed` / `Unavailable` | "Thử lại" (`canRetry`) / "Quay lại biểu mẫu" (`canBackToEdit`) | `REQ-008`, `011`, `019` | `Analyzing` / `Editing` | Phân tích lại hoặc quay lại `Editing` giữ nguyên dữ liệu đã sửa |
| `Completed` / `Failed` / `Unavailable` | Bấm "Xong" / "Đóng" | `REQ-022` | `Idle` | Xoá phiên tạm, giải phóng trạng thái bận với `D3` ngay |

---

## 6. Error Handling

| Điều kiện | Trạng thái | Hành vi & bảo toàn | REQ |
| :--- | :--- | :--- | :--- |
| `D3` gửi thư mục mới khi D4 đang mở | Giữ nguyên | Từ chối nguyên tử `.busy`, không ngắt phiên hiện tại | REQ-003 |
| Nhóm `B` chưa sẵn sàng / chỉ `C2` chưa sẵn sàng | `Unavailable` | Báo an toàn (`C2` không mở hộp thoại lưu, cho quay lại `Editing` giữ dữ liệu) | REQ-004, REQ-011 |
| Không có `.exe` hợp lệ (sau containment) hoặc chắc chắn installer (`B8`) | `Failed` | Không mở `Editing`, báo rõ (nêu `C5`), chỉ cho "Đóng" | REQ-006, REQ-007 |
| Phân tích lỗi hoặc quá 30 giây | `Failed` | Huỷ nền, bỏ kết quả muộn, hiện "Thử lại" và "Đóng" | REQ-008 |
| Biểu mẫu sai độ dài grapheme / ký tự điều khiển / thiếu tên | Giữ `Editing` | Vô hiệu "Tạo gói", gợi ý sửa (0 I/O) | REQ-010 |
| Vị trí lưu trong nguồn / vùng WinNest hoặc thiếu dung lượng ổ đích | Giữ `Editing` | Không gọi `C2`, giữ dữ liệu biểu mẫu, báo rõ | REQ-014, REQ-015 |
| TOCTOU thư mục nguồn / `.exe` chính trước lúc nén | `Failed` / `Editing` | Không gọi `C2`; nguồn mất → `Failed`; chỉ `.exe` mất còn ứng viên → `Editing` | REQ-016 |
| Lỗi ghi / hết chỗ / ổ bị rút lúc `Packaging` | `Failed` | Dọn tệp tạm, giữ nguyên tệp đích cũ, cho quay lại `Editing` hoặc "Đóng" | REQ-019 |
| Huỷ lúc `Packaging` (kể cả race đã kịp thay thế hoặc quá 5s) | `Completed` / `Idle` | Đã kịp thay thế → `Completed` trung thực; chưa thay thế → dọn tạm, `sessionID` chặn thay thế muộn | REQ-020, REQ-021 |

---

## 7. Acceptance Criteria

| ID | Tiêu chí kiểm chứng | Liên kết |
| :--- | :--- | :--- |
| AC-01 | Nhận thư mục hợp lệ từ `D3` ở `Idle` → `Analyzing` ≤ 200 ms; mọi trạng thái khác `Idle` xuất `isBusy = true` + `activeResolvedPath` khớp `FolderPackageIntakePort.currentStatus()` và từ chối nguyên tử `.busy` với yêu cầu mới; đóng/huỷ sạch giải phóng về `Idle`. | REQ-001, REQ-002, REQ-003, REQ-022, NFR-02 |
| AC-02 | Khi bộ phân tích nhóm `B` chưa sẵn sàng (stub) → chuyển `Unavailable` kèm thông báo an toàn, bấm "Đóng" về `Idle`. | REQ-004, REQ-022 |
| AC-03 | Phân tích hợp lệ trong hạn 30s (≥ 1 `.exe` sau containment) → `Editing` điền sẵn biểu mẫu; nếu mức **nghi ngờ** bộ cài đặt → vẫn vào `Editing` kèm cảnh báo rõ. | REQ-005, REQ-006 |
| AC-04 | Ứng viên `.exe` có đường dẫn tuyệt đối, `..` hoặc symlink thoát thư mục nguồn bị lọc bỏ qua adapter kiểm tra đường dẫn cục bộ (không tự quét sâu/đọc PE); hết ứng viên → `Failed` chỉ có "Đóng". | REQ-006, REQ-007 |
| AC-05 | Nhóm `B` báo không có `.exe` hoặc **chắc chắn** là bộ cài đặt (`B8`) → `Failed` kèm giải thích (nêu luồng `C5`), không vào `Editing`, chỉ cho "Đóng". | REQ-007 |
| AC-06 | Phân tích lỗi hoặc quá **30 giây** → gửi huỷ nền, bỏ kết quả muộn, `Failed` có "Thử lại" (`Analyzing`) và "Đóng" (`Idle`). | REQ-008, NFR-01 |
| AC-07 | Biểu mẫu `Editing` đúng quyền trường: Tên & `.exe` chính bắt buộc/cho sửa; Phiên bản/Nhà phát triển/Loại (`Unity`, `.NET`, `Electron`, `Win32`, `Khác`)/Thư viện gợi ý (chỉ bật/tắt) tuỳ chọn/cho sửa; Kiến trúc, cảnh báo & biểu tượng chỉ đọc. | REQ-009 |
| AC-08 | Biểu tượng trích xuất thiếu, hỏng hoặc > 5 MiB → tự rơi an toàn về ảnh mặc định WinNest, không sập UI. | REQ-009, NFR-03 |
| AC-09 | Kiểm tra biểu mẫu trong RAM ≤ 100 ms theo grapheme clusters sau NFC+trim: chặn tên rỗng / > 120 / ký tự điều khiển (`\0`, xuống dòng), phiên bản > 64 / nhà phát triển > 120; chỉ bật "Tạo gói" khi hợp lệ. | REQ-010, NFR-02 |
| AC-10 | Có nhóm `B` nhưng thiếu `C2` → vào `Editing`, bấm "Tạo gói" chuyển `Unavailable` **trước** hộp thoại lưu; "Quay lại biểu mẫu" giữ nguyên dữ liệu đã sửa (bấm "Tạo gói" lại vẫn về `Unavailable`). | REQ-011, REQ-022 |
| AC-11 | Bấm "Tạo gói" khi `C2` sẵn sàng → mở hộp thoại lưu gợi ý tên `.wapp` sạch (`/`, `:`, `\0` → `_`, fallback `"WinNestApp.wapp"`); Huỷ/Esc giữ nguyên `Editing` & dữ liệu không lỗi. | REQ-012, REQ-013 |
| AC-12 | (a) Vị trí lưu `.wapp` nằm trong thư mục nguồn hoặc vùng lưu trữ nội bộ WinNest (`realpath` không phân biệt hoa/thường, ranh giới `/`) → giữ `Editing` (`REQ-014`); (b) Ổ đích thiếu dung lượng ước lượng → chặn trước nén & giữ `Editing` (`REQ-015`). | REQ-014, REQ-015 |
| AC-13 | TOCTOU trước lúc nén (`REQ-016`): (a) thư mục nguồn mất/không đọc được → không gọi `C2`, `Failed` kèm "Đóng"; (b) chỉ `.exe` chọn mất nhưng nguồn còn ứng viên hợp lệ → báo rõ và quay lại `Editing` chọn lại (hết ứng viên → `Failed`). | REQ-016 |
| AC-14 | Đóng gói đạt → ghi tệp tạm + thay thế nguyên tử (chỉ ghi đè khi xác nhận qua hộp thoại lưu), cập nhật tiến trình bất đồng bộ, `Completed` (không tự thêm vào thư viện), bấm "Xong"/"Đóng" về `Idle`. | REQ-012, REQ-017, REQ-018, NFR-02 |
| AC-15 | Lỗi ghi/hết dung lượng/ổ đích bị rút lúc `Packaging` → dọn tệp tạm, tệp đích cũ nguyên vẹn, `Failed` có "Quay lại chỉnh sửa" (`Editing` giữ dữ liệu) và "Đóng". | REQ-019 |
| AC-16 | Huỷ/đóng/thoát lúc `Analyzing`/`Packaging` → phản hồi ≤ 200 ms, dọn tệp tạm về `Idle` ≤ 5s; giả lập `C2` đã kịp thay thế tệp đích nguyên tử trước khi tín hiệu huỷ có hiệu lực → chuyển `Completed` và thông báo trung thực (không báo "tệp đích không đổi"). | REQ-020, NFR-01 |
| AC-17 | Giả lập `C2` treo > 5s sau huỷ khiến UI đã giải phóng về `Idle` và mở phiên D4 mới → `sessionID` bảo đảm tác vụ kết thúc muộn chỉ dọn tệp tạm, tuyệt đối không thay thế tệp đích và không ghi đè phiên mới. | REQ-021, NFR-01 |
| AC-18 | Bấm liên tiếp "Tạo gói", "Huỷ", "Thử lại", "Đóng" → bỏ qua bấm trùng, không mở 2 hộp thoại lưu và không chạy 2 tác vụ nền song song. | REQ-023 |
| AC-19 | Mọi nhãn, biểu mẫu, hộp thoại, thông báo D4 có 0 "Wine"/logo, 0 stack trace/PII/đường dẫn nhạy cảm; hỗ trợ đầy đủ đường dẫn nguồn/đích có khoảng trắng & tiếng Việt có dấu. | REQ-024, REQ-025, NFR-04 |

---

## 8. Out of Scope

- **Ngoài chức năng D4:** Thuật toán `B1`–`B8` (đọc PE, DLL, icon, version, xếp hạng `.exe`, nhận diện loại app/installer), `C1` (`manifest.json`), `C2` (thuật toán nén ZIP), `C3` (giải nén an toàn), `C5` (đóng gói từ installer), `D3`, `C4`, `D1`, `D2`, `D5`, `D6`–`D9`, `G1`–`G4`.
- **Loại trừ bản đầu:** Tuỳ chọn "thêm luôn vào thư viện ứng dụng sau khi tạo gói" (hoãn sau khi `C3` có SDD), nút chọn ảnh biểu tượng thay thế từ đĩa, nhập tự do tên thư viện ngoài danh sách gợi ý chuẩn hoá, tự quét sâu thư mục tìm `.exe` trong D4.
- **Chuyển sang `PLAN.md` (`Q6`):** Chữ ký các port `AppFolderAnalyzerPort` / `WappPackageBuilderPort`, adapter hiện thực `FolderPackageIntakePort` nối `D3`, `NSSavePanel` tại `WinNestApp`, cơ chế huỷ & truyền tiến trình bất đồng bộ và ánh xạ sang schema `C1`.

---

## Feature Lock

- Locked scope: Màn hình tạo gói D4 với đủ 7 trạng thái vòng đời (`Idle`, `Analyzing`, `Editing`, `Packaging`, `Completed`, `Failed`, `Unavailable`); xuất `isBusy` & `activeResolvedPath` khớp `FolderPackageIntakePort.currentStatus()` của `D3` suốt lúc màn hình mở và từ chối nguyên tử `.busy`; điều phối phân tích nhóm `B` (hạn 30s, lọc containment ứng viên `.exe` qua adapter cục bộ không tự quét sâu/đọc PE, chặn không có `.exe`/installer chắc chắn sang `Failed`, cảnh báo installer nghi ngờ vào `Editing`, thiếu `B` → `Unavailable`); biểu mẫu đúng quyền trường (loại `Unity`/`.NET`/`Electron`/`Win32`/`Khác`, thư viện bật/tắt gợi ý chuẩn hoá, biểu tượng ≤ 5 MiB rơi mặc định, kiểm tra 0 I/O ≤ 100 ms theo grapheme clusters sau NFC+trim); xuất `.wapp` qua hộp thoại lưu (`Unavailable` trước hộp thoại nếu thiếu `C2`; tách riêng chặn đích cấm `REQ-014`, thiếu dung lượng `REQ-015`, TOCTOU nguồn/`.exe` `REQ-016`; ghi tệp tạm + thay thế nguyên tử; huỷ/đóng/thoát ≤ 5s xử lý trung thực race đã kịp thay thế `REQ-020` và bảo vệ `sessionID` sau 5s `REQ-021`); chống bấm trùng; 0 "Wine"/PII.
- Deferred work: `B1`–`B8`, `C1`–`C3`, `C5`, tuỳ chọn thêm vào thư viện sau khi tạo, chọn ảnh biểu tượng từ đĩa, nhập tự do thư viện, chốt `Q6` ở `PLAN.md`, đồng bộ hợp đồng với Người 2 khi chốt SDD nhóm `B` và `C1`–`C2` qua `/sdd-sync`.
- Change path: `/sdd-update --feature=package-creator --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature `package-creator` only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| # | Kịch bản Pre-mortem / Domain walkthrough | Tác động | Disposition |
| :--- | :--- | :--- | :--- |
| 1 | Người dùng chọn lưu `.wapp` ngay trong thư mục nguồn hoặc trong vùng dữ liệu nội bộ WinNest, hoặc ổ đích thiếu dung lượng / bị rút giữa chừng. | Vòng lặp tự nén vô hạn, hỏng dữ liệu WinNest hoặc để lại `.wapp` cắt cụt (`DATA-01`). | **Clarified rule:** `REQ-014`, `REQ-015`, `REQ-017`, `REQ-019`, `AC-12`, `AC-14`, `AC-15`. |
| 2 | Race khi bấm Huỷ đúng lúc `C2` vừa kịp thay thế tệp đích, hoặc `C2` treo > 5s rồi kết thúc muộn sau khi đã mở phiên D4 mới. | Thông báo sai sự thật ("tệp đích không đổi"), thay thế muộn tệp đã huỷ hoặc ghi đè trạng thái phiên mới. | **Clarified rule:** `REQ-020`, `REQ-021`, `NFR-01`, `AC-16`, `AC-17`. |
| 3 | Nhóm `B` trả ứng viên `.exe` có `..`/symlink thoát thư mục nguồn, hoặc `.exe` chọn bị xoá giữa `Editing` và `Packaging` (TOCTOU). | Đóng gói nhầm đường dẫn ngoài thư mục hoặc nén thất bại (`SEC-01`). | **Clarified rule:** `REQ-006`, `REQ-016`, `AC-04`, `AC-13`. |
| 4 | Nhóm `B` phân loại nhầm ứng dụng thường thành "nghi ngờ bộ cài đặt", hoặc chỉ `C2` chưa sẵn sàng trong bản dựng trung gian. | Chặn oan người dùng hoặc mất dữ liệu biểu mẫu khi quay lại từ `Unavailable`. | **Clarified rule:** `REQ-005`, `REQ-007`, `REQ-011`, `AC-03`, `AC-05`, `AC-10`. |
| 5 | Kéo thả thư mục thứ 2 vào `D3` khi D4 đang ở `Completed`/`Failed`, hoặc bấm "Tạo gói" 2 lần liên tiếp. | Mở 2 màn hình D4 hoặc 2 hộp thoại lưu chồng nhau. | **Clarified rule:** `REQ-002`, `REQ-003`, `REQ-023`, `AC-01`, `AC-18`. |

---

## Changelog

### v1.0.0 (2026-12-07) — DRAFT
- Khởi tạo đặc tả mức `DETAILED` (`Risk posture: elevated`) cho `package-creator` (D4) từ `CONTEXT.md` v0.1.0 (`APPROVED`), xác nhận 11 assumption Clarification-First (`BL-01`..`BL-04`, `NFR-Q1`..`NFR-Q3`, `EC-01`..`EC-04`) kèm 3 bổ sung và tinh chỉnh vòng 1 (tách riêng `REQ-014`/`REQ-015`/`REQ-016`, tách `REQ-020` xử lý race thay thế đích khi huỷ với `REQ-021` bảo vệ `sessionID` sau 5s, đếm độ dài theo grapheme clusters sau NFC+trim ở `REQ-010`, làm rõ adapter containment ở `REQ-006`, đồng bộ `isBusy`/`activeResolvedPath` với `FolderPackageIntakePort.currentStatus()` của D3): 25 REQ theo các mẫu EARS, 4 NFR đo được, bảng chuyển đủ 7 trạng thái, 19 AC, Feature Lock và Adversarial Quality Pass.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/package-creator/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 25 REQ, 4 NFR, 7 trạng thái, 19 AC)
- Recommendation: Chạy `/sdd-lint --feature=package-creator` để kiểm định độc lập cú pháp EARS/REQ/edge case, sau đó Người 3 (`hyy04`) duyệt khoá `SPEC.md` bằng `/sdd-review --feature=package-creator --artifact=spec --status=APPROVED ...` thành `APPROVED & LOCKED` trước khi sang `/sdd-plan --feature=package-creator`.
- Evidence: `.sdd/features/package-creator/CONTEXT.md` v0.1.0 (`APPROVED`, `hyy04`, `2026-12-07T14:07:42+07:00`); xác nhận Clarification-First (11 assumption + 3 bổ sung) và 3 nhóm tinh chỉnh ngày 2026-12-07; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `.sdd/features/drag-drop-import/{SPEC,PLAN}.md` v1.0.0 (`APPROVED`); `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (`APPROVED & LOCKED`).
- Risks and assumptions: (1) Nhóm `B` (`B1`–`B8`) và `C1`–`C2` chưa có SDD nên D4 dùng ranh giới trừu tượng kèm `Unavailable` an toàn ở bản dựng trung gian; (2) Nếu thoát đột ngột chưa kịp dọn tệp tạm thì tệp đích gốc vẫn nguyên vẹn nhờ ghi tạm + thay thế nguyên tử; (3) Ngưỡng `NFR-01` (30s / 200 ms / 5s) và `NFR-02` (200 ms / 100 ms) là giá trị ban đầu cần đo lại trên máy Mac thật; (4) `Q6` chốt ở `PLAN.md`.
- Alternatives considered: (1) Gộp lỗi vị trí lưu cấm, thiếu dung lượng và TOCTOU trong 1 REQ — bị loại vì 3 lỗi có trạng thái đích khác nhau (`Editing` vs `Failed`); (2) Gộp race huỷ-vừa-hoàn-tất với bảo vệ `sessionID` sau 5s — bị loại để tách rõ tiêu chí kiểm chứng `AC-16` và `AC-17`.
- Required human decision: Chạy `/sdd-lint --feature=package-creator`, kiểm tra 25 REQ, 4 NFR, bảng chuyển 7 trạng thái, 19 AC và Adversarial Quality Pass; sau đó ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet va khoa SPEC.md v1.0.0 muc DETAILED cho package-creator (D4): 25 REQ, 4 NFR, bang chuyen 7 trang thai, 19 AC da pass /sdd-lint (0 ERROR); chuyen W-01..W-03 sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-07T14:26:26+07:00
- Follow-up: /sdd-plan --feature=package-creator
