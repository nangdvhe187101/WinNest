# SPEC — delete-app

# Version: 1.0.0
# Status: APPROVED & LOCKED
# Feature: delete-app
# Owner: Người 3 (hyy04)
# Depth: FORMAL
# Risk posture: high
# Architecture Profile: .sdd/architecture-profile.md v2.0.0 (APPROVED)
# Constitution: CONSTITUTION.md v2.1.0 (LOCKED & APPROVED)
# Ngày tạo: 2026-12-05

---

## 1. Context & Goal

Chức năng D5 (`delete-app`) cho phép người dùng xoá từng ứng dụng Windows khỏi danh sách ứng dụng đã cài với hộp thoại xác nhận bắt buộc, cơ chế chuyển dữ liệu vào Thùng rác có thể khôi phục và các bất biến an toàn `DATA-01` theo [CONTEXT.md](./CONTEXT.md) (`APPROVED`, `hyy04`, `2026-12-04T23:54:04+07:00`).

- **Methodology Profile (kế thừa từ CONTEXT):** `Depth: FORMAL` · `Risk posture: high` · `High-risk review route`: `Human Final Review` bắt buộc qua `/sdd-review`, kiểm soát an toàn dữ liệu `DATA-01`/`.sdd/constraints/safety.md` và Human checkpoint trước mọi kiểm thử xoá đĩa thật trên macOS · `Decision owner`: Người 3 (`hyy04`).
- **Profile binding & giới hạn đã biết:** Swift 6 + SwiftUI, Clean Architecture 6 SPM target (`ARCH-01`), lưu JSON cục bộ ghi nguyên tử trong `Application Support` (`DATA-01`), không dùng DB/ORM/third-party package. D5 mở rộng thao tác gỡ bản ghi mới mà không sửa hành vi đọc/upsert đã khoá của `app-list` v1.0.0. Giới hạn đã biết: (1) theo `wine-run-exe` `REQ-010`, kiểm tra trạng thái chạy chỉ nhận biết phiên khởi tạo trong lần mở WinNest hiện tại; (2) kernel-level TOCTOU race từ tiến trình ngoài sau bước xác minh đường dẫn ngay trước lời gọi Thùng rác hệ điều hành là giới hạn của POSIX/macOS ngoài kiểm soát user-space; (3) khoá tác vụ Thùng rác quá hạn ở `REQ-014` chỉ tồn tại trong bộ nhớ của phiên WinNest hiện tại (khi thoát và mở lại WinNest, hệ thống kiểm tra lại trạng thái đĩa từ đầu theo D1); (4) đường dẫn vùng quản lý cụ thể (`Q6`) và phụ thuộc `embed-wine/T001` + `app-list` giữ `DEFERRED` đến `/sdd-plan`.

---

## 2. Actors & Roles

| Actor | Vai trò & giới hạn quyền |
| :--- | :--- |
| Người dùng cuối | Chọn xoá đúng một ứng dụng, chọn mức thao tác trong hộp thoại xác nhận, huỷ hoặc xác nhận, hoặc bấm "Thử gỡ lại khỏi danh sách"/Đóng khi `Failed`. |
| WinNest (`delete-app`) | Kiểm tra điều kiện an toàn, hiển thị hộp thoại xác nhận, chuyển thư mục/gói riêng vào Thùng rác bất đồng bộ, xác minh sau Thùng rác, đọc-sửa-ghi nguyên tử danh sách và bảo toàn `INV-01`–`INV-07`. |
| Hệ thống tệp & Thùng rác (macOS) | Kiểm tra đường dẫn thực/inode/symlink, chuyển nguyên khối thư mục ứng dụng vào Thùng rác và lưu danh sách nguyên tử. |
| Nguồn trạng thái chạy (`wine-run-exe` / D2) | Cung cấp trạng thái ứng dụng có phiên đang chạy trong lần mở hiện tại qua ranh giới kiểm tra trừu tượng. |

---

## 3. Functional Requirements

### REQ-001: Mở hộp thoại xác nhận bắt buộc với mặc định an toàn
WHEN người dùng khởi phát thao tác xoá cho đúng một ứng dụng khi hệ thống đang ở `Idle` và mục đó không bị khoá bởi tác vụ Thùng rác quá hạn đang chạy nền, the WinNest delete-app system SHALL chuyển sang `Confirming` và hiển thị hộp thoại xác nhận nêu tên ứng dụng, chọn mặc định mức "Chỉ gỡ khỏi danh sách" (`removeFromListOnly`), kèm nút Huỷ và nút Xác nhận.

### REQ-002: Mô tả phạm vi tác động an toàn trong hộp thoại xác nhận
The WinNest delete-app system SHALL mô tả rõ phạm vi dữ liệu bị tác động trong hộp thoại xác nhận theo mức đang chọn, chỉ sử dụng đường dẫn tương đối đã ẩn username nếu cần và SHALL không tính dung lượng thư mục đệ quy khi mở hộp thoại.

### REQ-003: Điều kiện bật tuỳ chọn "Xoá cả dữ liệu ứng dụng"
WHERE ứng dụng ở trạng thái `Available`, không đang chạy, thỏa `INV-02` và `INV-03` (`Trong vùng quản lý`, loại trừ mọi vùng dùng chung của WinNest) và không trùng hoặc lồng đường dẫn với bất kỳ mục nào khác theo `INV-04`, the WinNest delete-app system SHALL cho phép người dùng chọn mức "Xoá cả dữ liệu ứng dụng" (`deleteAppData`) trong hộp thoại xác nhận.

