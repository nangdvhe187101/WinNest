# SPEC — run-stop-app

# Version: 1.0.0
# Status: APPROVED & LOCKED
# Feature: run-stop-app
# Owner: Người 3 (hyy04)
# Depth: DETAILED
# Risk posture: elevated
# Architecture Profile: .sdd/architecture-profile.md v2.0.0 (APPROVED)
# Constitution: CONSTITUTION.md v2.1.0 (LOCKED & APPROVED)
# Ngày tạo: 2026-12-05

---

## 1. Context & Goal

Chức năng D2 (`run-stop-app`) gắn nút **Chạy**, nút **Dừng** và hiển thị **trạng thái vận hành thời gian thực** cho từng ứng dụng Windows ngay trên danh sách ứng dụng đã cài (`app-list`), nối với luồng khởi chạy của `wine-run-exe` (A2), ranh giới dịch vụ dừng tiến trình của A7 và đồng bộ 1-1 với `delete-app` (D5) theo [CONTEXT.md](./CONTEXT.md) (`APPROVED`, `hyy04`, `2026-12-05T18:57:48+07:00`).

- **Methodology Profile (kế thừa từ CONTEXT):** `Depth: DETAILED` · `Risk posture: elevated` · `High-risk review route`: `Human Final Review` bắt buộc qua `/sdd-review`, kiểm soát an toàn dữ liệu chưa lưu khi dừng êm/dừng cưỡng bức, kiểm chứng tương tác D2↔D5 và Human checkpoint trước mọi kiểm thử chạy/dừng ứng dụng thật trên macOS · `Decision owner`: Người 3 (`hyy04`).
- **Profile binding & giới hạn đã biết:** Swift 6 + SwiftUI, Clean Architecture 6 SPM target + 3 test target (`ARCH-01`), lưu cục bộ JSON (`Codable`) ghi nguyên tử trong `Application Support`, không dùng DB/ORM/third-party package; không sửa schema `library.json`/`AppEntry` đã khoá của D1/D5. Giới hạn đã biết: (1) theo `wine-run-exe` `REQ-010`, D2 chỉ theo dõi các phiên khởi tạo trong cửa sổ/phiên WinNest hiện tại (cửa sổ khác hoặc D5 ở cửa sổ khác không thấy phiên đó); (2) theo `wine-run-exe` `REQ-009`, thoát WinNest không dừng ứng dụng đang chạy; (3) **treo ở `Preparing`:** kế thừa `wine-run-exe` (`REQ-005` không có nút hủy khi `Preparing`, `NFR-01` không đặt trần thời gian chuẩn bị), nếu A2 không bao giờ phát tín hiệu `Running` hoặc kết thúc thì mục giữ `Preparing` (chặn D5) cho tới khi tiến trình kết thúc, người dùng mở lại WinNest hoặc chờ A7 bổ sung cơ chế dọn tiến trình treo; (4) quy tắc ẩn "Wine"/logo áp dụng cho toàn bộ giao diện WinNest thuộc feature này (trừ màn hình xem log và không gồm hộp thoại/menu hệ thống macOS ngoài phạm vi D2); (5) chi tiết lưu trữ riêng của D2, hợp đồng kỹ thuật A2/A7/D5 (`Q6`) và phụ thuộc `embed-wine/T001` giữ `DEFERRED` đến `/sdd-plan`.

---

## 2. Actors & Roles

| Actor | Vai trò & giới hạn quyền |
| :--- | :--- |
| Người dùng cuối | Bấm Chạy/Dừng trên từng dòng ứng dụng, chọn tệp thực thi chính cho mục thư mục khi cần, xác nhận thông báo truy cập tệp một lần, xác nhận dừng êm / dừng cưỡng bức dự phòng, bấm "Kiểm tra lại trạng thái" ở `StopFailed`, mở liên kết log phiên kết thúc. |
| WinNest (`run-stop-app` / D2) | Quản lý vòng đời 7 trạng thái cho từng mục (tối đa 1 phiên/mục), kiểm tra điều kiện an toàn và chống TOCTOU, lưu ghi nhớ tệp chạy chính riêng, đồng bộ 1-1 với D5, hiển thị hộp thoại xác nhận và thông báo an toàn không chứa "Wine"/PII. |
| Luồng khởi chạy (`wine-run-exe` / A2) | Kiểm tra runtime sẵn sàng, quét/chọn tệp thực thi, thông báo truy cập tệp một lần, khởi chạy ứng dụng và báo sự kiện phiên (`Preparing`, `Running`, `Exited`, `LaunchFailed`, mã thoát, đường dẫn log). |
| Dịch vụ dừng tiến trình (A7) | Thực thi dừng êm, (nếu hỗ trợ) dừng cưỡng bức và kiểm tra tiến trình còn sống/đã tắt mức hệ điều hành qua ranh giới trừu tượng. |
| Danh sách & Xoá ứng dụng (D1 & D5) | D1 cung cấp mục ứng dụng và trạng thái đĩa (`Available`/`NotFoundOnDisk`/`Inaccessible`); D5 tiêu thụ trạng thái đang chạy 1-1 và cung cấp trạng thái khoá xoá (`Deleting`/khoá nền quá hạn). |

---

## 3. Functional Requirements

### REQ-001: Hiển thị điều khiển Chạy/Dừng và 7 trạng thái vòng đời
The WinNest run-stop-app system SHALL hiển thị nút điều khiển Chạy/Dừng phù hợp cùng 7 trạng thái vận hành thời gian thực (`Idle`, `Preparing`, `Running`, `Stopping`, `Exited`, `LaunchFailed`, `StopFailed`) trên từng mục của danh sách ứng dụng.

