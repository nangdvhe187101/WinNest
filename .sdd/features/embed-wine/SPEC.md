# SPEC — embed-wine

# Version: 1.2.2 (DRAFT)
# Status: APPROVED & LOCKED
# Feature: embed-wine
# Depth: DETAILED
# Risk posture: elevated
# Ngày tạo: 2026-12-04
# Cập nhật: 2026-12-05

---

## 1. Context & Goal

WinNest cung cấp môi trường chạy phần mềm Windows trên macOS mà không yêu cầu người dùng tự tải hay cấu hình Wine. Feature này quản lý toàn bộ vòng đời Wine runtime: tải, kiểm chứng, cài đặt, khởi chạy, ghi log và giữ bản cũ để rollback. Wine được dùng như chương trình riêng, không sao chép mã nguồn vào dự án.

---

## 2. Actors & Roles

| Actor | Vai trò |
| :--- | :--- |
| Người dùng cuối | Khởi động WinNest, chạy phần mềm Windows, xem thông báo lỗi; không cần biết kỹ thuật. |
| WinNest | Hệ thống chủ động tải, kiểm chứng, cài đặt và khởi chạy Wine; phát hiện điều kiện môi trường. |
| Gcenx Wine runtime | Chương trình ngoài do WinNest tải và quản lý; không tham gia quyết định. |

---

## 3. Functional Requirements

### REQ-001: Phát hiện macOS thấp hơn mức tối thiểu

IF macOS của máy người dùng thấp hơn phiên bản tối thiểu mà bản Wine đang ghim yêu cầu, và không có bản Wine nào đã cài còn dùng được (định nghĩa ở mục 5), THEN WinNest SHALL chặn toàn bộ luồng cài đặt và khởi chạy, hiển thị thông báo nêu rõ phiên bản macOS tối thiểu cần có, và không tiến hành bước nào tiếp theo, trừ việc tải lại một phiên bản đủ điều kiện tải lại theo REQ-024.

> Phạm vi: máy chạy macOS thấp hơn phiên bản macOS tối thiểu của WinNest (do Architecture Profile chọn) không mở được WinNest vì macOS tự chặn, nên hành vi đó không thuộc WinNest. REQ-001 chỉ xảy ra trong WinNest khi bản Wine đang ghim yêu cầu macOS cao hơn phiên bản macOS tối thiểu của WinNest.

### REQ-002: Cảnh báo macOS chưa được nhóm thử

IF macOS của máy người dùng đạt mức tối thiểu nhưng không nằm trong danh sách phiên bản nhóm đã xác nhận, THEN WinNest SHALL hiển thị cảnh báo nêu rõ phiên bản này chưa được thử và cho người dùng quyết định có tiếp tục không.

### REQ-003: Phát hiện và cài Rosetta 2 trên máy Apple Silicon

WHEN WinNest chạy trên máy chip Apple và Rosetta 2 chưa được cài, WinNest SHALL thử cài Rosetta 2 tự động. IF cài Rosetta 2 thất bại hoặc người dùng từ chối, THEN WinNest SHALL hiển thị hướng dẫn cài thủ công và dừng luồng thiết lập.

### REQ-004: Hiển thị dung lượng trước khi tải

WHEN WinNest chuẩn bị tải Wine runtime lần đầu, WinNest SHALL hiển thị dung lượng file sẽ tải và dung lượng sau khi giải nén, lấy từ giá trị ghim sẵn trong WinNest cùng chỗ với phiên bản và SHA-256 của bản Wine đó, trước khi bắt đầu tải.

### REQ-005: Kiểm tra dung lượng đĩa

WHEN WinNest chuẩn bị tải Wine runtime, IF dung lượng đĩa trống không đủ cho cả file tải và dung lượng sau khi giải nén (giá trị ghim theo REQ-004), THEN WinNest SHALL hiển thị thông báo nêu rõ dung lượng cần và dung lượng hiện có, và không bắt đầu tải.

### REQ-006: Tải Wine runtime với tiến trình

WHEN người dùng xác nhận tải Wine runtime, WinNest SHALL tải file từ địa chỉ được cấu hình trong WinNest (không hardcode), hiển thị tiến trình tải theo thời gian thực, và cho phép người dùng hủy bất kỳ lúc nào trong quá trình tải. IF địa chỉ tải được cấu hình bị thiếu hoặc không hợp lệ, THEN WinNest SHALL không bắt đầu tải, báo cấu hình tải không hợp lệ, và không tự thử lại.

### REQ-007: Timeout khi không nhận được dữ liệu

WHILE đang tải, IF WinNest không nhận thêm dữ liệu trong 30 giây liên tiếp, THEN WinNest SHALL tính đây là lỗi kết nối và chuyển sang xử lý lỗi (REQ-010).

### REQ-008: Tải tiếp từ chỗ dở

WHEN WinNest tiếp tục tải sau khi bị gián đoạn, WinNest SHALL thử tải tiếp từ byte đã nhận bằng cơ chế HTTP range request. IF server không gửi ETag hoặc Last-Modified, giá trị ETag/Last-Modified khác với lần tải trước, hoặc server không hỗ trợ tải tiếp, THEN WinNest SHALL xóa phần đã tải và tải lại từ đầu.

### REQ-009: Hủy tải và mở lại

WHEN người dùng hủy tải hoặc đóng WinNest đang tải, WinNest SHALL dừng tải, giữ lại phần đã tải để có thể tiếp tục ở lần mở tiếp theo theo REQ-008.

### REQ-010: Thử lại tự động khi lỗi có thể tự hết

IF tải thất bại do lỗi có thể tự hết (mất kết nối tạm thời, timeout), THEN WinNest SHALL tự động thử lại tối đa 3 lần, chờ lần lượt 5, 10, 20 giây giữa các lần thử, hiển thị đếm ngược và cho người dùng hủy trong thời gian chờ. WHEN người dùng hủy trong thời gian chờ, WinNest SHALL dừng thử lại tự động và hiển thị nút "Thử lại".

### REQ-011: Dừng thử lại tự động và hiện nút thử lại

IF WinNest đã thử lại đủ 3 lần mà vẫn thất bại, THEN WinNest SHALL dừng thử tự động, hiển thị thông báo lỗi mô tả nguyên nhân, và hiển thị nút "Thử lại" để người dùng bắt đầu một lượt thử mới.

### REQ-012: Báo lỗi ngay với lỗi không thể tự hết

IF tải thất bại do lỗi không thể tự hết (thiếu dung lượng đĩa, không tìm thấy file trên server, máy chủ từ chối truy cập với HTTP 401, hoặc HTTP 403 không có dấu hiệu giới hạn tần suất theo REQ-021), THEN WinNest SHALL báo lỗi ngay lập tức, không thực hiện thử lại tự động, và hiển thị thông báo nêu nguyên nhân cụ thể.

