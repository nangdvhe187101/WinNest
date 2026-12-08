# SPEC — per-app-settings

# Version: 1.0.0
# Status: APPROVED & LOCKED
# Feature: per-app-settings
# Owner: Người 3 (hyy04)
# Depth: DETAILED
# Risk posture: elevated
# Architecture Profile: .sdd/architecture-profile.md v2.0.0 (APPROVED)
# Constitution: CONSTITUTION.md v2.1.0 (LOCKED & APPROVED)
# Ngày tạo: 2026-12-08

---

## 1. Context & Goal

Chức năng D6 (`per-app-settings`) cung cấp màn hình cài đặt riêng cho từng ứng dụng Windows đã cài (mở từ nút hoặc menu ngữ cảnh **"Cài đặt"** trên mỗi mục ứng dụng trong `D1`), cho phép xem, chỉnh sửa nháp, kiểm tra hợp lệ, lưu bền vững nguyên tử và đặt lại mặc định 3 nhóm tuỳ chọn (phiên bản Windows mô phỏng, đồ hoạ 3 nhóm, tham số dòng lệnh khởi chạy), theo [CONTEXT.md](./CONTEXT.md) v0.1.0 (`APPROVED`, `hyy04`, `2026-12-08T14:44:37+07:00`).

- **Methodology Profile:** `Depth: DETAILED` · `Risk posture: elevated` · `High-risk review route`: `Human Final Review` bắt buộc qua `/sdd-review`, kiểm soát bảo toàn tệp cấu hình nguyên tử (`DATA-01`), tách `argv` không nối shell & chặn ký tự điều khiển (`SEC-01`), 0 chữ "Wine"/logo ở 100% UI và khoá/giá trị lưu trữ bền vững, cùng Human checkpoint trước kiểm thử tay trên macOS · `Decision owner`: Người 3 (`hyy04`).
- **Ranh giới đã khoá & phụ thuộc:** Swift 6 + SwiftUI, Clean Architecture 6 SPM target + 3 test target (`ARCH-01`), lưu JSON (`Codable`) ghi nguyên tử trong `Application Support` tách biệt hoàn toàn với `library.json` của `app-list`/`delete-app` và tệp ghi nhớ `.exe` của `run-stop-app`; hoãn biến môi trường tuỳ chỉnh sang bản sau (`Q1`). Chi tiết đường dẫn tệp JSON riêng, mẫu tên sao lưu, `O_NOFOLLOW` và chữ ký `PerAppSettingsStorePort`/`PerAppSettingsReadPort` (`Q6`) chuyển sang `PLAN.md`.

---

## 2. Actors & Roles

| Actor | Vai trò & giới hạn quyền |
| :--- | :--- |
| Người dùng cuối | Mở "Cài đặt" trên từng mục ứng dụng trong `D1`, xem/chỉnh nháp 3 nhóm tuỳ chọn, bấm "Lưu", "Huỷ" (xác nhận bỏ thay đổi chưa lưu) hoặc "Đặt lại mặc định" (có xác nhận). |
| WinNest (`per-app-settings` / D6) | Quản lý vòng đời 6 trạng thái (`Idle`, `Loading`, `Editing`, `Saving`, `Blocked`, `Failed`), xác thực biểu mẫu & tách sẵn `argv` không qua shell, lưu đọc-sửa-ghi nguyên tử cô lập (`DATA-01`), phục hồi tệp hỏng tối đa 2 bản sao lưu, đồng bộ trạng thái `D1`/`D2`/`D5` và xuất ranh giới đọc nhất quán cho `D2`. |
| Danh sách, Chạy/Dừng & Xoá ứng dụng (`D1`, `D2`, `D5`) | `D1` cung cấp điểm vào và trạng thái đĩa (`Available`/`NotFoundOnDisk`/`Inaccessible`); `D2` cung cấp trạng thái đang chạy và đọc cấu hình D6 (kèm mảng `argv` tách sẵn) một lần nhất quán tại `Preparing`; `D5` cung cấp trạng thái khoá `Deleting`/khoá nền. |

---

## 3. Functional Requirements

### REQ-001: Điểm vào từ `D1`, 1 phiên duy nhất mỗi `appId` (trong cùng tiến trình) & xác nhận đổi ứng dụng
The WinNest per-app-settings system SHALL mở từ nút hoặc menu ngữ cảnh **"Cài đặt"** trên mỗi mục ứng dụng của `D1` và SHALL giới hạn tối đa **1 phiên/cửa sổ cài đặt duy nhất** cho mỗi `appId` tại một thời điểm **trong cùng tiến trình WinNest** (bấm lại "Cài đặt" trên cùng `appId` chỉ đưa màn hình đang mở lên trước). WHEN người dùng mở "Cài đặt" cho ứng dụng `B` trong khi màn hình cài đặt của ứng dụng `A` đang mở và có `hasUnsavedChanges == true`, hệ thống SHALL hỏi xác nhận bỏ thay đổi của `A` trước khi chuyển sang nạp `B` (`BL-04`).

### REQ-002: Nạp bất đồng bộ (tổng 3 giây) gắn `loadRequestID` & mặc định khi tệp D6 chưa tồn tại
WHEN người dùng mở cài đặt cho một `appId` hợp lệ, the WinNest per-app-settings system SHALL tăng `loadRequestID`, chuyển sang `Loading` trong `≤ 200 ms` (`NFR-02`) và thực hiện toàn bộ lượt nạp bất đồng bộ (đọc tệp D6 + đọc trạng thái `D1`/`D2`/`D5`) trong **tổng thời gian tối đa 3 giây** (`NFR-01`), bỏ hoàn toàn mọi kết quả về muộn không khớp `loadRequestID` hiện hành. IF tệp cấu hình riêng của D6 chưa tồn tại trên đĩa (lần mở đầu) hoặc `appId` chưa có bản ghi tuỳ chỉnh, THEN hệ thống SHALL không coi là lỗi, nạp ngay hồ sơ mặc định vào `Editing` và SHALL không tự ghi tệp lên đĩa nếu người dùng chỉ mở xem rồi đóng (`BL-03`).

