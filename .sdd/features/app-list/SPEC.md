# SPEC — app-list

# Version: 1.0.0
# Status: APPROVED & LOCKED
# Feature: app-list
# Owner: Người 3 (hyy04)
# Depth: DETAILED
# Risk posture: elevated
# Architecture Profile: .sdd/architecture-profile.md v2.0.0 (APPROVED)
# Constitution: CONSTITUTION.md v2.1.0 (LOCKED & APPROVED)
# Ngày tạo: 2026-12-04

---

## 1. Context & Goal

Chức năng D1 (`app-list`) cung cấp màn hình danh sách các ứng dụng Windows đã cài trong WinNest, hiển thị trạng thái rỗng khi chưa có ứng dụng nào, đọc và lưu bền vững danh sách giữa các lần đóng/mở app, kiểm tra khả dụng trên đĩa khi mở WinNest và xử lý an toàn mọi sự cố dữ liệu hoặc đĩa theo [CONTEXT.md](./CONTEXT.md) (`APPROVED`, `hyy04`, `2026-12-04T20:33:57+07:00`).

- **Methodology Profile (kế thừa từ CONTEXT):** `Depth: DETAILED` · `Risk posture: elevated` · `High-risk review route`: Human Final Review qua `/sdd-review` theo `Project Ownership: team`; sau khi Người 2 và Tech Lead đồng thuận về bộ trường tối thiểu (`Q1 APPROVED ASSUMPTION`), phải đồng bộ sang `.sdd/shared_context.md` qua `/sdd-sync` · `Unresolved-decision owner`: Người 3 (`hyy04`) phối hợp Người 2 và Tech Lead (`@nangdvhe187101`).
- **Profile binding sử dụng:** Swift 6 + SwiftUI, Clean Architecture 6 SPM target (`ARCH-01`), lưu cục bộ bằng file JSON (`Codable`) ghi nguyên tử trong `Application Support` (`DATA-01`), không dùng DB/ORM/third-party package. Q6 (vị trí cụ thể `Application Support/WinNest/library.json` và phụ thuộc `embed-wine` T001) giữ `DEFERRED` đến `/sdd-plan`.

---

## 2. Actors & Roles

| Actor | Vai trò & giới hạn quyền |
| :--- | :--- |
| Người dùng cuối | Mở WinNest để xem danh sách ứng dụng Windows đã cài, trạng thái rỗng, màn hình chặn (có hành động "Thử lại"); không có hành động thêm/chạy/xóa app trong D1. |
| WinNest (`app-list`) | Đọc/lưu bền vững danh sách ứng dụng, kiểm tra đĩa bất đồng bộ/song song lúc mở app, sắp xếp hiển thị, tải biểu tượng/ảnh mặc định và xử lý an toàn lỗi dữ liệu theo `DATA-01`. |
| Hệ thống tệp cục bộ (macOS) | Lưu trữ dữ liệu danh sách, tệp biểu tượng và vị trí gói ứng dụng; trả trạng thái tồn tại hoặc lỗi quyền/I/O. |
| Caller nội bộ (test / D3, D4 tương lai) | Gọi luồng lưu mục ứng dụng bền vững theo hợp đồng nghiệp vụ của D1 để kiểm chứng độc lập và tích hợp sau này. |

---

## 3. Functional Requirements

### REQ-001: Tải danh sách và kiểm tra đĩa bất đồng bộ, song song có giới hạn thời gian
WHEN người dùng mở WinNest hoặc kích hoạt hành động "Thử lại" từ màn hình trạng thái chặn, the WinNest app-list system SHALL đọc dữ liệu danh sách ứng dụng và kiểm tra vị trí trên đĩa của từng mục một cách bất đồng bộ và song song (áp dụng giới hạn thời gian kiểm tra đĩa tối đa 3 giây cho mỗi mục theo NFR-01 để không cộng dồn tuyến tính và không chặn giao diện người dùng), đồng thời hiển thị trạng thái đang tải (`Loading`) cho đến khi hoàn tất.

### REQ-002: Không hiển thị trạng thái rỗng trong khi đang tải
WHILE the WinNest app-list system đang ở trạng thái đang tải (`Loading`), the WinNest app-list system SHALL không hiển thị trạng thái rỗng (`Empty`).

### REQ-003: Trạng thái rỗng hợp lệ
WHEN quá trình tải danh sách hoàn tất và dữ liệu danh sách chưa tồn tại (lần mở đầu) hoặc chứa 0 mục ứng dụng, the WinNest app-list system SHALL hiển thị trạng thái rỗng rõ ràng và không báo lỗi.

