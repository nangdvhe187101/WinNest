# SPEC — drag-drop-import

# Version: 1.0.0
# Status: APPROVED & LOCKED
# Feature: drag-drop-import
# Owner: Người 3 (hyy04)
# Depth: DETAILED
# Risk posture: elevated
# Architecture Profile: .sdd/architecture-profile.md v2.0.0 (APPROVED)
# Constitution: CONSTITUTION.md v2.1.0 (LOCKED & APPROVED)
# Ngày tạo: 2026-12-06

---

## 1. Context & Goal

Chức năng D3 (`drag-drop-import`) bổ sung vùng kéo thả trực quan và nút chọn tệp/thư mục thay thế trên cửa sổ thư viện ứng dụng WinNest để tiếp nhận đúng 1 gói `.wapp` hoặc 1 thư mục ứng dụng Windows, xác thực sơ bộ an toàn, phân loại đầu vào rồi bàn giao sang đúng ranh giới tiếp nhận (`C3` cho `.wapp`, `D4` cho thư mục), đồng bộ trạng thái bận thống nhất với `C4` theo [CONTEXT.md](./CONTEXT.md) (`APPROVED`, `hyy04`, `2026-12-06T23:12:07+07:00`).

- **Methodology Profile (kế thừa từ CONTEXT):** `Depth: DETAILED` · `Risk posture: elevated` · `High-risk review route`: `Human Final Review` bắt buộc qua `/sdd-review`, kiểm soát an toàn đầu vào tệp/thư mục/liên kết (`SEC-01`, `DATA-01`) và Human checkpoint trước mọi kiểm thử kéo thả/chọn tệp thật trên macOS · `Decision owner`: Người 3 (`hyy04`).
- **Profile binding & giới hạn đã biết:** Swift 6 + SwiftUI, Clean Architecture 6 SPM target + 3 test target (`ARCH-01`), không dùng third-party package. Giới hạn đã biết: (1) D3 dùng chung ranh giới tiếp nhận `.wapp` với `C4` (`C3`), và định nghĩa ranh giới bàn giao/kiểm tra bận riêng cho nhánh thư mục (`D4`, đồng bộ hợp đồng khi triển khai SDD `D4` và B/C1–C3 của Người 2) — hành vi dự phòng khi `D4` chưa có là coi `D4` không bận ở tiền kiểm và luôn dựa vào từ chối nguyên tử khi bàn giao (kiểm chứng độc lập qua port giả); (2) giải nén `.wapp`/chống zip slip/`manifest.json` thuộc `C3` và phân tích sâu PE/tạo gói thuộc `D4`/`B1`–`B8` — **thư mục chỉ chứa thư mục con rỗng vẫn qua bước kiểm tra nông của D3** (`D4`/`B5` sẽ phân tích sâu), và kernel-level TOCTOU ngoài user-space là giới hạn hệ điều hành; (3) chi tiết kỹ thuật kéo thả, hộp thoại hệ điều hành, tái sử dụng validator của `C4` và hợp đồng cổng `C3`/`D4` (`Q6`) giữ `DEFERRED` đến `/sdd-plan`.

---

## 2. Actors & Roles

| Actor | Vai trò & giới hạn quyền |
| :--- | :--- |
| Người dùng cuối | Kéo thả 1 tệp `.wapp` hoặc 1 thư mục ứng dụng vào cửa sổ thư viện, hoặc dùng nút chọn tệp/thư mục thay thế; nhận phản hồi trạng thái vùng thả và thông báo lỗi an toàn nếu bị từ chối. |
| WinNest (`drag-drop-import` / D3) | Hiển thị vùng thả (`Ready`/`Hovering`/`Locked`) và nút chọn thay thế; kiểm tra ưu tiên đầu vào, giải liên kết tối đa 8 cấp chống vòng lặp, phân loại & kiểm tra nông short-circuit (timeout 3s), chặn thư mục cấm (`realpath`), kiểm tra lại TOCTOU và bàn giao sang `C3`/`D4` (không tự giải nén, không đóng gói, không chạy mã thực thi). |
| Ranh giới tiếp nhận `.wapp` (`C3`, dùng chung `C4`) & nhánh thư mục (`D4`) | `C3` cung cấp 1 nguồn trạng thái bận và đường dẫn `.wapp` đang xử lý dùng chung giữa `C4` và `D3`; `D4` cung cấp ranh giới bàn giao/kiểm tra bận riêng cho nhánh thư mục (mặc định không bận ở tiền kiểm khi `D4` chưa triển khai; cả `C3` lẫn `D4` luôn hỗ trợ từ chối nguyên tử khi bàn giao để chống TOCTOU). |
| Nguồn trạng thái hệ thống (D1, D5, `embed-wine`) | Cung cấp trạng thái chặn bảo vệ `DATA-01` (D1), trạng thái `Deleting` (D5) và trạng thái sẵn sàng của môi trường chạy (`embed-wine` / `wine-run-exe#REQ-003`). |

---

## 3. Functional Requirements

> **Thứ tự ưu tiên đánh giá khi nhận sự kiện thả hoặc kết quả từ hộp thoại chọn:** (1) `0 mục (no-op)` → (2) `> 1 mục` (`REQ-005`) → (3) `non-file://` (`REQ-006`) → (4) `trùng mục đang xử lý ở D3/C4/C3/D4` (`REQ-009`) → (5) `đang bận / Locked` (`REQ-008`) → (6) `xác thực sơ bộ & bàn giao` (`REQ-010`–`REQ-020`).

### REQ-001: Hiển thị vùng kéo thả và trạng thái trực quan `Ready` / `Hovering` / `Locked`
WHILE cửa sổ thư viện ứng dụng đang mở, the WinNest drag-drop-import system SHALL hiển thị vùng thả phản ánh đúng trạng thái trực quan `Ready` (sẵn sàng nhận thả), `Hovering` (khi người dùng kéo mục qua vùng thả ở trạng thái `Ready`, phản hồi ≤ 100 ms theo `NFR-02`) hoặc `Locked` (theo `REQ-007`, kể cả ngay sau `HandedOff` trong suốt thời gian `C3`/`D4` đang xử lý).