### REQ-004: Giới hạn về "Chỉ gỡ khỏi danh sách" khi không đủ điều kiện xoá đĩa
IF ứng dụng nằm ngoài vùng quản lý (`INV-02`/`INV-03`), ở trạng thái `NotFoundOnDisk`, ở trạng thái `Inaccessible`, hoặc trùng/lồng đường dẫn với mục khác theo `INV-04`, THEN the WinNest delete-app system SHALL vô hiệu hoá tuỳ chọn `deleteAppData` trong hộp thoại xác nhận, chỉ cho phép chọn `removeFromListOnly` và hiển thị giải thích/cảnh báo tương ứng.

### REQ-005: Huỷ hoặc đóng hộp thoại xác nhận
WHEN người dùng bấm Huỷ hoặc đóng hộp thoại xác nhận ở trạng thái `Confirming`, the WinNest delete-app system SHALL trở về `Idle` và SHALL không thực hiện bất kỳ thay đổi nào trên đĩa hay danh sách (`INV-01`).

### REQ-006: Khoá thao tác xoá trùng lặp trong lúc đang xoá
WHILE the WinNest delete-app system đang ở trạng thái `Deleting`, the WinNest delete-app system SHALL hiển thị trạng thái đang xoá trên mục đang xử lý và SHALL vô hiệu hoá mọi thao tác khởi phát xoá mới trên toàn danh sách cho tới khi lượt xoá hiện tại kết thúc.

### REQ-007: Thực thi "Chỉ gỡ khỏi danh sách"
WHEN người dùng xác nhận mức `removeFromListOnly`, the WinNest delete-app system SHALL chuyển sang `Deleting`, kiểm tra lại trạng thái chạy và trạng thái chặn `DATA-01`, đọc lại bản danh sách mới nhất từ đĩa (`NFR-03`), lọc bỏ bản ghi có cùng `id` (nếu `id` đã không còn trong danh sách thì đồng bộ lại danh sách mà không báo lỗi), ghi toàn bộ danh sách một cách nguyên tử mà không thay đổi tệp nào trên đĩa, rồi chuyển sang `Completed` (chuyển giao diện về `Empty` nếu danh sách còn 0 mục).

### REQ-008: Thực thi "Xoá cả dữ liệu ứng dụng" và xác minh sau Thùng rác
WHEN người dùng xác nhận mức `deleteAppData`, the WinNest delete-app system SHALL chuyển sang `Deleting`, kiểm tra lại toàn bộ điều kiện an toàn (`INV-02`–`INV-04`, không chạy, `Available`, bản ghi còn trong danh sách, không bị chặn `DATA-01`) trên chính đường dẫn đã xác minh và từ chối ngay nếu đường dẫn đích là symlink tại thời điểm thực thi, chuyển duy nhất thư mục/gói riêng đó vào Thùng rác hệ điều hành bất đồng bộ (giới hạn chờ 30 giây theo `NFR-02`, bảo toàn nguyên vẹn đích ngoài của mọi symlink bên trong theo `INV-05`), xác minh bước Thùng rác báo thành công và đường dẫn gốc không còn tồn tại trên đĩa (hoặc có xác nhận đích hợp lệ trong Thùng rác theo `INV-06`), rồi mới đọc lại danh sách mới nhất từ đĩa, lọc bỏ `id` và ghi nguyên tử sang `Completed` (`Empty` nếu còn 0 mục).

### REQ-009: Chặn xoá khi ứng dụng đang chạy
IF ứng dụng đang có phiên chạy hoạt động theo nguồn kiểm tra phiên chạy hiện tại (tại lúc khởi phát hoặc lúc kiểm tra lại trước `Deleting`), THEN the WinNest delete-app system SHALL chuyển sang `Blocked` với 0 thay đổi trên đĩa và danh sách (`INV-01`) và hiển thị thông báo yêu cầu người dùng đóng ứng dụng trước khi xoá.

### REQ-010: Chặn xoá khi danh sách đang ở trạng thái chặn `DATA-01`
IF dữ liệu danh sách hiện có trên đĩa đang ở trạng thái chặn bảo vệ `DATA-01` (vượt 5 MiB, `schemaVersion > 1`, lỗi đọc quyền/I/O, hoặc tệp hỏng chưa phục hồi theo `app-list` SPEC), THEN the WinNest delete-app system SHALL chuyển sang `Blocked` với 0 thay đổi trên đĩa và danh sách (`INV-01`, `INV-07`), không ghi đè tệp hiện có và hiển thị thông báo lỗi an toàn.

### REQ-011: Chặn xoá khi trạng thái thay đổi giữa `Confirming` và `Deleting` (TOCTOU)
IF ở bước kiểm tra lại ngay trước khi thực thi mức `deleteAppData`, bản ghi đã không còn trong danh sách, mục đột ngột chuyển sang `NotFoundOnDisk` hoặc `Inaccessible`, hoặc đường dẫn không còn thỏa `INV-02`–`INV-04` (bao gồm đích bị tráo thành symlink tại thời điểm thực thi), THEN the WinNest delete-app system SHALL dừng ở `Blocked` với 0 thay đổi trên đĩa và danh sách (`INV-01`), làm mới trạng thái mục/danh sách tương ứng và thông báo trạng thái đã thay đổi để người dùng xác nhận lại.