### REQ-013: Kiểm tra toàn vẹn file bằng SHA-256

WHEN WinNest nhận xong toàn bộ file tải về, WinNest SHALL tính SHA-256 của file và so sánh với giá trị được ghim sẵn trong WinNest cùng phiên bản Wine đó. IF checksum không khớp, THEN WinNest SHALL xóa file, hiển thị thông báo nêu file tải về bị lỗi và WinNest sẽ tải lại, chờ lần lượt 5, 10, 20 giây như REQ-010 (có đếm ngược và cho người dùng hủy), tải lại file từ đầu, và tính sự kiện này vào giới hạn 3 lần thử của lượt hiện tại; khi đã hết giới hạn thì áp dụng REQ-011.

### REQ-014: Kiểm tra thư viện bắt buộc

WHEN WinNest chuẩn bị khởi chạy Wine, WinNest SHALL kiểm tra sự có mặt của các thư viện bắt buộc. IF một thư viện bắt buộc bị thiếu, THEN WinNest SHALL chặn khởi chạy, hiển thị tên thư viện thiếu, hướng dẫn cài từ nguồn chính thức không yêu cầu dùng terminal, và hiển thị nút để kiểm tra lại sau khi cài.

### REQ-015: Cảnh báo thư viện phụ bị thiếu

IF một thư viện phụ bị thiếu, THEN WinNest SHALL hiển thị cảnh báo mô tả tính năng bị ảnh hưởng, ghi vào log, và vẫn cho phép tiếp tục khởi chạy Wine.

### REQ-016: Tải một lần, dùng offline

WHEN Wine runtime đã được cài thành công, WinNest SHALL khởi chạy Wine từ bản đã cài mà không cần kết nối mạng cho các lần tiếp theo. IF runtime đã cài bị hỏng theo REQ-020, THEN WinNest SHALL báo cho người dùng, cho phép tải lại runtime (theo REQ-024 khi macOS của máy thấp hơn phiên bản tối thiểu mà bản Wine đang ghim yêu cầu), và giữ nguyên dữ liệu người dùng (định nghĩa ở mục 5).

### REQ-017: Khởi chạy phần mềm Windows qua Wine

WHEN người dùng yêu cầu chạy phần mềm Windows, WinNest SHALL khởi chạy phần mềm đó qua Wine runtime đã cài. IF Wine không khởi động được, THEN WinNest SHALL hiển thị thông báo "WinNest chưa khởi chạy được phần mềm Windows" kèm mô tả sự cố và chỉ dẫn bước tiếp theo có thể thực hiện.

### REQ-018: Ghi log mỗi lần chạy

WHEN WinNest khởi chạy phần mềm Windows qua Wine, WinNest SHALL ghi toàn bộ stdout và stderr của Wine vào file log riêng cho mỗi phiên chạy, bao gồm đường dẫn Wine runtime đã dùng, đối số đầy đủ và biến môi trường đã đặt. WinNest SHALL xoay vòng log theo giới hạn NFR-06. IF WinNest không tạo được file log hoặc không ghi được phần thông tin đầu phiên, THEN WinNest SHALL vẫn chạy phần mềm, bỏ output của phiên đó và hiển thị cảnh báo cho người dùng.

WHILE WinNest đang mở và có phiên đang chạy được bắt đầu trong lần mở WinNest hiện tại, IF dung lượng trống của ổ chứa log xuống dưới ngưỡng NFR-08, THEN WinNest SHALL hiển thị cảnh báo rằng log có thể không còn được ghi đủ, và SHALL không dừng phần mềm.

> Phạm vi: lỗi ghi khác xảy ra giữa chừng không được phát hiện (mục "Giới hạn đã biết"). Cảnh báo dung lượng trong lúc chạy được thực hiện cùng phần theo dõi phiên của `wine-run-exe`.

### REQ-019: Giữ bản Wine cũ để rollback

The WinNest runtime manager SHALL cho phép giữ lại bản Wine cũ khi có bản mới. WHERE có bản Wine cũ đang được giữ và còn dùng được (định nghĩa ở mục 5), WinNest SHALL cho phép người dùng tự chọn chuyển về bản cũ đó. WHEN bản Wine đang dùng gặp lỗi (Wine không khởi động được theo REQ-017 hoặc REQ-020, hoặc runtime bị hỏng theo REQ-020) và có bản cũ dùng được, WinNest SHALL đề nghị người dùng quay về bản cũ và SHALL không tự rollback. IF rollback thất bại, THEN WinNest SHALL không chạy runtime lỗi, báo rõ lỗi cho người dùng, cho phép tải lại bản cũ (theo REQ-024 khi macOS của máy thấp hơn phiên bản tối thiểu mà bản Wine đang ghim yêu cầu), và không xóa dữ liệu người dùng (định nghĩa ở mục 5).

### REQ-020: Phát hiện runtime bị hỏng

WHEN WinNest được mở, đã có runtime cài đặt, và WinNest đã loại trừ macOS không hỗ trợ (REQ-001), thiếu Rosetta 2 (REQ-003) và thiếu thư viện bắt buộc (REQ-014), WinNest SHALL chạy kiểm tra nhanh gồm: (a) các file bắt buộc của runtime có mặt, và (b) lệnh xem phiên bản Wine chạy thành công trong thời hạn NFR-07.

WHEN kiểm tra nhanh lỗi, Wine không khởi động được, hoặc người dùng yêu cầu, và WinNest đã loại trừ ba nguyên nhân trên, WinNest SHALL kiểm tra toàn vẹn đầy đủ: mọi file bắt buộc của runtime có mặt và các file đã cài khớp thông tin toàn vẹn ghi lúc cài.

IF kiểm tra toàn vẹn đầy đủ lỗi, THEN WinNest SHALL coi runtime là bị hỏng và xử lý theo REQ-016.

IF kiểm tra nhanh lỗi nhưng kiểm tra toàn vẹn đầy đủ đạt, THEN WinNest SHALL báo "WinNest chưa khởi chạy được phần mềm Windows", cho người dùng xem log, thử lại, cài lại thủ công, hoặc rollback theo REQ-019 nếu có bản cũ dùng được, và SHALL không tự xóa hay tự tải lại runtime.

### REQ-021: Giới hạn tần suất từ máy chủ tải