### REQ-004: Hiển thị dạng danh sách và sắp xếp tất định trong cùng một locale (A → Z)
WHEN quá trình tải danh sách hoàn tất và có ít nhất 1 mục ứng dụng hợp lệ, the WinNest app-list system SHALL hiển thị danh sách dưới dạng List sắp xếp tất định trong cùng một locale theo tên không phân biệt chữ hoa/thường theo ngôn ngữ hệ thống và thứ tự số tự nhiên (A → Z), sau đó theo `addedAt` (UTC tăng dần), và cuối cùng theo `id` theo thứ tự mã ký tự/byte (lexicographical, không phụ thuộc locale); mỗi mục hiển thị biểu tượng (hoặc ảnh mặc định), tên, phiên bản (chỉ khi khác rỗng sau cắt khoảng trắng đầu/cuối) và trạng thái khả dụng.

### REQ-005: Kiểm tra khả dụng trên đĩa tại thời điểm mở ứng dụng
WHEN the WinNest app-list system kiểm tra từng mục ứng dụng trên đĩa tại thời điểm tải danh sách (hỗ trợ đầy đủ đường dẫn UTF-8/Unicode, khoảng trắng kể cả khoảng trắng đầu/cuối, và symlink), the WinNest app-list system SHALL đánh dấu mục ở trạng thái `Available` nếu đích tồn tại và đọc được trong thời hạn NFR-01.

### REQ-006: Mục không còn tồn tại trên đĩa
IF đích của vị trí ứng dụng trên đĩa không còn tồn tại (đã bị xóa, bị di chuyển hoặc là symlink gãy), THEN the WinNest app-list system SHALL đánh dấu mục ở trạng thái `NotFoundOnDisk`, giữ nguyên bản ghi trong danh sách, hiển thị cảnh báo phân biệt rõ với lỗi quyền truy cập và tiếp tục hiển thị bình thường các mục ứng dụng khác.

### REQ-007: Mục không thể truy cập trên đĩa hoặc quá thời hạn kiểm tra
IF đích của vị trí ứng dụng không thể đọc/kiểm tra do thiếu quyền truy cập hệ điều hành, ổ đĩa rời chưa được gắn, hoặc quá thời hạn kiểm tra đĩa 3 giây/mục theo NFR-01, THEN the WinNest app-list system SHALL đánh dấu mục ở trạng thái `Inaccessible`, giữ nguyên bản ghi trong danh sách, hiển thị cảnh báo phân biệt rõ với trạng thái không còn tồn tại trên đĩa và tiếp tục hoàn tất tải để hiển thị bình thường các mục ứng dụng khác.

### REQ-008: Ảnh mặc định khi biểu tượng thiếu, lỗi hoặc vượt giới hạn
IF mục ứng dụng không có `iconPath`, `iconPath` rỗng/toàn khoảng trắng, tệp biểu tượng không tồn tại, không đọc được, thiếu quyền truy cập, không phải định dạng ảnh được hỗ trợ hoặc vượt quá giới hạn dung lượng NFR-03 (10 MiB), THEN the WinNest app-list system SHALL hiển thị ảnh mặc định cho mục đó và SHALL không làm thay đổi trạng thái khả dụng của ứng dụng hay gây lỗi các mục khác.

### REQ-009: Dữ liệu danh sách vượt giới hạn dung lượng
IF dữ liệu danh sách trên đĩa vượt quá giới hạn dung lượng NFR-02 (5 MiB), THEN the WinNest app-list system SHALL từ chối đọc toàn bộ tệp vào bộ nhớ, giữ nguyên tệp gốc trên đĩa (không tự sao lưu và không đặt lại về rỗng), và chỉ hiển thị màn hình cảnh báo trạng thái chặn `LoadBlockedError` (không hiển thị danh sách ứng dụng hay `Empty`) kèm thông báo lỗi an toàn và hành động "Thử lại".

### REQ-010: Kiểm tra trước `schemaVersion` — phiên bản định dạng mới hơn hoặc không tương thích
IF dữ liệu danh sách trong giới hạn NFR-02 đọc được trường `schemaVersion` là số nguyên dương lớn hơn phiên bản hỗ trợ hiện tại (`1`), THEN the WinNest app-list system SHALL dừng ngay trước khi phân tích cấu trúc `apps`, giữ nguyên dữ liệu gốc trên đĩa (không coi là dữ liệu bị hỏng, không tự sao lưu và không đặt lại về rỗng), và chỉ hiển thị màn hình cảnh báo trạng thái chặn `IncompatibleVersion` (không hiển thị danh sách ứng dụng hay `Empty`) kèm hướng dẫn cập nhật WinNest và hành động "Thử lại".

