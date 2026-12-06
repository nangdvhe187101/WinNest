# SPEC — wapp-file-association

# Version: 1.0.0
# Status: APPROVED & LOCKED
# Feature: wapp-file-association
# Owner: Người 3 (hyy04)
# Depth: DETAILED
# Risk posture: elevated
# Architecture Profile: .sdd/architecture-profile.md v2.0.0 (APPROVED)
# Constitution: CONSTITUTION.md v2.1.0 (LOCKED & APPROVED)
# Ngày tạo: 2026-12-06

---

## 1. Context & Goal

Chức năng C4 (`wapp-file-association`) đăng ký phần mở rộng tệp gói ứng dụng `.wapp` với hệ điều hành macOS và tiếp nhận yêu cầu mở tệp `.wapp` từ hệ điều hành (nhấp đúp, "Open With WinNest", kéo thả lên biểu tượng app) ở cả khởi động nguội lẫn khi đang mở sẵn, xác thực sơ bộ an toàn rồi bàn giao sang ranh giới tiếp nhận gói (`C3`/`D3`) theo [CONTEXT.md](./CONTEXT.md) (`APPROVED`, `hyy04`, `2026-12-06T22:08:16+07:00`).

- **Methodology Profile (kế thừa từ CONTEXT):** `Depth: DETAILED` · `Risk posture: elevated` · `High-risk review route`: `Human Final Review` bắt buộc qua `/sdd-review`, kiểm soát an toàn đầu vào tệp/liên kết (`SEC-01`, `DATA-01`) và Human checkpoint trước mọi kiểm thử đăng ký/mở tệp thật trên macOS · `Decision owner`: Người 3 (`hyy04`).
- **Profile binding & giới hạn đã biết:** Swift 6 + SwiftUI, Clean Architecture 6 SPM target + 3 test target (`ARCH-01`), gói ứng dụng `.app` sinh bằng XcodeGen từ `project.yml` (`XcodeGen`/`xcodebuild` hiện `UNVERIFIED` tới sau `embed-wine/T001` và re-approval Architecture Profile), không dùng third-party package. Giới hạn đã biết: (1) `Q4 APPROVED ASSUMPTION`: tạm chốt `.wapp` là tệp lưu trữ nén đơn lẻ (không phải thư mục gói/bundle) và dùng biểu tượng mặc định của ứng dụng ở bản đầu — đồng bộ lại và cập nhật `.sdd/shared_context.md` qua `/sdd-sync` khi Người 2 chốt SDD C1/C2; (2) ranh giới tiếp nhận gói trừu tượng của `C3`/`D3` cung cấp trạng thái đang bận và đường dẫn tệp đang xử lý (nếu có) để C4 kiểm tra cho `REQ-007`/`REQ-008` ngay cả sau khi `HandedOff` chuyển tức thời về `Idle` (chi tiết hợp đồng kỹ thuật chốt ở `PLAN.md` `Q6` và kiểm chứng độc lập qua port giả); (3) kiểm tra toàn vẹn nội dung nén, `manifest.json` và chống zip slip thuộc trách nhiệm C3 sau khi bàn giao, và kernel-level TOCTOU ngoài user-space là giới hạn của hệ điều hành; (4) sự kiện khởi động nguội chỉ giữ tạm 1 lượt trong bộ nhớ tới khi giao diện khởi tạo xong (mất nếu thoát WinNest trước khi kịp xử lý); (5) chi tiết khai báo UTI/document types trong gói ứng dụng (`Q6`) giữ `DEFERRED` đến `/sdd-plan`.

---

## 2. Actors & Roles

| Actor | Vai trò & giới hạn quyền |
| :--- | :--- |
| Người dùng cuối | Nhấp đúp tệp `.wapp` hoặc chọn "Open With WinNest" từ Finder/hệ điều hành; xem thông báo nếu yêu cầu bị từ chối hoặc tiếp tục cài đặt tại luồng C3/D3 sau khi bàn giao. |
| Hệ điều hành macOS | Đọc khai báo định dạng tệp `.wapp` từ gói ứng dụng, hiển thị loại tài liệu/biểu tượng mặc định của WinNest và gửi sự kiện mở URL tệp khi cold launch hoặc warm launch. |
| WinNest (`wapp-file-association` / C4) | Giữ tạm tối đa 1 lượt cold launch, kiểm tra trạng thái bận/chặn từ D1/D5/runtime/C3, giải liên kết an toàn tối đa 8 cấp chống vòng lặp, xác thực sơ bộ tệp (timeout 3s), kiểm tra lại chống TOCTOU và bàn giao sang C3/D3 (tuyệt đối không tự chạy mã thực thi). |
| Ranh giới tiếp nhận gói (`C3`/`D3`) | Nhận đường dẫn tệp `.wapp` đích đã xác thực sơ bộ từ C4, cung cấp trạng thái đang bận và đường dẫn tệp đang xử lý (nếu có) để C4 kiểm tra `REQ-007`/`REQ-008`, và tự chịu trách nhiệm hộp thoại xác nhận cài đặt, kiểm tra cấu trúc nén và giải nén. |
| Nguồn trạng thái hệ thống (D1, D5, `embed-wine`) | Cung cấp trạng thái chặn `DATA-01` của danh sách (D1), trạng thái `Deleting` (D5) và trạng thái sẵn sàng của runtime (`embed-wine` / `wine-run-exe` `REQ-003`). |

---

## 3. Functional Requirements