### REQ-002: Bất biến tối đa 1 phiên hoạt động trên mỗi mục ứng dụng
The WinNest run-stop-app system SHALL cho phép chạy đồng thời nhiều mục ứng dụng khác nhau (`wine-run-exe` `REQ-008`), nhưng SHALL giới hạn tối đa **1 phiên đang hoạt động** cho mỗi mục ứng dụng trong D2 (`Q2`) và đồng bộ 1-1 trạng thái đang chạy sang D5.

### REQ-003: Vô hiệu hoá nút Chạy khi không đủ điều kiện
WHILE một mục ứng dụng ở trạng thái `NotFoundOnDisk`, `Inaccessible`, đang bị D5 xoá (`Deleting`) hoặc khoá tác vụ nền quá hạn, hoặc môi trường chạy chưa sẵn sàng (`wine-run-exe` `REQ-003`), the WinNest run-stop-app system SHALL vô hiệu hoá nút Chạy trên mục đó kèm lý do ngắn gọn rõ ràng (và đường dẫn tới luồng chuẩn bị môi trường chạy khi chưa sẵn sàng).

### REQ-004: Khởi chạy ứng dụng khi đã xác định tệp thực thi chính
WHEN người dùng bấm Chạy trên mục ở `Idle`, `Exited` hoặc `LaunchFailed` mà vị trí ứng dụng trỏ thẳng tệp thực thi (hoặc mục thư mục đã có tệp thực thi chính hợp lệ do D2 ghi nhớ nằm trong thư mục ứng dụng, hoặc nhận từ siêu dữ liệu gói ứng dụng), the WinNest run-stop-app system SHALL khoá thao tác Chạy trùng lặp trên mục đó, hoàn tất thông báo truy cập tệp một lần nếu chưa xác nhận (`wine-run-exe` `REQ-004`), kiểm tra lại toàn bộ điều kiện hợp lệ (`Q5`), rồi chuyển sang `Preparing`, báo trạng thái đang chạy sang D5 và gọi luồng khởi chạy của A2.

### REQ-005: Quét, chọn và ghi nhớ tệp thực thi chính cho mục thư mục
WHEN người dùng bấm Chạy trên mục dạng thư mục chưa có tệp thực thi chính được ghi nhớ, the WinNest run-stop-app system SHALL giữ trạng thái dòng ở `Idle` và chưa báo đang chạy sang D5 trong suốt lúc mở danh sách chọn tệp hoặc hộp thoại `REQ-004` (chỉ khoá thao tác Chạy trùng lặp trên mục đó), mở luồng quét/chọn tệp của A2 trong phạm vi thư mục ứng dụng, và sau khi người dùng chọn tệp hợp lệ nằm trong thư mục ứng dụng thì lưu ghi nhớ riêng theo `appId` (không sửa dữ liệu danh sách đã khoá của D1/D5) rồi tiếp tục bước thông báo truy cập tệp và khởi chạy như `REQ-004`.

### REQ-006: Lỗi đọc hoặc bản ghi nhớ tệp thực thi chính không hợp lệ
IF tệp ghi nhớ riêng của D2 vượt 1 MiB, là symlink, bị hỏng nội dung hoặc không đọc được (`NFR-03`), hoặc tệp thực thi chính đã lưu cho mục thư mục không còn tồn tại, không đọc được hay trỏ ra ngoài thư mục của mục ứng dụng đó (kể cả qua `..` hay symlink thoát thư mục theo `BL-02`), THEN the WinNest run-stop-app system SHALL không đi theo symlink, không làm sập ứng dụng, bỏ qua bản ghi nhớ không hợp lệ đó (coi như chưa lưu), hiển thị thông báo an toàn và mở lại luồng quét/chọn tệp của A2 (chỉ cập nhật ghi nhớ sau khi chọn tệp hợp lệ).

### REQ-007: Lỗi ghi tệp ghi nhớ riêng của D2
IF việc ghi tệp ghi nhớ riêng của D2 thất bại (đầy đĩa, thiếu quyền ghi, lỗi I/O hoặc tệp đích là symlink), THEN the WinNest run-stop-app system SHALL không đi theo symlink, không làm sập ứng dụng, vẫn tiếp tục khởi chạy lượt tệp hợp lệ người dùng vừa chọn kèm cảnh báo nhẹ và hỏi chọn lại ở lần chạy sau (`NFR-03`).

### REQ-008: Huỷ chọn tệp, huỷ thông báo `REQ-004` hoặc mục bị D5 xoá lúc đang chọn
IF người dùng huỷ/đóng danh sách chọn tệp hoặc hộp thoại thông báo truy cập tệp một lần (`wine-run-exe` `REQ-004`), hoặc trong lúc dòng vẫn ở `Idle` và đang mở danh sách chọn tệp/hộp thoại `REQ-004` mà mục bị D5 xoá/khoá hoặc mất điều kiện hợp lệ (`BL-02`, `BL-03`), THEN the WinNest run-stop-app system SHALL đóng danh sách/hộp thoại tương ứng, không khởi chạy, giữ trạng thái dòng ở `Idle` và giữ trạng thái không đang chạy với D5.

### REQ-009: Kiểm tra lại điều kiện ngay trước lúc khởi chạy (chống TOCTOU)
IF tại bước kiểm tra lại ngay trước lúc gọi khởi chạy (`Q5`, `EC-02`), môi trường chạy chưa sẵn sàng, mục biến mất khỏi danh sách, chuyển sang `NotFoundOnDisk`/`Inaccessible`, đang bị D5 `Deleting`/khoá nền, hoặc mục đã có phiên đang hoạt động, THEN the WinNest run-stop-app system SHALL không khởi chạy, giữ `Idle`, cập nhật nút Chạy sang vô hiệu và hiển thị lý do an toàn.