### REQ-002: Khôi phục sạch khi rời vùng thả hoặc huỷ hộp thoại chọn
WHEN người dùng kéo mục ra ngoài vùng thả mà không thả, hoặc bấm Huỷ/Esc trên hộp thoại chọn tệp/thư mục (`EC-02`), the WinNest drag-drop-import system SHALL khôi phục ngay trạng thái vùng thả về `Ready` (hoặc `Locked` nếu hệ thống đang bận), giải phóng khoá hộp thoại chọn, giữ/trở về `Idle` và không hiển thị thông báo lỗi.

### REQ-003: Tiếp nhận kéo thả đúng 1 mục cục bộ vào cửa sổ thư viện
WHEN người dùng thả đúng 1 URL tệp cục bộ (`file://`) vào vùng thả ở trạng thái `Idle`/`Ready` (và qua đủ chuỗi ưu tiên `0 mục` → `REQ-005` → `REQ-006` → `REQ-009` → `REQ-008`), the WinNest drag-drop-import system SHALL chuyển vùng thả sang `Locked`, chuyển trạng thái sang `Validating` và thực hiện xác thực sơ bộ + phân loại bất đồng bộ trong giới hạn `NFR-01`/`NFR-02`.

### REQ-004: Chọn tệp `.wapp` hoặc thư mục ứng dụng thay thế qua hộp thoại hệ điều hành
WHEN người dùng kích hoạt nút chọn tệp/thư mục thay thế ở trạng thái `Idle`/`Ready`, the WinNest drag-drop-import system SHALL khoá vùng thả (`Locked`) và vô hiệu nút chọn trong suốt thời gian hộp thoại chọn của hệ điều hành đang mở (áp dụng cho cả hộp thoại modal lẫn sheet không modal, chống mở 2 hộp thoại song song, `BL-03`) và, khi người dùng xác nhận chọn, đưa danh sách mục đã chọn qua đúng chuỗi ưu tiên và xác thực sơ bộ như `REQ-003`.

### REQ-005: Từ chối khi kéo thả hoặc chọn nhiều hơn 1 mục cùng lúc
IF một lượt kéo thả hoặc chọn từ hộp thoại chứa nhiều hơn 1 mục (kể cả khi hệ thống đang bận hoặc danh sách có chứa mục đang xử lý, `Q2`), THEN the WinNest drag-drop-import system SHALL đánh giá quy tắc này ở ưu tiên cao nhất sau `0 mục (no-op)` (trước `REQ-006`, `REQ-009`, `REQ-008`), không nhận mục nào, không ngắt lượt đang chạy nếu có, chuyển sang `Rejected` → `Idle` và hiển thị thông báo rõ "Mỗi lần chỉ nhập một tệp `.wapp` hoặc một thư mục ứng dụng" (đồng bộ tinh thần `wine-run-exe#REQ-002`).

### REQ-006: Từ chối dữ liệu không phải tệp cục bộ (`file://`)
IF dữ liệu kéo thả hoặc chọn không chứa URL tệp cục bộ (`file://`) hợp lệ (ví dụ liên kết web `https://...`, đoạn văn bản, ảnh tạm chưa lưu đĩa, URL sai định dạng, `EC-01`), THEN the WinNest drag-drop-import system SHALL không truy cập mạng hay đĩa, không làm sập ứng dụng, khôi phục vùng thả sạch, chuyển sang `Rejected` → `Idle` và hiển thị thông báo lỗi an toàn. *(Sự kiện 0 mục được bỏ qua an toàn `no-op` và khôi phục vùng thả không báo lỗi.)*

### REQ-007: Hiển thị khoá vùng thả và vô hiệu hoá nút chọn khi WinNest đang bận hoặc chưa sẵn sàng
WHILE WinNest đang ở bất kỳ trạng thái bận/chặn nào — D3 hoặc C4 đang `Validating`/`HandedOff`, hộp thoại chọn D3 đang mở, ranh giới `C3` hoặc `D4` báo đang xử lý (kể cả sau `HandedOff`), D5 đang `Deleting`, danh sách D1 bị chặn bảo vệ `DATA-01`, hoặc môi trường chạy chưa sẵn sàng (`wine-run-exe#REQ-003`) (`Q3`, `BL-03`), the WinNest drag-drop-import system SHALL giữ vùng thả ở trạng thái `Locked` kèm lý do rõ ràng (và đường tới luồng chuẩn bị môi trường chạy nếu runtime chưa sẵn sàng) và SHALL vô hiệu hoá nút chọn tệp/thư mục.

### REQ-008: Từ chối sự kiện thả mục mới khi vùng thả đang `Locked`
IF người dùng vẫn thả đúng 1 URL `file://` mới vào vùng thả khi hệ thống đang ở trạng thái `Locked` theo `REQ-007` (sau khi đã loại trừ `0 mục`, `REQ-005`, `REQ-006` và nhánh trùng mục đang xử lý của `REQ-009`), THEN the WinNest drag-drop-import system SHALL không xếp hàng đợi, không ngắt lượt đang chạy, chuyển sang `Rejected` (hoặc giữ nguyên lượt đang chạy) và hiển thị thông báo lý do đang bận/chưa sẵn sàng rõ ràng.

### REQ-009: Bỏ qua im lặng khi thả/chọn trùng mục đang xử lý ở D3, C4, C3 hoặc D4
IF sau khi qua kiểm tra `0 mục`, `REQ-005` (= 1 mục) và `REQ-006` (`file://`), mục đó trùng với tệp `.wapp` đang xử lý ở D3/C4/`C3` hoặc thư mục ứng dụng đang xử lý ở D3/`D4` — so sánh theo đường dẫn đích đã giải (hoặc đường dẫn đầu vào chuẩn hoá khi đang `Validating`) để không phát sinh thêm I/O chặn (`BL-04`, đồng bộ `wapp-file-association#REQ-008`), THEN the WinNest drag-drop-import system SHALL đánh giá quy tắc này **trước** `REQ-008`, bỏ qua yêu cầu trùng lặp mà không tạo lượt bàn giao thứ 2, không hiển thị thông báo lỗi bận và giữ nguyên trạng thái `Locked` hiện tại. (*Giới hạn chấp nhận:* nếu đang ở `Validating` mà thả một alias/symlink khác trỏ cùng đích thì so sánh đường dẫn chưa giải có thể không khớp và rơi an toàn về `REQ-008`.)