> Ghi chú làm rõ khác biệt với `REQ-007`: khác với `removeFromListOnly` có tính idempotent khi bản ghi đã biến mất, ở `deleteAppData` người dùng xác nhận dựa trên giả định dữ liệu trên đĩa còn khớp bản ghi nên phải dừng `Blocked` và đồng bộ lại danh sách thay vì tự hoàn tất.

### REQ-012: Lỗi bước đưa vào Thùng rác hoặc xác minh sau Thùng rác thất bại
IF thao tác chuyển vào Thùng rác thất bại trong hạn 30 giây (ổ đĩa không hỗ trợ Thùng rác, thiếu quyền, lỗi I/O) hoặc sau khi Thùng rác báo thành công nhưng đường dẫn gốc vẫn còn tồn tại trên đĩa (`INV-06`), THEN the WinNest delete-app system SHALL dừng ở `Blocked`, SHALL không thực hiện xoá vĩnh viễn tự động, giữ nguyên cả đĩa lẫn bản ghi danh sách (`INV-01`) và hiển thị thông báo lỗi an toàn.

### REQ-013: Quá thời gian chờ bước Thùng rác (30 giây)
IF thao tác chuyển vào Thùng rác vượt quá 30 giây (`NFR-02`), THEN the WinNest delete-app system SHALL chuyển sang `Failed(diskOutcome: unknown)`, ghi nhận mục đó có tác vụ Thùng rác quá hạn đang chạy nền, SHALL không thực hiện xoá vĩnh viễn, giữ nguyên bản ghi và thông báo quá thời gian chờ cần kiểm tra lại (không khẳng định chắc chắn hệ điều hành đã dừng hẳn bước đĩa).

### REQ-014: Khoá xoá riêng mục còn tác vụ Thùng rác quá hạn đang chạy nền
WHILE một mục vẫn còn tác vụ Thùng rác quá hạn từ `REQ-013` chưa kết thúc ở nền trong phiên WinNest hiện tại (sau khi người dùng bấm Đóng quay về `Idle`), the WinNest delete-app system SHALL khoá không cho khởi phát thao tác xoá mới trên chính mục đó (các mục khác hoạt động bình thường).

### REQ-015: Hoàn tất muộn của tác vụ Thùng rác quá hạn chạy nền
WHEN tác vụ Thùng rác quá hạn đang chạy nền của một mục theo `REQ-013` kết thúc, the WinNest delete-app system SHALL gỡ khoá nền cho mục đó và làm mới trạng thái khả dụng đĩa mà SHALL không tự gỡ bản ghi âm thầm: nếu bước Thùng rác hoàn tất thành công thì cập nhật trạng thái mục sang `NotFoundOnDisk`, còn nếu thất bại thì làm mới theo thực tế đĩa (giữ `Available` nếu còn tồn tại và đọc được) và cho phép người dùng khởi phát xoá lại.

### REQ-016: Ghi danh sách thất bại sau khi Thùng rác và xác minh đã thành công
IF bước Thùng rác kèm xác minh sau Thùng rác theo `REQ-008` đã thành công nhưng bước ghi cập nhật danh sách thất bại (đầy đĩa, thiếu quyền ghi, lỗi I/O hoặc danh sách vừa bị chặn `DATA-01`), THEN the WinNest delete-app system SHALL chuyển sang `Failed(diskOutcome: trashed)`, giữ nguyên dữ liệu danh sách trước đó trên đĩa và hiển thị thông báo rõ dữ liệu đã vào Thùng rác còn bản ghi chưa gỡ được kèm nút "Thử gỡ lại khỏi danh sách" và nút Đóng.

### REQ-017: Thử gỡ lại khỏi danh sách từ trạng thái `Failed(diskOutcome: trashed)`
WHEN người dùng bấm "Thử gỡ lại khỏi danh sách" từ `Failed(diskOutcome: trashed)`, the WinNest delete-app system SHALL chuyển sang `Deleting(retryListOnly)` (khoá thao tác xoá toàn danh sách theo `REQ-006`), đọc lại bản danh sách mới nhất từ đĩa (`NFR-03`), lọc bỏ đúng `id` và ghi nguyên tử mà SHALL không động lại vào dữ liệu trên đĩa, rồi chuyển sang `Completed` (`Empty` nếu còn 0 mục).

### REQ-018: Đóng thông báo `Failed(diskOutcome: trashed)` và đồng bộ trạng thái đĩa
WHEN người dùng bấm Đóng từ `Failed(diskOutcome: trashed)` thay vì thử gỡ lại, the WinNest delete-app system SHALL trở về `Idle` và làm mới trạng thái hiển thị của mục đó thành `NotFoundOnDisk` để khớp thực tế đĩa.

### REQ-019: Ghi danh sách thất bại ở chế độ `removeFromListOnly`
IF bước ghi cập nhật danh sách thất bại ở chế độ `removeFromListOnly` (`REQ-007`), THEN the WinNest delete-app system SHALL giữ nguyên vẹn dữ liệu danh sách hợp lệ trước đó trên đĩa (ghi nguyên tử), chuyển sang `Failed(diskOutcome: notModified)` và hiển thị thông báo lỗi an toàn.