### REQ-010: Trạng thái `Preparing` không cho hủy/dừng
WHILE một mục ứng dụng đang ở trạng thái `Preparing`, the WinNest run-stop-app system SHALL hiển thị trạng thái "Đang chuẩn bị" (bổ sung "Lần đầu có thể mất vài phút" khi tạo môi trường mới theo `wine-run-exe` `REQ-005`), SHALL không hiển thị hoặc vô hiệu hoá nút hủy và nút Dừng (`Q4`), khoá nút Chạy trên mục đó và duy trì trạng thái đang chạy với D5.

### REQ-011: Chuyển sang `Running` và bật nút Dừng
WHEN luồng A2 xác nhận ứng dụng đã bắt đầu hoạt động từ trạng thái `Preparing`, the WinNest run-stop-app system SHALL chuyển mục sang `Running`, tiếp tục khoá nút Chạy trên mục đó, bật nút **Dừng** và duy trì đồng bộ trạng thái đang chạy 1-1 sang D5.

### REQ-012: Khởi chạy thất bại (`LaunchFailed`)
IF luồng A2 báo không tạo được tiến trình ứng dụng trong lúc `Preparing`, THEN the WinNest run-stop-app system SHALL chuyển mục sang `LaunchFailed`, gỡ trạng thái đang chạy với D5, cho phép bấm Chạy lại (hoặc đóng thông báo về `Idle`), và hiển thị "WinNest chưa khởi chạy được phần mềm Windows" kèm mô tả sự cố và bước tiếp theo không chứa chữ "Wine" (`wine-run-exe` `REQ-007`).

### REQ-013: Chương trình kết thúc theo bằng chứng từ A2 hoặc A7 (gồm thoát muộn từ `StopFailed`)
WHEN hệ thống nhận bằng chứng tiến trình ứng dụng đã kết thúc từ sự kiện kết thúc phiên của A2 hoặc từ kết quả xác nhận tiến trình không còn sống của A7 (từ `Preparing`, `Running`, `Stopping`, hoặc kết thúc muộn từ `StopFailed`), the WinNest run-stop-app system SHALL tự đóng hộp thoại xác nhận dừng nếu đang mở, huỷ mọi trạng thái chờ/lỗi dừng, chuyển sạch sang `Exited` (hiển thị "Đã kết thúc", mã thoát hoặc "không có mã thoát", cùng đường dẫn nhật ký phiên nếu phiên có nhật ký — không coi bất kỳ mã thoát nào là lỗi theo `wine-run-exe` `REQ-006`), gỡ trạng thái đang chạy với D5 và cho phép bấm Chạy lại hoặc đóng về `Idle`.

> Ghi chú làm rõ ranh giới `REQ-013` vs `REQ-021`/`REQ-022`: sự kiện kết thúc phiên chủ động phát từ A2 (`wine-run-exe`, bên giữ tiến trình) là bằng chứng đủ để chuyển sang `Exited`; quy tắc ưu tiên kết quả kiểm tra tiến trình mức hệ điều hành của A7 áp dụng khi người dùng bấm truy vấn chủ động "Kiểm tra lại trạng thái" ở `REQ-021`/`REQ-022`.

### REQ-014: Mở hộp thoại xác nhận dừng êm bắt buộc
WHEN người dùng bấm **Dừng** ở `Running` hoặc **"Thử dừng lại"** ở `StopFailed` (khi chưa có hộp thoại xác nhận dừng hay lượt kiểm tra trạng thái nào đang chạy), the WinNest run-stop-app system SHALL hiển thị hộp thoại xác nhận dừng êm nêu tên ứng dụng và cảnh báo dữ liệu chưa lưu trong ứng dụng Windows có thể bị mất (`Q3`), kèm nút Huỷ và nút Xác nhận dừng.

### REQ-015: Huỷ hộp thoại xác nhận dừng êm hoặc dừng cưỡng bức
WHEN người dùng bấm Huỷ hoặc đóng hộp thoại xác nhận dừng êm hay hộp thoại xác nhận dừng cưỡng bức, the WinNest run-stop-app system SHALL không gửi yêu cầu dừng tới A7 và giữ nguyên trạng thái trước đó của mục (`Running` hoặc `StopFailed`).

### REQ-016: Thực thi dừng êm bất đồng bộ qua dịch vụ dừng A7
WHEN người dùng xác nhận dừng êm ở hộp thoại `REQ-014`, the WinNest run-stop-app system SHALL chuyển mục sang `Stopping` (khoá Chạy/Dừng trên mục đó và duy trì trạng thái đang chạy với D5) và gửi yêu cầu dừng êm bất đồng bộ qua dịch vụ dừng A7 với giới hạn chờ **10 giây** (`NFR-01`).

### REQ-017: Dừng êm thất bại hoặc quá 10 giây (`StopFailed`)
IF yêu cầu dừng êm bị A7 báo lỗi hoặc quá **10 giây** mà chưa nhận bằng chứng tiến trình kết thúc từ A2/A7 (`NFR-01`), THEN the WinNest run-stop-app system SHALL chuyển mục sang `StopFailed`, **tiếp tục coi mục là đang chạy đối với D5** cho tới khi có bằng chứng tiến trình đã kết thúc (`REQ-013`), giữ vô hiệu nút Chạy, và hiển thị thông báo an toàn kèm nút **"Thử dừng lại"** và nút **"Kiểm tra lại trạng thái"**.

### REQ-018: Tuỳ chọn dừng cưỡng bức dự phòng với hộp thoại xác nhận lần hai
WHERE dịch vụ dừng tiến trình (A7) hỗ trợ dừng cưỡng bức, the WinNest run-stop-app system SHALL hiển thị thêm nút **"Dừng cưỡng bức"** tại trạng thái `StopFailed` để mở hộp thoại xác nhận lần hai nêu tên ứng dụng và cảnh báo rõ hơn rằng dữ liệu chưa lưu sẽ bị mất ngay lập tức (`Q3`), kèm nút Huỷ và nút Xác nhận dừng cưỡng bức.