### REQ-010: Giải liên kết an toàn, xác thực sơ bộ và phân loại `.wapp` vs thư mục ứng dụng
WHEN hệ thống thực hiện xác thực sơ bộ 1 URL `file://` trong `Validating` (chạy bất đồng bộ giới hạn **3 giây** theo `NFR-01`), the WinNest drag-drop-import system SHALL giải liên kết (alias/symlink) an toàn tối đa **8 cấp** có phát hiện vòng lặp (`NFR-03`) và phân loại đích cuối tồn tại, đọc được (hỗ trợ khoảng trắng & Unicode/tiếng Việt theo `NFR-04`) thành đúng một trong hai loại hợp lệ: (a) **Gói `.wapp`**: tệp thường (`!isDirectory`, `!isPackage`), đuôi `.wapp` không phân biệt hoa/thường (`.wapp`/`.Wapp`/`.WAPP`), kích thước **> 0 byte** (`Q4`); hoặc (b) **Thư mục ứng dụng**: thư mục thường (`isDirectory`, `!isPackage`), tên không kết thúc bằng `.wapp`, không thuộc thư mục cấm (`REQ-014`), và có ít nhất 1 mục con trực tiếp không ẩn (`REQ-013`).

### REQ-011: Từ chối liên kết hỏng, vòng lặp, vượt quá 8 cấp hoặc trỏ sai loại
IF mục đầu vào là alias hoặc symlink bị hỏng, tạo thành vòng lặp, vượt quá **8 cấp** liên tiếp, hoặc trỏ tới đích không thuộc 2 loại hợp lệ của `REQ-010` (`Q4`, `NFR-03`), THEN the WinNest drag-drop-import system SHALL chuyển sang `Rejected` → `Idle` và hiển thị thông báo lỗi an toàn nêu liên kết không hợp lệ.

### REQ-012: Từ chối tệp `.exe` đơn lẻ (kèm hướng dẫn), sai định dạng, gói `.app`, thư mục `.wapp` và `.wapp` 0 byte
IF đích cuối là tệp `.exe` đơn lẻ (`Q1(c)`), tệp không có đuôi `.wapp` (như `.zip`, `.dmg`, `.txt`, ảnh...), gói ứng dụng hệ điều hành (`.app`/bundle), thư mục có tên kết thúc bằng `.wapp`, hoặc tệp `.wapp` rỗng **0 byte** (`Q1`, `Q4`), THEN the WinNest drag-drop-import system SHALL chuyển sang `Rejected` → `Idle`, tuyệt đối không tự chạy mã thực thi và không tự chuyển hướng sang `wine-run-exe`, đồng thời hiển thị lý do rõ ràng (riêng tệp `.exe` đơn lẻ kèm hướng dẫn sử dụng màn hình chạy trực tiếp của WinNest).

### REQ-013: Từ chối thư mục rỗng qua kiểm tra nông dừng sớm (short-circuit)
IF đích cuối là thư mục thường nhưng kiểm tra nông danh sách mục con trực tiếp — **dừng ngay khi gặp mục con trực tiếp đầu tiên không bắt đầu bằng dấu `.`** (bỏ qua `.DS_Store`, `._*`; tuyệt đối không quét đệ quy sâu để bảo đảm `NFR-02` ≤ 300 ms, `Q4`, `BL-02`) — không tìm thấy mục con nào, THEN the WinNest drag-drop-import system SHALL chuyển sang `Rejected` → `Idle` và hiển thị thông báo thư mục rỗng không chứa ứng dụng. *(Giới hạn đã biết: thư mục chỉ chứa thư mục con rỗng vẫn qua bước kiểm tra nông của D3 và do `D4`/`B5` phân tích sâu.)*

### REQ-014: Từ chối thư mục gốc, hệ thống, `/Users`, cá nhân, gốc ổ đĩa rời và vùng lưu trữ WinNest
IF đường dẫn thực đã giải (`realpath` — tự chuẩn hoá `..`, `/var` ↔ `/private/var`, `/etc` ↔ `/private/etc`, so sánh bảo thủ không phân biệt hoa/thường trên macOS) của thư mục đích là `/` (root), thư mục hệ thống macOS (`/System`, `/Library`, `/Applications`, `/usr`, `/bin`, `/sbin`, `/etc`, `/var`, `/private`, `/Users`), `/Volumes` hoặc chính thư mục gốc điểm gắn ổ đĩa ngoài ở cấp trực tiếp (`/Volumes/<TenO>`), thư mục cá nhân (`$HOME` hoặc chính các thư mục cấp 1 như `~/Library`, `~/Desktop`, `~/Documents`, `~/Downloads`), hoặc thư mục lưu trữ nội bộ của WinNest cùng mọi đường dẫn chứa/nằm trong vùng lưu trữ đó (`BL-01`), THEN the WinNest drag-drop-import system SHALL chuyển sang `Rejected` → `Idle` và hiển thị thông báo không thể nhập thư mục hệ thống/thư mục gốc này (vẫn cho phép thư mục ứng dụng con hợp lệ như `~/Downloads/MyApp` hoặc `/Volumes/<TenO>/MyGame`).

### REQ-015: Từ chối không tồn tại, thiếu quyền đọc, ổ đĩa chưa gắn hoặc quá hạn 3 giây
IF mục đích không còn tồn tại, thiếu quyền đọc, là liên kết tới ổ đĩa chưa được gắn (không tự mount ổ mạng, `EC-03`), hoặc bước xác thực sơ bộ vượt quá **3 giây** (`NFR-01`), THEN the WinNest drag-drop-import system SHALL chuyển sang `Rejected` → `Idle`, không để kẹt `Validating`/`Locked` và hiển thị thông báo lỗi không truy cập được / quá thời gian tương ứng (không báo nhầm ổ chưa gắn thành liên kết hỏng).