IF máy chủ trả HTTP 429, hoặc HTTP 403 kèm dấu hiệu rõ là giới hạn tần suất (ví dụ header Retry-After hoặc số lượt còn lại bằng 0), và thời gian chờ máy chủ báo không quá 60 giây, THEN WinNest SHALL coi đây là lỗi tạm thời, chờ đúng thời gian máy chủ báo với đếm ngược và nút hủy giống REQ-010, rồi thử lại, và tính lần thử này vào giới hạn 3 lần thử của lượt hiện tại. WHEN người dùng hủy trong thời gian chờ này, WinNest SHALL dừng thử lại tự động và hiển thị nút "Thử lại". IF lỗi giới hạn tần suất yêu cầu chờ quá 60 giây hoặc không xác định được thời gian chờ, THEN WinNest SHALL không tự thử lại, báo người dùng thời điểm có thể thử lại khi biết, và hiển thị nút "Thử lại".

### REQ-022: Cài đặt runtime và xử lý cài đặt thất bại

WHEN file tải về khớp SHA-256 (REQ-013), WinNest SHALL cài runtime từ file đó và chỉ đánh dấu runtime là sẵn sàng sau khi cài xong.

WHEN cài đặt thành công, WinNest SHALL ghi thông tin toàn vẹn các file đã cài (dùng cho REQ-020) và xóa file tải về.

IF cài đặt thất bại, THEN WinNest SHALL không đánh dấu runtime là sẵn sàng, xóa phần cài dở, báo lỗi kèm nguyên nhân, cho phép người dùng cài lại, giữ nguyên dữ liệu người dùng (định nghĩa ở mục 5) và các runtime cũ đang chạy được, không tự cài lại, và không tính lần thất bại này vào giới hạn 3 lần thử tải.

WHEN người dùng cài lại sau khi cài đặt thất bại, WinNest SHALL cài từ file tải về đã giữ lại mà không tải lại. IF file tải về đã giữ không còn khớp SHA-256, THEN WinNest SHALL xóa file đó và yêu cầu tải lại theo REQ-006.

### REQ-023: Giữ chạy bản Wine đã cài khi bản ghim mới yêu cầu macOS cao hơn máy

IF macOS của máy người dùng thấp hơn phiên bản tối thiểu mà bản Wine đang ghim yêu cầu, và đã có một bản Wine cài trước đó còn dùng được (định nghĩa ở mục 5), THEN WinNest SHALL tiếp tục dùng bản đã cài đó, SHALL không tải và không cài bản Wine đang ghim, và SHALL hiển thị thông báo nêu lý do, gồm phiên bản macOS hiện tại và phiên bản macOS mà bản Wine đang ghim yêu cầu.

### REQ-024: Tải lại phiên bản Wine đã từng cài khi bản ghim yêu cầu macOS cao hơn máy

WHEN người dùng chọn tải lại runtime theo REQ-016 hoặc tải lại bản cũ theo REQ-019 trong khi macOS của máy thấp hơn phiên bản tối thiểu mà bản Wine đang ghim yêu cầu, WinNest SHALL chỉ tải lại một phiên bản đủ điều kiện tải lại (định nghĩa ở mục 5), SHALL kiểm file tải về bằng SHA-256 đã ghim của chính phiên bản đó, SHALL áp dụng các quy tắc tải, thử lại và cài đặt hiện có (REQ-004 đến REQ-013, REQ-021, REQ-022) với giá trị đã ghim của chính phiên bản đó, và SHALL giữ nguyên dữ liệu người dùng (định nghĩa ở mục 5).

IF không có phiên bản nào đủ điều kiện tải lại, hoặc file của phiên bản đủ điều kiện không còn ở nguồn tải, hoặc phiên bản đó không có SHA-256 đã ghim, THEN WinNest SHALL không tải và không cài, và SHALL hiển thị thông báo nêu lý do và phiên bản macOS tối thiểu mà bản Wine đang ghim yêu cầu.

### REQ-025: Không hiện tên và logo Wine với người dùng

The WinNest SHALL không hiển thị chữ "Wine" hay logo Wine trên mọi màn hình, trạng thái, thông báo và hộp thoại của WinNest thuộc feature này, trừ nội dung log; WinNest SHALL gọi Wine runtime trên các chỗ đó là "thành phần tương thích" và chỉ hiện số phiên bản; WinNest SHALL không che hay sửa tên Wine trong nội dung log (việc che secret ở mục 5 giữ nguyên), SHALL coi output của lệnh xem phiên bản là nội dung log, và SHALL chỉ hiện nội dung log trong màn hình xem log, nơi tiêu đề và nút không có chữ "Wine". WinNest SHALL dùng cho mỗi thư viện trong danh mục ghim một tên hiển thị không chứa chữ "Wine".

> Phạm vi: hộp thoại do lớp tương thích tự hiện thuộc `wine-run-exe` REQ-012. Các chỗ chưa đạt ghi ở mục "Giới hạn đã biết".

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Timeout tải | 30 giây không nhận byte mới |
| NFR-02 | Thử lại tự động | Tối đa 3 lần; chờ 5, 10, 20 giây |
| NFR-03 | Toàn vẹn file | SHA-256 khớp giá trị ghim trong WinNest |
| NFR-04 | Khởi chạy offline | Không cần mạng sau lần cài đầu |
| NFR-05 | Địa chỉ tải có thể thay đổi | Không hardcode trong code; thay đổi được mà không build lại app |
| NFR-06 | Log rotation | Tổng dung lượng log bị giới hạn. WinNest không xóa và không cắt file log đang bị giữ (định nghĩa ở mục 5), nên tổng có thể tạm vượt giới hạn cho tới lần xoay vòng sau khi file được nhả; giá trị cụ thể xác định khi thử thực tế |
| NFR-07 | Thời hạn lệnh xem phiên bản Wine khi kiểm tra nhanh | Tối đa 30 giây (giá trị tạm) |
| NFR-08 | Cảnh báo dung lượng cho log khi có phiên đang chạy bắt đầu trong lần mở hiện tại | Kiểm 10 giây một lần; cảnh báo khi dung lượng trống dưới 10 MiB (giá trị tạm) |

> NFR-06: giá trị giới hạn log rotation là giá trị ban đầu, sẽ điều chỉnh sau khi đo thực tế qua `/sdd-update`.
>
> NFR-07: 30 giây là giá trị tạm, sẽ đo trên máy thật và điều chỉnh qua `/sdd-update` nếu cần.
>
> NFR-08: 10 giây và 10 MiB lấy theo `wine-run-exe` PLAN mục 12 Q4; là giá trị tạm.

---

## 5. Data Model

*Mô tả nghiệp vụ — cấu trúc lưu trữ cụ thể xác định ở PLAN sau khi binding được approve.*