### REQ-020: Ghi danh sách thất bại khi thử gỡ lại từ `Failed(diskOutcome: trashed)`
IF bước ghi cập nhật danh sách thất bại khi người dùng bấm "Thử gỡ lại khỏi danh sách" (`REQ-017`), THEN the WinNest delete-app system SHALL giữ nguyên vẹn dữ liệu danh sách hợp lệ trước đó trên đĩa (ghi nguyên tử), quay lại `Failed(diskOutcome: trashed)` (giữ nguyên hai nút "Thử gỡ lại khỏi danh sách" và Đóng) và hiển thị thông báo lỗi an toàn.

### REQ-021: Không hiển thị tên hoặc logo lớp tương thích trên giao diện WinNest
The WinNest delete-app system SHALL không hiển thị chữ "Wine" hay logo Wine trong mọi giao diện, nút bấm, hộp thoại xác nhận, trạng thái và thông báo do WinNest hiển thị (theo `wine-run-exe` `REQ-011`; không bao gồm hộp thoại hệ thống của macOS nằm ngoài kiểm soát của WinNest).

### REQ-022: Bảo vệ thông tin lỗi và log
The WinNest delete-app system SHALL không để lộ stack trace, username/PII, đường dẫn tuyệt đối nhạy cảm hay chi tiết kỹ thuật nội bộ trong hộp thoại xác nhận và thông báo lỗi do WinNest hiển thị, và SHALL mask PII nếu có ghi log theo `SEC-01` và `ENG-02`.

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Phản hồi mở hộp thoại & gỡ bản ghi | Mở hộp thoại xác nhận **≤ 150 ms** (không tính dung lượng đệ quy); `removeFromListOnly` hoàn tất **≤ 500 ms** với danh sách 200 mục trên ổ nội bộ (bao gồm cả bước kiểm tra trạng thái chạy; giá trị ban đầu, đo lại trên máy thật và chỉnh qua `/sdd-update` nếu cần). |
| NFR-02 | Thao tác Thùng rác bất đồng bộ & giới hạn chờ | Chuyển vào Thùng rác chạy bất đồng bộ (không đơ UI), giới hạn chờ **30 giây** (`REQ-013`). |
| NFR-03 | Nhất quán ghi & giảm rủi ro hồi sinh bản ghi | Luôn đọc lại danh sách mới nhất từ đĩa trước khi lọc `id` và ghi nguyên tử (read-modify-write); ghi nhận giới hạn cần rà soát khoá tệp liên tiến trình toàn cục cho D1+D3+D4+D5 khi hỗ trợ nhiều cửa sổ đồng thời. |
| NFR-04 | An toàn khi thoát đột ngột & khôi phục thủ công | Thoát đột ngột trong `Deleting` không làm hỏng tệp danh sách và không tạo rác mồ côi ẩn (lần mở sau D1 hiển thị `NotFoundOnDisk` để gỡ sạch). Nếu người dùng tự khôi phục thư mục từ Thùng rác macOS sau khi đã xoá xong, bản ghi không tự xuất hiện lại trong danh sách (cần nhập lại qua D3 sau này). |

---

## 5. Data Model, State Machine & Safety Invariants (`FORMAL`)

*Mô tả nghiệp vụ technology-neutral; đường dẫn cụ thể vùng quản lý (`Q6`) và mở rộng port/store chung với D1 chốt ở `PLAN.md`.*

- **DeleteTarget:** `appId`, `name`, `bundlePath`, `availability` (`Available` | `NotFoundOnDisk` | `Inaccessible`), `storageScope` (`Managed` | `Unmanaged`), `hasPathCollision` (`Bool`), `isRunning` (`Bool`), `hasPendingTimedOutTrash` (`Bool`).
- **DeleteMode:** `removeFromListOnly` (mặc định an toàn) | `deleteAppData`.
- **DeleteFlowState:** `Idle` | `Confirming(target, mode)` | `Deleting(target, mode | retryListOnly)` | `Completed(appId)` | `Blocked(reason)` | `Failed(reason, diskOutcome: trashed | notModified | unknown)`.

### Bảng chuyển trạng thái (`FORMAL`)