### REQ-016: Giữ nguyên vẹn thuộc tính quarantine của macOS
The WinNest drag-drop-import system SHALL không xoá, chỉnh sửa hay vượt qua cờ quarantine của hệ điều hành (`EC-03`): thuộc tính quarantine (`com.apple.quarantine`) của tệp/thư mục trên đĩa phải giống hệt trước và sau khi D3 bàn giao hoặc từ chối.

### REQ-017: Kiểm tra lại chống TOCTOU và bàn giao sang đúng ranh giới `C3` hoặc `D4`
WHEN xác thực sơ bộ `REQ-010` đạt hợp lệ, the WinNest drag-drop-import system SHALL kiểm tra lại ngay trước lúc bàn giao rằng đích cuối vẫn tồn tại, đọc được, đúng loại và không phải thư mục cấm (`EC-04`), rồi chuyển sang `HandedOff` và bàn giao đường dẫn đích đã giải sang ranh giới tiếp nhận gói (`C3` cho `.wapp`, dùng chung bên tiếp nhận với `C4`) hoặc ranh giới tạo gói (`D4` cho thư mục ứng dụng), đồng thời SHALL không tự giải nén, không tự đóng gói và không tự chạy mã thực thi (`Q1`).

### REQ-018: Từ chối khi xảy ra TOCTOU trên đĩa hoặc bên tiếp nhận vừa chuyển sang bận
IF tại bước kiểm tra lại ngay trước lúc bàn giao (`REQ-017`), đích cuối đã bị xoá, di chuyển, mất quyền đọc hoặc bị tráo loại (`EC-04`), THEN the WinNest drag-drop-import system SHALL không gọi ranh giới tiếp nhận, chuyển `Rejected` → `Idle` và hiển thị thông báo mục không còn khả dụng; nếu ranh giới tiếp nhận (`C3`/`D4`) từ chối nguyên tử do vừa chuyển sang bận (ví dụ va chạm đồng thời với `C4`), hệ thống SHALL xử lý theo nhánh từ chối bận (`REQ-008`) mà không tạo phiên chồng chéo.

### REQ-019: Phản hồi an toàn khi `C3` hoặc `D4` chưa sẵn sàng hoặc từ chối tiếp nhận
IF ranh giới tiếp nhận gói (`C3`) hoặc luồng tạo gói (`D4`) chưa sẵn sàng trong bản dựng trung gian hoặc từ chối tiếp nhận (`Q5`), THEN the WinNest drag-drop-import system SHALL chuyển sang `Rejected` → `Idle`, hiển thị thông báo an toàn nêu tính năng cài gói `.wapp` / thêm ứng dụng từ thư mục hiện chưa sẵn sàng hoặc không thể tiếp nhận, và SHALL giữ nguyên vùng thả cùng nút chọn để kiểm chứng độc lập (không ẩn thao tác, không im lặng, không sập).

### REQ-020: Chuyển tiếp tức thời `HandedOff` → `Idle` và duy trì `Locked` khi `C3`/`D4` đang xử lý
WHEN ranh giới tiếp nhận (`C3` hoặc `D4`) xác nhận tiếp quản phiên từ `HandedOff`, the WinNest drag-drop-import system SHALL chuyển tức thời trạng thái tiếp nhận từ `HandedOff` về `Idle` trong khi giữ vùng thả ở trạng thái `Locked` theo `REQ-007` cho tới khi bên tiếp nhận hoàn tất (`BL-03`; mọi sự kiện đến trong khoảnh khắc bàn giao vẫn áp dụng đúng thứ tự ưu tiên đầu mục 3).

### REQ-021: Không hiển thị tên hoặc logo lớp tương thích trên giao diện WinNest
The WinNest drag-drop-import system SHALL không hiển thị chữ "Wine" hay logo Wine trong vùng thả, nút chọn, hộp thoại và thông báo do WinNest hiển thị thuộc feature này (`wine-run-exe#REQ-011`).

### REQ-022: Bảo vệ thông tin lỗi và log
The WinNest drag-drop-import system SHALL không để lộ stack trace, username/PII, đường dẫn tuyệt đối nhạy cảm hay chi tiết kỹ thuật thô trong mọi thông báo lỗi của D3, và SHALL mask PII nếu có ghi log theo `SEC-01` và `ENG-02`.

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Giới hạn chờ xác thực sơ bộ bất đồng bộ | Giải liên kết, kiểm tra nông và xác thực sơ bộ chạy bất đồng bộ (không đơ UI), giới hạn tối đa **3 giây** cho ổ rời/ổ mạng chậm (`REQ-015`, đồng bộ C4 `NFR-01` & `app-list` `NFR-01`). |
| NFR-02 | Độ trễ phản hồi vùng thả & phần xử lý D3 | Phản hồi trực quan `Hovering`/khôi phục `Ready` **≤ 100 ms**; **phần xử lý của D3** trên ổ nội bộ (từ lúc thả hoặc chọn xong trên hộp thoại đến lúc kích hoạt bàn giao sang `C3`/`D4` hoặc trả `Rejected`, không tính giải nén/tạo gói bên trong `C3`/`D4`, dùng kiểm tra nông short-circuit `REQ-013`) đạt **≤ 300 ms** (giá trị ban đầu, đo lại trên máy Mac thật; đồng bộ C4 `NFR-02`). |
| NFR-03 | Độ sâu giải liên kết chống vòng lặp | Tối đa **8 cấp** giải alias/symlink liên tiếp kèm tập đường dẫn đã duyệt phát hiện vòng lặp ngay lập tức (`REQ-010`, `REQ-011`, đồng bộ C4 `NFR-03`). |
| NFR-04 | Tương thích đường dẫn macOS | Hỗ trợ đầy đủ đường dẫn và tên tệp `.wapp` / thư mục có khoảng trắng và ký tự Unicode/tiếng Việt có dấu (`wine-run-exe#NFR-04`). |

---

## 5. Data Model & Bảng chuyển trạng thái

*Mô tả nghiệp vụ technology-neutral; chi tiết kéo thả, hộp thoại hệ điều hành, tái sử dụng validator C4 và hợp đồng cổng `C3`/`D4` (`Q6`) chốt ở `PLAN.md`.*