**WineRuntimeRecord** — một bản ghi cho mỗi phiên bản Wine được quản lý:
- Phiên bản (version string)
- Trạng thái: đang dùng / đang tải / đang cài (chưa sẵn sàng) / sẵn có / bị giữ để rollback
- SHA-256 đã ghim
- Dung lượng tải và dung lượng sau khi giải nén đã ghim (đo trên bản thật, dùng cho REQ-004, REQ-005)
- Thông tin toàn vẹn các file đã cài, ghi lúc cài (dùng cho REQ-020)
- Địa chỉ tải
- Phiên bản macOS tối thiểu và danh sách phiên bản nhóm đã thử
- Danh sách thư viện bắt buộc và thư viện phụ (phân loại xác định khi thử thực tế)
- Đã từng cài thành công trên máy này hay chưa (theo REQ-022); thông tin này giữ lại cả khi runtime của phiên bản đó bị hỏng hoặc bị xóa (dùng cho REQ-024)

**DownloadSessionRecord** — trạng thái một lượt tải:
- Byte đã nhận
- ETag / Last-Modified của lần tải trước (dùng cho resume)
- Số lần đã thử trong lượt hiện tại
- Trạng thái: đang tải / bị gián đoạn / hoàn thành / thất bại

**LogSession** — một file log cho mỗi lần chạy phần mềm Windows:
- Wine runtime đã dùng
- Phần mềm được khởi chạy và đối số
- Biến môi trường đã đặt (đã mask secret nếu có)
- stdout + stderr của Wine

**Log đang bị giữ** (dùng trong NFR-06): file log mà một tiến trình của phiên còn mở, gồm cả tiến trình nền còn sống sau khi phần mềm đã đóng.

**Bản Wine đã cài còn dùng được** (dùng trong REQ-001, REQ-019, REQ-023): bản đã cài qua được kiểm tra toàn vẹn đầy đủ của REQ-020, và phiên bản macOS tối thiểu của chính bản đó không cao hơn macOS của máy.

**Phiên bản đủ điều kiện tải lại** (dùng trong REQ-001, REQ-024): phiên bản Wine đã từng cài thành công trên máy này theo REQ-022, và phiên bản macOS tối thiểu của chính phiên bản đó không cao hơn macOS của máy.

**Dữ liệu người dùng** — phạm vi được bảo vệ trong REQ-016, REQ-019, REQ-022 và REQ-024:
- Mọi prefix/bottle, gồm phần mềm Windows đã cài và file người dùng tạo trong đó
- Cấu hình của WinNest và cấu hình của từng app
- Log

Runtime Wine và file tải về không phải dữ liệu người dùng; WinNest được phép xóa và tải lại.

---

## 6. Error Handling

| Điều kiện | Hành vi | Thử lại tự động |
| :--- | :--- | :--- |
| macOS thấp hơn mức bản Wine ghim yêu cầu, không có bản cũ dùng được | Chặn, nêu phiên bản tối thiểu | Không (REQ-001) |
| macOS thấp hơn mức bản Wine ghim yêu cầu, có bản cũ dùng được | Chạy bản cũ, không tải và không cài bản mới, báo lý do | Không (REQ-023) |
| macOS thấp hơn mức bản Wine ghim yêu cầu, người dùng tải lại runtime hoặc bản cũ | Chỉ tải lại phiên bản đủ điều kiện tải lại, kiểm bằng SHA-256 đã ghim của phiên bản đó, giữ dữ liệu người dùng | Theo REQ-010, REQ-021 (REQ-024) |
| Như trên nhưng không có phiên bản đủ điều kiện, file không còn ở nguồn tải hoặc không có SHA-256 ghim | Không tải, không cài; báo lý do và phiên bản macOS cần có | Không (REQ-024) |
| Rosetta 2 thiếu — cài thất bại hoặc từ chối | Hướng dẫn thủ công, dừng | Không |
| Dung lượng đĩa không đủ | Báo ngay, nêu số cụ thể | Không (REQ-012) |
| File không tìm thấy trên server | Báo ngay | Không (REQ-012) |
| Máy chủ từ chối truy cập (401, hoặc 403 không phải giới hạn tần suất) | Báo ngay, nêu nguyên nhân | Không (REQ-012) |
| Giới hạn tần suất (429, hoặc 403 có dấu hiệu rõ), chờ ≤ 60 giây | Chờ đúng thời gian máy chủ báo (đếm ngược, hủy được) rồi thử lại; hủy → dừng, hiện nút "Thử lại" | Có, tính vào 3 lần thử (REQ-021) |
| Giới hạn tần suất, chờ > 60 giây hoặc không rõ thời gian chờ | Báo thời điểm thử lại nếu biết, hiện nút "Thử lại" | Không (REQ-021) |
| Mất kết nối tạm thời / timeout | Thử lại tối đa 3 lần, chờ 5/10/20 giây | Có (REQ-010) |
| Hết 3 lần thử | Dừng, hiện nút "Thử lại" | Người dùng khởi động lại |
| Checksum không khớp | Xóa file, báo file tải về bị lỗi và sẽ tải lại, chờ 5/10/20 giây (đếm ngược, hủy được), tải lại từ đầu, tính vào giới hạn 3 lần thử | Có (REQ-013) |
| File đổi khi resume | Xóa phần dở, tải lại từ đầu | Có (REQ-008) |
| Thư viện bắt buộc thiếu | Chặn, hướng dẫn cài, nút kiểm tra lại | Không (người dùng cài rồi nhấn kiểm tra lại) |
| Thư viện phụ thiếu | Cảnh báo, ghi log, tiếp tục | Không |
| Wine không khởi động | Báo "WinNest chưa khởi chạy được phần mềm Windows", mô tả sự cố, chỉ dẫn bước tiếp theo | Không (REQ-017) |
| Địa chỉ tải thiếu hoặc không hợp lệ | Không tải, báo cấu hình tải không hợp lệ | Không (REQ-006) |
| Kiểm tra nhanh lỗi, toàn vẹn đầy đủ đạt | Báo "WinNest chưa khởi chạy được phần mềm Windows"; cho xem log, thử lại, cài lại thủ công, rollback nếu có bản cũ | Không (REQ-020) |
| Cài đặt thất bại | Không đánh dấu sẵn sàng, xóa phần cài dở, báo nguyên nhân, cho cài lại từ file đã giữ; giữ dữ liệu người dùng và runtime cũ | Không, không tính vào 3 lần thử tải (REQ-022) |
| Runtime đã cài bị hỏng (kiểm tra toàn vẹn đầy đủ lỗi, REQ-020) | Báo người dùng, cho tải lại, giữ nguyên dữ liệu người dùng | Không (người dùng quyết định tải lại) |
| Không tạo được file log hoặc không ghi được phần đầu phiên | Vẫn chạy, bỏ output của phiên đó, hiện cảnh báo | Không (REQ-018) |
| Dung lượng trống dưới ngưỡng NFR-08 khi có phiên đang chạy bắt đầu trong lần mở hiện tại | Cảnh báo log có thể không còn được ghi đủ, không dừng phần mềm | Không (REQ-018) |
| Rollback thất bại | Không chạy runtime lỗi, báo rõ, cho tải lại bản cũ, không xóa dữ liệu người dùng | Không (người dùng quyết định tải lại) |