### REQ-003: Danh mục 3 nhóm tuỳ chọn cố định & khoá/giá trị trung lập
The WinNest per-app-settings system SHALL hỗ trợ đúng 3 nhóm tuỳ chọn sau với cả nhãn UI lẫn khoá/giá trị lưu trữ bền vững dùng tên nghiệp vụ trung lập (0 tên kỹ thuật lớp tương thích): (1) **Phiên bản Windows mô phỏng** (`systemDefault`, `windows11`, `windows10`, `windows81`, `windows7`); (2) **Thiết lập đồ hoạ 3 nhóm** — Chế độ hiển thị (`nativeWindow` | `virtualDesktop` kèm độ phân giải chuẩn chọn sẵn: `1024×768`, `1280×720` mặc định, `1280×800`, `1600×900`, `1920×1080`; khi chọn `nativeWindow` thì ẩn/vô hiệu độ phân giải và chuẩn hoá về không áp dụng `nil`), Tỷ lệ HiDPI/Retina (`systemDefault` | `enabled` | `disabled`), Chế độ kết xuất (`systemDefault` | `compatibility` | `performance`); (3) **Tham số dòng lệnh khởi chạy** (`Q1`, `BL-01`).

### REQ-004: Kiểm tra hợp lệ tham số khởi chạy thuần RAM & tách `argv` thân thiện đường dẫn Windows
WHEN người dùng nhập hoặc sửa chuỗi tham số dòng lệnh khởi chạy, the WinNest per-app-settings system SHALL kiểm tra hợp lệ thuần RAM trong `≤ 100 ms` (`NFR-02`): sau chuẩn hoá NFC và cắt khoảng trắng đầu/cuối, độ dài tối đa **1.024 Unicode grapheme clusters** và tối đa **64 đối số** sau khi tách; chặn toàn bộ ký tự điều khiển không in được ngoài khoảng trắng và `\t` (gồm `\0`, `\r`, `\n`, bidi `U+202A`–`U+202E`, `U+2066`–`U+2069`, `U+200E`, `U+200F`); dấu ngoặc đơn (`'`) và ngoặc kép (`"`) **chỉ mở chuỗi trích dẫn khi đứng ngay đầu đối số hoặc ngay sau `=`** (kiểu `--file="a b"`), còn dấu `'` đứng giữa từ (ví dụ `don't`, `C:\Users\O'Brien\app.cfg`) là ký tự thường không bị chặn oan là ngoặc chưa đóng; chặn mọi dấu ngoặc mở chuỗi trích dẫn nhưng chưa đóng. Khi tách đối số cho `argv`, hệ thống SHALL tách theo khoảng trắng ngoài chuỗi trích dẫn, **giữ nguyên ký tự `\` thông thường cho đường dẫn Windows** (ví dụ `C:\Game\data.cfg`), chỉ xử lý escape `\"` bên trong ngoặc kép, và tuyệt đối không nối chuỗi qua shell (`BL-02`, `SEC-01`).

### REQ-005: Theo dõi thay đổi chưa lưu (`hasUnsavedChanges`) & kích hoạt nút "Lưu"
WHILE màn hình ở `Editing`, the WinNest per-app-settings system SHALL tính `hasUnsavedChanges` bằng cách so sánh bản nháp và bản đã lưu trên **giá trị đã chuẩn hoá** (khoảng trắng thừa đầu/cuối ở tham số hoặc độ phân giải `nil` ở `nativeWindow` không làm lệch cờ thay đổi), và SHALL chỉ bật nút **"Lưu"** khi ứng dụng ở trạng thái đĩa `Available`, biểu mẫu hợp lệ (`REQ-004`) và `hasUnsavedChanges == true` (`Q3`, `BL-03`).

### REQ-006: Ứng dụng đang chạy (`D2`) vẫn cho lưu áp dụng ở lần chạy tiếp theo
WHILE `D2` báo ứng dụng đang có phiên hoạt động (`Preparing`, `Running`, `Stopping`, `StopFailed`), the WinNest per-app-settings system SHALL hiển thị biểu ngữ rõ ràng **"Thay đổi sẽ có hiệu lực ở lần khởi chạy tiếp theo"**, vẫn cho phép xem, chỉnh sửa, **"Lưu"** và **"Đặt lại mặc định"**, và SHALL tuyệt đối không gửi bất kỳ yêu cầu dừng hay khởi động lại nào sang `D2` (`Q2`, `EC-02`).

### REQ-007: Chế độ chỉ đọc khi ứng dụng mất tệp hoặc không truy cập được trên đĩa (`D1`)
WHILE `D1` báo ứng dụng ở trạng thái `NotFoundOnDisk` hoặc `Inaccessible`, the WinNest per-app-settings system SHALL mở màn hình `Editing` ở **chế độ chỉ đọc** kèm cảnh báo trạng thái đĩa, và SHALL vô hiệu hoá toàn bộ điều khiển chỉnh sửa, nút **"Lưu"** và nút **"Đặt lại mặc định"** (**chủ ý bảo toàn dữ liệu** cho tới khi xác minh lại ứng dụng trên đĩa) (`Q2`).

### REQ-008: Chặn khi ứng dụng đang bị xoá (`D5`) hoặc không còn trong `D1`
IF khi mở màn hình (hoặc kiểm tra lại) ứng dụng đang bị `D5` khoá (`Deleting` hoặc tác vụ Thùng rác quá hạn) hoặc bản ghi không còn tồn tại trong danh sách `D1`, THEN the WinNest per-app-settings system SHALL chuyển sang `Blocked` (0 thay đổi đĩa) kèm lý do an toàn; nút **"Thử lại"** chỉ hiển thị cho nguyên nhân có thể tự giải toả (chờ `D5`), không hiển thị khi mục đã bị xoá hẳn khỏi `D1` (`Q2`).