> **Thứ tự ưu tiên đánh giá khi nhận sự kiện mở tệp:** (1) Kiểm tra số lượng URL > 1 (`REQ-004` → từ chối toàn bộ); (2) nếu đúng 1 URL và đang xử lý (`Validating`, khoảnh khắc bàn giao `HandedOff`, hoặc `C3`/`D3` đang bận), kiểm tra trùng tệp đang xử lý (`REQ-008` → đưa cửa sổ ra trước và bỏ qua im lặng) **trước**; (3) nếu không trùng (hoặc không phải `file://` theo `REQ-005`), áp dụng từ chối bận/chặn (`REQ-007`).

### REQ-001: Đăng ký định dạng tệp `.wapp` với hệ điều hành macOS
The WinNest wapp-file-association system SHALL đăng ký phần mở rộng `.wapp` (không phân biệt hoa/thường) với hệ điều hành macOS là tệp lưu trữ nén đơn lẻ kế thừa định dạng lưu trữ nén (không phải thư mục gói/bundle, theo `Q4 APPROVED ASSUMPTION`), sử dụng biểu tượng mặc định của ứng dụng WinNest cho bản đầu và hiển thị WinNest trong danh sách mở tệp ("Open With").

### REQ-002: Tiếp nhận yêu cầu mở tệp khi WinNest đang mở sẵn (warm launch)
WHEN WinNest đang chạy ở trạng thái `Idle` nhận được sự kiện mở đúng 1 URL tệp cục bộ (`file://`) từ hệ điều hành (và hệ thống không bận/không bị chặn), the WinNest wapp-file-association system SHALL đưa cửa sổ WinNest ra phía trước, chuyển sang `Validating` và thực hiện xác thực sơ bộ bất đồng bộ trong giới hạn `NFR-01`/`NFR-02`.

### REQ-003: Giữ tạm đúng 1 lượt yêu cầu khi khởi động nguội (cold launch)
WHEN WinNest được hệ điều hành khởi động nguội kèm đúng 1 URL tệp cục bộ (`file://`) trong lúc trạng thái khởi tạo ban đầu chưa hoàn tất, the WinNest wapp-file-association system SHALL giữ tạm đúng 1 lượt yêu cầu đó trong bộ nhớ (mất nếu ứng dụng thoát trước khi kịp xử lý) và ngay khi trạng thái khởi động ban đầu (runtime và danh sách D1) hoàn tất thì đưa cửa sổ ra trước và xử lý xác thực sơ bộ theo `REQ-002` trong ≤ 500 ms (`NFR-02`).

### REQ-004: Từ chối khi một sự kiện mở chứa nhiều tệp cùng lúc từ hệ điều hành
IF **một** sự kiện mở tệp đơn lẻ từ hệ điều hành (ở cold launch, warm launch, hoặc khi đang xử lý một tệp khác kể cả khi danh sách có chứa tệp đang xử lý) chứa danh sách nhiều hơn 1 URL (`Q2`, `EC-01`, `EC-03`), THEN the WinNest wapp-file-association system SHALL đánh giá quy tắc này ở ưu tiên cao nhất (trước `REQ-008` và `REQ-007`), không giữ tệp nào trong bộ đệm, đưa cửa sổ ra trước khi giao diện sẵn sàng, chuyển sang `Rejected` → `Idle` (không ngắt lượt hợp lệ đang chạy nếu có) và hiển thị thông báo rõ "Mỗi lần chỉ mở một tệp `.wapp`" (đồng bộ tinh thần `wine-run-exe` `REQ-002`).

### REQ-005: Từ chối URL không phải tệp cục bộ
IF sự kiện mở từ hệ điều hành chứa URL không phải tệp cục bộ (`file://`) hoặc URL sai định dạng (`EC-04`), THEN the WinNest wapp-file-association system SHALL không thực hiện truy cập mạng hay đĩa, không làm sập ứng dụng, chuyển sang `Rejected` → `Idle` và hiển thị thông báo lỗi an toàn.

### REQ-006: Từ chối sự kiện mở thứ hai riêng rẽ trong lúc cold launch đã giữ tạm sự kiện đầu
IF WinNest đang khởi động nguội và nhận **hai** sự kiện mở riêng rẽ liên tiếp, trong đó sự kiện thứ nhất hợp lệ (đúng 1 URL `file://`) đã nằm trong bộ đệm cold launch chưa kịp xử lý mà nhận tiếp sự kiện mở thứ hai từ hệ điều hành (`EC-03`), THEN the WinNest wapp-file-association system SHALL giữ nguyên sự kiện thứ nhất đang giữ tạm (không ghi đè im lặng, không xếp hàng đợi) và từ chối sự kiện thứ hai theo quy tắc 1 tệp/lượt (`Q2`/`Q3`).

### REQ-007: Từ chối khi WinNest đang bận hoặc bị chặn
IF sau khi đã qua kiểm tra `REQ-004` (số lượng URL = 1) và không thuộc nhánh trùng tệp của `REQ-008`, tại thời điểm tiếp nhận (hoặc ngay sau khi cold launch khởi tạo xong), D5 đang ở trạng thái `Deleting`, danh sách D1 đang ở trạng thái chặn bảo vệ `DATA-01`, môi trường chạy `embed-wine` chưa sẵn sàng (`wine-run-exe` `REQ-003`), hoặc WinNest đang xử lý một tệp `.wapp` **khác** tại `Validating`, khoảnh khắc `HandedOff`, hay tại ranh giới tiếp nhận gói `C3`/`D3` (truy vấn qua trạng thái bận mà `C3`/`D3` cung cấp ngay cả sau khi `HandedOff` đã chuyển tức thời về `Idle`, `Q3`), THEN the WinNest wapp-file-association system SHALL đưa cửa sổ ra trước, huỷ lượt giữ tạm (nếu là cold launch), không xếp hàng đợi, chuyển sang `Rejected` → `Idle` (không ngắt lượt đang xử lý) và hiển thị thông báo lý do rõ ràng (kèm đường dẫn tới luồng chuẩn bị runtime nếu chưa sẵn sàng).