Mọi thông báo lỗi hiển thị cho người dùng SHALL không lộ stack trace, đường dẫn hệ thống nội bộ hoặc thông tin kỹ thuật thô (theo ENG-02, SEC-01), và SHALL tuân theo REQ-025.

---

## 7. Acceptance Criteria

| ID | Tiêu chí | Điều kiện |
| :--- | :--- | :--- |
| AC-01 | Bản Wine ghim yêu cầu macOS cao hơn macOS của máy (cấp phiên bản macOS giả qua port của Usecase), không có bản Wine cũ dùng được → chặn và nêu phiên bản tối thiểu | REQ-001 |
| AC-02 | macOS đạt tối thiểu nhưng chưa thử → cảnh báo, người dùng quyết | REQ-002 |
| AC-03 | Apple Silicon thiếu Rosetta → thử cài tự động; thất bại/từ chối → hướng dẫn thủ công | REQ-003 |
| AC-04 | Dung lượng tải và dung lượng sau giải nén (giá trị ghim) hiển thị trước khi tải; thiếu chỗ → báo rõ, không tải | REQ-004, REQ-005 |
| AC-05 | Tiến trình tải hiển thị; hủy được bất kỳ lúc nào | REQ-006 |
| AC-06 | Mất mạng 30 giây → tự thử lại tối đa 3 lần, đếm ngược hiển thị; hủy → dừng thử lại tự động, hiện nút "Thử lại" | REQ-007, REQ-010 |
| AC-07 | Hết 3 lần → dừng, hiện nút "Thử lại"; bấm nút → bắt đầu lượt mới | REQ-011 |
| AC-08 | Lỗi không thể tự hết (thiếu dung lượng, không tìm thấy file, 401, 403 không phải giới hạn tần suất) → báo ngay, không thử lại | REQ-012 |
| AC-09 | Checksum không khớp → xóa file, báo lỗi, chờ 5/10/20 giây có đếm ngược và hủy được, tải lại từ đầu, tính vào giới hạn 3 lần thử; hết giới hạn → hiện nút "Thử lại" | REQ-013, REQ-011 |
| AC-10 | Đóng app giữa chừng → lần sau mở lại tải tiếp hoặc tải lại từ đầu theo REQ-008 | REQ-009, REQ-008 |
| AC-11 | Thư viện bắt buộc thiếu → chặn, hướng dẫn cài, nút kiểm tra lại; không yêu cầu terminal | REQ-014 |
| AC-12 | Thư viện phụ thiếu → cảnh báo, ghi log, vẫn chạy được | REQ-015 |
| AC-13 | Lần sau mở WinNest không cần mạng, chạy được Notepad có trong Wine | REQ-016, REQ-017 |
| AC-14 | Chạy được Notepad++ | REQ-016, REQ-017 |
| AC-15 | Log mỗi phiên chạy có đủ thông tin; tổng vượt giới hạn → xóa phiên cũ nhất không bị giữ; file đang bị giữ không bị xóa hay cắt dù tổng còn vượt; lần xoay vòng sau khi file được nhả đưa file đó vào diện xóa | REQ-018, NFR-06 |
| AC-16 | Có thể giữ bản Wine cũ; người dùng tự chọn chuyển về bản cũ | REQ-019 |
| AC-17 | Địa chỉ tải thay đổi được mà không build lại app | NFR-05 |
| AC-18 | Runtime đã cài bị hỏng → báo người dùng, cho tải lại; dữ liệu người dùng còn nguyên | REQ-016 |
| AC-19 | Không tạo được file log hoặc không ghi được phần đầu phiên → vẫn chạy, bỏ output của phiên đó, hiện cảnh báo | REQ-018 |
| AC-20 | Rollback thất bại → không chạy runtime lỗi, báo rõ, cho tải lại bản cũ; dữ liệu người dùng không bị xóa | REQ-019 |
| AC-21 | Mỗi lần mở app có kiểm tra nhanh (file bắt buộc có mặt, lệnh xem phiên bản thành công trong 30 giây); kiểm tra nhanh lỗi → kiểm tra toàn vẹn đầy đủ; toàn vẹn đầy đủ lỗi (thiếu file hoặc file bị sửa) → runtime hỏng, chuyển sang AC-18 | REQ-020, NFR-07 |
| AC-22 | Thiếu Rosetta, thiếu thư viện bắt buộc hoặc macOS không hỗ trợ → báo theo REQ tương ứng, không chạy kiểm tra runtime và không coi là runtime hỏng | REQ-020 |
| AC-23 | Người dùng yêu cầu kiểm tra → chạy kiểm tra toàn vẹn đầy đủ | REQ-020 |
| AC-24 | 429 hoặc 403 có Retry-After ≤ 60 giây → chờ đúng thời gian, có đếm ngược và nút hủy, rồi thử lại, tính vào 3 lần thử | REQ-021 |
| AC-25 | Giới hạn tần suất với thời gian chờ > 60 giây hoặc không rõ → không tự thử lại, báo thời điểm nếu biết, hiện nút "Thử lại" | REQ-021 |
| AC-26 | Người dùng hủy trong lúc chờ giới hạn tần suất → dừng thử lại tự động, hiện nút "Thử lại" | REQ-021 |
| AC-27 | Địa chỉ tải thiếu hoặc không hợp lệ → không tải, báo cấu hình không hợp lệ, không tự thử lại | REQ-006 |
| AC-28 | Kiểm tra nhanh lỗi nhưng toàn vẹn đầy đủ đạt → báo "WinNest chưa khởi chạy được phần mềm Windows", có xem log, thử lại, cài lại thủ công, rollback nếu có bản cũ; runtime không bị xóa hay tự tải lại | REQ-020 |
| AC-29 | Bản đang dùng lỗi và có bản cũ dùng được → WinNest đề nghị quay về; không tự rollback | REQ-019 |
| AC-30 | Cài đặt thất bại → runtime không được đánh dấu sẵn sàng, phần cài dở bị xóa, báo nguyên nhân; dữ liệu người dùng và runtime cũ còn nguyên; không tự cài lại; số lần thử tải không đổi | REQ-022 |
| AC-31 | Cài lại sau thất bại dùng file đã giữ, không tải lại; file không còn khớp SHA-256 → xóa và yêu cầu tải lại | REQ-022 |
| AC-32 | Cài đặt thành công → ghi thông tin toàn vẹn và xóa file tải về | REQ-022 |
| AC-33 | Bản Wine ghim yêu cầu macOS cao hơn macOS của máy (macOS giả qua port của Usecase), có bản Wine cũ dùng được → chạy bản cũ, không tải và không cài bản mới, thông báo nêu macOS hiện tại và macOS bản mới yêu cầu | REQ-023 |
| AC-34 | Bản Wine cũ không qua kiểm tra REQ-020, hoặc chính nó yêu cầu macOS cao hơn máy → không coi là dùng được, áp dụng REQ-001 | REQ-001, REQ-023 |
| AC-35 | macOS giả thấp hơn mức bản Wine ghim yêu cầu, runtime hỏng hoặc rollback thất bại, có phiên bản đủ điều kiện tải lại → chỉ tải lại phiên bản đó, kiểm bằng SHA-256 đã ghim của phiên bản đó, dữ liệu người dùng không đổi | REQ-016, REQ-019, REQ-024 |
| AC-36 | Như AC-35 nhưng file của phiên bản đó không còn ở nguồn tải, hoặc phiên bản đó không có SHA-256 ghim → không tải, không cài, thông báo nêu lý do và phiên bản macOS cần có | REQ-024 |
| AC-37 | Phiên bản chưa từng cài thành công trên máy này, hoặc yêu cầu macOS cao hơn máy → không được chọn để tải lại; nếu không còn phiên bản nào khác thì xử lý như AC-36 | REQ-024 |
| AC-38 | Rà mọi màn hình, trạng thái, thông báo, hộp thoại của WinNest thuộc feature này (chặn hoặc cảnh báo macOS, Rosetta, dung lượng, tải và lỗi tải, thư viện, cài đặt, runtime hỏng, rollback, tải lại, tiêu đề và nút của màn hình log) → không có chữ "Wine" hay logo Wine; runtime được gọi "thành phần tương thích" và phiên bản chỉ hiện số; tên Wine trong nội dung log, gồm output lệnh xem phiên bản, không bị che hay sửa, và nội dung đó chỉ hiện trong màn hình log | REQ-025 |
| AC-39 | Giả lập không tạo được tiến trình khi chạy phần mềm Windows → hiện "WinNest chưa khởi chạy được phần mềm Windows", mô tả sự cố và bước tiếp theo; không có chữ "Wine" | REQ-017, REQ-025 |
| AC-40 | Giả lập dung lượng trống dưới ngưỡng NFR-08 khi WinNest đang mở và có phiên đang chạy bắt đầu trong lần mở hiện tại → hiện cảnh báo, phần mềm không bị dừng; chỉ còn phần mềm chạy từ lần mở trước → không hiện cảnh báo; thử qua phần theo dõi phiên của `wine-run-exe` | REQ-018, NFR-08 |