### REQ-019: Thực thi dừng cưỡng bức bất đồng bộ qua dịch vụ dừng A7
WHEN người dùng xác nhận dừng cưỡng bức ở hộp thoại lần hai (`REQ-018`), the WinNest run-stop-app system SHALL chuyển mục sang `Stopping` (khoá Chạy/Dừng trên mục đó và duy trì trạng thái đang chạy với D5) và gửi yêu cầu dừng cưỡng bức bất đồng bộ qua dịch vụ dừng A7 với giới hạn chờ **5 giây** (`NFR-01`).

### REQ-020: Dừng cưỡng bức thất bại/quá 5 giây hoặc A7 không hỗ trợ
IF yêu cầu dừng cưỡng bức thất bại/quá **5 giây** hoặc dịch vụ dừng A7 không hỗ trợ dừng cưỡng bức tại `StopFailed` (`BL-04`), THEN the WinNest run-stop-app system SHALL giữ mục ở `StopFailed` (vẫn coi là đang chạy với D5), giữ nút "Thử dừng lại" và "Kiểm tra lại trạng thái", và hiển thị hướng dẫn đóng thủ công qua cửa sổ ứng dụng, Activity Monitor hoặc mở lại WinNest.

### REQ-021: Kiểm tra lại trạng thái tiến trình ở `StopFailed`
WHEN người dùng bấm **"Kiểm tra lại trạng thái"** tại `StopFailed` (khi không có hộp thoại xác nhận hay lượt kiểm tra nào đang chạy), the WinNest run-stop-app system SHALL truy vấn lại trạng thái phiên từ A2 và kiểm tra tiến trình mức hệ điều hành từ A7 (trong đó kết quả kiểm tra tiến trình mức hệ điều hành từ A7 có độ ưu tiên cao hơn khi A2 và A7 trả kết quả khác nhau), và nếu A7 xác nhận tiến trình đã tắt thì chuyển mục sang `Exited` (cập nhật mã thoát/"không có mã thoát" + đường dẫn log từ A2 nếu có) và gỡ cờ đang chạy với D5 theo `REQ-013`.

### REQ-022: Kiểm tra lại trạng thái ở `StopFailed` chưa xác nhận tiến trình đã tắt
IF bước "Kiểm tra lại trạng thái" (`REQ-021`) cho thấy A7 báo tiến trình vẫn còn sống hoặc A7 không thể xác nhận tiến trình đã tắt (kể cả khi A2 báo khác hoặc lỗi truy vấn), THEN the WinNest run-stop-app system SHALL giữ mục ở `StopFailed` (vẫn coi là đang chạy với D5 để ưu tiên an toàn dữ liệu), giữ hướng dẫn đóng thủ công / mở lại WinNest và giữ khả dụng các nút "Thử dừng lại", "Dừng cưỡng bức" (nếu A7 hỗ trợ) và "Kiểm tra lại trạng thái".

### REQ-023: Chống nhấn trùng lặp nút Chạy, Dừng và Kiểm tra lại trạng thái
WHILE một mục đang mở danh sách chọn tệp/thông báo `REQ-004`, đang ở `Preparing`, `Running`, `Stopping`, hoặc `StopFailed`, the WinNest run-stop-app system SHALL bỏ qua/vô hiệu hoá mọi lượt bấm **Chạy** trùng lặp trên mục đó; tại `StopFailed` hệ thống cho phép bấm "Thử dừng lại", "Dừng cưỡng bức" (khi A7 hỗ trợ) và "Kiểm tra lại trạng thái", nhưng SHALL bỏ qua các lượt bấm trùng lặp cho nhóm nút dừng/kiểm tra này khi hộp thoại xác nhận đang mở, đang ở `Stopping`, hoặc đang xử lý "Kiểm tra lại trạng thái".

### REQ-024: Không hiển thị tên hoặc logo lớp tương thích trên giao diện WinNest
The WinNest run-stop-app system SHALL không hiển thị chữ "Wine" hay logo Wine trên mọi màn hình, nút bấm, nhãn trạng thái, hộp thoại xác nhận và thông báo lỗi do WinNest hiển thị thuộc feature này (ngoại lệ duy nhất là nội dung log tại màn hình xem log theo `wine-run-exe` `REQ-011`, và không gồm hộp thoại/menu hệ thống của macOS nằm ngoài phạm vi D2).

### REQ-025: Bảo vệ thông tin lỗi và log
The WinNest run-stop-app system SHALL không để lộ stack trace, username/PII, đường dẫn tuyệt đối nhạy cảm hay chi tiết kỹ thuật thô trong giao diện và thông báo lỗi (đường dẫn mở nhật ký phiên kết thúc là ngoại lệ được phép theo `wine-run-exe` `NFR-03`), và SHALL mask PII nếu có ghi log theo `SEC-01` và `ENG-02`.

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Giới hạn chờ dừng bất đồng bộ | Dừng êm tối đa **10 giây**, dừng cưỡng bức tối đa **5 giây** trước khi chuyển `StopFailed`; chạy bất đồng bộ không làm đơ UI (giá trị ban đầu, đo lại trên máy Mac thật khi tích hợp A7). Lưu ý: vượt 10 giây dừng êm (`StopFailed`) chỉ có nghĩa ứng dụng chưa thoát trong thời hạn (ví dụ đang lưu tệp lớn), không đồng nghĩa ứng dụng đã treo. |
| NFR-02 | Phản hồi thao tác UI & cập nhật trạng thái | Phản hồi bấm Chạy/Dừng (mở hộp thoại hoặc chuyển `Preparing`/`Stopping`) **≤ 200 ms**; cập nhật hiển thị trạng thái trên dòng khi nhận sự kiện từ A2/A7/D5 **≤ 500 ms** (giá trị ban đầu, đo lại trên máy thật; thời gian bên trong `Preparing` không đặt trần theo `wine-run-exe` `NFR-01`). |
| NFR-03 | Độ bền & bảo mật tệp ghi nhớ riêng của D2 (`DATA-01`) | Tệp ghi nhớ tệp chạy chính riêng của D2 tối đa **1 MiB**, ghi nguyên tử và **không đi theo symlink** khi đọc/ghi; tệp hỏng/> 1 MiB/symlink/lỗi ghi không làm sập D2 và không chặn lượt khởi chạy hợp lệ; bản ghi dư khi D5 gỡ ứng dụng là vô hại. |
| NFR-04 | Đường dẫn & vòng đời thoát WinNest | Hỗ trợ đường dẫn tệp thực thi có khoảng trắng và tiếng Việt có dấu (`wine-run-exe` `NFR-04`); thoát WinNest không dừng ứng dụng đang chạy (`wine-run-exe` `REQ-009`), mở lại WinNest không hiển thị phiên cũ (`wine-run-exe` `REQ-010`). |