### REQ-008: Bỏ qua im lặng khi nhấp đúp trùng đúng tệp `.wapp` đang xử lý
IF sau khi đã qua kiểm tra `REQ-004` (số lượng URL = 1), WinNest đang ở `Validating`, trong khoảnh khắc bàn giao `HandedOff`, hoặc ranh giới tiếp nhận gói `C3`/`D3` báo đang bận xử lý một tệp `.wapp`, và yêu cầu mới là đúng 1 URL `file://` trùng với tệp đang xử lý — so sánh theo đường dẫn đích đã giải (từ `HandedOff` hoặc do ranh giới `C3`/`D3` cung cấp) hoặc đường dẫn đầu vào đã chuẩn hoá khi đang trong `Validating` để không phát sinh thêm I/O chặn (`EC-01`), THEN the WinNest wapp-file-association system SHALL đánh giá quy tắc này **trước** `REQ-007`, đưa cửa sổ WinNest ra trước và bỏ qua yêu cầu trùng lặp mà không tạo lượt bàn giao thứ hai và không hiển thị thông báo lỗi bận. (*Giới hạn chấp nhận:* nếu đang ở bước `Validating` mà nhận một alias/symlink khác trỏ cùng tệp đích thì so sánh đường dẫn đầu vào chưa giải có thể không khớp và rơi an toàn về `REQ-007` báo đang bận.)

### REQ-009: Giải liên kết an toàn và xác thực sơ bộ tệp `.wapp` hợp lệ
WHEN hệ thống thực hiện xác thực sơ bộ 1 URL `file://` trong trạng thái `Validating` (chạy bất đồng bộ với giới hạn chờ **3 giây** theo `NFR-01`), the WinNest wapp-file-association system SHALL giải liên kết (alias/symlink) an toàn tối đa **8 cấp** có phát hiện vòng lặp (`NFR-03`) và xác nhận tệp đích cuối tồn tại, đọc được, là tệp thường (không phải thư mục/gói), có kích thước **> 0 byte** (`BL-02`) và có phần mở rộng `.wapp` không phân biệt hoa/thường (hỗ trợ khoảng trắng và ký tự Unicode/tiếng Việt có dấu theo `NFR-04`).

### REQ-010: Từ chối liên kết hỏng, vòng lặp hoặc vượt quá 8 cấp
IF mục đầu vào là alias hoặc symlink bị hỏng, tạo thành vòng lặp, vượt quá **8 cấp** giải liên kết liên tiếp, hoặc trỏ tới đích không phải tệp thường có đuôi `.wapp` (`Q5`, `NFR-03`), THEN the WinNest wapp-file-association system SHALL chuyển sang `Rejected` → `Idle` và hiển thị thông báo lỗi an toàn nêu liên kết tệp không hợp lệ.

### REQ-011: Từ chối sai đuôi, thư mục/gói giả danh hoặc tệp rỗng 0 byte
IF tệp đầu vào (hoặc đích cuối sau giải liên kết) không có đuôi `.wapp` (ví dụ `.exe`, `.zip`, `.txt`), là thư mục hoặc gói (kể cả khi tên kết thúc bằng `.wapp`), hoặc có kích thước bằng **0 byte** (`BL-02`, `EC-04`), THEN the WinNest wapp-file-association system SHALL chuyển sang `Rejected` → `Idle`, hiển thị thông báo lỗi rõ ràng và SHALL không chuyển hướng sang luồng chạy `.exe` của `wine-run-exe`.

### REQ-012: Từ chối tệp không tồn tại, thiếu quyền đọc hoặc quá hạn 3 giây
IF tệp đích không còn tồn tại, không đọc được / bị macOS từ chối quyền truy cập, hoặc bước xác thực sơ bộ trên ổ đĩa rời / ổ mạng vượt quá **3 giây** (`BL-03`, `NFR-01`), THEN the WinNest wapp-file-association system SHALL chuyển sang `Rejected` → `Idle`, không để kẹt trạng thái `Validating` và hiển thị thông báo lỗi an toàn tương ứng.

### REQ-013: Giữ nguyên vẹn thuộc tính quarantine của macOS
The WinNest wapp-file-association system SHALL không tự xoá, chỉnh sửa hay vượt qua cờ quarantine của hệ điều hành trên tệp `.wapp` tải từ internet (`BL-03`): sau khi C4 xác thực và bàn giao (hoặc từ chối), thuộc tính quarantine của tệp trên đĩa phải được giữ nguyên vẹn như trước khi mở; nếu hệ điều hành cho phép đọc tệp hợp lệ thì tiếp tục quy trình bàn giao bình thường.

### REQ-014: Kiểm tra lại chống TOCTOU và bàn giao sang ranh giới tiếp nhận gói
WHEN xác thực sơ bộ `REQ-009` đạt hợp lệ, the WinNest wapp-file-association system SHALL kiểm tra lại ngay trước lúc bàn giao rằng tệp đích đã giải liên kết vẫn tồn tại, là tệp thường đọc được (> 0 byte), rồi chuyển sang `HandedOff` và bàn giao đường dẫn đích đã giải sang ranh giới tiếp nhận gói (`C3`/`D3`), đồng thời SHALL không tự chạy mã thực thi và không tự giải nén gói (`Q1`, `EC-02`).