### REQ-011: Dữ liệu danh sách bị hỏng thực sự và phục hồi an toàn
IF dữ liệu danh sách trong giới hạn NFR-02 không thuộc trường hợp `schemaVersion > 1` của REQ-010 nhưng bị lỗi cú pháp/cấu trúc, bị cắt cụt, thiếu/sai kiểu hoặc `schemaVersion <= 0`, hoặc có bất kỳ mục nào thiếu trường bắt buộc (`id`, `name`, `bundlePath`, `addedAt`), có `id`/`name` rỗng sau cắt khoảng trắng đầu/cuối, có `bundlePath` rỗng/toàn khoảng trắng hay trùng `id` (so sánh sau khi cắt khoảng trắng đầu/cuối), THEN the WinNest app-list system SHALL kiểm tra số bản sao lưu tệp hỏng hiện có; khi nhỏ hơn giới hạn NFR-04 (5 bản), the WinNest app-list system SHALL bảo toàn nguyên trạng dữ liệu gốc sang một bản sao lưu riêng trước khi khởi tạo danh sách rỗng hợp lệ ở vị trí chính (để lần mở kế tiếp vào trạng thái `Empty` bình thường, không lặp lại cảnh báo hỏng), đưa giao diện về trạng thái rỗng và hiển thị cảnh báo an toàn (`CorruptedRecovered`). IF sao lưu bản gốc thành công nhưng bước ghi danh sách rỗng mới thất bại, THEN the WinNest app-list system SHALL giữ nguyên bản sao lưu đã tạo, không báo đã phục hồi và chỉ hiển thị màn hình trạng thái chặn `LoadBlockedError` (không hiển thị danh sách ứng dụng hay `Empty`) kèm hành động "Thử lại".

### REQ-012: Đạt trần bản sao lưu tệp hỏng hoặc sao lưu thất bại
IF dữ liệu danh sách bị hỏng theo REQ-011 nhưng số bản sao lưu tệp hỏng đã đạt giới hạn NFR-04 (5 bản) hoặc việc sao lưu bản gốc thất bại (đầy đĩa, thiếu quyền ghi), THEN the WinNest app-list system SHALL không tự động xóa bản sao lưu cũ, không ghi đè hay xóa dữ liệu gốc trên đĩa, và chỉ hiển thị màn hình trạng thái chặn `LoadBlockedError` (không hiển thị danh sách ứng dụng hay `Empty`) kèm hành động "Thử lại" và hướng dẫn dọn bớt bản sao lưu cũ tại đường dẫn tương đối không chứa PII (ví dụ `~/Library/Application Support/WinNest/`) hoặc khắc phục lỗi lưu trữ.

### REQ-013: Lỗi đọc tệp danh sách do quyền truy cập hoặc I/O
IF tệp danh sách tồn tại trong giới hạn NFR-02 nhưng không thể đọc do thiếu quyền truy cập hệ điều hành hoặc lỗi I/O (không xác định được nội dung có bị hỏng hay không), THEN the WinNest app-list system SHALL không coi là dữ liệu bị hỏng, không tự sao lưu và không đặt lại về rỗng, giữ nguyên tệp gốc trên đĩa và chỉ hiển thị màn hình trạng thái chặn `LoadBlockedError` (không hiển thị danh sách ứng dụng hay `Empty`) kèm thông báo lỗi an toàn và hành động "Thử lại".

### REQ-014: Lưu bền vững danh sách nguyên tử và idempotent (upsert giữ nguyên `addedAt`)
WHEN caller nội bộ yêu cầu lưu một mục ứng dụng hợp lệ vào danh sách bền vững, the WinNest app-list system SHALL cắt khoảng trắng đầu/cuối cho `id`, `name` và `version` (coi `version` rỗng sau cắt là không có phiên bản), giữ nguyên chuỗi gốc của `bundlePath` (và `iconPath` nếu khác khoảng trắng), cập nhật ghi đè mục cùng `id` trong khi giữ nguyên `addedAt` ban đầu của bản ghi đã lưu (chỉ dùng `addedAt` mới khi thêm mục chưa tồn tại), và ghi toàn bộ danh sách một cách nguyên tử để giữ nguyên dữ liệu giữa các lần đóng/mở WinNest.

### REQ-015: Từ chối lưu mục ứng dụng không hợp lệ
IF yêu cầu lưu mục ứng dụng có `id` hoặc `name` rỗng sau cắt khoảng trắng đầu/cuối, `bundlePath` rỗng hoặc chỉ chứa khoảng trắng, hoặc thiếu/sai định dạng `addedAt` (UTC), THEN the WinNest app-list system SHALL từ chối lưu, giữ nguyên dữ liệu danh sách hiện có trên đĩa và trả lỗi xác thực dữ liệu an toàn.