| Từ | Sự kiện | Điều kiện | Tới | Tác động đĩa / danh sách |
| :--- | :--- | :--- | :--- | :--- |
| `Idle` | Chọn xoá mục | Không chạy & không khoá nền quá hạn | `Confirming` | 0 thay đổi |
| `Idle` | Chọn xoá mục | Mục đang chạy (`REQ-009`) | `Blocked` | 0 thay đổi |
| `Idle` | Chọn xoá mục | Mục đang có tác vụ Thùng rác quá hạn nền (`REQ-014`) | `Idle` (bị khoá trên mục đó) | 0 thay đổi; các mục khác bình thường |
| `Confirming` | Huỷ / Đóng (`REQ-005`) | Mọi trường hợp | `Idle` | 0 thay đổi |
| `Confirming` | Xác nhận | Bắt đầu kiểm tra lại & thực thi | `Deleting(target, mode)` | Khoá xoá toàn danh sách (`REQ-006`) |
| `Deleting` | Chặn trước khi thay đổi | `REQ-009`..`REQ-012` | `Blocked` | 0 thay đổi đĩa & danh sách |
| `Deleting` | Thùng rác quá 30s (`REQ-013`) | Chế độ `deleteAppData` | `Failed(diskOutcome: unknown)` | Đặt cờ `hasPendingTimedOutTrash`; giữ bản ghi |
| `Deleting` | Ghi danh sách lỗi sau Thùng rác OK (`REQ-016`) | Chế độ `deleteAppData` | `Failed(diskOutcome: trashed)` | Đĩa ở Thùng rác; giữ bản ghi cũ |
| `Deleting` | Ghi danh sách lỗi ở `removeFromListOnly` (`REQ-019`) | Không động đĩa | `Failed(diskOutcome: notModified)` | 0 thay đổi đĩa & danh sách |
| `Deleting(retryListOnly)` | Ghi danh sách lỗi lần nữa (`REQ-020`) | Đĩa đã ở Thùng rác | `Failed(diskOutcome: trashed)` | Không động lại đĩa; giữ nguyên 2 nút |
| `Deleting` / `Deleting(retryListOnly)` | Hoàn tất hợp lệ (`REQ-007`/`008`/`017`) | Đĩa (nếu có) OK + xác minh & ghi danh sách OK | `Completed` → `Idle` | Cập nhật nhất quán (`Empty` nếu còn 0) |
| `Failed(diskOutcome: trashed)` | Bấm "Thử gỡ lại khỏi danh sách" (`REQ-017`) | Chỉ chạy lại bước danh sách | `Deleting(retryListOnly)` | Không động lại vào đĩa |
| `Failed(diskOutcome: trashed)` | Bấm Đóng (`REQ-018`) | Làm mới hiển thị | `Idle` | Đổi hiển thị mục thành `NotFoundOnDisk` |
| `Failed(diskOutcome: unknown)` | Bấm Đóng (`REQ-014`) | Tác vụ nền chưa xong | `Idle` (giữ khoá mục đó) | Khi tác vụ nền xong: gỡ khoá & làm mới đĩa (`REQ-015`) |
| `Blocked` / `Failed(notModified)` | Bấm Đóng | — | `Idle` | 0 thay đổi |

### Bất biến an toàn — Safety Invariants (`DATA-01`)

- **INV-01 (No-change-on-cancel/block):** Huỷ ở `Confirming` hoặc dừng ở `Blocked` bảo đảm 0 thay đổi trên cả đĩa lẫn danh sách.
- **INV-02 (Strict Managed Scope & Same Verified Path):** Chỉ coi `Managed` khi đường dẫn là hậu duệ nghiêm ngặt bên trong thư mục gốc vùng quản lý (không trùng gốc/cha), chính nó không phải symlink và không chứa thành phần trung gian là symlink trỏ ra ngoài; bước kiểm tra lại và bước gọi Thùng rác dùng cùng đường dẫn đã xác minh và từ chối ngay nếu đích là symlink tại thời điểm thực thi.
- **INV-03 (Shared-Region Exclusion):** Mọi vùng dùng chung của WinNest (runtime dùng chung, prefix mặc định dùng chung, thư mục tải/log/sao lưu và tệp danh sách) tuyệt đối bị loại trừ khỏi phạm vi xoá đĩa.
- **INV-04 (Resolved Path & File-Identity Non-Overlap):** Khi đích tồn tại, so sánh trùng/lồng bằng đường dẫn thực đã resolve (`realpath`) kết hợp định danh tệp/thư mục của hệ điều hành (file/inode ID) để không bỏ lọt hard link, APFS firmlink hay symlink ở cấp cha ngoài vùng quản lý; khi mục không resolve được (`Inaccessible`/`NotFoundOnDisk`), fallback về so sánh chuỗi đã chuẩn hóa (`..`, `/` thừa, ngữ nghĩa hoa/thường macOS) và ghi nhận giới hạn không kiểm được inode của đích không truy cập được.
- **INV-05 (Symlink Target Preservation):** Khi chuyển thư mục ứng dụng hợp lệ vào Thùng rác, mọi tệp/thư mục thật bên ngoài được trỏ tới bởi symlink bên trong thư mục ứng dụng phải còn nguyên vẹn 100%.
- **INV-06 (Trash-First, Post-Trash Verify & Crash-Safe):** Thứ tự bắt buộc là kiểm tra an toàn → Thùng rác → xác minh đường dẫn gốc không còn trên đĩa (hoặc xác nhận đích hợp lệ trong Thùng rác) → gỡ danh sách; tuyệt đối không xoá vĩnh viễn tự động; thoát đột ngột không làm hỏng danh sách và không để rác mồ côi ẩn.
- **INV-07 (`DATA-01` List Guard):** Tuyệt đối không ghi đè tệp danh sách đang ở trạng thái chặn `DATA-01`.

---

## 6. Error Handling