### REQ-015: Từ chối khi xảy ra TOCTOU ngay trước lúc bàn giao
IF tại bước kiểm tra lại ngay trước lúc bàn giao (`REQ-014`), tệp đích đã bị xoá, di chuyển, mất quyền đọc hoặc bị tráo thành thư mục/liên kết không hợp lệ (`EC-02`), THEN the WinNest wapp-file-association system SHALL không gọi ranh giới tiếp nhận gói, chuyển sang `Rejected` → `Idle` và hiển thị thông báo tệp không còn khả dụng.

### REQ-016: Xử lý khi ranh giới tiếp nhận gói (`C3`/`D3`) chưa sẵn sàng hoặc từ chối
IF ranh giới tiếp nhận gói (`C3`/`D3`) chưa được kích hoạt trong bản tích hợp trung gian hoặc trả kết quả không thể tiếp nhận tệp (`BL-01`), THEN the WinNest wapp-file-association system SHALL chuyển sang `Rejected` → `Idle` và hiển thị thông báo an toàn nêu tính năng cài đặt gói `.wapp` hiện chưa sẵn sàng/không thể tiếp nhận (không im lặng và không sập ứng dụng).

### REQ-017: Chuyển tiếp tức thời từ `HandedOff` về `Idle`
WHEN ranh giới tiếp nhận gói (`C3`/`D3`) đã xác nhận tiếp quản phiên tiếp nhận từ `HandedOff`, the WinNest wapp-file-association system SHALL chuyển tức thời từ `HandedOff` về `Idle`; mọi sự kiện đến trong khoảnh khắc bàn giao vẫn áp dụng đúng thứ tự ưu tiên `REQ-004` → `REQ-008` → `REQ-007`, và sau khi về `Idle`, C4 tiếp tục kiểm tra trạng thái bận cùng đường dẫn tệp đang xử lý do ranh giới `C3`/`D3` cung cấp cho các lượt mở tiếp theo (`REQ-007`, `REQ-008`).

### REQ-018: Không hiển thị tên hoặc logo lớp tương thích trên giao diện WinNest
The WinNest wapp-file-association system SHALL không hiển thị chữ "Wine" hay logo Wine trong nhãn loại tài liệu, giao diện, hộp thoại và thông báo lỗi do WinNest hiển thị thuộc feature này (`wine-run-exe` `REQ-011`; không bao gồm hộp thoại hệ thống của macOS nằm ngoài kiểm soát của C4).

### REQ-019: Bảo vệ thông tin lỗi và log
The WinNest wapp-file-association system SHALL không để lộ stack trace, username/PII, đường dẫn tuyệt đối nhạy cảm hay chi tiết kỹ thuật thô trong mọi thông báo lỗi của C4, và SHALL mask PII nếu có ghi log theo `SEC-01` và `ENG-02`.

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Giới hạn chờ xác thực sơ bộ bất đồng bộ | Giải liên kết và xác thực sơ bộ chạy bất đồng bộ (không đơ UI), giới hạn chờ tối đa **3 giây** cho ổ rời/ổ mạng chậm (`REQ-012`, nhất quán `app-list` `NFR-01`). |
| NFR-02 | Độ trễ tiếp nhận sự kiện mở tệp | Warm launch (ổ nội bộ): **phần xử lý của C4** (từ lúc nhận URL đến lúc kích hoạt lời gọi bàn giao hoặc trả `Rejected`, không bao gồm thời gian giải nén/UI bên trong `C3`/`D3`) đạt **≤ 300 ms**; cold launch: phần xử lý của C4 cho lượt giữ tạm đạt **≤ 500 ms** sau khi kiểm tra khởi động ban đầu hoàn tất (giá trị ban đầu, đo lại trên máy Mac thật khi có app bundle `.app`). |
| NFR-03 | Độ sâu giải liên kết chống vòng lặp | Tối đa **8 cấp** giải liên kết (alias/symlink) liên tiếp kèm tập đường dẫn đã duyệt để phát hiện vòng lặp ngay lập tức (`REQ-009`, `REQ-010`). |
| NFR-04 | Tương thích đường dẫn macOS | Hỗ trợ đầy đủ đường dẫn và tên tệp `.wapp` có khoảng trắng và ký tự Unicode/tiếng Việt có dấu (`wine-run-exe` `NFR-04`). |

---

## 5. Data Model & Bảng chuyển trạng thái

*Mô tả nghiệp vụ technology-neutral; khai báo kỹ thuật trong gói ứng dụng (`project.yml`/UTI) và hợp đồng bàn giao `C3`/`D3` (`Q6`) chốt ở `PLAN.md`.*