---

## 5. Data Model & Bảng chuyển 7 trạng thái

*Mô tả nghiệp vụ technology-neutral; đường dẫn tệp ghi nhớ riêng của D2 và hợp đồng kỹ thuật A2/A7/D5 (`Q6`) chốt ở `PLAN.md`.*

- **AppRunControlState:** `appId`, `appName`, `diskAvailability` (`Available` | `NotFoundOnDisk` | `Inaccessible`), `isLockedByDelete` (`Bool`), `isRuntimeReady` (`Bool`), `rememberedExecutablePath?`, `lifecycleState`, `activeSessionId?`, `isRevalidatingStatus` (`Bool`), `supportsForceStop` (`Bool`), `lastExitCode?`, `lastLogPath?`, `lastSafeMessage?`.
- **RunLifecycleState (7 trạng thái):** `Idle` | `Preparing` | `Running` | `Stopping` | `Exited` | `LaunchFailed` | `StopFailed`.
- **Bất biến đồng bộ D5 (`isAppRunning`):** Trả `true` khi và chỉ khi `lifecycleState ∈ {Preparing, Running, Stopping, StopFailed}`; trả `false` khi `lifecycleState ∈ {Idle, Exited, LaunchFailed}`. Bằng chứng kết thúc chỉ đến từ sự kiện kết thúc phiên của A2 hoặc kết quả kiểm tra tiến trình không còn sống từ A7.

### Bảng chuyển trạng thái (7 trạng thái vòng đời)

| Từ | Sự kiện | Điều kiện | Tới | Báo D5 (`isAppRunning`) |
| :--- | :--- | :--- | :--- | :--- |
| `Idle` / `Exited` / `LaunchFailed` | Bấm Chạy | Đủ điều kiện (`REQ-004`/`005`), qua `REQ-004` & kiểm tra lại `REQ-009` | `Preparing` | `true` |
| `Idle` / `Exited` / `LaunchFailed` | Bấm Chạy | Huỷ chọn tệp / huỷ `REQ-004` / D5 xoá lúc đang chọn / lỗi `REQ-009` | `Idle` | `false` |
| `Exited` / `LaunchFailed` | Đóng/Ẩn thông báo | — | `Idle` | `false` |
| `Preparing` | Ứng dụng đã bắt đầu (`REQ-011`) | Tín hiệu từ A2 | `Running` | `true` |
| `Preparing` | Không tạo được tiến trình (`REQ-012`) | Lỗi khởi chạy A2 | `LaunchFailed` | `false` |
| `Preparing` | Kết thúc sớm (`REQ-013`) | Bằng chứng kết thúc từ A2/A7 | `Exited` | `false` |
| `Running` | Xác nhận dừng êm (`REQ-014`/`016`) | Qua hộp thoại lần 1 (Huỷ → giữ `Running`) | `Stopping` | `true` |
| `Running` | Ứng dụng tự đóng (`REQ-013`) | Đóng hộp thoại dừng nếu mở; bằng chứng A2/A7 | `Exited` | `false` |
| `Stopping` | Tiến trình kết thúc (`REQ-013`) | Dừng xong hoặc tự thoát lúc đang `Stopping` | `Exited` | `false` |
| `Stopping` | Lỗi dừng / quá hạn (`REQ-017`/`020`) | Dừng êm > 10s hoặc dừng cưỡng bức > 5s / lỗi A7 | `StopFailed` | **`true`** (chặn D5) |
| `StopFailed` | Xác nhận "Thử dừng lại" (`REQ-014`/`016`) | Qua hộp thoại xác nhận dừng êm | `Stopping` | `true` |
| `StopFailed` | Xác nhận "Dừng cưỡng bức" (`REQ-018`/`019`) | A7 hỗ trợ + qua hộp thoại xác nhận lần hai | `Stopping` | `true` |
| `StopFailed` | Sự kiện thoát muộn (`REQ-013`) hoặc "Kiểm tra lại trạng thái" (`REQ-021`) | A2/A7 xác nhận tiến trình đã tắt (ưu tiên kết quả kiểm tra mức OS từ A7 khi kiểm tra lại) | `Exited` | `false` |
| `StopFailed` | "Kiểm tra lại trạng thái" chưa thấy tắt (`REQ-022`) | A7 báo còn sống hoặc không xác nhận được đã tắt | `StopFailed` | **`true`** (chặn D5) |

---

## 6. Error Handling