### REQ-009: Xác nhận bỏ thay đổi khi Huỷ hoặc đóng màn hình
WHEN người dùng bấm **"Huỷ"** hoặc đóng màn hình tại `Editing` hoặc `Failed`: IF `hasUnsavedChanges == true`, THEN the WinNest per-app-settings system SHALL mở hộp thoại xác nhận bỏ thay đổi (chọn "Tiếp tục chỉnh sửa" giữ nguyên bản nháp; chọn "Bỏ thay đổi" đóng sạch về `Idle` không ghi đĩa); IF `hasUnsavedChanges == false`, THEN hệ thống SHALL đóng ngay về `Idle` (`Q3`, `EC-03`).

### REQ-010: Đặt lại mặc định có hộp thoại xác nhận bắt buộc
WHILE màn hình ở `Editing` với ứng dụng `Available` (vô hiệu khi `NotFoundOnDisk`/`Inaccessible` theo chủ ý bảo toàn dữ liệu của `REQ-007`), the WinNest per-app-settings system SHALL bật nút **"Đặt lại mặc định"** khi hồ sơ trên biểu mẫu **hoặc** hồ sơ đã lưu khác mặc định. WHEN người dùng bấm **"Đặt lại mặc định"**, hệ thống SHALL hiển thị hộp thoại xác nhận; sau khi xác nhận: IF hồ sơ đã lưu trên đĩa vốn đã là mặc định (chỉ mới chỉnh nháp), THEN hệ thống SHALL đưa biểu mẫu về mặc định sạch mà không ghi đè vô ích lên đĩa; IF hồ sơ trên đĩa khác mặc định, THEN hệ thống SHALL chuyển `Saving` để lưu nguyên tử hồ sơ mặc định (tăng `revision`) và đặt `hasUnsavedChanges = false` (`Q3`, `BL-03`).

### REQ-011: Lưu đọc-sửa-ghi nguyên tử cô lập (`DATA-01`) & vai trò `revision`
WHEN người dùng bấm **"Lưu"** hợp lệ (hoặc xác nhận đặt lại có thay đổi trên đĩa theo `REQ-010`), the WinNest per-app-settings system SHALL chuyển `Saving` trong `≤ 200 ms`, kiểm tra lại TOCTOU (`REQ-012`), đọc lại bản mới nhất của tệp cấu hình riêng D6 (tách biệt hoàn toàn với `library.json` của `D1`/`D5` và tệp ghi nhớ `.exe` của `D2`), cập nhật đúng bản ghi `appId` kèm `updatedAt` (UTC) và `revision` tăng dần (bảo toàn nguyên vẹn toàn bộ `appId` khác), ghi tệp tạm cùng thư mục + **thay thế tệp nguyên tử** không đi theo symlink trong hạn **3 giây** (`NFR-01`), rồi quay lại `Editing` với `hasUnsavedChanges = false` (`BL-04`). *(Giới hạn đã biết: nếu nhiều tiến trình WinNest chạy song song cùng sửa 1 `appId`, bản lưu sau thắng theo `last-write-wins`; `revision` chỉ dùng để truy vết/đồng bộ quan sát với `D2`, không dùng để từ chối ghi khi xung đột.)*

### REQ-012: Chặn TOCTOU ngay trước khi ghi lưu ở `Saving`
IF tại bước kiểm tra lại ngay trước khi ghi lưu ở `Saving`, ứng dụng đã biến mất khỏi `D1`, chuyển sang `NotFoundOnDisk`/`Inaccessible`, bị `D5` khoá `Deleting`/khoá nền, hoặc tệp cấu hình riêng chuyển sang trạng thái chặn `DATA-01` (`REQ-013`), THEN the WinNest per-app-settings system SHALL dừng ghi, giữ nguyên vẹn đĩa và chuyển sang `Blocked` kèm lý do an toàn (`EC-01`).

### REQ-013: Chặn bảo vệ khi tệp cấu hình vượt 2 MiB, `schemaVersion > 1`, symlink hoặc lỗi đọc
IF tệp cấu hình riêng của D6 vượt **2 MiB** (`NFR-03`), có `schemaVersion > 1`, chính tệp là symlink, hoặc không đọc được do thiếu quyền/lỗi I/O/quá **3 giây**, THEN the WinNest per-app-settings system SHALL từ chối đọc và không ghi đè tệp gốc trên đĩa, chuyển sang `Blocked` kèm thông báo an toàn; nút **"Thử lại"** chỉ hiển thị khi nguyên nhân có thể tự giải toả (lỗi đọc tạm hoặc sau khi người dùng xử lý tệp), tuyệt đối không cho ghi đè (`Q4`, `DATA-01`).

### REQ-014: Phục hồi thành công tệp hỏng cú pháp thật sự khi số bản sao lưu `< 2` (`DATA-01`)
IF tệp cấu hình riêng trong giới hạn 2 MiB không thuộc `schemaVersion > 1` nhưng hỏng cú pháp, thiếu trường bắt buộc, `schemaVersion <= 0` hoặc bản ghi sai kiểu, và số bản sao lưu hiện có khớp **mẫu tên cố định chứa tiền tố/hậu tố nhận diện duy nhất** (ví dụ `*.corrupt.<UTC-timestamp>.json` chốt cụ thể ở `PLAN.md`) nhỏ hơn **2 bản**, THEN the WinNest per-app-settings system SHALL đổi tên giữ nguyên trạng bản gốc hỏng theo đúng mẫu tên cố định đó rồi tạo tệp rỗng hợp lệ mới, đưa màn hình vào `Editing` (hồ sơ mặc định) kèm cảnh báo đã phục hồi (`Q4`, `EC-04`).

### REQ-015: Chặn bảo vệ khi không thể phục hồi tệp hỏng (đạt trần 2 bản sao lưu hoặc lỗi sao lưu/tạo tệp)
IF tệp cấu hình riêng bị hỏng cú pháp thật sự theo `REQ-014` nhưng số bản sao lưu khớp mẫu tên cố định đã đạt trần **2 bản**, việc đổi tên sao lưu thất bại, hoặc sao lưu thành công nhưng bước tạo tệp rỗng hợp lệ mới thất bại, THEN the WinNest per-app-settings system SHALL không tự xoá bản sao lưu cũ, không ghi đè bản gốc và chuyển sang `Blocked` kèm hướng dẫn dọn bớt bản sao lưu (`Q4`, `EC-04`).