- **IncomingPackageRequest:** `rawURLs` (danh sách URL từ OS), `launchMode` (`coldLaunch` | `warmLaunch`), `receivedAt`, `normalizedInputPath?`, `resolvedCanonicalPath?`.
- **FileOpenIntakeState (4 trạng thái):** `Idle` | `Validating(activeInputPath)` | `HandedOff(resolvedPath)` (trạng thái chuyển tiếp tức thời về `Idle` ngay khi `C3`/`D3` xác nhận tiếp quản; sự kiện đến trong khoảnh khắc bàn giao vẫn áp dụng thứ tự `REQ-004` → `REQ-008` → `REQ-007`) | `Rejected(reason)`.
- **Trạng thái bận từ ranh giới `C3`/`D3`:** Ranh giới tiếp nhận gói trừu tượng cung cấp trạng thái đang bận và đường dẫn tệp đang xử lý (nếu có) để C4 kiểm tra `REQ-007`/`REQ-008` ngay cả sau khi `HandedOff` đã chuyển tức thời về `Idle` (chốt hợp đồng kỹ thuật ở `PLAN.md` `Q6`, kiểm chứng độc lập qua port giả).
- **ColdLaunchBuffer:** Giữ tối đa **1 lượt** sự kiện đơn hợp lệ (`file://`, đúng 1 URL) trong bộ nhớ khi giao diện/khởi động ban đầu chưa hoàn tất; mất nếu thoát app trước khi xử lý; không xếp hàng đợi.

### Bảng chuyển trạng thái (áp dụng ưu tiên `REQ-004` → `REQ-008` → `REQ-007`)

| Từ | Sự kiện | Điều kiện | Tới | Hành vi |
| :--- | :--- | :--- | :--- | :--- |
| `Idle` | Nhận sự kiện mở từ OS (warm launch) | Đúng 1 URL `file://`, không bận/không bị chặn | `Validating` | Đưa cửa sổ ra trước, kiểm tra bất đồng bộ ≤ 3s |
| `Idle` | Nhận sự kiện mở lúc cold launch (chưa khởi tạo xong) | Đúng 1 URL `file://` và bộ đệm cold đang trống (`REQ-003`) | `Idle` (giữ tạm 1 lượt) | Xử lý ngay khi khởi tạo xong (≤ 500 ms) |
| `Idle` | 1 sự kiện chứa > 1 URL (warm/cold), hoặc URL non-`file://`, hoặc sự kiện thứ 2 riêng rẽ khi cold buffer đã có sự kiện 1 | `REQ-004`, `REQ-005`, `REQ-006` | `Rejected` → `Idle` | `REQ-004` không giữ tệp nào; `REQ-006` giữ nguyên sự kiện 1; báo an toàn |
| `Idle` | Nhận đúng 1 URL `file://` nhưng hệ thống bận/chặn (`Deleting`, `DATA-01`, runtime chưa sẵn sàng, hoặc `C3`/`D3` báo bận tệp **khác**) | Không trùng tệp đang xử lý ở `C3`/`D3` (`REQ-007`) | `Rejected` → `Idle` | Đưa cửa sổ ra trước; báo lý do rõ, không xếp hàng |
| `Validating` / `HandedOff` / `Idle` (khi `C3`/`D3` bận) | Nhận đúng 1 URL `file://` trùng tệp đang xử lý (`EC-01`) | Ưu tiên **trước** `REQ-007`; so sánh đích đã giải hoặc input chuẩn hoá (0 I/O chặn) | Giữ nguyên trạng thái | Đưa cửa sổ ra trước, bỏ qua trùng lặp (`REQ-008`) |
| `Validating` / `HandedOff` / `Idle` (khi `C3`/`D3` bận) | 1 sự kiện > 1 URL (ưu tiên `REQ-004`, kể cả chứa tệp đang xử lý) hoặc 1 URL tệp khác (`REQ-007`) | Không rơi vào `REQ-008` | Báo `Rejected` (không ngắt lượt đang chạy) | Từ chối yêu cầu mới kèm lý do rõ |
| `Validating` | Xác thực lỗi / quá 3s / TOCTOU trước bàn giao | `REQ-010`, `011`, `012`, `015` | `Rejected` → `Idle` | Hiển thị lý do an toàn, giải phóng `Validating` |
| `Validating` | Xác thực + kiểm tra lại TOCTOU đạt (`REQ-014`) | Ranh giới `C3`/`D3` tiếp nhận thành công | `HandedOff` → `Idle` (tức thời) | Bàn giao đường dẫn đích đã giải; sau đó dựa trạng thái bận từ `C3`/`D3` (`REQ-017`) |
| `Validating` | Xác thực đạt nhưng `C3`/`D3` chưa sẵn sàng hoặc từ chối (`REQ-016`) | Ranh giới `C3`/`D3` báo lỗi/chưa sẵn sàng | `Rejected` → `Idle` | Thông báo an toàn, không im lặng/không sập |

---

## 6. Error Handling

| Điều kiện | Trạng thái | Hành vi & bảo toàn | REQ |
| :--- | :--- | :--- | :--- |
| 1 sự kiện đơn lẻ chứa > 1 URL (kể cả cold launch hay đang xử lý tệp trùng) | `Rejected` → `Idle` | Ưu tiên cao nhất; không giữ tệp nào; báo "Mỗi lần chỉ mở một tệp `.wapp`" | REQ-004 |
| URL không phải `file://` hoặc sai định dạng | `Rejected` → `Idle` | Không truy cập mạng/đĩa, không sập; báo lỗi an toàn | REQ-005 |
| Hệ thống bận/chặn (`Deleting`, `DATA-01`, runtime chưa sẵn sàng, `C3`/`D3` bận tệp khác, hoặc sự kiện thứ 2 riêng rẽ khi cold buffer đã có sự kiện 1) | `Rejected` → `Idle` | Không xếp hàng đợi (`REQ-006` giữ nguyên sự kiện 1); báo lý do rõ (+ đường tới luồng runtime nếu cần) | REQ-006, REQ-007 |
| Liên kết hỏng, vòng lặp, vượt 8 cấp, sai đích | `Rejected` → `Idle` | Chặn vòng lặp; báo liên kết không hợp lệ | REQ-010 |
| Sai đuôi (`.exe`/`.zip`...), thư mục/gói giả danh `.wapp`, hoặc tệp 0 byte | `Rejected` → `Idle` | Từ chối; không chuyển sang luồng chạy `.exe` của A2 | REQ-011 |
| Tệp không tồn tại, thiếu quyền đọc, hoặc kiểm tra quá 3 giây | `Rejected` → `Idle` | Không treo `Validating`; giữ nguyên vẹn thuộc tính quarantine trên đĩa | REQ-012, REQ-013 |
| TOCTOU trước bàn giao hoặc C3/D3 chưa sẵn sàng/từ chối | `Rejected` → `Idle` | Không bàn giao tệp hỏng; báo lỗi an toàn | REQ-015, REQ-016 |