| Điều kiện | Trạng thái | Hành vi & bảo toàn | REQ |
| :--- | :--- | :--- | :--- |
| Không đủ điều kiện (`NotFoundOnDisk`, `Inaccessible`, D5 `Deleting`/khoá nền, runtime chưa sẵn sàng) | Giữ `Idle` (Chạy vô hiệu) | Lý do rõ + đường dẫn luồng runtime nếu cần; kiểm lại chống TOCTOU | REQ-003, REQ-009 |
| Lỗi đọc tệp ghi nhớ (`> 1 MiB`/symlink/hỏng) hoặc tệp chạy chính mất/thoát thư mục ứng dụng | Giữ `Idle` → chọn lại | Không theo symlink, bỏ qua bản ghi nhớ, mở lại luồng chọn tệp A2 | REQ-006 |
| Lỗi ghi tệp ghi nhớ riêng của D2 (hoặc đích là symlink) | Không sập; chạy lượt hợp lệ | Không theo symlink, vẫn chạy lượt vừa chọn kèm cảnh báo nhẹ | REQ-007, NFR-03 |
| Không tạo được tiến trình ứng dụng | `LaunchFailed` | Gỡ cờ D5; thông báo chuẩn không chứa "Wine" + bước tiếp theo | REQ-012, REQ-024 |
| Chương trình kết thúc mã khác 0 / không có mã thoát | `Exited` | Hiển thị trung tính + đường dẫn log nếu có; gỡ cờ D5 | REQ-013 |
| Dừng êm lỗi/quá 10s; dừng cưỡng bức lỗi/quá 5s hoặc A7 không hỗ trợ | `StopFailed` | **Vẫn báo đang chạy sang D5**; nút "Thử dừng lại", "Kiểm tra lại trạng thái", "Dừng cưỡng bức" (nếu A7 hỗ trợ) + hướng dẫn đóng thủ công | REQ-017, 018, 020, 022 |

---

## 7. Acceptance Criteria

| ID | Tiêu chí kiểm chứng | Liên kết |
| :--- | :--- | :--- |
| AC-01 | Mỗi mục hiển thị nút Chạy/Dừng và 7 trạng thái vòng đời tách bạch rõ ràng. | REQ-001 |
| AC-02 | Chạy đồng thời 2 mục ứng dụng khác nhau hoạt động bình thường; cùng 1 mục ứng dụng chỉ tối đa 1 phiên hoạt động và đồng bộ 1-1 trạng thái đang chạy sang D5. | REQ-002 |
| AC-03 | Mục ở `NotFoundOnDisk`, `Inaccessible`, bị D5 `Deleting`/khoá nền, hoặc runtime chưa sẵn sàng → nút Chạy bị vô hiệu kèm lý do rõ ràng (và đường dẫn luồng runtime nếu chưa sẵn sàng). | REQ-003 |
| AC-04 | Bấm Chạy mục trỏ thẳng `.exe` hoặc mục thư mục đã ghi nhớ tệp hợp lệ → qua `REQ-004` (nếu lần đầu), phản hồi ≤ 200 ms sang `Preparing`, báo đang chạy sang D5, nhận tín hiệu bắt đầu sang `Running` ≤ 500 ms. | REQ-004, REQ-011, NFR-02 |
| AC-05 | Bấm Chạy mục thư mục chưa ghi nhớ → dòng vẫn giữ `Idle` và chưa báo D5 khi mở danh sách chọn tệp/`REQ-004`; chọn tệp hợp lệ trong thư mục ứng dụng → lưu ghi nhớ riêng (không sửa `library.json` D1/D5) và khởi chạy; lần sau chạy thẳng. | REQ-005 |
| AC-06 | Tệp ghi nhớ D2 > 1 MiB, là symlink, hỏng nội dung, hoặc tệp chạy chính đã lưu bị xoá/không đọc được/trỏ ra ngoài thư mục ứng dụng (`..`/symlink) → không theo symlink, bỏ qua bản ghi nhớ và mở lại luồng chọn tệp A2. | REQ-006, NFR-03 |
| AC-07 | Lỗi ghi tệp ghi nhớ riêng của D2 (đầy đĩa/thiếu quyền/đích symlink) → không theo symlink, không sập, vẫn khởi chạy lượt tệp hợp lệ vừa chọn kèm cảnh báo nhẹ; ghi hợp lệ là ghi nguyên tử. | REQ-007, NFR-03 |
| AC-08 | Huỷ chọn tệp / huỷ `REQ-004`, hoặc D5 xoá/khoá mục lúc đang mở danh sách chọn tệp/`REQ-004` → đóng hộp thoại, không khởi chạy, giữ `Idle` và báo không đang chạy sang D5. | REQ-008 |
| AC-09 | TOCTOU ngay trước lúc khởi chạy (runtime hỏng, đĩa mất, D5 vừa `Deleting`) → không khởi chạy, giữ `Idle`, vô hiệu nút Chạy và hiện lý do. | REQ-009 |
| AC-10 | Khi `Preparing` → hiện "Đang chuẩn bị" (thêm "Lần đầu có thể mất vài phút" khi tạo môi trường mới), không có nút hủy/Dừng, khoá nút Chạy, báo đang chạy sang D5. | REQ-010 |
| AC-11 | Không tạo được tiến trình → `LaunchFailed`, gỡ cờ D5, hiện thông báo chuẩn không có "Wine", cho bấm Chạy lại hoặc đóng về `Idle`. | REQ-012, REQ-024 |
| AC-12 | Nhận bằng chứng kết thúc từ A2 hoặc A7 (mã 0, mã khác 0, không có mã thoát, kết thúc sớm ở `Preparing`, tự thoát ở `Stopping`, hoặc thoát muộn ở `StopFailed`) → đóng hộp thoại dừng nếu mở, chuyển `Exited` trung tính kèm đường tới log (nếu có), gỡ cờ D5. | REQ-013 |
| AC-13 | Bấm Dừng ở `Running` → mở hộp thoại xác nhận dừng êm ≤ 200 ms cảnh báo mất dữ liệu chưa lưu; Huỷ → giữ `Running`; Xác nhận → `Stopping`, gọi dừng êm A7 (timeout 10s); quá 10s/lỗi → `StopFailed` (vẫn báo đang chạy sang D5), hiện "Thử dừng lại", "Kiểm tra lại trạng thái" và "Dừng cưỡng bức" (khi A7 hỗ trợ). | REQ-014..017, NFR-01, NFR-02 |
| AC-14 | Bấm "Dừng cưỡng bức" khi A7 hỗ trợ → mở hộp thoại xác nhận lần hai cảnh báo mất dữ liệu ngay lập tức; Huỷ → giữ `StopFailed`; Xác nhận → `Stopping`, gọi dừng cưỡng bức A7 (timeout 5s); lỗi/quá 5s hoặc A7 không hỗ trợ → giữ `StopFailed` (vẫn chặn D5) kèm hướng dẫn đóng thủ công. | REQ-015, 018..020, NFR-01 |
| AC-15 | Bấm "Kiểm tra lại trạng thái" tại `StopFailed` → hỏi lại A2/A7 (ưu tiên kết quả kiểm tra tiến trình mức OS từ A7 khi hai nguồn khác nhau): nếu A7 xác nhận đã tắt thì chuyển `Exited` (cập nhật mã thoát/log) và gỡ cờ D5; nếu A7 báo còn sống hoặc không xác nhận được thì giữ `StopFailed` (vẫn chặn D5) và giữ hướng dẫn đóng thủ công/mở lại WinNest. | REQ-021, REQ-022 |
| AC-16 | Nhấn trùng nút Chạy bị bỏ qua/vô hiệu khi đang chọn tệp/`Preparing`/`Running`/`Stopping`/`StopFailed`; tại `StopFailed` vẫn bấm được "Thử dừng lại", "Dừng cưỡng bức" (nếu A7 hỗ trợ) và "Kiểm tra lại trạng thái", nhưng bấm trùng nhóm nút này khi hộp thoại mở / `Stopping` / đang kiểm tra bị bỏ qua. | REQ-023 |
| AC-17 | Mọi giao diện, nút bấm, trạng thái, hộp thoại và thông báo do WinNest hiển thị không chứa chữ "Wine"/logo, stack trace, username/PII hay đường dẫn tuyệt đối nhạy cảm (trừ đường dẫn log phiên kết thúc). | REQ-024, REQ-025 |
| AC-18 | Chạy/dừng được ứng dụng nằm trong đường dẫn có khoảng trắng và chữ tiếng Việt có dấu; thoát WinNest không dừng ứng dụng đang chạy (`wine-run-exe` `REQ-009`), mở lại WinNest không hiển thị phiên cũ (`wine-run-exe` `REQ-010`). | NFR-04 |

