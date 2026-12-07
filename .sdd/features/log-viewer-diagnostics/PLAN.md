# PLAN — log-viewer-diagnostics

# Version: 1.0.0
# Status: DRAFT
# Spec: `.sdd/features/log-viewer-diagnostics/SPEC.md` v1.0.0 APPROVED & LOCKED
# Feature: log-viewer-diagnostics
# Owner: Người 3 (hyy04)
# Depth: DETAILED (kế thừa CONTEXT/SPEC) · Risk posture: elevated
# Ngày tạo: 2026-12-07

---

## 1. Architecture Profile Reference

- **Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0 mở 5 path Swift theo A-01); `.sdd/reviews/lint-log-viewer-diagnostics.md` (`PASS & APPROVED`, `hyy04`, `2026-12-07T15:41:19+07:00`).
- **Binding sử dụng:** Swift 6 (`swift-tools-version: 6.0`), SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 SPM target + đúng 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), Foundation (`URL`, `FileManager`), Darwin/POSIX (`open(O_RDONLY | O_NOFOLLOW | O_NONBLOCK)`, `fstat`, `fcntl(F_GETPATH)`, `realpath`, `pread`), AppKit chỉ tại tầng `WinNestApp` (`NSPasteboard`), Swift Testing (`import Testing`).
- **Exact approved commands:** `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Không dùng / chưa kiểm chứng:** Không dùng HTTP server, DB, ORM, cache, message broker hay third-party package; không dùng lệnh `UNVERIFIED` (`XcodeGen`, `xcodebuild`, CI macOS, ký/notarize); không tạo test target ngoài 3 test target của profile.
- **Phụ thuộc khởi tạo & tích hợp:** Repository chưa có `Package.swift` và `Sources/WinNest*`. Triển khai code của D7 phụ thuộc: (1) merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0); (2) `embed-wine/T001` hoàn tất khung SPM + Human duyệt lại `.sdd/architecture-profile.md` (`ENG-03` RFC-002); (3) thành phần dùng chung từ `embed-wine` (`LogSession`, `LogStorePort`, `ClockPort`) và `wapp-file-association` (`maskPathForLog`), cùng điểm liên kết mở phiên từ `run-stop-app` (D2) / `wine-run-exe` (A2).

---

## 2. Architectural Approach

Áp dụng Clean Architecture / Hexagonal (`ARCH-01`) ở mức `DETAILED` / `elevated`: toàn bộ thuật toán cắt đuôi UTF-8/`\n`, vô hiệu hoá ký tự điều khiển/bidi, tìm kiếm NFC/NFD (`"1.000+"`), bộ lọc che PII tuyến tính (`O(n)`), chia đoạn hiển thị mềm cho dòng đơn dài 512 KiB và máy trạng thái hai trục độc lập (`5` trạng thái đọc + `6` trạng thái chẩn đoán) nằm trong `WinNestDomain` và `WinNestUsecase`; `WinNestInfrastructure` triển khai đọc tệp chỉ đọc nguyên tử chống symlink/FIFO và stub an toàn cho `F3`; `WinNestInterface` (SwiftUI) bọc mỏng `@MainActor`; `WinNestApp` cách ly `NSPasteboard` và nối dây từ D2/`wine-run-exe`/`embed-wine` mà không sửa file nguồn đã khoá của các feature khác.

- **Mở tệp chỉ đọc nguyên tử chống TOCTOU, symlink & treo FIFO (`Q1`, `W-01`, `REQ-004`–`006`, `DATA-01`):** `LocalLogSessionReader` (`WinNestInfrastructure`) chỉ nhận `sessionID` (từ chối `/`, `\`, `..`, `\0`), phân giải tệp bên trong `realpath(logsRoot)` nhất quán với `embed-wine`, mở bằng **`open(path, O_RDONLY | O_NOFOLLOW | O_NONBLOCK)`** (chặn ngay symlink qua `ELOOP` và không bị treo syscall trên FIFO/device) → kiểm **`fstat(fd)`** (`S_ISREG` trước để loại ngay FIFO/device, lấy `st_size`) → kiểm **`fcntl(fd, F_GETPATH)`** nằm trong `realpath(logsRoot)` theo ranh giới `/` (chặn cả **symlink ở thư mục trung gian**) → đọc trực tiếp bằng **`pread`** trên cùng `fd` (`0 byte` → `Empty`; `≤ 512 KiB` → đọc trọn bộ; `> 512 KiB` → `pread` 512 KiB cuối). *Giới hạn `F_GETPATH`:* phản ánh đường dẫn tại thời điểm kiểm tra; nếu tệp bị xoay vòng đổi tên sau đó thì `pread` vẫn đọc an toàn đúng inode đã mở, không ghi/xoá tệp và không tranh chấp `flock`.
- **Giải mã `verbatimText`, tìm kiếm NFC/NFD, che PII tuyến tính & chunking UI (`Q2`, `W-02`, `REQ-007`, `012`, `013`, `NFR-03`):**
  - `LogTextPolicy` (`WinNestDomain`) dịch tiến tối đa `4 KiB` tới đầu ký tự UTF-8 hợp lệ rồi ưu tiên `\n` gần nhất, thay byte UTF-8 hỏng bằng `U+FFFD`, vô hiệu hoá ký tự điều khiển không in được (trừ `\t`, `\n`, `\r`, gồm `\0` và ký tự bidi `U+202A`–`U+202E`, `U+2066`–`U+2069`, `U+200E`, `U+200F`), tạo chuỗi `verbatimText` thống nhất cho hiển thị, tìm kiếm, sao chép (sau lọc PII) và `F3`; chia đoạn mềm tối đa `4.096` ký tự/đoạn cho `LazyVStack` chịu dòng đơn 512 KiB không `\n`.
  - `LogSearchEngine` (`WinNestDomain`) dùng **`String.range(of:options: [.caseInsensitive])`** (không `.literal`, không `.diacriticInsensitive`) trực tiếp trên `verbatimText` để so khớp tương đương Unicode NFC/NFD, phân biệt dấu tiếng Việt và trả `Range<String.Index>` trực tiếp trên `verbatimText` gốc (không lệch vị trí đánh dấu khi tệp chứa NFD), kiểm `Task.isCancelled` định kỳ mỗi **64 kết quả khớp** hoặc mỗi **8 KiB**, giới hạn 1.000 kết quả đầu (`"1.000+"`).
  - `LogCopyRedactor` (`WinNestDomain`) triển khai scanner tuyến tính (`O(n)`, không regex lồng quantifier / không backtracking, `≤ 200 ms`) che đường dẫn `/Users/<tên>/`, `C:\Users\<tên>\` / `C:/Users/<tên>/` (hỗ trợ khoảng trắng/Unicode như `C:\Users\Nguyễn Văn A\`), email (`usr_***@domain.com`), Bearer/JWT (`[TOKEN]`), API key `sk-...` (`sk-***...{last4}`), khoá bí mật khác (`[REDACTED_KEY]`), và `password=`/`token=`/`secret=`/`api_key=` (`[REDACTED]`), giữ nguyên tên kỹ thuật trong log.
- **Máy trạng thái 2 trục tách gọn ≤ 200 dòng/file & 3 port thuần dữ liệu (`Q3`, `W-01`, `W-03`, `Q6`):**
  - Tách `LogViewerReadCoordinator` (Trục 1 + tìm kiếm) và `LogViewerFlowController` (Trục 2 `F3` + sao chép + điều phối đóng màn hình) trong `WinNestUsecase` để mỗi file ≤ 200 dòng và unit-test 100% trong `WinNestUsecaseTests` không cần `WinNestInterfaceTests`.
  - Nhất quán `REQ-009`/`010`: đổi phiên khi `Loading` huỷ lượt cũ & tăng `readRequestID`/`diagnosisRequestID`; bấm **"Làm mới"** lúc `Loading` bị bỏ qua; khi làm mới xong giữ `searchQuery` tìm lại, reset `activeMatchIndex` và báo cuộn cuối.
  - Hạn mức tác vụ nền độc lập cho 2 trục (`Q1`, `Q3`, `W-01`): Trục 1 giữ tối đa **1 lượt đọc hiện hành** (`REQ-008`) và cho phép tối đa **1 lượt đọc nền cũ đang chờ thoát sau timeout 5s** (`maxInFlightBackgroundReadTasks = 2`) để khi phiên A treo I/O người dùng vẫn đổi sang phiên B được — chỉ khi cả 2 slot đang bận mới từ chối sinh thêm tác vụ với thông báo an toàn chờ lượt cũ giải phóng; Trục 2 giữ `maxInFlightDiagnosisTasks = 1` độc lập nên `F3` treo không chặn đọc log.
  - 3 port thuần dữ liệu (0 SwiftUI/AppKit): `LogSessionReaderPort`, `LogDiagnosticsPort` (gửi `snapshot.verbatimText` 100% cục bộ offline; kèm `UnavailableLogDiagnosticsAdapter` cho `DiagnosisUnavailable`), và `ClipboardCopyPort` (`NSPasteboardClipboardAdapter` chỉ ở `WinNestApp`).

---

## 3. Components

Toàn bộ file đặt dưới `LogViewerDiagnostics/` và `LogViewerDiagnosticsAssembly.swift` (không chạm file nguồn đã khoá của `embed-wine`, `wine-run-exe`, `RunStopApp/`, `AppList/`, `DeleteApp/`, `WappFileAssociation/`, `DragDropImport/`, `PackageCreator/`); mỗi source file ≤ 200 dòng, method ≤ 50 dòng (`.sdd/constraints/global.md` §3); mọi business method trong `WinNestUsecase` gắn `/// @ears .sdd/features/log-viewer-diagnostics/SPEC.md#REQ-XXX` (`ENG-01`).