---

## 7. Acceptance Criteria

| ID | Tiêu chí kiểm chứng | Liên kết |
| :--- | :--- | :--- |
| AC-01 | Khai báo đăng ký `.wapp` với macOS đúng loại tệp lưu trữ nén đơn lẻ (không phải bundle), dùng biểu tượng mặc định của WinNest và xuất hiện WinNest trong "Open With". | REQ-001 |
| AC-02 | Warm launch với 1 tệp có đủ ba biến thể đuôi `.wapp`, `.Wapp`, `.WAPP` trên ổ nội bộ → đưa cửa sổ ra trước, phần xử lý của C4 (xác thực sơ bộ tới lúc kích hoạt bàn giao đường dẫn đích đã giải sang `C3`/`D3`) đạt ≤ 300 ms, không tự chạy mã thực thi. | REQ-002, REQ-009, REQ-014, NFR-02 |
| AC-03 | Cold launch nhận 1 sự kiện hợp lệ (đúng 1 URL `.wapp`) → giữ tạm trong bộ đệm, phần xử lý của C4 hoàn tất ≤ 500 ms sau khởi tạo; nếu có sự kiện mở thứ 2 riêng rẽ đến trước khi khởi tạo xong → giữ nguyên sự kiện 1 và từ chối sự kiện 2 (`REQ-006`). | REQ-003, REQ-006, NFR-02 |
| AC-04 | **Một** sự kiện đơn lẻ từ OS chứa ≥ 2 URL (warm launch, cold launch, hoặc lúc đang xử lý kể cả khi có chứa tệp đang xử lý) → ưu tiên cao nhất (`REQ-004`), không giữ tệp nào trong bộ đệm, báo "Mỗi lần chỉ mở một tệp `.wapp`". | REQ-004 |
| AC-05 | Nhận URL không phải `file://` (như `https://...`, scheme lạ) → từ chối an toàn (`Rejected`), không truy cập mạng/đĩa, không sập. | REQ-005 |
| AC-06 | Nhận 1 tệp `.wapp` (không trùng tệp đang xử lý) khi D5 `Deleting`, danh sách D1 bị chặn `DATA-01`, runtime chưa sẵn sàng (gồm cả sau khởi tạo cold launch), hoặc `C3`/`D3` báo đang bận xử lý tệp khác (kiểm chứng qua port giả sau khi `HandedOff` về `Idle`) → từ chối kèm lý do rõ, không xếp hàng đợi. | REQ-007, REQ-017 |
| AC-07 | Nhấp đúp trùng đúng 1 tệp `.wapp` đang xử lý ở `Validating`, khoảnh khắc `HandedOff`, hoặc khi `C3`/`D3` báo bận (port giả trả đường dẫn đang xử lý) → áp dụng **trước** `REQ-007`, so sánh không sinh I/O chặn, đưa cửa sổ ra trước, bỏ qua im lặng (ghi nhận giới hạn alias khác lúc `Validating` rơi an toàn về `REQ-007`). | REQ-008, REQ-017 |
| AC-08 | Alias/symlink hợp lệ (1..8 cấp) trỏ tới tệp thường đọc được đuôi `.wapp` → giải tới tệp đích và bàn giao đường dẫn đích đã giải. | REQ-009, REQ-014, NFR-03 |
| AC-09 | Ca lỗi liên kết (`REQ-009`/`REQ-010`): alias/symlink hỏng, vòng lặp, vượt quá 8 cấp, hoặc trỏ tới thư mục/tệp không có đuôi `.wapp` → `Rejected` với thông báo liên kết không hợp lệ. | REQ-009, REQ-010, NFR-03 |
| AC-10 | Ca lỗi định dạng/loại mục (`REQ-009`/`REQ-011`): (a) sai đuôi (`.exe`/`.zip`/`.txt`), (b) thư mục/gói giả danh có tên kết thúc `.wapp`, (c) tệp `.wapp` rỗng 0 byte → từng ca đều `Rejected` với lý do rõ, không chuyển sang luồng chạy `.exe` của A2. | REQ-009, REQ-011 |
| AC-11 | Ca lỗi truy cập/thời gian (`REQ-009`/`REQ-012`): (a) tệp không tồn tại, (b) thiếu quyền đọc, (c) kiểm tra trên ổ rời/ổ mạng quá 3 giây → từng ca đều `Rejected` → `Idle`, không treo UI và không kẹt `Validating`. | REQ-009, REQ-012, NFR-01 |
| AC-12 | Tệp `.wapp` có gắn thuộc tính quarantine trên đĩa → sau khi C4 xác thực và bàn giao (khi đọc được) hoặc `Rejected` (khi hệ điều hành từ chối quyền), thuộc tính quarantine của tệp trên đĩa vẫn giữ nguyên vẹn như trước khi mở (không bị C4 xoá hay chỉnh sửa). | REQ-012, REQ-013 |
| AC-13 | Giả lập tệp bị xoá/đổi thành thư mục ngay giữa lúc xong `REQ-009` và trước lời gọi bàn giao `REQ-014` → không gọi C3/D3, chuyển `Rejected` → `Idle`. | REQ-014, REQ-015 |
| AC-14 | Khi C3/D3 chưa sẵn sàng (stub trung gian) hoặc từ chối bàn giao → `Rejected` → `Idle` kèm thông báo an toàn, không im lặng/không sập; khi C3/D3 tiếp nhận thành công → `HandedOff` → `Idle`. | REQ-016, REQ-017 |
| AC-15 | Mọi nhãn loại tài liệu, giao diện, hộp thoại và thông báo do WinNest hiển thị thuộc C4 không chứa chữ "Wine"/logo, stack trace, username/PII hay đường dẫn tuyệt đối nhạy cảm. | REQ-018, REQ-019 |
| AC-16 | Mở và bàn giao thành công tệp `.wapp` nằm trong đường dẫn và tên tệp có khoảng trắng, ký tự Unicode/tiếng Việt có dấu. | REQ-009, NFR-04 |