### REQ-016: Lỗi ghi lưu cấu hình (`Failed`) giữ bản nháp trên biểu mẫu
IF bước ghi nguyên tử tại `Saving` thất bại (đầy đĩa, thiếu quyền ghi, lỗi I/O, tệp đích là symlink, quá 3 giây), THEN the WinNest per-app-settings system SHALL dọn sạch tệp tạm (nếu có), giữ nguyên vẹn tệp cấu hình hợp lệ trước đó trên đĩa, chuyển sang `Failed` và **giữ nguyên bản nháp trên biểu mẫu** để người dùng thử bấm **"Lưu"** lại hoặc **"Huỷ"** (`Q4`).

### REQ-017: Ranh giới đọc nhất quán cho `D2` tại `Preparing`, truyền thẳng `argv` & không chặn khởi chạy
The WinNest per-app-settings system SHALL cung cấp ranh giới chỉ đọc để `D2` đọc **một lần nhất quán tại thời điểm `Preparing`** (gồm giá trị cấu hình, mảng `argv` đã được D6 tách sẵn theo `REQ-004` để **`D2` truyền thẳng cho tiến trình mà không tự tách lại chuỗi**, `updatedAt`, `revision`); nhờ cơ chế thay thế tệp nguyên tử của `REQ-011`, khi `D2` đọc đồng thời lúc D6 đang lưu thì luôn nhận trọn vẹn bản cũ hoặc bản mới (không bao giờ nửa cũ nửa mới). IF `appId` chưa có bản ghi tuỳ chỉnh hoặc tệp cấu hình D6 đang lỗi/hỏng/`Blocked`, THEN ranh giới đọc SHALL trả ngay hồ sơ mặc định (kèm cảnh báo nhẹ) và **tuyệt đối không làm sập WinNest hay chặn `D2` khởi chạy ứng dụng**; bản ghi dư sau khi xoá app ở `D5` là vô hại (`Q2`, `Q4`).

### REQ-018: Ghi chú minh bạch cho tuỳ chọn chờ nền tảng chạy áp dụng đầy đủ
WHERE một số tuỳ chọn trong `REQ-003` chưa được nền tảng khởi chạy (`D2`/`wine-run-exe`/`A5`) áp dụng đầy đủ ở bản dựng trung gian, the WinNest per-app-settings system SHALL vẫn cho phép xem, chỉnh sửa và lưu đầy đủ bộ tuỳ chọn hợp lệ, đồng thời hiển thị ghi chú ngắn gọn minh bạch cho biết cấu hình đã được lưu và sẽ áp dụng khi thành phần khởi chạy hỗ trợ (`Q5`).

### REQ-019: Chống bấm trùng lặp & đóng màn hình an toàn lúc `Saving`
WHILE màn hình đang ở `Loading`, `Saving` hoặc đang mở hộp thoại xác nhận, the WinNest per-app-settings system SHALL bỏ qua mọi lượt bấm trùng lặp trên "Lưu", "Đặt lại mặc định", "Thử lại" và nút xác nhận hộp thoại. IF người dùng đóng màn hình giữa lúc đang `Saving`, THEN hệ thống SHALL bảo đảm lượt ghi nguyên tử hoàn tất gọn không để lại tệp hỏng và bỏ toàn bộ cập nhật UI sau khi đóng (`EC-03`).

### REQ-020: Tuyệt đối 0 chữ "Wine"/logo trên 100% UI và khoá/giá trị lưu trữ bền vững
The WinNest per-app-settings system SHALL bảo đảm 100% tiêu đề, nhãn trường, tuỳ chọn đồ hoạ/Windows, ghi chú, tooltip, menu, nhãn trợ năng (accessibility label), hộp thoại xác nhận, thông báo lỗi **và toàn bộ khoá/giá trị lưu trữ bền vững** của D6 có **0 chữ "Wine" hay logo Wine** (ngoại lệ giữ tên ứng dụng do người dùng tự đặt **chỉ áp dụng hiển thị trên tiêu đề UI, tuyệt đối không dùng làm khoá lưu trữ trong tệp JSON — chỉ dùng `appId` trung lập**, đồng bộ `wine-run-exe#REQ-011` và `embed-wine#REQ-025`).

### REQ-021: Thông báo lỗi an toàn & bảo vệ dữ liệu (`SEC-01`, `ENG-02`)
The WinNest per-app-settings system SHALL không để lộ stack trace, chi tiết ngoại lệ hệ thống thô hay tên người dùng/đường dẫn cá nhân nhạy cảm trong mọi thông báo lỗi (hướng dẫn dọn bản sao lưu tệp hỏng chỉ nêu đường dẫn tương đối như `~/Library/Application Support/WinNest/`), và SHALL mask PII nếu có ghi log nội bộ.