| Điều kiện | Trạng thái | Hành vi & bảo toàn (`DATA-01`) | REQ |
| :--- | :--- | :--- | :--- |
| Ứng dụng đang chạy | `Blocked` | 0 thay đổi; yêu cầu đóng ứng dụng trước | REQ-009 |
| Danh sách đang bị chặn `DATA-01` | `Blocked` | 0 thay đổi; không ghi đè tệp hiện có | REQ-010 |
| TOCTOU ở `deleteAppData` (mất bản ghi/`NotFoundOnDisk`/`Inaccessible`/mất `INV-02`–`04`) | `Blocked` | 0 thay đổi; làm mới trạng thái mục/danh sách để xác nhận lại | REQ-011 |
| Lỗi Thùng rác ≤ 30s hoặc đích gốc vẫn còn trên đĩa sau Thùng rác | `Blocked` | Không xoá vĩnh viễn; giữ nguyên đĩa & danh sách | REQ-012 |
| Thùng rác quá 30s | `Failed(unknown)` | Giữ bản ghi; khoá riêng mục đó tới khi tác vụ nền xong rồi làm mới đĩa (không tự gỡ) | REQ-013..015 |
| Ghi danh sách lỗi sau khi Thùng rác + xác minh OK | `Failed(trashed)` | Nút "Thử gỡ lại khỏi danh sách" (lỗi lại → giữ `Failed(trashed)`) hoặc Đóng (đổi hiển thị `NotFoundOnDisk`) | REQ-016..018, REQ-020 |
| Ghi danh sách lỗi ở `removeFromListOnly` | `Failed(notModified)` | Dữ liệu danh sách cũ còn nguyên (ghi nguyên tử) | REQ-019 |

---

## 7. Acceptance Criteria

| ID | Tiêu chí kiểm chứng | Liên kết |
| :--- | :--- | :--- |
| AC-01 | Chọn xoá 1 mục → mở hộp thoại ≤ 150 ms nêu tên app, mặc định `removeFromListOnly`, mô tả phạm vi ẩn username, không tính dung lượng đệ quy, không hiện "Wine"/PII. | REQ-001, REQ-002, REQ-021, REQ-022, NFR-01 |
| AC-02 | Mục `Available`, `Managed` (`INV-02`/`03`), không trùng/lồng (`INV-04`), không chạy → bật `deleteAppData`. | REQ-003 |
| AC-03 | Mục ngoài vùng quản lý, `NotFoundOnDisk`, `Inaccessible` hoặc trùng/lồng (gồm `realpath`/inode ID cho hard link/APFS firmlink và fallback chuẩn hóa chuỗi) → vô hiệu hoá `deleteAppData`, chỉ cho `removeFromListOnly` kèm cảnh báo. | REQ-004, INV-02..04 |
| AC-04 | Huỷ hoặc đóng hộp thoại xác nhận → về `Idle`, 0 thay đổi đĩa và danh sách. | REQ-005, INV-01 |
| AC-05 | Trong lúc `Deleting` → hiển thị đang xoá trên mục đó và vô hiệu hoá khởi phát xoá mới trên toàn danh sách. | REQ-006 |
| AC-06 | Xác nhận `removeFromListOnly` → kiểm tra lại trạng thái chạy + đọc lại danh sách mới nhất từ đĩa, lọc `id`, ghi nguyên tử ≤ 500 ms (200 mục), đĩa nguyên vẹn; xoá mục cuối → `Empty`; mục đã mất → đồng bộ an toàn. | REQ-007, NFR-01, NFR-03 |
| AC-07 | Xác nhận `deleteAppData` → kiểm tra lại + từ chối nếu đích là symlink trên cùng đường dẫn xác minh, chuyển Thùng rác, xác minh đường dẫn gốc không còn trên đĩa rồi mới gỡ bản ghi; đóng/mở lại WinNest giữ trạng thái sau xoá; xoá mục cuối → `Empty`. | REQ-008, INV-02, INV-06 |
| AC-08 | `bundlePath` là symlink/symlink trung gian/trùng gốc vùng quản lý/vùng dùng chung (runtime, prefix mặc định, tải/log/sao lưu, tệp danh sách) → cấm xoá đĩa; symlink bên trong thư mục ứng dụng trỏ ra tệp thật ngoài → đích ngoài nguyên vẹn 100%. | REQ-004, REQ-008, INV-02, INV-03, INV-05 |
| AC-09 | Ứng dụng đang chạy (lúc bấm xoá hoặc trước `Deleting`) → `Blocked`, 0 thay đổi, báo đóng ứng dụng trước. | REQ-009, INV-01 |
| AC-10 | Danh sách đang bị chặn `DATA-01` → `Blocked`, 0 thay đổi, không ghi đè tệp gốc. | REQ-010, INV-07 |
| AC-11 | TOCTOU ở `deleteAppData` (bản ghi biến mất, chuyển `NotFoundOnDisk`/`Inaccessible`, mất `INV-02`–`04`) → `Blocked`, 0 thay đổi, làm mới trạng thái mục/danh sách. | REQ-011, INV-01 |
| AC-12 | Thùng rác lỗi ≤ 30s hoặc đường dẫn gốc vẫn còn trên đĩa sau khi Thùng rác báo xong → `Blocked`, không xoá vĩnh viễn, giữ nguyên đĩa và bản ghi. | REQ-012, INV-06 |
| AC-13 | Thùng rác quá 30s → `Failed(unknown)`, giữ bản ghi, báo cần kiểm tra lại; bấm Đóng về `Idle` nhưng khoá xoá riêng mục đó tới khi tác vụ nền xong; khi tác vụ nền xong → gỡ khoá, không tự gỡ bản ghi, cập nhật `NotFoundOnDisk` (nếu thành công) hoặc làm mới theo thực tế đĩa/`Available` và cho xoá lại (nếu thất bại). | REQ-013, REQ-014, REQ-015, NFR-02 |
| AC-14 | Thùng rác + xác minh OK nhưng ghi danh sách lỗi → `Failed(trashed)` kèm nút "Thử gỡ lại khỏi danh sách" (chỉ chạy lại bước danh sách, lỗi lần nữa quay về `Failed(trashed)`) và nút Đóng (về `Idle`, đổi hiển thị mục thành `NotFoundOnDisk`). | REQ-016, REQ-017, REQ-018, REQ-020 |
| AC-15 | Ghi danh sách lỗi ở `removeFromListOnly` → `Failed(notModified)`, dữ liệu đĩa danh sách cũ nguyên vẹn. | REQ-019 |
| AC-16 | Mọi giao diện, nút bấm, hộp thoại xác nhận, trạng thái và thông báo do WinNest hiển thị không chứa chữ "Wine"/logo, stack trace, username/PII hay đường dẫn tuyệt đối nhạy cảm. | REQ-021, REQ-022 |
| AC-17 | Thoát đột ngột trong `Deleting` không làm hỏng tệp danh sách và không tạo rác mồ côi ẩn (mở lại WinNest kiểm tra đĩa từ đầu theo D1); người dùng tự khôi phục thư mục từ Thùng rác macOS sau khi xoá xong không tự tái tạo bản ghi. | NFR-04 |
| AC-18 | Trong khi một mục đang bị khoá bởi tác vụ Thùng rác quá hạn chạy nền (`REQ-014`), người dùng vẫn khởi phát và xoá thành công một mục ứng dụng khác độc lập bình thường. | REQ-001, REQ-014 |