### REQ-016: Ghi lưu bền vững thất bại hoặc đang bị chặn bảo vệ dữ liệu
IF quá trình ghi danh sách bền vững thất bại (đầy đĩa, thiếu quyền ghi, lỗi I/O) hoặc dữ liệu danh sách hiện có trên đĩa đang ở trạng thái chặn bảo vệ dữ liệu theo `DATA-01` (vượt NFR-02, `schemaVersion > 1`, lỗi đọc quyền/I/O hoặc tệp hỏng chưa thể sao lưu theo REQ-012), THEN the WinNest app-list system SHALL không ghi đè tệp hiện có, giữ nguyên vẹn dữ liệu trên đĩa và trả lỗi lưu trữ an toàn.

### REQ-017: Bảo vệ thông tin lỗi và log
The WinNest app-list system SHALL không để lộ stack trace, username/PII, đường dẫn tuyệt đối nhạy cảm hay chi tiết kỹ thuật nội bộ trong thông báo lỗi người dùng, và SHALL mask PII trong log nếu có ghi log theo `SEC-01` và `ENG-02`.

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Quy mô, hiệu năng tải & chống treo | Hỗ trợ tối thiểu **200 mục ứng dụng**; đọc và kiểm tra trên ổ nội bộ **≤ 500 ms** với 200 mục (giá trị ban đầu, đo lại trên máy thử và chỉnh qua `/sdd-update` nếu cần); kiểm tra đĩa chạy bất đồng bộ, song song với **timeout 3 giây/mục** để không cộng dồn tuyến tính và không treo `Loading` vô hạn. |
| NFR-02 | Giới hạn dung lượng tệp danh sách | Tối đa **5 MiB** (5.242.880 byte). |
| NFR-03 | Giới hạn dung lượng tệp biểu tượng | Tối đa **10 MiB** (10.485.760 byte) mỗi mục ứng dụng. |
| NFR-04 | Giới hạn bản sao lưu tệp hỏng (`DATA-01`) | Tối đa **5 bản sao lưu**; không tự động xóa bản cũ. |
| NFR-05 | Toàn vẹn ghi & đồng thời (concurrency) | Ghi nguyên tử toàn bộ danh sách; D1 dùng chính sách `last-write-wins` (ghi chú bắt buộc: xem lại chính sách concurrency khi tích hợp D3/D4). |
| NFR-06 | Sắp xếp tất định trong cùng một locale | Cùng tập bản ghi và cùng locale luôn cho một thứ tự duy nhất (`name` localized case-insensitive natural → `addedAt` UTC tăng dần → `id` theo thứ tự mã ký tự/byte lexicographical không phụ thuộc locale). |

---

## 5. Data Model

*Mô tả nghiệp vụ technology-neutral; vị trí lưu trữ cụ thể (`library.json` trong `Application Support/WinNest/`) và cơ chế cài đặt chốt ở `PLAN.md`. Bộ trường `AppEntry` kế thừa `Q1 APPROVED ASSUMPTION` trong `CONTEXT.md` và cần đồng bộ sang `.sdd/shared_context.md` qua `/sdd-sync` sau đồng thuận Người 2 và Tech Lead.*

- **AppLibraryDocument:** `schemaVersion` (số nguyên dương, bắt buộc; D1 hỗ trợ `1`; **luôn kiểm tra trước khi phân tích `apps`**), `apps` (danh sách `AppEntry`, `id` không trùng lặp sau khi cắt khoảng trắng đầu/cuối).
- **AppEntry:**
  - `id` (chuỗi, bắt buộc, cắt khoảng trắng đầu/cuối, không rỗng sau cắt, duy nhất trong danh sách)
  - `name` (chuỗi, bắt buộc, cắt khoảng trắng đầu/cuối, không rỗng sau cắt; lưu sẵn để vẫn biết tên khi gói không truy cập được)
  - `version` (chuỗi, tùy chọn, cắt khoảng trắng đầu/cuối; rỗng sau cắt chuẩn hóa thành không có phiên bản; lưu sẵn trong danh sách)
  - `bundlePath` (chuỗi đường dẫn UTF-8, bắt buộc, không rỗng/không toàn khoảng trắng; **không cắt khoảng trắng đầu/cuối**, giữ nguyên chuỗi gốc)
  - `iconPath` (chuỗi đường dẫn UTF-8, tùy chọn; rỗng/toàn khoảng trắng coi là không có biểu tượng, nếu hợp lệ thì **giữ nguyên chuỗi gốc**)
  - `addedAt` (mốc thời gian UTC chuẩn ISO-8601, bắt buộc; giữ nguyên giá trị ban đầu khi upsert mục trùng `id`)