> Kiểm thử AC-01, AC-33 đến AC-37: cấp phiên bản macOS giả cho WinNest qua port do Usecase khai báo; không cần máy hay máy ảo chạy macOS cũ.

---

## 8. Out of Scope

- Tự build Wine từ mã nguồn.
- Chuyển phần mềm Windows thành app Mac độc lập.
- Giao diện quản lý bottle.
- Hỗ trợ D3DMetal / Apple Game Porting Toolkit.
- Phân loại cụ thể thư viện nào bắt buộc / phụ (xác định khi thử thực tế, trước PLAN).
- Xác nhận GitHub Releases hỗ trợ ETag, Last-Modified và HTTP range request, cùng hành vi giới hạn tần suất thực tế (mã 429/403, header Retry-After và số lượt còn lại) cho REQ-021 (kiểm chứng trước PLAN — V5 theo gate RFC-001).
- Mac Intel: chưa có máy thử, deferred.
- Giá trị giới hạn log rotation cụ thể (đo sau bản thử đầu).
- Giá trị ngưỡng dung lượng tải chấp nhận được (đo sau bản thử đầu).
- Danh sách file bắt buộc của runtime dùng cho REQ-020 (xác định ở PLAN dựa trên bản Wine thật).
- Giá trị dung lượng tải và dung lượng sau giải nén ghim trong WinNest (đo trên bản thật, không tự đoán).
- Giao diện chọn file `.exe`: thuộc `wine-run-exe`; feature này cung cấp việc khởi chạy theo REQ-017.
- Hộp thoại do lớp tương thích tự hiện khi chuẩn bị môi trường hoặc khi chương trình sập: thuộc `wine-run-exe` REQ-012.
- Đổi tên và icon mà macOS hiện trên Dock, Cmd+Tab, menu trên cùng; trang Giấy phép (feature riêng, trước phát hành).
- Nội dung trang web bên ngoài mà WinNest dẫn tới, gồm trang hướng dẫn cài thư viện (REQ-014), không thuộc REQ-025; chữ và nhãn liên kết trong WinNest vẫn theo REQ-025.

---

## Giới hạn đã biết

Theo `wine-run-exe` SPEC, mục "Giới hạn đã biết"; feature này không có yêu cầu nào làm thay đổi các chỗ đó:

- Tên "wine" trên Dock, Cmd+Tab và tên "Wine", `Hide Wine`, `Quit Wine` ở menu trên cùng: chưa đạt, chưa có feature nhận.
- Notepad đi kèm Wine hiện icon có ly rượu vang trên Dock.

Về log, phải xem lại trước khi phát hành:

- Lỗi ghi log xảy ra giữa chừng mà không do hết dung lượng (ví dụ mất quyền ghi, ổ bị tháo) không được cảnh báo, vì phần mềm ghi thẳng vào file. Sau khi WinNest đã thoát thì không có cảnh báo nào.
- Tổng log có thể tạm vượt giới hạn NFR-06 khi file đang bị giữ; một phần mềm ghi log liên tục có thể làm đầy đĩa, WinNest chỉ cảnh báo theo NFR-08 khi đang mở.
- Cảnh báo dung lượng chỉ áp cho phiên bắt đầu trong lần mở WinNest hiện tại. Phần mềm chạy từ lần mở trước còn đang chạy thì không được cảnh báo.

---

## 9. Ghi chú chuyển cho PLAN

Các điểm chi tiết kỹ thuật dưới đây không đổi hành vi đã nêu trong SPEC; PLAN phải giải quyết và ghi evidence.