---

## 8. Out of Scope

- **Ngoài chức năng D2:** Cài đặt/kiểm tra/rollback runtime (`embed-wine`); viết lại luồng kéo thả quét độc lập (`wine-run-exe`); tự triển khai cơ chế dừng/dọn tiến trình mức hệ điều hành (A7); D1 (`app-list`), D5 (`delete-app`), D3, D4, D6, D7 (màn hình log đầy đủ), D8, D9, C4.
- **Loại trừ bản đầu:** Nhiều phiên song song trên cùng 1 mục ở D2; nút hủy/dừng trong `Preparing`; tự dọn bản ghi nhớ dư từ luồng D5; theo dõi phiên từ lần mở WinNest trước hoặc cửa sổ khác (`wine-run-exe` `REQ-010`); tự dừng ứng dụng khi thoát WinNest (`wine-run-exe` `REQ-009`).
- **Chuyển sang `PLAN.md` (`Q6`):** Đường dẫn/tệp cụ thể lưu ghi nhớ tệp chạy chính của D2, hợp đồng kỹ thuật A2/A7/D5 và phụ thuộc `embed-wine/T001`.

---

## Feature Lock

- Locked scope: Điều khiển Chạy/Dừng và 7 trạng thái (`Idle`, `Preparing`, `Running`, `Stopping`, `Exited`, `LaunchFailed`, `StopFailed`) trên từng mục danh sách; tối đa 1 phiên/mục (chạy nhiều ứng dụng khác nhau đồng thời); tệp ghi nhớ chạy chính riêng của D2 (≤ 1 MiB, nguyên tử, không theo symlink, nằm trong thư mục ứng dụng, tách rõ lỗi đọc và lỗi ghi, không sửa schema `library.json` D1/D5); vô hiệu nút Chạy kèm lý do + kiểm lại TOCTOU; giữ `Idle` trong lúc chọn tệp/`REQ-004`; không hủy khi `Preparing`; xác nhận 2 lớp dừng êm (10s) / dừng cưỡng bức dự phòng (5s, khi A7 hỗ trợ); `StopFailed` luôn chặn D5 tới khi có bằng chứng kết thúc từ A2/A7, có nút "Kiểm tra lại trạng thái" và lối thoát đóng thủ công; không hiện "Wine"/logo hay PII trên giao diện WinNest.
- Deferred work: A7 lõi dừng mức hệ điều hành, D3/D4/D6/D7/D8/D9/C4, dọn bản ghi nhớ dư qua hợp đồng D5 mở rộng, đa cửa sổ, chốt `Q6` ở `PLAN.md`.
- Change path: `/sdd-update --feature=run-stop-app --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature `run-stop-app` only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| # | Kịch bản Pre-mortem / Domain walkthrough | Tác động | Disposition |
| :--- | :--- | :--- | :--- |
| 1 | Dừng êm quá hạn → `StopFailed`, người dùng chuyển sang D5 xoá thư mục khi tiến trình Windows vẫn đang ghi file, hoặc tiến trình đã tắt nhưng sự kiện A2 bị rơi. | Hỏng dữ liệu (`DATA-01`) hoặc kẹt `StopFailed` mãi không xoá được. | **Clarified rule:** `REQ-013`, `REQ-017`, `REQ-020`–`022`, `AC-15` (`StopFailed` luôn chặn D5 tới khi có bằng chứng kết thúc từ A2/A7; bổ sung nút "Kiểm tra lại trạng thái" để chủ động xác minh và thoát sạch sang `Exited`). |
| 2 | Tệp ghi nhớ D2 bị chỉnh trỏ ra `../../evil.exe`, thay bằng symlink, phình > 1 MiB hoặc gặp lỗi ghi khi đầy đĩa. | Chạy mã ngoài thư mục ứng dụng, ghi đè file qua symlink hoặc chặn nhầm chạy (`SEC-01`, `DATA-01`). | **Clarified rule:** Tách `REQ-006` (lỗi đọc/không hợp lệ → bỏ qua & chọn lại) và `REQ-007` (lỗi ghi → vẫn chạy lượt hợp lệ + cảnh báo nhẹ), `NFR-03`, `AC-06`, `AC-07`. |
| 3 | Bấm Chạy đồng thời với D5 xoá (hoặc D5 xoá ngay lúc đang mở danh sách chọn tệp/`REQ-004` khi dòng đang `Idle`). | Race vừa khởi chạy vừa chuyển vào Thùng rác (`DATA-01`). | **Clarified rule:** `REQ-005`, `REQ-008`, `REQ-009`, `AC-05`, `AC-08`, `AC-09`. |
| 4 | A2 không bao giờ phát tín hiệu `Running` hay kết thúc khi đang ở `Preparing` (do `wine-run-exe` `REQ-005` không cho hủy và `NFR-01` không đặt trần). | Dòng giữ `Preparing` và chặn D5 trong phiên hiện tại. | **Limitation:** Ghi rõ giới hạn kế thừa tại mục 1 (chờ tiến trình kết thúc, mở lại WinNest, hoặc chờ A7 bổ sung dọn tiến trình treo). |
| 5 | Mở 2 cửa sổ WinNest hoặc đóng/mở lại WinNest khi ứng dụng vẫn chạy. | Cửa sổ kia hoặc D5 không thấy phiên chạy. | **Limitation:** Ghi rõ giới hạn kế thừa `wine-run-exe` `REQ-009`/`REQ-010` tại mục 1 và Out of Scope. |

---

## Changelog

### v1.0.0 (2026-12-05) — DRAFT
- Khởi tạo và hoàn thiện đặc tả mức `DETAILED` (`Risk posture: elevated`) cho `run-stop-app` (D2) từ `CONTEXT.md` v0.1.0 (`APPROVED`), Clarification-First và các vòng chỉnh sửa ngày 2026-12-05: 25 REQ theo các mẫu EARS (tách riêng bất biến 1 phiên/mục, tách lỗi đọc và lỗi ghi tệp ghi nhớ D2, bổ sung nguồn bằng chứng kết thúc A2/A7 và nút "Kiểm tra lại trạng thái" ưu tiên A7 tại `StopFailed`, làm rõ chống bấm trùng tại `StopFailed`), 4 NFR đo được, bảng chuyển 7 trạng thái, 18 AC, Feature Lock và Adversarial Quality Pass (ghi nhận giới hạn treo ở `Preparing`).

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/run-stop-app/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 25 REQ, 4 NFR, bảng chuyển 7 trạng thái, 18 AC)
- Recommendation: Chạy `/sdd-lint --feature=run-stop-app` để kiểm định độc lập cú pháp EARS/REQ/edge case, sau đó Người 3 (`hyy04`) duyệt khoá `SPEC.md` bằng `/sdd-review --feature=run-stop-app --artifact=spec --status=APPROVED ...` thành `APPROVED & LOCKED` trước khi sang `/sdd-plan --feature=run-stop-app`.
- Evidence: `.sdd/features/run-stop-app/CONTEXT.md` v0.1.0 (`APPROVED`, `hyy04`, `2026-12-05T18:57:48+07:00`); xác nhận Clarification-First và 5 điểm chỉnh sửa ngày 2026-12-05; `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (`APPROVED & LOCKED`); `.sdd/features/app-list/SPEC.md` v1.0.0 (`APPROVED & LOCKED`); `.sdd/features/delete-app/SPEC.md` v1.0.0 (`APPROVED & LOCKED`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0.
- Risks and assumptions: (1) Ngưỡng `NFR-01` (10s dừng êm / 5s dừng cưỡng bức) và `NFR-02` (200 ms / 500 ms) là giá trị ban đầu cần đo lại trên máy Mac thật khi tích hợp A7; (2) A7 chưa có SDD trong repo nên ranh giới dừng và kiểm tra tiến trình còn sống giữ trừu tượng; (3) Giới hạn treo ở `Preparing`, đa cửa sổ (`wine-run-exe` `REQ-010`) và thoát WinNest (`wine-run-exe` `REQ-009`) đã ghi rõ ở mục 1; (4) `Q6` chốt ở `PLAN.md`.
- Alternatives considered: (1) Cho phép tự động hạ `StopFailed` về `Idle` khi không nhận được sự kiện A2 — bị loại để tránh mất an toàn `DATA-01` với D5, thay bằng nút "Kiểm tra lại trạng thái" hỏi trực tiếp A2/A7 (`REQ-021`/`022`); (2) Gộp lỗi đọc và lỗi ghi tệp ghi nhớ D2 vào cùng 1 REQ — đã tách thành `REQ-006`/`REQ-007` để rõ hành vi từng nhánh.
- Required human decision: Chạy `/sdd-lint --feature=run-stop-app`, kiểm tra 25 REQ, 4 NFR, bảng chuyển 7 trạng thái, 18 AC và Adversarial Quality Pass; sau đó ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet va khoa SPEC.md v1.0.0 muc DETAILED cho run-stop-app (D2): 25 REQ, 4 NFR, bang chuyen 7 trang thai, 18 AC da pass /sdd-lint (0 ERROR); chuyen W-01..W-03 sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-06T20:56:20+07:00
- Follow-up: /sdd-plan --feature=run-stop-app