- **AppAvailability** (tính khi tải danh sách, không lưu bền vững): `Available` | `NotFoundOnDisk` | `Inaccessible`.
- **AppLibraryViewState:** `Loading` | `Empty` | `Populated` | `CorruptedRecovered` | `IncompatibleVersion` (chỉ màn hình chặn + "Thử lại") | `LoadBlockedError` (chỉ màn hình chặn + "Thử lại").
- **Bảo vệ dữ liệu (`DATA-01`):** Không tự xóa bản ghi mất/khó truy cập đĩa, không tự xóa bản sao lưu tệp hỏng cũ, không tự reset hoặc ghi đè khi tệp > 5 MiB, `schemaVersion > 1`, lỗi đọc quyền/I/O, hoặc không thể sao lưu tệp hỏng.

---

## 6. Error Handling

| Điều kiện lỗi | Hành vi hiển thị & khắc phục | Bảo toàn dữ liệu (`DATA-01`) | REQ |
| :--- | :--- | :--- | :--- |
| Mục không còn tồn tại / symlink gãy | Gắn `NotFoundOnDisk`, cảnh báo riêng, các mục khác bình thường | Giữ nguyên bản ghi, không tự xóa | REQ-006 |
| Mục thiếu quyền / ổ rời chưa gắn / quá 3 giây | Gắn `Inaccessible`, cảnh báo riêng, tiếp tục hiển thị mục khác | Giữ nguyên bản ghi, không tự xóa | REQ-007 |
| Biểu tượng thiếu, rỗng, hỏng, thiếu quyền, > 10 MiB | Dùng ảnh mặc định; không đổi `AppAvailability` | Không sửa danh sách | REQ-008 |
| Tệp danh sách > 5 MiB | Chỉ hiện màn hình chặn `LoadBlockedError` + "Thử lại" | Giữ nguyên tệp gốc, không sao lưu/reset | REQ-009 |
| `schemaVersion > 1` (kiểm trước `apps`) | Chỉ hiện màn hình chặn `IncompatibleVersion` + hướng dẫn cập nhật + "Thử lại" | Dừng trước khi đọc `apps`, giữ nguyên tệp gốc | REQ-010 |
| Tệp hỏng thực sự (< 5 bản sao lưu) | Sao lưu bản gốc, ghi danh sách rỗng hợp lệ, hiện `CorruptedRecovered` (lần mở sau vào `Empty`); nếu ghi tệp rỗng lỗi → `LoadBlockedError` + "Thử lại" | Bảo toàn nguyên trạng bản gốc trước khi thay vị trí chính | REQ-011 |
| Tệp hỏng (đủ 5 bản sao lưu hoặc sao lưu lỗi) | Chỉ hiện `LoadBlockedError` + "Thử lại" + hướng dẫn đường dẫn tương đối không chứa PII (`~/Library/Application Support/WinNest/`) | Không xóa bản cũ, giữ nguyên tệp gốc | REQ-012 |
| Lỗi quyền truy cập / I/O khi đọc tệp danh sách | Chỉ hiện `LoadBlockedError` + "Thử lại" | Không coi là hỏng, giữ nguyên tệp gốc | REQ-013 |
| Dữ liệu lưu không hợp lệ | Từ chối lưu, trả lỗi xác thực an toàn | Dữ liệu đĩa không đổi | REQ-015 |
| Lỗi ghi I/O / đầy đĩa hoặc tệp bị chặn `DATA-01` | Từ chối ghi đè, trả lỗi lưu trữ an toàn | Dữ liệu hiện có trên đĩa còn nguyên vẹn | REQ-016 |

Mọi thông báo lỗi không lộ stack trace, username/PII hay chi tiết nội bộ (`REQ-017`, `SEC-01`, `ENG-02`).

---

## 7. Acceptance Criteria