---

## 8. Out of Scope

- **Ngoài chức năng C4:** Thiết kế `manifest.json` (`C1`), nén/tạo gói `.wapp` (`C2`, `D4`), hộp thoại xác nhận cài đặt, giải nén an toàn / chống zip slip / kiểm tra cấu trúc bên trong gói (`C3`), kéo thả vào cửa sổ (`D3`), `D1`, `D2`, `D5`, `D6`–`D9`, đóng gói/ký mã/Gatekeeper (`G1`–`G4`).
- **Loại trừ bản đầu:** Xếp hàng đợi nhiều tệp `.wapp`, mở song song nhiều yêu cầu `.wapp`, thiết kế tệp biểu tượng riêng cho `.wapp`, gỡ cờ quarantine macOS.
- **Chuyển sang `PLAN.md` (`Q6`):** Định danh UTI, khai báo trong `project.yml`/`Info.plist`, cơ chế nhận sự kiện cold/warm launch trong `WinNestApp`, hợp đồng bàn giao kỹ thuật sang C3/D3 và phụ thuộc `embed-wine/T001` (`XcodeGen`).

---

## Feature Lock

- Locked scope: Đăng ký phần mở rộng `.wapp` (không phân biệt hoa/thường: `.wapp`/`.Wapp`/`.WAPP`) là tệp lưu trữ nén đơn lẻ dùng biểu tượng mặc định của WinNest (`Q4 APPROVED ASSUMPTION`); tiếp nhận sự kiện mở tệp ở warm launch (phần C4 ≤ 300 ms) và cold launch (giữ tạm 1 sự kiện đơn trong bộ nhớ, phần C4 ≤ 500 ms sau khởi tạo); áp dụng đúng thứ tự ưu tiên `REQ-004` (> 1 URL trong 1 sự kiện) → `REQ-008` (trùng đúng 1 tệp đang xử lý, 0 I/O chặn) → `REQ-007` (bận/chặn, kể cả trạng thái bận do ranh giới `C3`/`D3` cung cấp sau khi `HandedOff` chuyển tức thời về `Idle`); chỉ nhận `file://`; phân biệt rõ `REQ-004` (1 sự kiện nhiều URL) và `REQ-006` (2 sự kiện liên tiếp lúc cold launch); giải alias/symlink tối đa 8 cấp chống vòng lặp, timeout 3s bất đồng bộ, từ chối tệp 0 byte/thư mục giả danh/sai đuôi; giữ nguyên vẹn thuộc tính quarantine trên đĩa; kiểm tra lại TOCTOU rồi bàn giao đường dẫn đích đã giải sang `C3`/`D3` (tuyệt đối không tự chạy mã thực thi); không hiện "Wine"/logo hay PII.
- Deferred work: C1/C2/C3/D3, D4/D6–D9, G1–G4, biểu tượng `.wapp` riêng, hàng đợi mở nhiều tệp, chốt `Q6` ở `PLAN.md`, đồng bộ `Q4` vào `.sdd/shared_context.md` khi Người 2 chốt C1/C2.
- Change path: `/sdd-update --feature=wapp-file-association --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature `wapp-file-association` only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| # | Kịch bản Pre-mortem / Domain walkthrough | Tác động | Disposition |
| :--- | :--- | :--- | :--- |
| 1 | Tệp `.wapp` là symlink vòng lặp, chuỗi liên kết > 8 cấp, hoặc trỏ tới thư mục/tệp nhạy cảm ngoài ý muốn. | Treo vô hạn hoặc truyền sai loại mục sang C3 (`SEC-01`, `DATA-01`). | **Clarified rule:** `REQ-009`, `REQ-010`, `NFR-03`, `AC-08`, `AC-09` (tối đa 8 cấp + phát hiện vòng lặp + đích cuối phải là tệp thường đọc được đuôi `.wapp`). |
| 2 | Tệp `.wapp` nằm trên ổ mạng chậm bị treo lúc xác thực, hoặc bị tráo giữa lúc xác thực và bàn giao. | Kẹt `Validating` chặn mọi lượt mở sau hoặc bàn giao tệp đã tráo. | **Clarified rule + Limitation:** `REQ-012`, `REQ-014`, `REQ-015`, `NFR-01`, `AC-11`, `AC-13` (timeout 3s bất đồng bộ + kiểm tra lại TOCTOU; ghi nhận giới hạn kernel-level TOCTOU ở mục 1). |
| 3 | Nhấp đúp nhanh 2 lần cùng tệp `.wapp`, hoặc chọn mở 2 tệp cùng lúc trong Finder (gồm cả cold launch). | Mở 2 luồng cài đặt chồng chéo hoặc giữ nhầm tệp đầu. | **Clarified rule:** `REQ-004`, `REQ-006`, `REQ-008`, `AC-03`, `AC-04`, `AC-07`. |
| 4 | Người dùng chọn "Open With WinNest" trên `.exe`/thư mục giả danh `.wapp` hoặc mở URL không phải `file://`. | Kích hoạt nhầm luồng chạy mã thực thi A2 hoặc crash parse URL (`SEC-01`). | **Clarified rule:** `REQ-005`, `REQ-011`, `REQ-014`, `AC-05`, `AC-10`. |
| 5 | Bản dựng trung gian chưa có C3/D3 hoặc Người 2 sau này đổi `.wapp` sang bundle thay vì tệp nén đơn lẻ. | Nhấp đúp im lặng không phản hồi hoặc lệch đăng ký UTI. | **Clarified rule + Approved assumption:** `REQ-016`, `AC-14` (báo an toàn khi C3/D3 chưa sẵn sàng); `Q4 APPROVED ASSUMPTION` đồng bộ lại qua `/sdd-sync` & `/sdd-update` nếu C1/C2 đổi bản chất định dạng. |