- Quy trình phát hành phải giữ file và SHA-256 đã ghim của các phiên bản Wine cũ ở nguồn tải, để REQ-024 tải lại được.
- Log nào người dùng được xem trong nhánh "kiểm tra nhanh lỗi, toàn vẹn đầy đủ đạt" của REQ-020: log của lần kiểm tra hay log phiên chạy theo REQ-018; cả hai chỉ hiện trong màn hình log (REQ-025).
- REQ-025: PLAN nêu cách kiểm bằng `swift test` rằng câu chữ hiện cho người dùng không chứa "Wine", vì profile không có test target cho giao diện.
- Phát hiện và dọn phần cài dở sau mất điện hoặc thoát đột ngột ở lần mở tiếp theo; cách cài đặt nguyên tử cho REQ-022.
- Hành vi khi bản phát hành thiếu giá trị ghim (dung lượng, SHA-256): đây là lỗi quy trình release, cần chặn trước khi phát hành.
- Thứ tự kiểm tra REQ-001, REQ-003, REQ-014 trước REQ-020 khi mở app.
- Danh sách tín hiệu giới hạn tần suất cho REQ-021 sau khi kiểm chứng V5.
- Nguồn file cho "cài lại thủ công" ở REQ-020: file tải về đã bị xóa sau khi cài thành công (REQ-022), nên cài lại cần tải lại và cần mạng; PLAN ghi rõ luồng này.
- Xử lý khi cài đặt xong nhưng ghi thông tin toàn vẹn (REQ-022) thất bại; runtime khi đó không kiểm chứng được bằng REQ-020.
- Xử lý khi không lưu được phần đã tải lúc hủy hoặc đóng app (REQ-009); mặc định an toàn là tải lại từ đầu theo REQ-008.
- REQ-024: khi có nhiều phiên bản đủ điều kiện tải lại, chọn phiên bản nào (ví dụ: phiên bản mới nhất), hay để người dùng chọn.
- REQ-024: chỉ coi là "file không còn ở nguồn tải" khi máy chủ báo không tìm thấy (REQ-012); lỗi mạng hoặc lỗi có thể tự hết vẫn đi theo REQ-010, REQ-011.
- REQ-024: phiên bản cũ thiếu giá trị dung lượng đã ghim (REQ-004, REQ-005) là lỗi quy trình phát hành, giống ghi chú về giá trị ghim ở trên.
- REQ-024: nơi lưu SHA-256, dung lượng, địa chỉ tải và phiên bản macOS tối thiểu của các phiên bản đã từng cài, để vẫn còn khi runtime bị hỏng hoặc bị xóa.

---

## Feature Lock