| ID | Tiêu chí kiểm chứng | Liên kết |
| :--- | :--- | :--- |
| AC-01 | Mở WinNest (hoặc bấm "Thử lại") khi đang tải → hiển thị `Loading`, không nhấp nháy sang `Empty`; đường dẫn chậm bị timeout sau 3 giây/mục (chạy song song không cộng dồn tuyến tính), không treo UI hay `Loading` vô hạn. | REQ-001, REQ-002, NFR-01 |
| AC-02 | Lần mở đầu chưa có dữ liệu danh sách hoặc danh sách 0 mục → hiển thị `Empty`, không báo lỗi. | REQ-003 |
| AC-03 | Danh sách nhiều mục (trùng tên, hoa/thường, số tự nhiên, có/không `version`) → hiển thị List tất định trong cùng một locale theo `name` → `addedAt` → `id` (lexicographical/byte); ẩn phần phiên bản khi `version` rỗng/toàn khoảng trắng. | REQ-004, NFR-06 |
| AC-04 | Mục hợp lệ (UTF-8, khoảng trắng kể cả đầu/cuối trong `bundlePath`, symlink hợp lệ) → `Available`. | REQ-005 |
| AC-05 | Mục bị xóa/di chuyển/broken symlink → `NotFoundOnDisk`, cảnh báo riêng, bản ghi giữ nguyên, các mục khác bình thường. | REQ-006 |
| AC-06 | Mục thiếu quyền đọc, ổ rời chưa gắn hoặc kiểm tra đĩa quá 3 giây → `Inaccessible`, cảnh báo khác với `NotFoundOnDisk`, bản ghi giữ nguyên, các mục khác vẫn hoàn tất hiển thị. | REQ-007, NFR-01 |
| AC-07 | Biểu tượng thiếu/`iconPath` toàn khoảng trắng/hỏng/thiếu quyền/sai định dạng/> 10 MiB → ảnh mặc định, `AppAvailability` không đổi. | REQ-008, NFR-03 |
| AC-08 | Tệp danh sách > 5 MiB → chỉ hiện màn hình chặn `LoadBlockedError` (không hiện List/`Empty`) + "Thử lại"; tệp gốc giữ nguyên. | REQ-009, NFR-02 |
| AC-09 | Tệp có `schemaVersion > 1` (kể cả cấu trúc `apps` khác bản 1) → dừng ngay trước khi phân tích `apps`, chỉ hiện màn hình chặn `IncompatibleVersion` + hướng dẫn cập nhật + "Thử lại"; tệp gốc giữ nguyên. | REQ-010 |
| AC-10 | Tệp thiếu/sai kiểu/`schemaVersion <= 0`, lỗi cú pháp/cắt cụt, thiếu trường bắt buộc hoặc trùng `id` (sau cắt khoảng trắng) với < 5 bản sao lưu → sao lưu bản gốc, ghi tệp rỗng hợp lệ, hiện `CorruptedRecovered` (lần mở sau vào `Empty` không lặp cảnh báo); nếu bước ghi tệp rỗng lỗi → giữ bản sao lưu và hiện `LoadBlockedError` + "Thử lại". | REQ-011, NFR-04 |
| AC-11 | Như AC-10 khi đã có đủ 5 bản sao lưu hoặc sao lưu lỗi → không xóa bản cũ, không ghi đè tệp gốc, chỉ hiện `LoadBlockedError` + "Thử lại" + hướng dẫn đường dẫn tương đối không chứa PII. | REQ-012, NFR-04 |
| AC-12 | Tệp danh sách tồn tại nhưng bị từ chối quyền đọc / lỗi I/O → chỉ hiện `LoadBlockedError` + "Thử lại", không coi là hỏng, tệp gốc giữ nguyên. | REQ-013 |
| AC-13 | Lưu mục hợp lệ (cắt khoảng trắng `id`/`name`/`version`, giữ nguyên chuỗi gốc `bundlePath`/`iconPath`), upsert cùng `id` giữ nguyên `addedAt` ban đầu, đóng/mở lại WinNest giữ nguyên dữ liệu. | REQ-014, NFR-05 |
| AC-14 | Lưu mục có `id`/`name` rỗng sau cắt, `bundlePath` rỗng/toàn khoảng trắng, hoặc thiếu/sai `addedAt` → từ chối lưu, dữ liệu đĩa không đổi. | REQ-015 |
| AC-15 | Ghi lưu lỗi I/O, đầy đĩa, hoặc tệp hiện có đang ở trạng thái chặn `DATA-01` → không ghi đè, dữ liệu đĩa giữ nguyên, trả lỗi an toàn. | REQ-016, NFR-05 |
| AC-16 | Danh sách mẫu 200 mục trên ổ nội bộ đọc và kiểm tra song song hoàn tất trong ≤ 500 ms. | NFR-01 |
| AC-17 | Mọi thông báo lỗi và màn hình chặn (gồm hướng dẫn thư mục ở REQ-012) không lộ stack trace, username/PII hay đường dẫn tuyệt đối nhạy cảm. | REQ-017 |

---

## 8. Out of Scope