### REQ-022: Hỗ trợ Unicode tiếng Việt & đường dẫn Windows
The WinNest per-app-settings system SHALL xử lý đúng tên ứng dụng và chuỗi tham số dòng lệnh chứa khoảng trắng, đường dẫn Windows (`\`) và tiếng Việt có dấu (NFC/NFD) (`NFR-04`).

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Timeout đọc/ghi bất đồng bộ | **Tổng thời gian** cho một lượt nạp (đọc tệp D6 + đọc trạng thái `D1`/`D2`/`D5`) tối đa **3 giây** (`Blocked`); ghi nguyên tử tối đa **3 giây** (`Failed`), chạy bất đồng bộ không khoá UI. |
| NFR-02 | Phản hồi thao tác & kiểm tra biểu mẫu | Mở màn hình / bấm Lưu, Huỷ, Đặt lại phản hồi **≤ 200 ms**; kiểm tra hợp lệ tham số & tính `hasUnsavedChanges` thuần RAM **≤ 100 ms** (giá trị ban đầu, đo lại trên máy Mac thật). |
| NFR-03 | Quy mô, dung lượng tệp & sao lưu (`DATA-01`) | Tệp cấu hình riêng tối đa **2 MiB** (`2.097.152 byte`), hỗ trợ tối thiểu **200 mục ứng dụng** (~1–2 KiB/ứng dụng → 200 ứng dụng ≈ 200–400 KiB, dư rộng dưới trần 2 MiB); tối đa **2 bản sao lưu tệp hỏng** khớp mẫu tên cố định; tham số ≤ **1.024 grapheme clusters** & ≤ **64 đối số**. |
| NFR-04 | Tương thích Unicode & toàn vẹn | Hỗ trợ đầy đủ khoảng trắng, dấu `\` đường dẫn Windows và tiếng Việt (NFC/NFD); đọc/ghi không đi theo symlink, thay thế tệp nguyên tử. |

---

## 5. Data Model & Bảng chuyển 6 trạng thái

*Mô tả nghiệp vụ technology-neutral; đường dẫn tệp JSON riêng, mẫu tên sao lưu, `O_NOFOLLOW` và chữ ký ports (`Q6`) chốt ở `PLAN.md`.*

- **PerAppSettingsProfile:** `appId` (khoá lưu trữ duy nhất), `schemaVersion` (`1`), `windowsVersion` (`systemDefault`|`windows11`|`windows10`|`windows81`|`windows7`), `displayMode` (`nativeWindow`|`virtualDesktop`), `virtualDesktopResolution?` (`1024x768`|`1280x720`|`1280x800`|`1600x900`|`1920x1080`; luôn `nil` khi `nativeWindow`), `hiDPIMode` (`systemDefault`|`enabled`|`disabled`), `graphicsRenderMode` (`systemDefault`|`compatibility`|`performance`), `launchArgumentsRaw` (`String`), `updatedAt` (UTC), `revision` (`UInt64`, dùng cho truy vết/quan sát với `D2`).
- **PerAppSettingsState (6 trạng thái):** `Idle` | `Loading` | `Editing` | `Saving` | `Blocked` | `Failed`.

### Bảng chuyển 6 trạng thái vòng đời

| Từ | Sự kiện | Điều kiện | Tới | Hành vi |
| :--- | :--- | :--- | :--- | :--- |
| `Idle` / `Editing` / `Blocked` / `Failed` | Mở "Cài đặt" cho `appId` (hoặc chuyển sang `B` sau xác nhận bỏ thay đổi `A`) | `REQ-001`, `REQ-002` (tăng `loadRequestID`) | `Loading` | Đọc bất đồng bộ (tổng ≤ 3s) tệp D6 + trạng thái `D1`/`D2`/`D5`; phản hồi ≤ 200 ms |
| `Loading` | Nạp xong (`loadRequestID` khớp) | Tệp chưa có / hợp lệ / phục hồi thành công `< 2` bản sao lưu (`REQ-014`), `D5` không khoá, còn trong `D1` | `Editing` | Nạp bản gốc + bản nháp; chỉ đọc nếu `NotFoundOnDisk`/`Inaccessible` (`REQ-007`); biểu ngữ nếu đang chạy (`REQ-006`) |
| `Loading` | Nạp gặp chặn (`loadRequestID` khớp) | `D5` đang xoá/mất khỏi `D1` (`REQ-008`), tệp > 2 MiB/`schemaVersion > 1`/symlink/lỗi đọc (`REQ-013`), hoặc không phục hồi được (`REQ-015`) | `Blocked` | Giữ nguyên tệp gốc; hiện "Thử lại" chỉ khi nguyên nhân có thể tự giải toả |
| `Editing` / `Failed` | Bấm **"Lưu"** hoặc xác nhận **"Đặt lại mặc định"** có thay đổi trên đĩa | Hợp lệ, `Available`, không đang `Saving` (`REQ-005`, `010`, `011`) | `Saving` | Khoá bấm trùng; kiểm TOCTOU (`REQ-012`), đọc-sửa-ghi nguyên tử (≤ 3s) |
| `Saving` | TOCTOU phát hiện chặn (`REQ-012`) | `D5` đang xoá / mất `Available` / tệp chặn `DATA-01` | `Blocked` | Dừng ghi, 0 thay đổi đĩa, báo lý do an toàn |
| `Saving` | Ghi nguyên tử thành công (`REQ-011`) | Màn hình còn mở | `Editing` | Cập nhật bản gốc + `revision`, `hasUnsavedChanges = false` |
| `Saving` | Ghi thất bại / quá 3 giây (`REQ-016`) | Lỗi đĩa/quyền/symlink/timeout | `Failed` | Dọn tệp tạm, giữ tệp cũ hợp lệ & giữ bản nháp trên biểu mẫu để "Lưu" lại / "Huỷ" |
| `Editing` / `Failed` / `Blocked` / `Loading` | Bấm **"Huỷ"** / Đóng (sau xác nhận nếu `hasUnsavedChanges`) | `REQ-009`, `REQ-019` | `Idle` | Huỷ `loadRequestID`; đóng màn hình sạch |

---

## 6. Error Handling

| Điều kiện | Trạng thái | Hành vi & bảo toàn | REQ |
| :--- | :--- | :--- | :--- |
| Chuỗi tham số > 1.024 ký tự / > 64 đối số / ký tự điều khiển / ngoặc chưa đóng | Giữ `Editing` | Vô hiệu "Lưu", hiện gợi ý sửa trong ≤ 100 ms (0 I/O) | REQ-004, REQ-005 |
| Ứng dụng `NotFoundOnDisk` hoặc `Inaccessible` (`D1`) | `Editing` (chỉ đọc) | Cảnh báo trạng thái đĩa; vô hiệu chỉnh sửa, "Lưu" và "Đặt lại mặc định" (chủ ý bảo toàn) | REQ-007 |
| Ứng dụng bị `D5` khoá `Deleting`/khoá nền hoặc mất khỏi `D1` | `Blocked` | 0 thay đổi đĩa; chỉ hiện "Thử lại" nếu chờ `D5` (không hiện nếu đã xoá khỏi `D1`) | REQ-008, REQ-012 |
| Tệp D6 > 2 MiB, `schemaVersion > 1`, symlink, lỗi đọc quyền/I/O/tổng 3s | `Blocked` | Giữ nguyên tệp gốc; ranh giới đọc `D2` vẫn trả mặc định không chặn chạy app | REQ-013, REQ-017 |
| Tệp D6 hỏng cú pháp: `< 2` bản sao lưu vs đạt trần 2 bản / lỗi sao lưu-tạo tệp | `Editing` (mặc định) / `Blocked` | `< 2` bản → đổi tên theo mẫu tên cố định + tạo tệp mới (`REQ-014`); ngược lại → `Blocked` (`REQ-015`) | REQ-014, REQ-015 |
| Lỗi ghi lưu nguyên tử (đầy đĩa, thiếu quyền, symlink, quá 3s) | `Failed` | Dọn tệp tạm, giữ tệp hợp lệ cũ, giữ bản nháp để bấm "Lưu" lại hoặc "Huỷ" | REQ-016 |

---

## 7. Acceptance Criteria

| ID | Tiêu chí kiểm chứng | Liên kết |
| :--- | :--- | :--- |
| AC-01 | Mở từ nút/menu "Cài đặt" trên mục `D1`; mỗi `appId` tối đa 1 phiên trong cùng tiến trình (bấm lại đưa lên trước); chuyển A → B lúc A có `hasUnsavedChanges` hỏi xác nhận bỏ thay đổi của A. | REQ-001 |
| AC-02 | Lần đầu khi tệp D6 chưa tồn tại → nạp ngay mặc định vào `Editing` (tổng nạp ≤ 3s, phản hồi ≤ 200 ms), đóng không sửa thì 0 ghi đĩa; đổi app nhanh bỏ kết quả `loadRequestID` muộn. | REQ-002, NFR-01, NFR-02 |
| AC-03 | Đủ 3 nhóm tuỳ chọn đúng tập cố định; khi chọn `nativeWindow` độ phân giải ẩn/vô hiệu và chuẩn hoá `nil`; cả UI lẫn JSON lưu trữ dùng khoá/giá trị trung lập (`appId`, 0 tên lớp tương thích). | REQ-003, REQ-020 |
| AC-04 | Kiểm tra tham số thuần RAM ≤ 100 ms: chặn > 1.024 grapheme clusters (NFC+trim), > 64 đối số, ký tự điều khiển (`\0`, `\r`, `\n`, bidi `U+202E`), ngoặc mở trích dẫn chưa đóng; cho phép `'` giữa từ (`don't`, `C:\Users\O'Brien\app.cfg`); tách `argv` giữ `\` Windows (`C:\Game\data.cfg`), chỉ escape `\"` trong `"`, 0 shell. | REQ-004, NFR-02, NFR-03 |
| AC-05 | `hasUnsavedChanges` tính trên giá trị đã chuẩn hoá; "Lưu" chỉ bật khi `Available`, hợp lệ và có thay đổi chưa lưu. | REQ-005 |
| AC-06 | Khi `D2` báo đang chạy (`Preparing`/`Running`/`Stopping`/`StopFailed`) → hiện biểu ngữ "Thay đổi sẽ có hiệu lực ở lần khởi chạy tiếp theo", vẫn Lưu/Đặt lại được, 0 lệnh dừng/khởi động lại gửi sang `D2`. | REQ-006 |
| AC-07 | Khi `D1` báo `NotFoundOnDisk` hoặc `Inaccessible` → mở `Editing` chỉ đọc kèm cảnh báo, vô hiệu chỉnh sửa, "Lưu" và "Đặt lại mặc định" (chủ ý bảo toàn dữ liệu). | REQ-007 |
| AC-08 | Khi `D5` đang `Deleting`/khoá nền hoặc mục không còn trong `D1` → `Blocked` (0 thay đổi đĩa; không hiện "Thử lại" nếu mục đã bị xoá hẳn khỏi `D1`). | REQ-008 |
| AC-09 | Bấm "Huỷ"/đóng khi `hasUnsavedChanges == true` (ở `Editing` hoặc `Failed`) → mở hộp thoại xác nhận; chọn "Tiếp tục" giữ nháp, chọn "Bỏ thay đổi" đóng về `Idle` không ghi đĩa. | REQ-009 |
| AC-10 | "Đặt lại mặc định" mở hộp thoại xác nhận: nếu đĩa vốn đã mặc định (chỉ chỉnh nháp) → đặt biểu mẫu về mặc định không ghi đĩa vô ích; nếu đĩa đã tuỳ chỉnh → lưu nguyên tử hồ sơ mặc định (tăng `revision`). | REQ-010 |
| AC-11 | "Lưu" đọc-sửa-ghi thay thế tệp nguyên tử cô lập khỏi `library.json` (D1/D5) và tệp `.exe` (D2), cập nhật đúng `appId` (`updatedAt`, `revision` tăng, `last-write-wins`), bảo toàn mọi `appId` khác (≥ 200 app dưới trần 2 MiB). | REQ-011, NFR-03 |
| AC-12 | TOCTOU ngay trước khi ghi ở `Saving` (`D5` vừa khoá, mất `Available`, tệp vừa bị chặn `DATA-01`) → dừng ghi, 0 thay đổi đĩa, chuyển `Blocked`. | REQ-012 |
| AC-13 | Tệp D6 > 2 MiB, `schemaVersion > 1`, chính tệp là symlink, hoặc lỗi đọc/quá tổng 3 giây → `Blocked`, giữ nguyên tệp gốc; nút "Thử lại" chỉ hiện khi nguyên nhân có thể tự giải toả. | REQ-013, NFR-01 |
| AC-14 | Tệp D6 hỏng cú pháp và `< 2` bản sao lưu khớp mẫu tên cố định → đổi tên giữ bản gốc hỏng đúng mẫu + tạo tệp mới + vào `Editing` mặc định kèm cảnh báo đã phục hồi. | REQ-014, NFR-03 |
| AC-15 | Tệp D6 hỏng cú pháp nhưng đã đạt trần 2 bản sao lưu khớp mẫu tên, sao lưu thất bại, hoặc sao lưu thành công nhưng tạo tệp mới thất bại → `Blocked` không xoá bản cũ, không ghi đè bản gốc. | REQ-015, NFR-03 |
| AC-16 | Lỗi ghi đĩa/thiếu quyền/symlink/quá 3s tại `Saving` → dọn tệp tạm, giữ tệp cũ hợp lệ, chuyển `Failed` giữ nguyên bản nháp để bấm "Lưu" lại hoặc "Huỷ". | REQ-016, NFR-01 |
| AC-17 | Ranh giới đọc `D2` tại `Preparing` luôn nhận trọn vẹn bản cũ hoặc bản mới (nhờ thay thế nguyên tử `REQ-011`) kèm mảng `argv` tách sẵn để `D2` truyền thẳng không tự tách lại; khi tệp D6 lỗi/hỏng/`Blocked` trả mặc định + cảnh báo nhẹ không chặn chạy app; bản ghi dư sau xoá `D5` vô hại; hiện ghi chú minh bạch bản dựng trung gian. | REQ-017, REQ-018 |
| AC-18 | Chống bấm trùng khi `Loading`/`Saving`/hộp thoại mở; đóng màn hình lúc `Saving` bảo đảm lượt ghi nguyên tử hoàn tất gọn không hỏng tệp và bỏ cập nhật UI sau đóng. | REQ-019 |
| AC-19 | 100% UI (tiêu đề, nhãn, tuỳ chọn, tooltip, menu, accessibility label, hộp thoại, lỗi) và khoá/giá trị JSON có 0 chữ "Wine"/logo (tên app người dùng đặt chỉ hiện tiêu đề UI, không dùng làm khoá JSON); 0 stack trace/PII; hỗ trợ khoảng trắng, `\` Windows & tiếng Việt NFC/NFD. | REQ-020, REQ-021, REQ-022, NFR-04 |

---

## 8. Out of Scope

- Cài đặt toàn cục WinNest; biến môi trường tuỳ chỉnh ở bản đầu (`Q1` — hoãn sang bản sau, ưu tiên allowlist).
- Khởi chạy/dừng ứng dụng (`D2`/`A2`), quản lý môi trường cô lập hệ thống (`A5`), ánh xạ trực tiếp cấu hình xuống lớp chạy/driver đồ hoạ.
- Sửa schema `library.json` (`D1`/`D5`) hoặc tệp ghi nhớ `.exe` (`D2`); `C1`–`C4`, `D3`–`D5`, `D7`–`D9`, `F3`–`F6`, `G1`–`G4`; chi tiết đường dẫn JSON/mẫu tên sao lưu/port (`Q6`) chốt ở `PLAN.md`.

---

## Feature Lock

- Locked scope: Màn hình cài đặt từng ứng dụng D6 (vòng đời 6 trạng thái `Idle`/`Loading`/`Editing`/`Saving`/`Blocked`/`Failed`) mở từ nút/menu "Cài đặt" của `D1` (tối đa 1 phiên mỗi `appId` trong cùng tiến trình, xác nhận bỏ thay đổi khi chuyển ứng dụng hoặc đóng); 3 nhóm tuỳ chọn chuẩn (phiên bản Windows cố định, đồ hoạ 3 nhóm với `nativeWindow` chuẩn hoá độ phân giải `nil`, tham số dòng lệnh ≤ 1.024 grapheme clusters & ≤ 64 đối số tách sẵn `argv` giữ nguyên `\` Windows & dấu `'` giữa từ, không nối shell); cả UI lẫn khoá/giá trị JSON trung lập 0 "Wine"/logo (chỉ dùng `appId` làm khoá JSON); đang chạy (`D2`) cho lưu áp dụng lần chạy sau, đang xoá (`D5`) → `Blocked`, mất tệp/không truy cập (`D1`) → chỉ đọc (chủ ý bảo toàn); lưu đọc-sửa-ghi thay thế nguyên tử cô lập (≤ 2 MiB, `O_NOFOLLOW`, `updatedAt`/`revision` truy vết quan sát, phục hồi tệp hỏng tách 2 nhánh `< 2` vs `≥ 2` bản sao lưu khớp mẫu tên cố định, chống TOCTOU); ranh giới đọc `D2` tại `Preparing` luôn nhận trọn vẹn bản cũ/mới kèm mảng `argv` tách sẵn và rơi mặc định khi D6 lỗi.
- Deferred work: Biến môi trường tuỳ chỉnh (ưu tiên allowlist ở bản sau), ánh xạ cấu hình xuống `A5`/driver đồ hoạ, chốt `Q6` ở `PLAN.md`, đồng bộ hợp đồng đọc `PerAppSettingsReadPort` với `D2`/`A2`/`A5` qua `/sdd-sync`.
- Change path: `/sdd-update --feature=per-app-settings --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature `per-app-settings` only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| # | Kịch bản Pre-mortem / Domain walkthrough | Tác động | Disposition |
| :--- | :--- | :--- | :--- |
| 1 | Tham số chứa đường dẫn Windows (`C:\Game\data.cfg`), dấu `'` giữa từ (`C:\Users\O'Brien\app.cfg`, `don't`), hoặc chèn `; rm -rf`/`\0`/bidi `U+202E`. | Hỏng đường dẫn Windows, chặn oan dấu `'` giữa từ, hoặc command injection (`SEC-01`). | **Clarified rule:** `REQ-004`, `AC-04` (dấu `'`/`"` chỉ mở chuỗi trích dẫn ở đầu đối số hoặc sau `=`; giữ nguyên `\` thường; truyền thuần `argv` 0 shell). |
| 2 | Tệp cấu hình D6 hỏng cú pháp, vượt 2 MiB hoặc `schemaVersion > 1` lúc `D2` cần khởi chạy, hoặc đã đủ 2 bản sao lưu tệp hỏng. | Chặn oan chạy ứng dụng, ghi đè tệp tương lai hoặc đẻ vô hạn tệp sao lưu (`DATA-01`). | **Clarified rule:** `REQ-013`, `REQ-014`, `REQ-015`, `REQ-017`, `AC-13`–`AC-15`, `AC-17`. |
| 3 | Ứng dụng bị xoá ở `D5` hoặc mất tệp trên đĩa giữa lúc `Editing` và `Saving` (TOCTOU). | Tạo bản ghi mồ côi hoặc ghi đè xung đột với `D5`. | **Clarified rule:** `REQ-008`, `REQ-012`, `AC-08`, `AC-12`. |
| 4 | Chỉnh nháp trên ứng dụng A rồi mở "Cài đặt" ứng dụng B, hoặc đổi độ phân giải rồi chuyển về `nativeWindow`. | Mất nháp của A hoặc bật nhầm cờ `hasUnsavedChanges` do độ phân giải thừa. | **Clarified rule:** `REQ-001`, `REQ-003`, `REQ-005`, `AC-01`, `AC-03`, `AC-05`. |
| 5 | `D2` đọc cấu hình tại `Preparing` đúng lúc D6 đang ghi lưu, hoặc `D2` tự tách lại chuỗi tham số khác quy tắc D6. | `D2` nhận cấu hình nửa cũ nửa mới hoặc lệch đối số `argv`. | **Clarified rule:** `REQ-011`, `REQ-017`, `AC-11`, `AC-17` (thay thế tệp nguyên tử + D6 tách sẵn mảng `argv` để `D2` truyền thẳng). |
| 6 | Nhiều tiến trình WinNest chạy song song cùng chỉnh sửa cài đặt của cùng một `appId`. | Xung đột ghi đè giữa hai tiến trình. | **Known limitation:** `REQ-011` (bản lưu sau thắng theo `last-write-wins`; `revision` chỉ dùng truy vết quan sát với `D2`, không từ chối ghi). |
| 7 | Đóng màn hình ngay giữa lúc `Saving` hoặc bấm "Đặt lại mặc định" khi đĩa vốn đã mặc định. | Tệp cắt cụt hoặc ghi đĩa thừa vô ích. | **Clarified rule:** `REQ-010`, `REQ-019`, `AC-10`, `AC-18`. |

---

## Changelog

### v1.0.0 (2026-12-08) — DRAFT
- Khởi tạo và tinh chỉnh vòng 1 đặc tả mức `DETAILED` (`Risk posture: elevated`) cho `per-app-settings` (D6) từ `CONTEXT.md` v0.1.0 (`APPROVED`), xác nhận 11 assumption Clarification-First + 5 bổ sung và 3 nhóm vá + 6 chỉnh nhỏ (bảo đảm đọc nguyên tử trọn bản cũ/mới + D6 tách sẵn `argv` cho `D2`; tách `REQ-014`/`REQ-015` & `AC-14`/`AC-15` với mẫu tên sao lưu cố định; giới hạn đa tiến trình `last-write-wins` & vai trò `revision`; `'` giữa từ không mở trích dẫn; tổng 3s cho lượt nạp; chủ ý bảo toàn ở `NotFoundOnDisk`/`Inaccessible`; tên app chỉ hiển thị tiêu đề UI, khoá JSON chỉ dùng `appId`; ước lượng dung lượng 200 app ≈ 200–400 KiB): 22 REQ theo các mẫu EARS (Ubiquitous, State-driven, Event-driven, Unwanted), 4 NFR đo được, bảng chuyển 6 trạng thái, 19 AC, Feature Lock và Adversarial Quality Pass (7 kịch bản).

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/per-app-settings/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 22 REQ, 4 NFR, 6 trạng thái, 19 AC)
- Recommendation: Chấp nhận kết quả `/sdd-lint --feature=per-app-settings` (`PASS`), sau đó Người 3 (`hyy04`) duyệt khoá `SPEC.md` v1.0.0 thành `APPROVED & LOCKED` bằng `/sdd-review --feature=per-app-settings --artifact=spec --status=APPROVED ...` trước khi sang `/sdd-plan --feature=per-app-settings`.
- Evidence: `.sdd/features/per-app-settings/CONTEXT.md` v0.1.0 (`APPROVED`, `hyy04`, `2026-12-08T14:44:37+07:00`); xác nhận Clarification-First (11 assumption + 5 bổ sung) và vòng vá ngày 2026-12-08; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `.sdd/features/{app-list,run-stop-app,delete-app}/SPEC.md` v1.0.0; `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (`REQ-011`).
- Risks and assumptions: (1) Môi trường cô lập từng ứng dụng (`A5`) chưa có SDD nên bản dựng trung gian lưu đủ bộ tuỳ chọn hợp lệ kèm ghi chú minh bạch (`REQ-018`); (2) Nhiều tiến trình WinNest chạy song song áp dụng `last-write-wins` (`REQ-011`); (3) Ngưỡng 2 MiB, 3 giây, 200 ms/100 ms là giá trị ban đầu cần đo lại trên máy Mac thật; (4) `Q6` chốt ở `PLAN.md`.
- Alternatives considered: (1) Gộp 2 nhánh phục hồi tệp hỏng trong 1 REQ — đã tách `REQ-014`/`REQ-015` và `AC-14`/`AC-15` cho rành mạch; (2) Dùng `revision` để từ chối ghi khi xung đột đa tiến trình — bị loại để giữ đơn giản nhất quán `last-write-wins` với `app-list` `NFR-05`.
- Required human decision: Chấp nhận báo cáo `/sdd-lint` và ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` của `.sdd/features/per-app-settings/SPEC.md`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet khoa SPEC.md v1.0.0 (22 REQ, 4 NFR, 19 AC, da tach REQ-014/015 va dat sdd-lint PASS)
- Reviewer: hyy04
- Reviewed at: 2026-12-08T14:55:38+07:00
- Follow-up: Chay /sdd-plan --feature=per-app-settings