- **ImportRequest:** `source` (`dragAndDrop` | `filePicker`), `rawURLs`, `receivedAt`, `normalizedInputPath?`, `resolvedCanonicalPath?`, `kind` (`wappPackage` | `applicationFolder` | `unsupported`).
- **DropZoneVisualState (3 trạng thái):** `Ready` | `Hovering` | `Locked(reason)` (`REQ-007`: khi D3/C4 đang `Validating`/`HandedOff`, hộp thoại chọn mở, `C3` hoặc `D4` đang xử lý sau `HandedOff`, D5 `Deleting`, D1 `DATA-01` hoặc runtime chưa sẵn sàng).
- **ImportIntakeState (4 trạng thái):** `Idle` | `Validating(activeInputPath)` | `HandedOff(resolvedPath, target)` (chuyển tiếp tức thời về `Idle`) | `Rejected(reason)`.
- **Trạng thái bận từ `C3` (dùng chung `C4`) và `D4` (riêng nhánh thư mục):** D3 dùng chung ranh giới tiếp nhận `.wapp` với `C4` (`C3`: `isBusy`, `activeResolvedPath?`), và định nghĩa ranh giới kiểm tra bận/bàn giao riêng cho nhánh thư mục (`D4`: dự phòng mặc định `isBusy = false` ở tiền kiểm khi `D4` chưa có và luôn dựa vào từ chối nguyên tử khi bàn giao; chốt hợp đồng kỹ thuật ở `PLAN.md` `Q6`, kiểm chứng độc lập qua port giả).

### Bảng chuyển trạng thái (ưu tiên: `0 mục` → `REQ-005` → `REQ-006` → `REQ-009` → `REQ-008` → `REQ-010+`)

| Từ (Intake / DropZone) | Sự kiện | Điều kiện | Tới | Hành vi |
| :--- | :--- | :--- | :--- | :--- |
| `Idle` / `Ready` | Kéo mục vào / ra vùng thả | Không bận (`REQ-001`, `002`) | `Idle` / `Hovering` ↔ `Ready` | Phản hồi ≤ 100 ms, không lỗi khi rời |
| `Idle` / `Ready` | Bấm nút chọn tệp/thư mục | Không bận (`REQ-004`) | `Idle` / `Locked` (hộp thoại mở) | Vô hiệu nút chọn & vùng thả (modal/sheet); Huỷ/Esc → `Ready` (`REQ-002`) |
| Bất kỳ | Nhận `0 mục` | `EC-01` | Giữ nguyên Intake / khôi phục DropZone | `no-op`, không báo lỗi |
| Bất kỳ | Nhận > 1 mục (kể cả chứa mục đang xử lý) | `REQ-005` | Báo `Rejected` (không ngắt lượt đang chạy) | Báo "Mỗi lần chỉ nhập một tệp `.wapp` hoặc một thư mục ứng dụng" |
| Bất kỳ | Nhận 1 mục non-`file://` | `REQ-006` | Báo `Rejected` (không ngắt lượt đang chạy) | Không truy cập mạng/đĩa, khôi phục DropZone |
| `Validating` / `HandedOff` / `Idle` (`C4`/`C3`/`D4` bận) | Nhận 1 URL `file://` trùng mục đang xử lý | `REQ-009` (ưu tiên **trước** `REQ-008`, 0 I/O chặn) | Giữ nguyên trạng thái & `Locked` | Bỏ qua im lặng, không bàn giao lần 2 |
| `Idle` (`Locked`) hoặc đang xử lý mục khác | Nhận 1 URL `file://` khác khi đang `Locked` (`REQ-007`) | `REQ-008` | Báo `Rejected` (không ngắt lượt đang chạy) | Không xếp hàng; báo lý do rõ (+ đường tới runtime nếu cần) |
| `Idle` / `Ready` (hoặc xong chọn) | Nhận 1 URL `file://`, không bận | `REQ-003`, `REQ-004` | `Validating` / `Locked` | Xác thực + phân loại bất đồng bộ ≤ 3s |
| `Validating` / `Locked` | Lỗi xác thực / rỗng / cấm / quá 3s / TOCTOU | `REQ-011`–`015`, `018` | `Rejected` → `Idle` / `Ready` | Báo lý do an toàn, giải phóng `Validating` |
| `Validating` / `Locked` | Đạt + TOCTOU đạt; `C3`/`D4` tiếp nhận thành công | `REQ-017`, `REQ-020` | `HandedOff` → `Idle` (tức thời) / `Locked` | Bàn giao đích đã giải; giữ `Locked` (`REQ-007`) tới khi `C3`/`D4` xong |
| `Validating` / `Locked` | Đạt nhưng `C3`/`D4` trả bận nguyên tử hoặc chưa sẵn sàng/từ chối | `REQ-018`, `REQ-019` | `Rejected` → `Idle` / `Ready` (hoặc `Locked` nếu bận) | Báo rõ, giữ nguyên nút/vùng thả (`Q5`) |

---

## 6. Error Handling

| Điều kiện | Trạng thái | Hành vi & bảo toàn | REQ |
| :--- | :--- | :--- | :--- |
| Thả/chọn > 1 mục cùng lúc | `Rejected` → `Idle` | Ưu tiên cao nhất; báo "Mỗi lần chỉ nhập một tệp `.wapp` hoặc một thư mục ứng dụng" | REQ-005 |
| Dữ liệu không phải `file://` (link web, text, ảnh tạm) | `Rejected` → `Idle` | Không truy cập mạng/đĩa, không sập; báo lỗi an toàn | REQ-006 |
| Đang bận/chặn (`D3`/`C4`/`C3`/`D4`, hộp thoại mở, `Deleting`, `DATA-01`, runtime chưa sẵn sàng) | `Locked` / `Rejected` | Giữ vùng thả `Locked` & vô hiệu nút chọn (`REQ-007`); thả mới bị từ chối không xếp hàng (`REQ-008`) | REQ-007, REQ-008 |
| Liên kết hỏng, vòng lặp, > 8 cấp, trỏ sai loại | `Rejected` → `Idle` | Chặn vòng lặp; báo liên kết không hợp lệ | REQ-011 |
| Tệp `.exe` đơn lẻ, sai định dạng, gói `.app`, thư mục `.wapp`, `.wapp` 0 byte | `Rejected` → `Idle` | Không chạy mã; riêng `.exe` kèm hướng dẫn sang màn hình chạy trực tiếp | REQ-012 |
| Thư mục rỗng (kiểm tra nông short-circuit bỏ qua `.*`) hoặc thư mục cấm (`realpath`, không phân biệt hoa/thường: `/`, hệ thống, `/Users`, `/Volumes`, `/Volumes/<TenO>`, `$HOME`, WinNest) | `Rejected` → `Idle` | Không quét đệ quy sâu; không bàn giao sang `D4` | REQ-013, REQ-014 |
| Không tồn tại, thiếu quyền, ổ chưa gắn (không tự mount), quá 3 giây | `Rejected` → `Idle` | Không kẹt `Validating`/`Locked`; giữ nguyên vẹn `com.apple.quarantine`; không báo nhầm liên kết hỏng | REQ-015, REQ-016 |
| TOCTOU đĩa, `.busy` nguyên tử hoặc `C3`/`D4` chưa sẵn sàng/từ chối | `Rejected` → `Idle` | Không bàn giao tệp hỏng; báo an toàn và giữ nguyên vùng thả/nút chọn (`Q5`) | REQ-018, REQ-019 |