- **Chức năng ngoài D1:** D5 (xoá app), D2 (chạy/dừng), D3 (kéo thả `.wapp`/thư mục), D4 (màn hình tạo gói), D6 (cài đặt từng app), D7 (xem log/chẩn đoán), D8 (icon Dock/Launchpad), D9 (mở ổ `C:` Finder), C4 (đăng ký đuôi `.wapp`).
- **UI & vận hành ngoài bản đầu D1:** Hiển thị dạng lưới (Grid), tìm kiếm, tùy chọn sắp xếp khác A → Z, theo dõi thay đổi thư mục nền liên tục (D1 chỉ kiểm tra đĩa khi tải danh sách), nút thêm ứng dụng tạm trên UI.
- **Chi tiết chuyển sang `PLAN.md` hoặc giai đoạn tích hợp:** Đường dẫn cụ thể `Application Support/WinNest/library.json` và cơ chế triển khai ghi nguyên tử (Q6 `DEFERRED`), đồng bộ ghi đa tiến trình nâng cao ngoài `last-write-wins` (xem lại khi tích hợp D3/D4).

---

## Feature Lock

- Locked scope: Đọc và lưu bền vững danh sách ứng dụng Windows đã cài (cắt khoảng trắng `id`/`name`/`version`, giữ nguyên `bundlePath`/`iconPath`, upsert giữ nguyên `addedAt`); hiển thị `Loading`, `Empty` và List sắp xếp tất định trong cùng một locale A → Z (`name` → `addedAt` → `id` lexicographical); kiểm tra đĩa bất đồng bộ, song song (timeout 3 giây/mục) tách 3 trạng thái (`Available`, `NotFoundOnDisk`, `Inaccessible`); ảnh mặc định cho biểu tượng thiếu/lỗi; kiểm `schemaVersion` trước `apps`; màn hình trạng thái chặn có hành động "Thử lại" cho tệp > 5 MiB, `schemaVersion > 1`, lỗi đọc quyền/I/O và tệp hỏng không thể sao lưu; phục hồi tệp hỏng bảo toàn bản gốc tối đa 5 bản (không tự xóa bản cũ).
- Deferred work: D5, D2, D3, D4, D6, D7, D8, D9, C4; hiển thị Grid/tìm kiếm/sắp xếp khác; theo dõi thư mục nền; xem lại chính sách concurrency đa tiến trình khi tích hợp D3/D4; chi tiết bố cục lưu trữ Q6 cho `PLAN.md`.
- Change path: `/sdd-update --feature=app-list --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature `app-list` only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| # | Kịch bản Pre-mortem / Domain walkthrough | Tác động | Disposition |
| :--- | :--- | :--- | :--- |
| 1 | Tệp của WinNest bản mới (`schemaVersion > 1`) có cấu trúc `apps` mới bị phân tích trước `schemaVersion` rồi bị nhận nhầm là tệp hỏng và reset. | Mất dữ liệu hợp lệ của người dùng (`DATA-01`). | **Clarified rule:** `REQ-010` kiểm tra `schemaVersion` trước khi phân tích `apps`; `> 1` dừng ngay ở `IncompatibleVersion`; `<= 0`/thiếu/sai kiểu mới vào `REQ-011`. |
| 2 | Lỗi quyền truy cập hoặc I/O khi đọc tệp danh sách bị hiểu nhầm là tệp hỏng và tự reset về rỗng. | Mất dữ liệu hiển thị dù tệp vẫn lành. | **Clarified rule:** `REQ-013` tách riêng lỗi đọc quyền/I/O khỏi tệp hỏng; chỉ hiện `LoadBlockedError` + "Thử lại", giữ nguyên tệp gốc (`DATA-01`). |
| 3 | Tệp danh sách quá lớn hoặc ảnh biểu tượng hàng trăm MiB gây tràn bộ nhớ lúc mở app. | Treo/crash WinNest ngay khi khởi động. | **Clarified rule:** `REQ-009` + `NFR-02` (> 5 MiB vào `LoadBlockedError`, giữ nguyên tệp gốc); `REQ-008` + `NFR-03` (> 10 MiB dùng ảnh mặc định). |
| 4 | Ổ rời/ổ mạng phản hồi chậm hoặc treo khiến màn hình `Loading` đứng vô hạn hoặc cộng dồn chậm tuyến tính. | Người dùng không mở được danh sách ứng dụng. | **Clarified rule:** `REQ-001`, `REQ-002`, `REQ-007`, `NFR-01` (kiểm tra bất đồng bộ, song song, timeout 3 giây/mục → `Inaccessible`, không chặn mục khác). |
| 5 | Tệp hỏng lặp lại nhiều lần hoặc lỗi ở bước ghi tệp rỗng sau khi đã sao lưu bản gốc; hoặc người dùng kẹt ở màn hình chặn không có cách thử lại. | Đầy đĩa, mất bản sao lưu cũ, báo phục hồi sai hoặc bế tắc UX. | **Clarified rule:** `REQ-011` (ghi tệp rỗng lỗi → giữ bản sao lưu, vào `LoadBlockedError`), `REQ-012` (trần 5 bản không tự xóa cũ, hướng dẫn đường dẫn tương đối không PII), mọi màn hình chặn có "Thử lại". |
| 6 | Cắt khoảng trắng `bundlePath` làm hỏng đường dẫn macOS hợp lệ; hoặc upsert thay `addedAt` làm nhảy thứ tự sắp xếp khi trùng tên. | Báo sai `NotFoundOnDisk` hoặc danh sách bị nhảy vị trí. | **Clarified rule:** `REQ-014` + `REQ-015` giữ nguyên chuỗi gốc `bundlePath`/`iconPath` và giữ nguyên `addedAt` ban đầu khi upsert. |
| 7 | Tác vụ lưu mới vô tình ghi đè tệp đang bị chặn `DATA-01`; hoặc hai phiên bản WinNest cùng ghi; hoặc lệch trường `manifest.json` của Người 2. | Mất dữ liệu (`DATA-01`) hoặc lệch schema khi tích hợp D3/D4. | **Clarified rule + Deferred + Approved assumption:** `REQ-016` chặn ghi đè tệp bảo vệ `DATA-01`; `NFR-05` giữ `last-write-wins` cho D1 (xem lại khi tích hợp D3/D4); `Q1` đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` sau đồng thuận Người 2 & Tech Lead. |