---

## Changelog

### v1.0.0 (2026-12-06) — DRAFT
- Khởi tạo đặc tả mức `DETAILED` (`Risk posture: elevated`) cho `wapp-file-association` (C4) từ `CONTEXT.md` v0.1.0 (`APPROVED`) và xác nhận 10 assumption Clarification-First (`BL-01`..`BL-03`, `NFR-Q1`..`NFR-Q3`, `EC-01`..`EC-04`) kèm 3 bổ sung (`EC-01` so sánh không I/O chặn và từ chối > 1 URL kể cả chứa tệp đang xử lý, `EC-03` từ chối ngay > 1 URL lúc cold launch không giữ bộ đệm, `EC-04` chỉ chấp nhận `file://`): 19 REQ theo các mẫu EARS (chốt thứ tự ưu tiên `REQ-004` → `REQ-008` → `REQ-007`, phân biệt `REQ-004` vs `REQ-006`, nguồn trạng thái bận & đường dẫn từ `C3`/`D3`, `HandedOff` chuyển tiếp tức thời về `Idle`, kiểm chứng giữ nguyên thuộc tính quarantine ở `REQ-013`/`AC-12`), 4 NFR đo được (biên đo C4 ở `NFR-02`), bảng chuyển 4 trạng thái, 16 AC, Feature Lock và Adversarial Quality Pass.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 19 REQ, 4 NFR, 16 AC)
- Recommendation: Chạy `/sdd-lint --feature=wapp-file-association` để kiểm định độc lập cú pháp EARS/REQ/edge case, sau đó Người 3 (`hyy04`) duyệt khoá `SPEC.md` bằng `/sdd-review --feature=wapp-file-association --artifact=spec --status=APPROVED ...` thành `APPROVED & LOCKED` trước khi sang `/sdd-plan --feature=wapp-file-association`.
- Evidence: `.sdd/features/wapp-file-association/CONTEXT.md` v0.1.0 (`APPROVED`, `hyy04`, `2026-12-06T22:08:16+07:00`); xác nhận Clarification-First (10 assumption + 3 bổ sung) ngày 2026-12-06; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (`REQ-001`, `REQ-002`, `REQ-003`, `REQ-011`, `NFR-04`); `.sdd/features/{app-list,delete-app,run-stop-app}/SPEC.md` v1.0.0.
- Risks and assumptions: (1) `Q4 APPROVED ASSUMPTION` (tệp lưu trữ nén đơn lẻ, biểu tượng mặc định) cần đối chiếu và đồng bộ `.sdd/shared_context.md` khi Người 2 chốt SDD C1/C2; (2) Ngưỡng `NFR-01` (3s) và `NFR-02` (300 ms / 500 ms) là giá trị ban đầu cần đo lại trên máy Mac thật khi có app bundle `.app`; (3) Kiểm chứng đăng ký `.wapp` trên macOS phụ thuộc `XcodeGen` (`UNVERIFIED` tới sau `embed-wine/T001`); (4) `Q6` chốt ở `PLAN.md`.
- Alternatives considered: (1) Cho C4 đọc luôn header ZIP để xác thực sâu — bị loại để giữ ranh giới sạch với C1/C3; (2) Xếp hàng đợi khi đang bận hoặc cold launch nhận nhiều lượt — bị loại theo Q2/Q3 để tránh cài đặt bất ngờ ngoài ý muốn.
- Required human decision: Chạy `/sdd-lint --feature=wapp-file-association`, kiểm tra 19 REQ, 4 NFR, bảng chuyển trạng thái, 16 AC và Adversarial Quality Pass; sau đó ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet va khoa SPEC.md v1.0.0 muc DETAILED cho wapp-file-association (C4): 19 REQ, 4 NFR, 16 AC da pass /sdd-lint (0 ERROR); chuyen W-01..W-03 sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-06T22:25:27+07:00
- Follow-up: /sdd-plan --feature=wapp-file-association