---

## 7. Acceptance Criteria

| ID | Tiêu chí kiểm chứng | Liên kết |
| :--- | :--- | :--- |
| AC-01 | Vùng thả hiển thị đúng 3 trạng thái `Ready`, `Hovering` (≤ 100 ms khi kéo vào) và `Locked` (theo `REQ-007`, gồm cả sau `HandedOff` lúc `C3`/`D4` đang xử lý); rời vùng thả khôi phục sạch không báo lỗi. | REQ-001, REQ-002, REQ-007, REQ-020, NFR-02 |
| AC-02 | Nút chọn tệp/thư mục khoá vùng thả & vô hiệu nút chọn trong suốt lúc hộp thoại mở (cả modal lẫn sheet không modal); Huỷ/Esc khôi phục `Idle`/`Ready` không lỗi; xác nhận chọn chạy cùng luồng với kéo thả. | REQ-002, REQ-004, REQ-007 |
| AC-03 | Thả/chọn 1 tệp `.wapp` (đủ 3 biến thể `.wapp`, `.Wapp`, `.WAPP`, > 0 byte) trên ổ nội bộ → phần xử lý D3 đạt ≤ 300 ms, bàn giao đường dẫn đích đã giải sang `C3`, không tự giải nén/chạy mã. | REQ-003, REQ-004, REQ-010, REQ-017, NFR-02 |
| AC-04 | Thả/chọn 1 thư mục ứng dụng hợp lệ (không rỗng, không thuộc danh sách cấm, kể cả `~/Downloads/MyApp` hoặc `/Volumes/<TenO>/MyGame`) → phần xử lý D3 ≤ 300 ms (short-circuit không quét sâu), bàn giao sang `D4`. | REQ-003, REQ-004, REQ-010, REQ-013, REQ-014, REQ-017, NFR-02 |
| AC-05 | Thả/chọn ≥ 2 mục cùng lúc (kể cả khi đang bận hoặc có chứa mục đang xử lý) → ưu tiên `REQ-005`, không nhận mục nào, báo "Mỗi lần chỉ nhập một tệp `.wapp` hoặc một thư mục ứng dụng". | REQ-005 |
| AC-06 | Thả `0 mục` → `no-op` khôi phục sạch; thả dữ liệu non-`file://` (`https://...`, text, ảnh tạm) → `Rejected` an toàn, không truy cập mạng/đĩa, không sập. | REQ-006 |
| AC-07 | Khi D3/C4 đang `Validating`, hộp thoại mở, `C3`/`D4` đang bận sau `HandedOff`, D5 `Deleting`, D1 `DATA-01`, hoặc runtime chưa sẵn sàng → vùng thả `Locked` & nút chọn vô hiệu kèm lý do rõ (`REQ-007`); thả 1 mục khác bị `Rejected` không xếp hàng (`REQ-008`). | REQ-007, REQ-008, REQ-020 |
| AC-08 | Thả/chọn đúng 1 mục trùng tệp `.wapp` đang xử lý ở D3/C4/`C3` hoặc thư mục đang xử lý ở D3/`D4` → ưu tiên trước `REQ-008`, so sánh không I/O chặn, bỏ qua im lặng không báo lỗi bận (alias khác lúc `Validating` rơi về `REQ-008`). | REQ-009, REQ-020 |
| AC-09 | Alias/symlink hợp lệ (1..8 cấp) trỏ tới `.wapp` (> 0 byte) hoặc thư mục hợp lệ → giải tới đích và bàn giao đúng `C3`/`D4`. | REQ-010, REQ-017, NFR-03 |
| AC-10 | Ca lỗi liên kết (`REQ-010`/`REQ-011`): alias/symlink hỏng, vòng lặp, > 8 cấp, hoặc trỏ sai loại → `Rejected` với thông báo liên kết không hợp lệ. | REQ-010, REQ-011, NFR-03 |
| AC-11 | Ca lỗi định dạng/loại mục (`REQ-010`/`REQ-012`): (a) tệp `.exe` đơn lẻ → `Rejected` kèm hướng dẫn sang màn hình chạy trực tiếp (không tự chạy); (b) `.zip`/`.dmg`/`.txt`; (c) gói `.app`/bundle; (d) thư mục đuôi `.wapp`; (e) `.wapp` 0 byte → từng ca đều `Rejected` rõ lý do. | REQ-010, REQ-012 |
| AC-12 | Ca lỗi thư mục rỗng (`REQ-010`/`REQ-013`): thư mục rỗng hoàn toàn hoặc chỉ chứa `.DS_Store`/`._*` → `Rejected` qua kiểm tra nông dừng sớm (short-circuit khi gặp mục không ẩn đầu tiên). | REQ-010, REQ-013 |
| AC-13 | Ca lỗi thư mục cấm (`REQ-010`/`REQ-014`): `/`, hệ thống macOS (gồm `/var` ↔ `/private/var`, `/etc` ↔ `/private/etc`, `/Users`), `/Volumes`, `/Volumes/<TenO>`, `$HOME`, `~/Desktop|Downloads|Documents|Library`, vùng lưu trữ WinNest (so sánh `realpath` không phân biệt hoa/thường, kể cả qua symlink/alias) → đều `Rejected` an toàn. | REQ-010, REQ-014 |
| AC-14 | Ca lỗi truy cập/thời gian (`REQ-010`/`REQ-015`): (a) không tồn tại, (b) thiếu quyền đọc, (c) Finder Alias ổ chưa gắn (không tự mount → không truy cập được, không báo nhầm liên kết hỏng), (d) quá 3 giây → `Rejected` → `Idle`, không kẹt UI/vùng thả. | REQ-010, REQ-015, NFR-01 |
| AC-15 | Thuộc tính `com.apple.quarantine` trên đĩa giống hệt trước và sau khi D3 bàn giao hoặc từ chối (D3 không xoá hay chỉnh sửa thuộc tính này). | REQ-015, REQ-016 |
| AC-16 | Giả lập TOCTOU đĩa trước bàn giao → không gọi `C3`/`D4`, chuyển `Rejected` → `Idle`; giả lập `C3`/`D4` trả bận nguyên tử (kể cả khi `D4` tiền kiểm không bận hoặc va chạm C4) → xử lý theo `REQ-008`. | REQ-017, REQ-018 |
| AC-17 | Khi `C3` hoặc `D4` chưa sẵn sàng (stub trung gian) hoặc từ chối → `Rejected` → `Idle` kèm thông báo an toàn và giữ nguyên vùng thả/nút chọn; khi tiếp nhận thành công → `HandedOff` → `Idle` tức thời & giữ vùng thả `Locked`. | REQ-019, REQ-020 |
| AC-18 | Mọi vùng thả, nút, hộp thoại, thông báo của D3 có 0 "Wine"/logo, 0 stack trace/PII/đường dẫn nhạy cảm; hỗ trợ đầy đủ đường dẫn có khoảng trắng & tiếng Việt có dấu. | REQ-021, REQ-022, NFR-04 |