---

## Changelog

### v1.0.0 (2026-12-04) — DRAFT
- Khởi tạo và hoàn thiện bản nháp `SPEC.md` cho `app-list` (D1) từ `CONTEXT.md` v0.1.0 (`APPROVED`), xác nhận Clarification-First và bổ sung review (kiểm `schemaVersion` trước `apps`, giữ nguyên `bundlePath`/`iconPath`, màn hình trạng thái chặn kèm "Thử lại", timeout 3 giây/mục song song, sắp xếp tất định trong cùng locale với `id` lexicographical, upsert giữ `addedAt`, tách AC-16/AC-17).

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/app-list/SPEC.md` v1.0.0 (`DRAFT`, 17 REQ, 6 NFR, 17 AC)
- Recommendation: Chạy `/sdd-lint --feature=app-list` để kiểm định độc lập cú pháp EARS/REQ/edge case, sau đó Human reviewer có thẩm quyền duyệt khóa `SPEC.md` bằng `/sdd-review --feature=app-list --artifact=spec --status=APPROVED ...` để chuyển sang `APPROVED & LOCKED` trước khi chạy `/sdd-plan --feature=app-list`.
- Evidence: `.sdd/features/app-list/CONTEXT.md` v0.1.0 (`APPROVED`, `hyy04`, `2026-12-04T20:33:57+07:00`); xác nhận Clarification-First và 5 nhóm điều chỉnh review ngày 2026-12-04; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `.sdd/constraints/{global,business,safety}.md`.
- Risks and assumptions: (1) `AppEntry` dùng `Q1 APPROVED ASSUMPTION`, cần đồng thuận Người 2 + Tech Lead và đồng bộ `.sdd/shared_context.md` qua `/sdd-sync`; (2) Ngưỡng 500 ms / 200 mục và timeout 3 giây/mục (`NFR-01`) là giá trị ban đầu cần đo lại trên máy thật; (3) Chính sách `last-write-wins` (`NFR-05`) đủ cho D1 nhưng phải rà soát lại khi tích hợp D3/D4; (4) `PLAN.md`/`TASKS.md` và code vẫn phụ thuộc Q6 và `embed-wine` T001.
- Alternatives considered: (1) Phân tích toàn bộ JSON trước rồi mới kiểm `schemaVersion` — bị loại vì dễ báo nhầm tệp bản mới là tệp hỏng (`DATA-01`); (2) Cắt khoảng trắng `bundlePath` — bị loại vì macOS cho phép khoảng trắng đầu/cuối trong đường dẫn; (3) Kiểm tra đĩa tuần tự không timeout — bị loại vì nguy cơ treo `Loading` vô hạn trên ổ rời chậm.
- Required human decision: Chạy `/sdd-lint --feature=app-list`, kiểm tra 17 REQ, 6 NFR, 17 AC, Feature Lock và Adversarial Quality Pass; sau đó ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` (không tự đặt `APPROVED & LOCKED` thay Human).

## Human Final Review

- Status: APPROVED
- Decision: Duyet va khoa SPEC.md v1.0.0 cho app-list (D1): 17 REQ, 6 NFR, 17 AC da pass /sdd-lint (0 ERROR); chuyen W-01..W-04 sang PLAN.md (W-03: luu tao moi schemaVersion=1 khi chua co tep, chan ghi de khi tep dang hong theo DATA-01)
- Reviewer: hyy04
- Reviewed at: 2026-12-04T21:42:17+07:00
- Follow-up: /sdd-plan --feature=app-list