| Layer / Target | File (đề xuất) | Trách nhiệm & giao diện chính |
| :--- | :--- | :--- |
| `WinNestDomain` | `Sources/WinNestDomain/LogViewerDiagnostics/LogViewerModels.swift` | Thuần Swift (0 dependency): `LogSessionItem`, `LogDocumentSnapshot`, `LogReadState` (5), `LogReadFailureReason` + `canRetryRead`, `DiagnosticSeverity`, `DiagnosticFinding`, `DiagnosticSummary`, `DiagnosticsState` (6), `LogSearchResult`, `LogViewerState` |
| `WinNestDomain` | `Sources/WinNestDomain/LogViewerDiagnostics/LogTextPolicy.swift` | Cắt đuôi 512 KiB tại ranh giới UTF-8 hợp lệ ưu tiên `\n` (tối đa 4 KiB), giải mã thay `U+FFFD` & vô hiệu `\0`/bidi `U+202E` tạo `verbatimText` (`REQ-006`/`007`), chia đoạn mềm ≤ 4.096 ký tự cho dòng đơn dài (`NFR-03`, `W-02`) |
| `WinNestDomain` | `Sources/WinNestDomain/LogViewerDiagnostics/LogSearchAndRedactionPolicy.swift` | `LogSearchEngine` (`String.range(of:options:[.caseInsensitive])` NFC/NFD trả `Range<String.Index>` trên `verbatimText` gốc, kiểm `Task.isCancelled` mỗi 64 khớp hoặc 8 KiB, `"1.000+"`, `REQ-012`); `LogCopyRedactor` (scanner tuyến tính `O(n)` ≤ 200 ms che đủ mẫu `.sdd/constraints/business.md` §2, giữ tên kỹ thuật `REQ-013`) |
| `WinNestShared` | `Sources/WinNestShared/LogViewerDiagnostics/LogViewerMessages.swift` | Thông điệp tĩnh, tooltip, nhãn trợ năng tiếng Việt (kho rỗng vs 0 byte, lỗi an toàn `REQ-003`/`004`/`008`, chờ giải phóng slot I/O, xác nhận sao chép nhắc best-effort & `Truncated`, `DiagnosisUnavailable`/`Failed`), 0 "Wine"/logo (`REQ-020`), 0 stack trace/PII (`REQ-021`, dùng `maskPathForLog`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/LogViewerDiagnostics/LogViewerPorts.swift` | 3 protocol thuần dữ liệu (0 AppKit/SwiftUI): `LogSessionReaderPort`, `LogDiagnosticsPort` (`F3` 100% offline), `ClipboardCopyPort`; tái sử dụng `ClockPort` (`embed-wine`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/LogViewerDiagnostics/LoadLogSessionUseCase.swift`, `RunLogDiagnosticsUseCase.swift` | `LoadLogSessionUseCase`: hạn tổng **5 giây** (danh sách ≤ 50 + mục tạm ngoài top 50 + đọc nguyên tử, phân tách `canRetryRead` `REQ-001`–`008`); `RunLogDiagnosticsUseCase`: kiểm `F3` khả dụng (`REQ-016`), gọi offline trên `snapshot.verbatimText` hạn **10 giây** (`REQ-015`/`017`/`018`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/LogViewerDiagnostics/LogViewerReadCoordinator.swift`, `LogViewerFlowController.swift` | `LogViewerReadCoordinator` (Trục 1 + `readRequestID` + `maxInFlightBackgroundReadTasks = 2` + tích hợp `LogSearchEngine`, giữ `searchQuery`/cuộn cuối, bỏ qua "Làm mới" lúc `Loading`); `LogViewerFlowController` (Trục 2 `F3` + `diagnosisRequestID` + `maxInFlightDiagnosisTasks = 1` + huỷ khi Làm mới/`Empty`/`ReadFailed` + luồng sao chép che PII/lỗi clipboard + đóng màn hình huỷ sạch mọi tác vụ nền; mỗi file ≤ 200 dòng) |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/LogViewerDiagnostics/LocalLogSessionReader.swift`, `UnavailableLogDiagnosticsAdapter.swift` | `LocalLogSessionReader`: phân giải `sessionID` trong `realpath(logsRoot)` nhất quán `embed-wine`, `open(O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK)` + `fstat` (`S_ISREG`/`st_size`) + `fcntl(F_GETPATH)` + `pread` trên cùng `fd` (`W-01`, 0 ghi/xoá); `UnavailableLogDiagnosticsAdapter` (`isAvailable = false` → `DiagnosisUnavailable`, không bao giờ giả báo `NoIssueDetected`) |
| `WinNestInterface` | `Sources/WinNestInterface/LogViewerDiagnostics/LogViewerViewModel.swift`, `LogContentPaneView.swift`, `LogDiagnosticsSidebarView.swift`, `LogViewerView.swift` | `@MainActor` Observable bọc mỏng; `LogContentPaneView` hiển thị `verbatimText` chia đoạn mềm (`LazyVStack`), thanh tìm `"1.000+"`, nút Sao chép + phản hồi (**ghi rõ giới hạn đã biết thao tác bôi đen `Cmd+C` lấy nguyên văn bỏ qua lớp che của nút này**); danh sách phiên (giữ tên app người dùng đặt), bảng chẩn đoán độc lập (không nút sao chép riêng, ghi chú `Truncated`), 0 "Wine"/logo ở cả tooltip/menu/accessibility |
| `WinNestApp` | `Sources/WinNestApp/LogViewerDiagnosticsAssembly.swift` | Composition root + `NSPasteboardClipboardAdapter` (`W-03`), nối điểm mở `sessionID` từ D2/`wine-run-exe` và `Logs/` của `embed-wine` không sửa file nguồn đã khoá |

---

## 4. REQ-to-Component Mapping

| REQ / NFR | Component chính | Kiểm chứng (`swift test` trừ khi ghi khác) |
| :--- | :--- | :--- |
| REQ-001, 002 | `LoadLogSessionUseCase`, `LocalLogSessionReader`, `LogViewerReadCoordinator` | Chỉ nhận `sessionID` (không path thô), tối đa 50 phiên mới nhất trước + mục tạm ngoài top 50 (`AC-01`); phân biệt kho rỗng vs tệp 0 byte `Empty` + `Idle`, không gọi `F3` (`AC-02`) |
| REQ-003, 004, W-01 | `LocalLogSessionReader`, `LoadLogSessionUseCase` | Phiên bị bỏ output/xoay vòng mất → `ReadFailed(canRetryRead=false)` không có "Thử tải lại" (`AC-03`); `open(O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK)` + `fstat` (`S_ISREG`, chống treo FIFO) + `F_GETPATH` (gồm symlink ở thư mục trung gian) + `pread` nguyên tử (`canRetryRead=false`, `AC-04`) |
| REQ-005..007, NFR-02, 03, W-02 | `LocalLogSessionReader`, `LogTextPolicy` | `1 B..512 KiB` → `Loaded` ≤ 200 ms (`AC-05`); `> 512 KiB` cắt đuôi ranh giới UTF-8/`\n` (≤ 4 KiB) + dòng đơn 512 KiB không `\n` chia đoạn mềm (`AC-06`); byte lỗi `U+FFFD`, `\0`, bidi `U+202E` tạo `verbatimText` thống nhất (`AC-07`) |
| REQ-008, NFR-01, W-01 | `LoadLogSessionUseCase`, `LogViewerReadCoordinator` | Tổng thời gian mở/làm mới > 5s hoặc lỗi I/O → huỷ nền, `ReadFailed(canRetryRead=true)` có "Thử tải lại"; `maxInFlightBackgroundReadTasks = 2` cho phép đổi sang B khi A treo > 5s và từ chối an toàn khi cả 2 slot đều bận (`AC-08`) |
| REQ-009, 010, 019, NFR-02 | `LogViewerReadCoordinator`, `LogViewerFlowController` | "Làm mới" (khác `Loading`) phản hồi ≤ 200 ms, giữ `searchQuery`, reset `activeMatchIndex`, cuộn cuối; bỏ qua lúc `Loading` (`AC-09`); đổi phiên A→B huỷ đọc/`F3` cũ qua `readRequestID`/`diagnosisRequestID`; Làm mới/`Empty`/`ReadFailed` huỷ `F3` về `Idle` (`AC-10`) |
| REQ-011, 020 | `LogViewerMessages`, `LogContentPaneView`, `LogViewerView` | Nội dung log có "Wine" hiển thị nguyên văn; mọi nhãn, tiêu đề, nút, tooltip, menu, accessibility label có 0 "Wine"/logo (giữ tên app người dùng đặt, `AC-11`) |
| REQ-012, NFR-02, W-02 | `LogSearchEngine`, `LogViewerReadCoordinator` | `String.range(of:options:[.caseInsensitive])` NFC/NFD đúng `Range<String.Index>` trên văn bản NFD + từ khoá NFC, phân biệt dấu tiếng Việt ≤ 150 ms, kiểm huỷ mỗi 64 khớp/8 KiB, `"1.000+"`, ghi chú `Truncated` (`AC-12`) |
| REQ-013, 014, NFR-02, W-02, W-03 | `LogCopyRedactor`, `LogViewerFlowController`, `NSPasteboardClipboardAdapter` | Lọc PII tuyến tính ≤ 200 ms chỉ trên bản sao clipboard (bảng test Windows `C:\Users\Nguyễn Văn A\`, `sk-...` → `sk-***...{last4}`, `[REDACTED_KEY]`, email, JWT, giữ tên kỹ thuật, `AC-13`); phản hồi nhắc best-effort & `Truncated`, xử lý lỗi clipboard (`AC-14`) |
| REQ-015..018, NFR-01, W-03 | `RunLogDiagnosticsUseCase`, `UnavailableLogDiagnosticsAdapter`, `LogViewerFlowController` | `F3` không khả dụng → `DiagnosisUnavailable` không có "Thử lại" & không giả báo `NoIssueDetected`, vẫn xem/tìm/sao chép (`AC-15`); `F3` offline trên `snapshot.verbatimText` → `Diagnosed`/`NoIssueDetected` (không tự sửa `F4`, không nút sao chép riêng, ghi chú `Truncated`, `AC-16`); lỗi/quá 10s → `DiagnosisFailed` có "Thử lại" chống bấm trùng (`AC-17`) |
| REQ-021, 022, NFR-04 | `LogViewerMessages`, `LogViewerFlowController`, `LocalLogSessionReader` | Đóng D7 huỷ sạch đọc & `F3`; 0 stack trace/PII trong lỗi cố định; đường dẫn/tên app/tìm kiếm tiếng Việt NFC/NFD (`AC-18`) |

---

## 5. Data Flow

1. **Mở phiên & Đọc tệp chỉ đọc nguyên tử (`REQ-001`–`010`, `W-01`):**
   Điểm vào (`D2`/`wine-run-exe` truyền `sessionID` hoặc mở chung) → `LogViewerViewModel` → `LogViewerReadCoordinator` (kiểm `maxInFlightBackgroundReadTasks = 2`; đổi phiên huỷ lượt đọc & `F3` cũ và tăng `readRequestID`/`diagnosisRequestID`; bấm "Làm mới" lúc `Loading` bị bỏ qua) → `LoadLogSessionUseCase` (hạn tổng **5 giây**) → `LocalLogSessionReader` (liệt kê tối đa 50 phiên mới nhất + giữ mục tạm nếu `sessionID` ngoài top 50; `open(O_RDONLY | O_NOFOLLOW | O_NONBLOCK)` → `fstat` `S_ISREG`/`st_size` → `fcntl(F_GETPATH)` trong `realpath(logsRoot)` → `pread` trên cùng `fd`) → `LogTextPolicy` (cắt đuôi UTF-8/`\n`, thay `U+FFFD`, vô hiệu `\0`/bidi → `verbatimText`) → đối chiếu `readRequestID` → `Empty` / `Loaded` / `Truncated` / `ReadFailed(canRetryRead)` (làm mới xong ở `Loaded`/`Truncated` thì chạy lại `searchQuery`, reset `activeMatchIndex`, cuộn cuối).
2. **Tìm kiếm, Sao chép che PII & Chẩn đoán cục bộ `F3` (`REQ-011`–`022`, `W-02`, `W-03`):**
   - *Tìm kiếm:* `searchQuery` → huỷ lượt tìm cũ → `LogSearchEngine` (`String.range(of:options:[.caseInsensitive])` trực tiếp trên `verbatimText`, kiểm `Task.isCancelled` mỗi 64 khớp/8 KiB, ≤ 150 ms, `"1.000+"`).
   - *Sao chép:* Bấm "Sao chép" (`Loaded`/`Truncated`, chống bấm trùng) → `LogCopyRedactor` (tuyến tính ≤ 200 ms chỉ trên bản sao) → `ClipboardCopyPort` (`NSPasteboardClipboardAdapter` tại `WinNestApp`) → phản hồi nhắc best-effort (+ nhắc `Truncated`).
   - *Chẩn đoán độc lập:* Ngay khi Trục 1 vào `Loaded`/`Truncated` → `LogViewerFlowController` gọi `RunLogDiagnosticsUseCase` (`maxInFlightDiagnosisTasks = 1`): kiểm `LogDiagnosticsPort.isAvailable` (`false` → `DiagnosisUnavailable`) → gửi `snapshot.verbatimText` + `isTruncated` + `diagnosisRequestID` (hạn **10 giây**, 100% offline) → đối chiếu `diagnosisRequestID` → `Diagnosed` / `NoIssueDetected` (+ ghi chú `Truncated`) / `DiagnosisFailed` (+ "Thử lại").

---

## 6. State-change classification & Shared-contract impact

| Luồng | Category | Checkpoint yêu cầu |
| :--- | :--- | :--- |
| Liệt kê phiên, mở đọc `O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK` + `pread`, giải mã, tìm kiếm NFC/NFD, gọi `F3` offline | `none` (100% read-only trên kho `Logs/`; state chỉ trong RAM) | Unit + integration test đầy đủ (`AC-01`–`18`); post-code review theo mức ở Mục 8 |
| Ghi bản sao đã che PII ra clipboard hệ thống (`NSPasteboard`) & kiểm thử tay `T006` trên macOS | `external side effect` (ghi clipboard người dùng; không thay đổi tệp log gốc `DATA-01`) | Unit test chặt `LogCopyRedactor` (`AC-13`/`14`) và **kiểm thử tay `T006` chỉ dùng kho log mẫu cô lập sau Human checkpoint bắt buộc** |

- **Shared-contract impact:**
  1. **`embed-wine` (`LogSession`, `LogStorePort`, `ClockPort`, `Logs/`):** Compatible read-only (không sửa file nguồn đã khoá của `embed-wine`).
  2. **`run-stop-app` (D2) & `wine-run-exe` (A2):** Compatible (`D7` nhận `sessionID` qua composition root `LogViewerDiagnosticsAssembly`, không sửa file nguồn D2/A2).
  3. **Nhóm `F` (`F3` — `LogDiagnosticsPort`):** `pending decision` (Người 1 chưa có SDD nhóm `F`; D7 định nghĩa port thuần dữ liệu + stub `UnavailableLogDiagnosticsAdapter`, ghi rõ yêu cầu hợp đồng phía `F3` chạy 100% offline, tuân thủ `wine-run-exe#REQ-011` và không trích PII/stack trace thô; đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` khi Người 1 chốt SDD nhóm `F`). Owner đồng bộ phía D7: **Người 3 (`hyy04`)**.

---

## 7. Xử lý các điểm từ Context & Lint (`Q6`, `W-01`..`W-03`)

| Mã | Quyết định kỹ thuật áp dụng trong PLAN | Component |
| :--- | :--- | :--- |
| Q6 / Q1–Q4 | Định nghĩa 3 port thuần dữ liệu (`LogSessionReaderPort`, `LogDiagnosticsPort` + stub `F3`, `ClipboardCopyPort`), đọc chỉ đọc nguyên tử chống FIFO trên 1 `fd`, và tách **9 task** ≤ 3,5 giờ (`T003b`/`T003c` tách riêng). | `LogViewerPorts`, `LocalLogSessionReader`, `UnavailableLogDiagnosticsAdapter`, `LogViewerDiagnosticsAssembly` |
| W-01 | `LocalLogSessionReader` dùng `open(O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK)` → `fstat` (`S_ISREG`/`st_size`) → `fcntl(F_GETPATH)` kiểm ranh giới `realpath(logsRoot)` (chặn cả symlink thư mục trung gian) → `pread` trên cùng `fd`; `LogViewerReadCoordinator` giữ `maxInFlightBackgroundReadTasks = 2` (1 hiện hành + tối đa 1 nền chờ thoát sau 5s) và `LogViewerFlowController` giữ `maxInFlightDiagnosisTasks = 1`. | `LocalLogSessionReader`, `LogViewerReadCoordinator`, `LogViewerFlowController` |
| W-02 | `LogCopyRedactor` dùng scanner tuyến tính `O(n)` (không backtracking); `LogSearchEngine` dùng `String.range(of:options:[.caseInsensitive])` NFC/NFD trả `Range<String.Index>` gốc, kiểm `Task.isCancelled` mỗi 64 khớp/8 KiB; `LogTextPolicy` chia đoạn mềm ≤ 4.096 ký tự/đoạn cho `LazyVStack`. | `LogTextPolicy`, `LogSearchAndRedactionPolicy`, `LogContentPaneView` |
| W-03 | `LogSessionReaderPort` tương thích `LogStorePort`/`LogSession` của `embed-wine` và chỉ phân giải `sessionID` trong `realpath(logsRoot)`; `LogDiagnosticsPort` + stub `UnavailableLogDiagnosticsAdapter` (không giả báo `NoIssueDetected`); `ClipboardCopyPort` tách `NSPasteboard` vào `WinNestApp`. | `LogViewerPorts`, `UnavailableLogDiagnosticsAdapter`, `LogViewerDiagnosticsAssembly` |

---

## 8. Consistency Map

| REQ / NFR | Component | Task dự kiến | Exact approved command | Trace / test evidence | `/sdd-sync` | Post-code review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-006, 007, 011, 020, 021, NFR-03, W-02 | `LogViewerModels`, `LogTextPolicy`, `LogViewerMessages` | T001 (Domain Models, UTF-8/Bidi/Chunking Policy & Messages) | `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift` | `WinNestDomainTests`: cắt đuôi 512 KiB ranh giới UTF-8/`\n` (≤ 4 KiB), `U+FFFD`, `\0`, bidi `U+202E`, chia đoạn dòng đơn 512 KiB, 0 "Wine"/logo/PII ở nhãn/tooltip/accessibility (`AC-06`, `07`, `11`, `18`) | Không | Có (chuẩn) |
| REQ-012, 013, NFR-02, 04, W-02 | `LogSearchEngine`, `LogCopyRedactor` | T002 (Domain Search NFC/NFD & Linear-Time PII Redactor) | 3 lệnh swift | `WinNestDomainTests`: văn bản NFD + từ khoá NFC đúng `Range<String.Index>`, phân biệt dấu tiếng Việt ≤ 150 ms, `"1.000+"`, kiểm huỷ 64 khớp/8 KiB; bảng test PII gồm `C:\Users\Nguyễn Văn A\`, `sk-...` → `sk-***...{last4}`, `[REDACTED_KEY]`, email, JWT, giữ tên kỹ thuật (`AC-12`, `13`, `18`) | Không | Có (sâu) |
| REQ-001..008, 015..018, NFR-01, W-03 | `LogViewerPorts`, `LoadLogSessionUseCase`, `RunLogDiagnosticsUseCase` | T003a (Ports + Fakes + Load 5s & Diagnostics 10s UseCases) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `sessionID` ngoài top 50, phân biệt kho rỗng/0 byte, tách `canRetryRead`, timeout 5s/10s, `F3` không khả dụng vs `Diagnosed`/`NoIssueDetected`/`DiagnosisFailed` (`AC-01`–`05`, `08`, `15`–`17`) | Không | Có (chuẩn) |
| REQ-001..012, NFR-01, 02, W-01 | `LogViewerReadCoordinator` | T003b (Trục 1 Read/Refresh/Switch + `maxInFlightBackgroundReadTasks = 2` + Search) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `@Test(arguments:)` 5 trạng thái Trục 1, đổi phiên huỷ cũ vs "Làm mới" bỏ qua lúc `Loading`, giữ `searchQuery`/cuộn cuối, test biên lượt A treo > 5s → đổi sang B → quay lại A (`maxInFlightBackgroundReadTasks = 2`) (`AC-01`–`10`, `12`) | Không | Có (sâu) |
| REQ-010, 013..022, NFR-01, 02, W-01, W-03 | `LogViewerFlowController` | T003c (Trục 2 `F3` Diagnostics + Copy PII/Clipboard + Close Screen Cleanup) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `@Test(arguments:)` 6 trạng thái Trục 2, `diagnosisRequestID` + `maxInFlightDiagnosisTasks = 1`, huỷ `F3` khi Làm mới/`Empty`/`ReadFailed`, sao chép che PII + nhắc best-effort/`Truncated` + lỗi clipboard, đóng màn hình huỷ sạch (`AC-10`, `13`–`18`) | Không | Có (sâu) |
| REQ-001..006, 008, 016, NFR-04, W-01 | `LocalLogSessionReader`, `UnavailableLogDiagnosticsAdapter` | T004 (Infra Atomic `O_NOFOLLOW \| O_NONBLOCK`/`fstat`/`F_GETPATH`/`pread` & Stub `F3`) | 3 lệnh swift | `WinNestInfrastructureTests`: symlink file, **symlink ở thư mục trung gian**, FIFO không treo syscall, không phải tệp thường, `0 B`/`≤ 512 KiB`/`> 512 KiB` trên 1 `fd`, tệp mất giữa chừng, tiếng Việt NFD/NFC, không sửa tệp gốc; `UnavailableLogDiagnosticsAdapter` không giả báo `NoIssueDetected` (`AC-01`–`06`, `15`, `18`) | Không | Có (sâu) |
| REQ-005..014, 020..022, W-02 | `LogViewerViewModel`, `LogContentPaneView` | T005a (Interface ViewModel + Soft-Chunked Log Content, Search & Copy UI) | 3 lệnh swift | Build/lint sạch + `LazyVStack` chia đoạn mềm dòng 512 KiB, thanh tìm `"1.000+"`, nút Sao chép + nhắc best-effort/`Truncated` (ghi rõ giới hạn `Cmd+C` nguyên văn), 0 "Wine"/logo ở tooltip/menu/accessibility (`AC-05`–`14`) | Không | Có (chuẩn) |
| REQ-001..022, W-03 | `LogDiagnosticsSidebarView`, `LogViewerView`, `LogViewerDiagnosticsAssembly` | T005b (Interface Session List/Diagnostics UI + `NSPasteboard` Assembly) | 3 lệnh swift | Build/lint sạch + bảng chẩn đoán 6 trạng thái độc lập (không nút sao chép riêng, ghi chú `Truncated`), `NSPasteboard` chỉ ở `WinNestApp`, nối D2/`wine-run-exe`/`embed-wine` (`AC-01`–`18`) | Có | Có (chuẩn) |
| REQ-001..022, NFR-01..04 | Màn hình xem log & chẩn đoán (macOS) | T006 (Kiểm thử tay macOS trên kho log mẫu cô lập sau Human checkpoint) | Checklist thử tay macOS (sau Human checkpoint) | Báo cáo thử tay ghi nhận phiên bản macOS + APFS case-sensitive/insensitive, đủ 2 trục 5+6, tệp > 512 KiB/dòng đơn dài/UTF-8 hỏng/symlink/FIFO, đo thực tế `NFR-01`/`02`, clipboard che PII, 0 "Wine"/logo ở UI/tooltip/VoiceOver (`AC-01`–`18`) | Có | N/A |

---

## 9. Dependencies & Sizing Signal

- **Phụ thuộc bên ngoài feature:** (1) Merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0); (2) `embed-wine/T001` tạo khung SPM + Human duyệt lại `.sdd/architecture-profile.md`; (3) thành phần dùng chung của `embed-wine` (`LogSession`, `LogStorePort`, `ClockPort`), `wapp-file-association` (`maskPathForLog`) và điểm liên kết `sessionID` của D2/`wine-run-exe`. *(Lưu ý cho `/sdd-tasks`: đối chiếu chính xác mã task `blockedBy` từ `.sdd/features/embed-wine/TASKS.md` và `.sdd/features/wapp-file-association/TASKS.md`.)*
- **Thứ tự nội bộ:** `T001` → `T002` → `T003a` → `T003b` → `T003c` (và `T004` song song được sau `T003a`) → `T005a` → `T005b` → `T006` (kiểm thử tay macOS sau Human checkpoint).
- **Sizing signal cho `/sdd-tasks`:** Chia thành **9 task mảnh** (`T001`, `T002`, `T003a`, `T003b`, `T003c`, `T004`, `T005a`, `T005b`, `T006`), mỗi task dự kiến **2,5–3,5 giờ** (`≤ 3,5 giờ` `within-guideline`, `sequential-handoff` cho Người 3 `hyy04`).

---

## 10. Risks & Mitigations

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| **TOCTOU symlink (tệp hoặc thư mục trung gian), FIFO treo `open()`, hoặc tệp đang ghi tăng vượt 512 KiB (`SEC-01`, `DATA-01`, `W-01`):** | Cao | `LocalLogSessionReader` mở bằng `open(O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK)` → `fstat` (`S_ISREG`/`st_size`) → `fcntl(F_GETPATH)` kiểm ranh giới `realpath(logsRoot)` → `pread` trên cùng `fd`; chấp nhận giới hạn `F_GETPATH` (nếu đổi tên sau kiểm tra thì `pread` vẫn đọc đúng inode đã mở; test đầy đủ ở T004). |
| **Treo UI SwiftUI với dòng đơn dài 512 KiB không `\n`, lệch chỉ số tìm NFD, hoặc ReDoS bộ lọc PII (`NFR-02`, `NFR-03`, `W-02`):** | Cao | `LogTextPolicy` chia đoạn mềm ≤ 4.096 ký tự/đoạn cho `LazyVStack`; `LogSearchEngine` dùng `String.range(of:options:[.caseInsensitive])` trực tiếp trên `verbatimText` (kiểm huỷ mỗi 64 khớp/8 KiB); `LogCopyRedactor` dùng scanner tuyến tính `O(n)` không backtracking (test sâu ở T001/T002). |
| **Luồng I/O đọc tệp treo quá 5s khoá cứng đổi phiên hoặc `F3` treo quá 10s tích tụ thread (`W-01`):** | Trung bình | `LogViewerReadCoordinator` giữ `maxInFlightBackgroundReadTasks = 2` (1 hiện hành + tối đa 1 nền chờ thoát sau 5s, cho phép đổi A → B khi A treo, chặn khi cả 2 slot bận); `LogViewerFlowController` giữ `maxInFlightDiagnosisTasks = 1` độc lập kèm `readRequestID`/`diagnosisRequestID` (test sâu ở T003b/T003c). |
| **Nhóm `F` (`F3`) chưa có SDD khi D7 triển khai:** | Trung bình | Ship `UnavailableLogDiagnosticsAdapter` (`DiagnosisUnavailable`, có test khẳng định không giả báo `NoIssueDetected` ở T004); toàn bộ nhánh `Diagnosed`/`NoIssueDetected`/`DiagnosisFailed` + ghi chú `Truncated` kiểm 100% qua port giả ở T003a/T003c; đồng bộ qua `/sdd-sync` khi Người 1 chốt SDD nhóm `F`. |
| **Ghi đè clipboard hoặc ảnh hưởng kho `Logs/` thật khi kiểm thử tay `T006` (`DATA-01`):** | Trung bình | Bắt buộc Human checkpoint trước `T006`; chỉ dùng kho log mẫu cô lập và ghi nhận rõ phiên bản macOS cùng cấu hình APFS (case-sensitive/insensitive). |

---

## 11. Các quyết định kỹ thuật đã chốt (Q1–Q4 — ĐÃ CHỐT bởi Người 3 `hyy04`)

| Mã | Trạng thái | Quyết định đã chốt áp dụng cho `PLAN.md` & `/sdd-tasks` |
| :--- | :--- | :--- |
| Q1 | RESOLVED | Chốt mở tệp nguyên tử `open(path, O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK)` → `fstat(fd)` (`S_ISREG` loại FIFO không treo, lấy `st_size`) → `fcntl(fd, F_GETPATH)` kiểm ranh giới `realpath(logsRoot)` (gồm test symlink thư mục trung gian ở T004, chấp nhận giới hạn `F_GETPATH` sau rename vẫn `pread` đúng inode) → `pread` trên cùng `fd`; đặt `maxInFlightBackgroundReadTasks = 2` (1 hiện hành + tối đa 1 nền chờ thoát sau 5s, có test A treo > 5s → đổi B → quay lại A ở T003b). |
| Q2 | RESOLVED | Chốt `LogSearchEngine` dùng `String.range(of:options:[.caseInsensitive])` trực tiếp trên `verbatimText` (NFC/NFD đúng `Range<String.Index>`, phân biệt dấu tiếng Việt, kiểm `Task.isCancelled` mỗi 64 khớp/8 KiB + test NFD/NFC ở T002); `LogCopyRedactor` tuyến tính `O(n)` + bảng test PII đầy đủ ở T002; `LogTextPolicy` chia đoạn mềm ≤ 4.096 ký tự/đoạn cho `LazyVStack`; ghi nhắc giới hạn `Cmd+C` nguyên văn ở `LogContentPaneView`. |
| Q3 | RESOLVED | Chốt 3 port thuần dữ liệu (`LogSessionReaderPort`, `LogDiagnosticsPort` + stub `UnavailableLogDiagnosticsAdapter` không giả báo `NoIssueDetected`, `ClipboardCopyPort` tách `NSPasteboard` ở `WinNestApp`) và tách độc lập hạn mức đọc (`maxInFlightBackgroundReadTasks = 2`) với chẩn đoán (`maxInFlightDiagnosisTasks = 1`). |
| Q4 | RESOLVED | Chốt tách `T003b` thành `T003b` (Trục 1 + Search) & `T003c` (Trục 2 `F3` + Copy + Close) thành **9 task** (`T001`, `T002`, `T003a`, `T003b`, `T003c`, `T004`, `T005a`, `T005b`, `T006`, mọi task ≤ 3,5 giờ `within-guideline`); phân mức post-code review `Có (sâu)` cho `T002`/`T003b`/`T003c`/`T004`, `Có (chuẩn)` cho `T001`/`T003a`/`T005a`/`T005b`, `N/A` cho `T006`; `T006` dùng kho log mẫu cô lập ghi nhận macOS & APFS; đối chiếu chính xác mã task `blockedBy` từ `embed-wine`/`wapp-file-association` khi lập `TASKS.md`. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/log-viewer-diagnostics/PLAN.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`) cho `SPEC.md` v1.0.0 (`APPROVED & LOCKED`, 22 REQ, 4 NFR, 2 trục trạng thái 5+6, 18 AC) — đã chốt Q1–Q4
- Recommendation: Người 3 (`hyy04`) kiểm tra lại các bổ sung kỹ thuật đã chốt Q1–Q4 trong `.sdd/features/log-viewer-diagnostics/PLAN.md` v1.0.0 và ghi phê duyệt bằng `/sdd-review --feature=log-viewer-diagnostics --artifact=plan --status=APPROVED ...` trước khi chạy `/sdd-tasks --feature=log-viewer-diagnostics`.
- Evidence: `.sdd/features/log-viewer-diagnostics/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-07T15:42:02+07:00`); `.sdd/features/log-viewer-diagnostics/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-log-viewer-diagnostics.md` (`PASS & APPROVED`, `W-01`–`W-03`); chỉ đạo chốt Q1–Q4 ngày 2026-12-07; `.sdd/features/embed-wine/PLAN.md` v1.1.0 (`APPROVED`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0 (chờ merge PR `chore/approve-agents-edit` lên v2.1.0).
- Risks and assumptions: 5 rủi ro kỹ thuật và biện pháp giảm thiểu ở mục 10; Q1–Q4 đã RESOLVED tại mục 11; thực thi code phụ thuộc merge PR `chore/approve-agents-edit`, `embed-wine/T001` + re-approval Architecture Profile và thành phần dùng chung từ `embed-wine`/C4/D2 (đối chiếu mã task `blockedBy` chính xác ở `/sdd-tasks`); đồng bộ hợp đồng `LogDiagnosticsPort` (`F3`) qua `/sdd-sync` khi Người 1 chốt SDD nhóm `F`.
- Alternatives considered: (1) Dùng `maxInFlightReadTasks = 1` cứng — đã nâng lên `maxInFlightBackgroundReadTasks = 2` (1 hiện hành + tối đa 1 nền chờ thoát sau 5s) theo Q1 để người dùng vẫn đổi sang phiên khác khi 1 phiên bị treo I/O; (2) Gộp Trục 1 và Trục 2 trong một file/task `T003b` — đã tách `T003b`/`T003c` theo Q4 để giữ mỗi file ≤ 200 dòng và mọi task ≤ 3,5 giờ.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` của `.sdd/features/log-viewer-diagnostics/PLAN.md`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet PLAN.md v1.0.0 (da chot Q1-Q4, bo sung O_NONBLOCK/FIFO, maxInFlightBackgroundReadTasks=2, tim kiem NFC/NFD dung Range, tach 9 task T003b/T003c <= 3.5h)
- Reviewer: hyy04
- Reviewed at: 2026-12-07T15:51:02+07:00
- Follow-up: Chay /sdd-tasks --feature=log-viewer-diagnostics