---

## 8. Out of Scope

- **Ngoài chức năng D3:** `C1`–`C3` (manifest, nén/giải nén `.wapp`, chống zip slip, hộp thoại xác nhận cài gói), `B1`–`B8` (phân tích PE), `D4` (màn hình chỉnh sửa/tạo gói từ thư mục), quét đệ quy sâu nội dung thư mục (gồm phân tích thư mục chỉ chứa thư mục con rỗng), luồng chạy trực tiếp A2 (`wine-run-exe`), `C4` (`wapp-file-association`), `D1`, `D2`, `D5`, `D6`–`D9`, `G1`–`G4`.
- **Loại trừ bản đầu:** Xếp hàng đợi nhiều mục, nhập song song nhiều mục, tự động chạy `.exe` thả vào thư viện, gỡ cờ quarantine.
- **Chuyển sang `PLAN.md` (`Q6`):** Cơ chế kéo thả SwiftUI (`onDrop`), hộp thoại `NSOpenPanel`, tái sử dụng validator/normalizer của C4, dùng chung ranh giới `PackageIntakePort` (`C3`/`C4`) và định nghĩa cổng bàn giao/kiểm tra bận riêng cho nhánh thư mục (`D4`).

---

## Feature Lock

- Locked scope: Vùng kéo thả trực quan (`Ready`/`Hovering` ≤ 100 ms/`Locked` `REQ-007` kể cả sau `HandedOff` khi `C3`/`D4` đang xử lý) và nút chọn tệp/thư mục thay thế (khoá cả modal lẫn sheet không modal `REQ-004`); thứ tự ưu tiên `0 mục` → `> 1 mục` (`REQ-005`) → `non-file://` (`REQ-006`) → `trùng mục đang xử lý ở D3/C4/C3/D4` (`REQ-009`, 0 I/O chặn) → `từ chối khi Locked` (`REQ-008`) → `xác thực sơ bộ & bàn giao` (phần D3 ≤ 300 ms, timeout 3s bất đồng bộ, giải alias/symlink ≤ 8 cấp chống vòng lặp, phân loại `.wapp` > 0 byte sang `C3` dùng chung `C4` vs thư mục thường không rỗng kiểm tra nông short-circuit bỏ qua `.*` sang `D4` với ranh giới bận riêng + dự phòng không bận tiền kiểm + từ chối nguyên tử, từ chối `.exe` đơn lẻ kèm hướng dẫn / gói `.app` / thư mục `.wapp` / thư mục cấm `realpath` không phân biệt hoa/thường gồm `/Users` & `/Volumes/<TenO>` / ổ chưa gắn không tự mount, giữ nguyên vẹn `com.apple.quarantine` trên đĩa, kiểm tra lại TOCTOU đĩa & `.busy` nguyên tử, báo an toàn giữ nguyên vùng thả/nút chọn khi `C3`/`D4` chưa sẵn sàng, 0 "Wine"/PII).
- Deferred work: `C1`–`C3`, `B1`–`B8`, `D4`, `D6`–`D9`, `G1`–`G4`, xếp hàng nhiều mục, chốt `Q6` ở `PLAN.md`, đồng bộ hợp đồng khi triển khai `D4` và Người 2 chốt B/C1–C3 qua `/sdd-sync`.
- Change path: `/sdd-update --feature=drag-drop-import --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature `drag-drop-import` only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| # | Kịch bản Pre-mortem / Domain walkthrough | Tác động | Disposition |
| :--- | :--- | :--- | :--- |
| 1 | Người dùng kéo thả `/`, `/Users`, `/var` (symlink tới `/private/var`), `$HOME`, `~/Downloads`, `/Volumes/<TenO>` hoặc biến thể hoa/thường/symlink trỏ vào vùng lưu trữ WinNest. | `D4` cố đóng gói dữ liệu hệ thống/cá nhân hoặc tự đệ quy dữ liệu WinNest (`DATA-01`, `SEC-01`). | **Clarified rule:** `REQ-010`, `REQ-014`, `AC-13` (so sánh trên `realpath` không phân biệt hoa/thường; vẫn cho phép thư mục ứng dụng con hợp lệ). |
| 2 | Người dùng vừa kéo thả tệp `.wapp` vào D3 vừa nhấp đúp tệp khác (hoặc cùng tệp) qua C4, hoặc thả thư mục khi D4 vừa mở. | Phát sinh 2 phiên đồng thời hoặc báo lỗi bận sai khi trùng mục. | **Clarified rule:** `REQ-007`, `REQ-008`, `REQ-009`, `REQ-018`, `REQ-020`, `AC-07`, `AC-08`, `AC-16` (dùng chung `C3` với `C4`, ranh giới bận riêng cho `D4` + từ chối nguyên tử `.busy` + bỏ qua trùng 0 I/O chặn). |
| 3 | Thả thư mục rỗng chỉ chứa `.DS_Store`, thư mục có 10.000 mục con trên ổ mạng chậm, hoặc Finder Alias tới ổ chưa gắn. | Lọt thư mục rỗng, chậm vượt 300 ms/treo UI, hoặc báo sai liên kết hỏng. | **Clarified rule + Limitation:** `REQ-013`, `REQ-015`, `NFR-01`, `NFR-02`, `AC-12`, `AC-14` (kiểm tra nông short-circuit dừng ngay ở mục không ẩn đầu tiên, timeout 3s, ổ chưa gắn → không truy cập được; ghi nhận giới hạn thư mục chứa thư mục con rỗng ở mục 1). |
| 4 | Thả tệp `.exe` đơn lẻ, link web, gói `.app`, hoặc bấm nút chọn 2 lần khi sheet không modal đang mở. | Tự chạy mã ngoài ý muốn, crash parse dữ liệu hoặc mở 2 hộp thoại chọn song song (`SEC-01`). | **Clarified rule:** `REQ-004`, `REQ-006`, `REQ-007`, `REQ-012`, `AC-02`, `AC-06`, `AC-11`. |
| 5 | Bản dựng trung gian chưa có `C3`/`D4`, hoặc sau `HandedOff` vùng thả bật `Ready` sớm khi `C3`/`D4` đang mở. | Kéo thả im lặng không phản hồi hoặc thả đè lên phiên `C3`/`D4` đang xử lý. | **Clarified rule:** `REQ-001`, `REQ-007`, `REQ-019`, `REQ-020`, `AC-01`, `AC-17`. |

---

## Changelog

### v1.0.0 (2026-12-06) — DRAFT
- Khởi tạo đặc tả mức `DETAILED` (`Risk posture: elevated`) cho `drag-drop-import` (D3) từ `CONTEXT.md` v0.1.0 (`APPROVED`) và xác nhận 11 assumption Clarification-First (`BL-01`..`BL-04`, `NFR-Q1`..`NFR-Q3`, `EC-01`..`EC-04`) kèm 2 bổ sung và tinh chỉnh vòng 1 (tách `REQ-007` `WHILE` hiển thị `Locked` và `REQ-008` `IF...THEN` từ chối thả khi `Locked`; làm rõ nguồn bận dùng chung `C3`/`C4` vs ranh giới riêng `D4`; so sánh thư mục cấm trên `realpath` không phân biệt hoa/thường kèm `/Users` và `/Volumes/<TenO>`; kiểm tra nông short-circuit `REQ-013`; `REQ-016` giữ nguyên vẹn `com.apple.quarantine`; `REQ-004` khoá cả modal lẫn sheet không modal): 22 REQ EARS liên tục, 4 NFR đo được, bảng chuyển trạng thái Intake & DropZone, 18 AC, Feature Lock và Adversarial Quality Pass.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/drag-drop-import/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 22 REQ, 4 NFR, 18 AC)
- Recommendation: Chạy `/sdd-lint --feature=drag-drop-import` để kiểm định độc lập cú pháp EARS/REQ/edge case, sau đó Người 3 (`hyy04`) duyệt khoá `SPEC.md` bằng `/sdd-review --feature=drag-drop-import --artifact=spec --status=APPROVED ...` thành `APPROVED & LOCKED` trước khi sang `/sdd-plan --feature=drag-drop-import`.
- Evidence: `.sdd/features/drag-drop-import/CONTEXT.md` v0.1.0 (`APPROVED`, `hyy04`, `2026-12-06T23:12:07+07:00`); xác nhận Clarification-First (11 assumption + 2 bổ sung) và 4 điểm tinh chỉnh ngày 2026-12-06; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 (`APPROVED & LOCKED`); `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (`APPROVED & LOCKED`).
- Risks and assumptions: (1) `C3` và `D4` chưa có SDD nên D3 dùng ranh giới tiếp nhận trừu tượng (dùng chung `C3` với `C4`, ranh giới riêng cho `D4` dự phòng không bận ở tiền kiểm + từ chối nguyên tử khi bàn giao) và giữ vùng thả/nút chọn kèm thông báo an toàn theo `Q5`; (2) Thư mục chỉ chứa thư mục con rỗng vẫn qua bước kiểm tra nông short-circuit của D3 (`D4`/`B5` phân tích sâu); (3) Ngưỡng `NFR-01` (3s) và `NFR-02` (100 ms / 300 ms phần xử lý D3) là giá trị ban đầu cần đo lại trên máy Mac thật; (4) `Q6` chốt ở `PLAN.md`.
- Alternatives considered: (1) Gộp hiển thị `Locked` và từ chối sự kiện thả trong 1 REQ — bị loại để mỗi REQ giữ đúng 1 mẫu EARS (`WHILE` cho `REQ-007`, `IF...THEN` cho `REQ-008`); (2) Quét đệ quy sâu thư mục ở D3 — bị loại để bảo đảm `NFR-02` ≤ 300 ms và ranh giới sạch với `D4`/`B1`–`B8`.
- Required human decision: Chạy `/sdd-lint --feature=drag-drop-import`, kiểm tra 22 REQ, 4 NFR, bảng chuyển trạng thái, 18 AC và Adversarial Quality Pass; sau đó ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet va khoa SPEC.md v1.0.0 muc DETAILED cho drag-drop-import (D3): 22 REQ, 4 NFR, 18 AC da pass /sdd-lint (0 ERROR); chuyen W-01..W-03 sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-06T23:25:17+07:00
- Follow-up: /sdd-plan --feature=drag-drop-import