---

## 8. Out of Scope

- **Chức năng ngoài D5:** D1 (`app-list`), D2 (chạy/dừng), D3, D4, D6, D7, D8, D9, C4; dọn cấu hình D6 và shortcut D8 (xử lý qua hợp đồng riêng khi các feature đó được triển khai); tự động tái nhập bản ghi khi người dùng khôi phục thư mục từ Thùng rác macOS.
- **Hành vi loại trừ bản đầu:** Xoá hàng loạt nhiều ứng dụng cùng lúc, xoá vĩnh viễn tự động, xoá runtime hoặc môi trường/prefix dùng chung của `embed-wine`.
- **Chi tiết chuyển sang `PLAN.md` hoặc giai đoạn sau:** Đường dẫn vùng quản lý cụ thể trong `Application Support/WinNest/` (`Q6`), mở rộng port/store chung với D1, khoá tệp liên tiến trình toàn cục cho nhiều cửa sổ đồng thời (`NFR-03`).

---

## Feature Lock

- Locked scope: Xoá từng ứng dụng với hộp thoại xác nhận 2 mức (`removeFromListOnly` mặc định an toàn, `deleteAppData` chỉ bật khi thỏa `INV-02`–`INV-04`, `Available` và không chạy); kiểm tra lại trên cùng đường dẫn xác minh → chuyển Thùng rác bất đồng bộ 30s → xác minh sau Thùng rác → đọc-sửa-ghi nguyên tử danh sách; khoá riêng mục còn tác vụ Thùng rác quá hạn chạy nền và làm mới đĩa khi xong (không tự gỡ); tách `Blocked` và `Failed(trashed|notModified|unknown)` với nút "Thử gỡ lại khỏi danh sách" và Đóng làm mới `NotFoundOnDisk`; bảo toàn 7 bất biến `INV-01`–`INV-07`; không hiện "Wine"/logo hay PII trên giao diện WinNest.
- Deferred work: D1–D4, D6–D9, C4; dọn dữ liệu D6/D8; xoá hàng loạt; xoá vĩnh viễn; khoá tệp đa cửa sổ toàn cục; chốt đường dẫn vùng quản lý `Q6` ở `PLAN.md`.
- Change path: `/sdd-update --feature=delete-app --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature `delete-app` only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| # | Kịch bản Pre-mortem / Domain walkthrough | Tác động | Disposition |
| :--- | :--- | :--- | :--- |
| 1 | Thư mục ứng dụng chứa symlink trỏ ra home/`/`, hoặc `bundlePath` bị tráo thành symlink / `..` thoát vùng quản lý ngay trước bước Thùng rác. | Mất dữ liệu cá nhân (`DATA-01`). | **Clarified rule + Limitation:** `INV-02`, `INV-03`, `INV-05`, `REQ-008`, `REQ-011`, `AC-08` (kiểm và gọi trên cùng đường dẫn xác minh, từ chối symlink lúc thực thi; ghi nhận giới hạn kernel-level race ngoài user-space ở mục 1). |
| 2 | Hai bản ghi trỏ cùng thư mục qua hard link, APFS firmlink, symlink cấp cha, khác hoa/thường macOS hoặc đường dẫn lồng cha/con. | Xoá app A làm mất dữ liệu app B (`DATA-01`). | **Clarified rule:** `INV-04`, `REQ-004`, `REQ-011`, `AC-03` (dùng `realpath` + file/inode ID khi đích tồn tại; fallback chuẩn hóa chuỗi khi không truy cập được). |
| 3 | Thùng rác trả thành công giả (đích gốc vẫn còn trên đĩa) hoặc treo > 30s rồi kết thúc muộn trong khi người dùng bấm xoá lại cùng mục. | Gỡ mất bản ghi để lại rác mồ côi hoặc chạy 2 tác vụ Thùng rác đè lên nhau. | **Clarified rule:** `REQ-008` + `REQ-012` + `INV-06` (xác minh sau Thùng rác); `REQ-013`–`REQ-015` (khoá riêng mục quá hạn tới khi tác vụ nền xong rồi làm mới đĩa, không tự gỡ). |
| 4 | TOCTOU giữa `Confirming` và `Deleting`, hoặc ghi danh sách lỗi (lần 1 và khi thử gỡ lại) sau khi đĩa đã vào Thùng rác. | Tự đổi ý định xoá hoặc UI sai lệch thực tế đĩa. | **Clarified rule:** `REQ-011` (`Blocked` + giải thích khác `REQ-007`), `REQ-016`–`REQ-020` (`Failed(trashed)` + "Thử gỡ lại khỏi danh sách" + Đóng đổi thành `NotFoundOnDisk`). |
| 5 | Mở 2 cửa sổ WinNest cùng lúc (rủi ro hồi sinh bản ghi `last-write-wins`) hoặc phiên cũ chạy từ lần mở trước (`wine-run-exe` `REQ-010`). | Bản ghi hồi sinh hoặc tiến trình cũ không bị chặn. | **Clarified rule + Deferred + Limitation:** `NFR-03` (read-modify-write từ đĩa, rà soát khoá đa tiến trình cho D1+D3+D4+D5); ghi nhận giới hạn `wine-run-exe` `REQ-010` ở mục 1. |

---

## Changelog

### v1.0.0 (2026-12-05) — DRAFT
- Khởi tạo và hoàn thiện đặc tả mức `FORMAL` cho `delete-app` (D5) từ `CONTEXT.md` v0.1.0 (`APPROVED`), xác nhận Clarification-First và các bổ sung FORMAL (22 REQ tuân thủ đúng một mẫu EARS cho mỗi REQ, 4 NFR đo được, bảng chuyển trạng thái đầy đủ gồm khoá tác vụ Thùng rác quá hạn nền và retry `Failed(trashed)`, 7 Safety Invariants `INV-01`–`INV-07` với `realpath`/inode ID và xác minh sau Thùng rác, 18 AC, Feature Lock và Adversarial Quality Pass).

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/delete-app/SPEC.md` v1.0.0 (`DRAFT`, `Depth: FORMAL`, `Risk posture: high`, 22 REQ, 4 NFR, 7 Safety Invariants, 18 AC)
- Recommendation: Chạy `/sdd-lint --feature=delete-app` để kiểm định độc lập cú pháp EARS/REQ/edge case, sau đó Người 3 (`hyy04`) duyệt khoá `SPEC.md` bằng `/sdd-review --feature=delete-app --artifact=spec --status=APPROVED ...` thành `APPROVED & LOCKED` trước khi sang `/sdd-plan --feature=delete-app`.
- Evidence: `.sdd/features/delete-app/CONTEXT.md` v0.1.0 (`APPROVED`, `hyy04`, `2026-12-04T23:54:04+07:00`); xác nhận Clarification-First và các vòng tinh chỉnh FORMAL ngày 2026-12-05; `.sdd/features/app-list/SPEC.md` v1.0.0 (`APPROVED & LOCKED`); `.sdd/features/wine-run-exe/SPEC.md` v0.2.0 (`REQ-010`, `REQ-011`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0 (`DATA-01`, `ARCH-01`, `SEC-01`, `ENG-02`).
- Risks and assumptions: (1) Các giới hạn đã biết về `wine-run-exe` `REQ-010`, kernel-level TOCTOU race và khoá nền `REQ-014` chỉ tồn tại trong bộ nhớ phiên hiện tại đã ghi rõ ở mục 1; (2) Ngưỡng `NFR-01`/`NFR-02` là giá trị ban đầu cần đo lại trên máy thật; (3) Khi mục ở trạng thái `Inaccessible`/`NotFoundOnDisk` không resolve được `realpath`/inode nên fallback chuẩn hóa chuỗi; (4) `PLAN.md` cần chốt `Q6` và ranh giới mở rộng port/store chung với D1.
- Alternatives considered: (1) Gộp nhiều nhánh `IF`/`WHEN` vào cùng một REQ — bị loại để mỗi REQ dùng đúng 1 mẫu EARS chuẩn dễ truy vết `@ears`; (2) Mở khoá cho xoá lại ngay sau khi đóng `Failed(unknown)` — bị loại vì tác vụ Thùng rác ở mức OS có thể vẫn đang chạy nền gây race.
- Required human decision: Chạy `/sdd-lint --feature=delete-app`, kiểm tra 22 REQ, 4 NFR, bảng chuyển trạng thái, 7 Safety Invariants, 18 AC và Adversarial Quality Pass; sau đó ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet va khoa SPEC.md v1.0.0 muc FORMAL cho delete-app (D5): 22 REQ, 4 NFR, 7 Safety Invariants, 18 AC da pass /sdd-lint (0 ERROR); chuyen W-01..W-03 sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-05T10:08:04+07:00
- Follow-up: /sdd-plan --feature=delete-app