- Locked scope: Tải, kiểm chứng và cài đặt Wine runtime lần đầu; phát hiện và xử lý lỗi môi trường (macOS, Rosetta, dung lượng, kết nối, thư viện); giữ chạy bản Wine đã cài, hoặc tải lại phiên bản đã từng cài, khi bản ghim mới yêu cầu macOS cao hơn máy; khởi chạy phần mềm Windows qua Wine; ghi log; giữ bản cũ để rollback; không hiện tên và logo Wine trên giao diện WinNest thuộc feature này, trừ nội dung log.
- Deferred work: Tự build Wine; tạo app Mac riêng; quản lý bottle; D3DMetal; Mac Intel; phân loại thư viện bắt buộc/phụ chính xác; giá trị log rotation và ngưỡng dung lượng; tên và icon trên Dock, Cmd+Tab, menu; trang Giấy phép.
- Change path: `/sdd-update --feature=embed-wine --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature embed-wine only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| Scenario | Tác động | Disposition |
| :--- | :--- | :--- |
| Người dùng bị mất điện giữa chừng khi cài (giải nén) | Cài dở, Wine runtime không dùng được | REQ-013 + REQ-022 bao: checksum toàn file trước khi cài; runtime chỉ được đánh dấu sẵn sàng sau khi cài xong; file tải về được giữ để cài lại. Cách dọn phần cài dở ở lần mở sau ghi ở mục 9 cho PLAN. |
| Checksum ghim trong app bị sai do lỗi publish | Người dùng không tải được dù file đúng | Rủi ro quy trình release; không phải behavior của feature. Ghi vào constraint release. |
| File tải về đúng checksum nhưng Wine bị nhiễm độc từ nguồn Gcenx | Wine chạy code độc hại | Rủi ro chuỗi cung ứng ngoài phạm vi feature; phụ thuộc vào uy tín Gcenx và quy trình verify của nhóm khi ghim bản. Ghi như assumption đã chấp nhận. |
| Server GitHub Releases trả 200 thay vì 206 khi range request | Resume không hoạt động, tải lại từ đầu | REQ-008 bao: fallback tải lại từ đầu. Không là lỗi — chỉ kém tối ưu. |
| Người dùng có nhiều phiên bản macOS khác nhau trong nhóm thử | REQ-002 cần danh sách phiên bản nhóm đã thử được cập nhật đúng | Dữ liệu này thuộc WineRuntimeRecord, cập nhật theo từng bản phát hành. |
| Log ghi quá nhiều với app lỗi, đầy đĩa | App bị treo hoặc crash | REQ-018 yêu cầu rotation, nhưng không xóa hay cắt file đang bị giữ (NFR-06). Còn lại: cảnh báo dung lượng theo NFR-08; ghi ở Giới hạn đã biết, xem lại trước phát hành. |
| Nguyên nhân lỗi lấy từ hệ thống hoặc từ chương trình giải nén chứa đường dẫn có chữ "Wine" | Lộ tên Wine trên thông báo | REQ-025 và quy tắc cuối mục 6 (không lộ đường dẫn, thông tin kỹ thuật thô); AC-38 |
| Người dùng chạy chương trình khi chưa có phần chuẩn bị môi trường của `wine-run-exe` | Có thể hiện cửa sổ do lớp tương thích tự hiện, có tên Wine | Ngoài phạm vi feature này; giao diện chạy phần mềm thuộc `wine-run-exe` (mục 8) |

---

## Changelog

### v1.2.2 (2026-12-05) — DRAFT, chờ review

- REQ-018, NFR-08, bảng Error Handling, AC-40: cảnh báo dung lượng chỉ áp cho phiên bắt đầu trong lần mở WinNest hiện tại.
- Giới hạn đã biết: thêm giới hạn tương ứng, phải xem lại trước phát hành.

### v1.2.1 (2026-12-05) — APPROVED & LOCKED (nang, 2026-12-05T08:57:55+07:00)

- REQ-018: thu hẹp cảnh báo lỗi ghi log về hai trường hợp phát hiện được: không tạo được file hoặc không ghi được phần đầu phiên; dung lượng trống dưới ngưỡng khi có phiên đang chạy.
- NFR-06: tổng log có thể tạm vượt giới hạn khi file đang bị giữ. Thêm NFR-08, định nghĩa "log đang bị giữ", AC-40; sửa AC-15, AC-19, bảng Error Handling, Adversarial Quality Pass.
- Giới hạn đã biết: thêm hai giới hạn về log, phải xem lại trước phát hành. Gộp dòng NFR-07 vào bảng NFR.

### v1.2.0 (2026-12-05) — APPROVED & LOCKED (nang, 2026-12-05T08:52:35+07:00)

- Thêm REQ-025: không hiện tên và logo Wine trên giao diện WinNest thuộc feature này, trừ nội dung log (D1a).
- REQ-020, bảng Error Handling, AC-28: thay "Wine không khởi động được" bằng "WinNest chưa khởi chạy được phần mềm Windows" (D2a). REQ-017 và dòng lỗi tương ứng dùng cùng câu.
- Thêm AC-38 (REQ-025) và AC-39 (nhánh lỗi của REQ-017).
- REQ-025: tên hiển thị của thư viện trong danh mục ghim không chứa chữ "Wine" (L5-01); trang web bên ngoài ngoài phạm vi REQ-025 (L5-02).
- Out of Scope: giao diện chọn file `.exe`, hộp thoại tự hiện, Dock và menu, trang Giấy phép; thêm mục "Giới hạn đã biết"; cập nhật mục 9, Feature Lock, Adversarial Quality Pass.

### v1.1.0 (2026-12-04) — APPROVED & LOCKED (nang, 2026-12-04T03:45:04+07:00)

- REQ-001: chỉ chặn khi không có bản Wine đã cài còn dùng được; thêm ghi chú phạm vi: REQ-001 chỉ xảy ra trong WinNest khi bản Wine ghim yêu cầu macOS cao hơn phiên bản macOS tối thiểu của WinNest (do Architecture Profile chọn).
- Thêm REQ-023: có bản Wine cũ dùng được thì chạy bản cũ, không tải và không cài bản mới, báo lý do.
- Thêm REQ-024 (xử lý W-10): khi macOS thấp hơn mức bản ghim yêu cầu, tải lại runtime (REQ-016) hoặc bản cũ (REQ-019) chỉ được dùng phiên bản đã từng cài thành công trên máy này và không yêu cầu macOS cao hơn máy, kiểm bằng SHA-256 ghim của phiên bản đó; không có file hoặc SHA-256 thì không cài và báo lý do. REQ-001, REQ-016, REQ-019 tham chiếu REQ-024.
- Chuyển định nghĩa "còn dùng được" sang mục 5 và thêm định nghĩa "phiên bản đủ điều kiện tải lại" (W-11, W-12); bỏ ghi chú tương ứng ở mục 9; thêm ghi chú quy trình phát hành giữ file và SHA-256 bản cũ.
- AC-01 kiểm thử bằng phiên bản macOS giả cấp qua port của Usecase; thêm AC-33 đến AC-37; cập nhật Data Model, Error Handling và Feature Lock.

### v1.0.0 (2026-12-04)

- Tạo SPEC; APPROVED & LOCKED bởi nang lúc 2026-12-04T02:47:45+07:00. Review đó mất hiệu lực khi có v1.1.0.

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: cảnh báo dung lượng ở REQ-018 chỉ áp cho phiên bắt đầu trong lần mở WinNest hiện tại (PLAN Q14, Human chọn B); sửa NFR-08, bảng Error Handling, AC-40; thêm một giới hạn đã biết. Bump `patch`.
- Feature Lock boundary affected: no change.
- Material state-change classification: none.
- Downstream artifacts invalidated: review SPEC v1.2.1. PLAN v1.1.0 đang chờ duyệt, đã cập nhật cho khớp. TASKS v1.0.0 vốn chờ cập nhật. `wine-run-exe` REQ-010 và T005 khớp phạm vi này.
- Required trace, test, and sync actions: `/sdd-lint --feature=embed-wine`; `/sdd-sync --feature=embed-wine` sau khi duyệt; `/sdd-trace` N/A (chưa có code).
- Review follow-up: Human review SPEC v1.2.2, rồi PLAN v1.1.0.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/embed-wine/SPEC.md` v1.2.2 DRAFT: REQ-018, NFR-08, Error Handling, AC-40, Giới hạn đã biết, Changelog
- Recommendation: Duyệt SPEC v1.2.2, rồi duyệt PLAN v1.1.0.
- Evidence: Human chọn B cho Q14 ngày 2026-12-05; `wine-run-exe` SPEC REQ-010 và TASKS T005 (phiên chỉ giữ trong bộ nhớ); lint lượt 8 (`.sdd/reviews/lint-embed-wine.md`); 25 requirements, 40 acceptance criteria.
- Risks and assumptions: Phần mềm chạy từ lần mở trước không được cảnh báo dung lượng. Các giới hạn về log phải xem lại trước phát hành. SPEC vẫn dài hơn giới hạn 300 dòng.
- Alternatives considered: Chỉ ghi cách hiểu ở PLAN (phương án A, Human không chọn); theo dõi cả log đang bị giữ (phương án C, phải sửa `wine-run-exe`).
- Required human decision: Approve hoặc REVISE SPEC v1.2.2, gồm ngoại lệ độ dài cho bản này.

## Human Final Review

- Status: APPROVED
- Decision: Duyet SPEC embed-wine v1.2.2: canh bao dung luong chi ap cho phien bat dau trong lan mo WinNest hien tai, ghi gioi han va xem lai truoc phat hanh; chap nhan ngoai le do dai SPEC cho ban nay
- Reviewer: nang
- Reviewed at: 2026-12-05T09:03:03+07:00
- Follow-up: Chay sdd-sync, roi cho duyet PLAN embed-wine

Lần duyệt trước (v1.2.1): APPROVED, nang, 2026-12-05T08:57:55+07:00, "Duyet SPEC embed-wine v1.2.1: thu hep canh bao loi ghi log o REQ-018, tong log duoc tam vuot gioi han o NFR-06, them NFR-08 va AC-40; hai gioi han ve log phai xem lai truoc phat hanh; chap nhan ngoai le do dai SPEC cho ban nay"; hết hiệu lực do cập nhật v1.2.2.

Lần duyệt trước (v1.2.0): APPROVED, nang, 2026-12-05T08:52:35+07:00, "Duyet SPEC embed-wine v1.2.0: REQ-025, cau thay the D2a, AC-38, AC-39; dong y L5-01 den L5-03; chap nhan ngoai le do dai SPEC theo L5-04"; hết hiệu lực do cập nhật v1.2.1.

Lần duyệt trước (v1.1.0): APPROVED, nang, 2026-12-04T03:45:04+07:00, "Duyet SPEC v1.1.0: REQ-001, REQ-023, REQ-024; W-09 va W-13 den W-16 de PLAN"; hết hiệu lực do cập nhật v1.2.0.
