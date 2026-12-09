# PLAN — wapp-file-association

# Version: 1.0.0
# Status: DRAFT
# Spec: `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 APPROVED & LOCKED
# Feature: wapp-file-association
# Owner: Người 3 (hyy04)
# Depth: DETAILED (kế thừa CONTEXT/SPEC) · Risk posture: elevated
# Ngày tạo: 2026-12-06

---

## 1. Architecture Profile Reference

- **Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0 mở 5 path Swift theo A-01); `.sdd/reviews/lint-wapp-file-association.md` (`PASS & APPROVED`, `hyy04`, `2026-12-06T22:24:51+07:00`).
- **Binding sử dụng:** Swift 6 (`swift-tools-version: 6.0`), SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 SPM target + đúng 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), Foundation (`URL`, `FileManager`), Darwin/POSIX (`lstat`, `readlink`, `open(O_RDONLY)`), AppKit chỉ tại composition root `WinNestApp` (`NSApplicationDelegateAdaptor`, `NSApplication.shared.activate`), Swift Testing (`import Testing`).
- **Exact approved commands:** `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Không dùng / chưa kiểm chứng:** Không dùng HTTP server, DB, ORM, cache, message broker hay third-party package; không tạo test target ngoài 3 test target của profile. `XcodeGen` (`xcodegen generate`) và `xcodebuild` hiện **UNVERIFIED** (không dùng làm exact approved command trước khi `embed-wine/T001` hoàn tất và Human duyệt lại `.sdd/architecture-profile.md` theo `ENG-03` RFC-002).
- **Phụ thuộc khởi tạo & tích hợp:** Repository chưa có `Package.swift`, `project.yml` và `Sources/WinNest*`. Triển khai code của C4 phụ thuộc: (1) merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0); (2) `embed-wine/T001` hoàn tất tạo khung SPM + `project.yml` và Human duyệt lại Architecture Profile; (3) nguồn trạng thái đọc từ D1 (`app-list`), D5 (`delete-app`) và `embed-wine` (`wine-run-exe#REQ-003`).

---

## 2. Architectural Approach

Áp dụng Clean Architecture / Hexagonal (`ARCH-01`) ở mức `DETAILED` / `elevated`: mọi luật tiếp nhận, thứ tự ưu tiên `REQ-004` → `REQ-008` → `REQ-007`, bộ đệm cold launch 1 lượt (`REQ-003`/`006`), kiểm tra chống lặp không I/O và điều phối timeout/TOCTOU nằm trong `WinNestDomain` và `WinNestUsecase`, giao tiếp với OS/filesystem/D1/D5/`embed-wine`/`C3`/`D3` qua **port** thuần dữ liệu. `WinNestInfrastructure` triển khai xác thực tệp cục bộ, stub `C3`/`D3` và cấu trúc khai báo `Info.plist`; `WinNestInterface` hiển thị thông báo lỗi an toàn; `WinNestApp` giữ cầu nối sự kiện OS và khai báo `project.yml`.

- **Tách `FileOpenFlowController` vào `WinNestUsecase`:** Toàn bộ state machine 4 trạng thái (`Idle`, `Validating`, `HandedOff` chuyển tiếp tức thời về `Idle`, `Rejected`), `ColdLaunchBuffer` tối đa 1 sự kiện đơn và thứ tự ưu tiên `0 URL (no-op, W-01)` → `REQ-004 (> 1 URL)` → `REQ-005 (non-file://, W-01)` → `REQ-003`/`REQ-006` (cold launch) → `REQ-008` (trùng tệp, 0 I/O chặn) → `REQ-007` (bận/chặn) → `REQ-002` (warm launch) nằm trong `WinNestUsecase` để đạt 100% unit-test coverage trong `WinNestUsecaseTests` mà không cần `WinNestInterfaceTests`.
- **Cầu nối sự kiện OS qua `NSApplicationDelegateAdaptor` trong `WinNestApp` (`Q6` / Q2):** Thay vì SwiftUI `.onOpenURL` (tách từng URL đơn lẻ nên không phân biệt được 1 sự kiện nhiều tệp `REQ-004` với 2 sự kiện rời rẽ `REQ-006`), `WinNestApp` đăng ký `NSApplicationDelegate.application(_:open urls: [URL])` để nhận nguyên batch `[URL]` từ macOS LaunchServices cho cả cold launch lẫn warm launch rồi chuyển ngay sang `FileOpenFlowController`. Không import AppKit trong Domain/Usecase (`ARCH-01`).
- **Xác thực tệp bất đồng bộ an toàn (`W-01`, `W-02`, `NFR-01`, `NFR-03`, `REQ-013`):** `LocalWappFileValidator` chạy I/O trên hàng đợi nền tách biệt (tránh nghẽn Swift cooperative pool khi ổ mạng treo), giải liên kết từng hop tối đa **8 cấp** kèm `Set<String>` phát hiện vòng lặp cho cả POSIX symlink (`lstat`/`readlink`) và macOS Finder Alias (`URL(resolvingAliasFileAt:options:[.withoutUI, .withoutMounting])` — khi `.withoutMounting` thất bại do ổ đĩa chưa được gắn thì ánh xạ sang lỗi "không truy cập được" `REQ-012`/`AC-11`, không báo nhầm "liên kết hỏng" `AC-09`), dùng **một lần đọc thuộc tính chung** (`URL.resourceValues(forKeys: [.isRegularFileKey, .isDirectoryKey, .isPackageKey, .fileSizeKey])`) kiểm regular file / `!isDirectory` / `!isPackage` / `> 0 byte`, kiểm đọc được (`open(O_RDONLY)` rồi đóng ngay — tuyệt đối không đụng xattr nên giữ nguyên vẹn `com.apple.quarantine` trên đĩa theo `REQ-013`), đuôi `.wapp` không phân biệt hoa/thường. `ValidateAndHandoffWappUseCase` gắn `requestID`/`generation` cùng timeout **3 giây** để huỷ hoàn toàn kết quả quá hạn (`W-02`); do `REQ-007` từ chối mọi lượt mới khi đang `Validating` nên bình thường tối đa chỉ có 1 lượt đang xác thực, và bảo vệ thêm bằng dedup đường dẫn / giới hạn số tác vụ nền đang dở (tối đa 2) nếu người dùng thử lại ngay sau khi timeout 3s đã đưa máy trạng thái về `Idle`. `WappPathNormalizer` chuẩn hoá `standardizedFileURL.path` + Unicode NFC (`precomposedStringWithCanonicalMapping`) không phát sinh I/O cho `REQ-008` (`W-01`, `NFR-04`).
- **Ranh giới `PackageIntakePort` chống TOCTOU & Stub an toàn (`Q6` / Q3, `BL-01`):** `PackageIntakePort` cung cấp `currentStatus() -> PackageIntakeStatus` (`isBusy`, `activeResolvedPath?`) làm tiền kiểm nhanh cho `REQ-007`/`REQ-008` ngay cả sau khi `HandedOff` chuyển tức thời về `Idle`, và `acceptPackage(resolvedCanonicalPath:) async -> PackageIntakeResult` (`.accepted` | `.busy(activeResolvedPath:)` | `.unavailable` | `.declined`) **tự kiểm tra và từ chối nguyên tử** khi `C3`/`D3` vừa chuyển sang bận (ví dụ do D3 kéo thả đồng thời giữa lúc C4 kết thúc `Validating`) để C4 xử lý đúng theo `REQ-007` mà không coi `currentStatus()` là cổng kiểm tra duy nhất. Khi `C3`/`D3` chưa có SDD, `UnavailablePackageIntakeAdapter` trả `isBusy = false` và `.unavailable` → C4 trả `Rejected` → `Idle` kèm thông báo an toàn (`REQ-016`), kiểm chứng nhánh bận/tiếp nhận/TOCTOU thật qua port giả trong `swift test`.
- **Khai báo `.wapp` trong `project.yml` & quy ước mã REQ (`Q6` / Q1, `W-03`):** `WappDocumentTypeSpec` và `WappInfoPlistDeclaration` cố định khai báo `UTExportedTypeDeclarations` (`com.winnest.wapp`, đối chiếu khớp Bundle ID khi `embed-wine/T001` tạo `project.yml`, kế thừa `public.zip-archive` & `public.data`, **không** thêm `com.apple.package` theo `Q4 APPROVED ASSUMPTION`, biểu tượng mặc định của app) + `CFBundleDocumentTypes` (`Viewer`, `Owner`) để unit-test trực tiếp bằng `swift test`, rồi đồng bộ vào `project.yml` sau `embed-wine/T001`. Luôn ghi đầy đủ `wine-run-exe#REQ-002`, `wine-run-exe#REQ-003`, `wine-run-exe#REQ-011`, `wine-run-exe#NFR-04` trong code/comment `@ears`/test (`W-03`).

---

## 3. Components

Mọi file đặt dưới thư mục con `WappFileAssociation/` và `WappFileAssociationAssembly.swift` (không chạm file nguồn D1, D2, D5, `embed-wine` hay `wine-run-exe`; riêng `project.yml` chỉ cập nhật ở task sau `embed-wine/T001`); mỗi file ≤ 200 dòng, method ≤ 50 dòng (`.sdd/constraints/global.md` §3); mọi business method trong `WinNestUsecase` gắn `/// @ears .sdd/features/wapp-file-association/SPEC.md#REQ-XXX` (`ENG-01`).

| Layer / Target | File (đề xuất) | Trách nhiệm & giao diện chính |
| :--- | :--- | :--- |
| `WinNestDomain` | `Sources/WinNestDomain/WappFileAssociation/WappFileAssociationModels.swift` | Thuần Swift (0 dependency): `FileOpenLaunchMode`, `FileOpenIntakeState` (4 trạng thái), `WappRejectionReason`, `PackageIntakeStatus`, `SystemIntakeBlockStatus`, `FileValidationOutcome`, `PackageIntakeResult` (`.accepted` \| `.busy(activeResolvedPath:)` \| `.unavailable` \| `.declined`), `WappDocumentTypeSpec` |
| `WinNestDomain` | `Sources/WinNestDomain/WappFileAssociation/WappFileAssociationPolicy.swift` | Luật thuần: `isSupportedExtension` (`.wapp`/`.Wapp`/`.WAPP`), `classifyIncomingEvent` (ưu tiên `0 URL no-op` → `REQ-004` → `REQ-005` → `REQ-003`/`006` → `REQ-008` → `REQ-007` → `REQ-002`), `validateDocumentRegistrationSpec` (`REQ-001`, `REQ-018`) |
| `WinNestShared` | `Sources/WinNestShared/WappFileAssociation/WappFileAssociationMessages.swift` | Thông điệp tiếng Việt tĩnh theo `WappRejectionReason` (câu chuẩn `REQ-004`, gợi ý luồng runtime `REQ-007`, 0 "Wine"/logo `REQ-018`, 0 stack trace/PII `REQ-019`), hàm `maskPathForLog` |
| `WinNestShared` | `Sources/WinNestShared/WappFileAssociation/WappPathNormalizer.swift` | Parse `file://` URL không I/O (`REQ-005`), giải mã UTF-8/khoảng trắng, chuẩn hoá đường dẫn + Unicode NFC (`W-01`, `REQ-008`, `NFR-04`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/WappFileAssociation/WappFileAssociationPorts.swift` | Protocol thuần dữ liệu (0 SwiftUI/AppKit): `WappFileValidationPort`, `PackageIntakePort` (`currentStatus()` tiền kiểm + `acceptPackage` tự kiểm tra nguyên tử trả `.busy`/`.declined` khi C3/D3 vừa bận), `SystemIntakeBlockPort`, `WindowActivationPort`, `WappAssociationClockPort` |
| `WinNestUsecase` | `Sources/WinNestUsecase/WappFileAssociation/ValidateAndHandoffWappUseCase.swift` | Điều phối `REQ-009`–`017`, `NFR-01`, `NFR-03`, `W-02`: timeout 3s gắn `requestID`/`generation` (huỷ kết quả muộn) + dedup/giới hạn tác vụ nền đang dở, giải liên kết 8 cấp, kiểm tra lại TOCTOU, khoảnh khắc `HandedOff` → `Idle` tức thời, xử lý `.busy` (ánh xạ `REQ-007`) và `.unavailable`/`.declined` (`REQ-016`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/WappFileAssociation/FileOpenFlowController.swift` | State machine 4 trạng thái + `ColdLaunchBuffer` 1 lượt (`REQ-002`–`008`, `017`, `W-01`): xử lý batch `[String]` từ OS, `markStartupCompleted()`, ưu tiên `REQ-004` → `REQ-008` → `REQ-007`, không phát sinh I/O chặn khi so sánh trùng |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/WappFileAssociation/LocalWappFileValidator.swift` | Triển khai `WappFileValidationPort` trên nền tách biệt: giải POSIX symlink (`lstat`/`readlink`) & Finder Alias (`.withoutUI`, `.withoutMounting` — lỗi ổ chưa gắn → `.fileUnavailableOrPermissionDenied` `AC-11`, không báo nhầm `AC-09`) tối đa 8 hop + chống vòng lặp (`W-02`), đọc chung một nguồn `resourceValues` cho regular file / `!isDirectory` / `!isPackage` / `> 0 byte`, kiểm đọc `O_RDONLY` (không đụng xattr `REQ-013`), kiểm lại TOCTOU (`REQ-014`/`015`) |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/WappFileAssociation/UnavailablePackageIntakeAdapter.swift`, `SystemIntakeBlockAdapter.swift` | Stub `PackageIntakePort` trả `isBusy = false` & `.unavailable` (`REQ-016`, `BL-01`); adapter đọc trạng thái `Deleting` (D5), `DATA-01` (D1) và sẵn sàng runtime (`embed-wine`/`wine-run-exe#REQ-003`) |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/WappFileAssociation/WappInfoPlistDeclaration.swift` | Xây dựng & kiểm định cấu trúc `UTExportedTypeDeclarations` + `CFBundleDocumentTypes` từ `WappDocumentTypeSpec` (`REQ-001`, `REQ-018`) |
| `WinNestInterface` | `Sources/WinNestInterface/WappFileAssociation/FileOpenIntakeViewModel.swift`, `FileOpenNoticeView.swift` | `@MainActor` Observable bọc mỏng `FileOpenFlowController` + SwiftUI banner/alert hiển thị thông báo từ chối an toàn và nút tới luồng chuẩn bị runtime |
| `WinNestApp` | `Sources/WinNestApp/WappFileAssociationAssembly.swift`, `project.yml` (sau `embed-wine/T001`) | Composition root + `@NSApplicationDelegateAdaptor` nhận `application(_:open urls: [URL])` (`Q2`) + `WindowActivationPort`; cập nhật `info.properties` trong `project.yml` cho `.wapp` sau khi `embed-wine/T001` hoàn tất |

---

## 4. REQ-to-Component Mapping

| REQ / NFR | Component chính | Kiểm chứng (`swift test` trừ khi ghi khác) |
| :--- | :--- | :--- |
| REQ-001 | `WappDocumentTypeSpec`, `WappFileAssociationPolicy`, `WappInfoPlistDeclaration`, `project.yml` | `WinNestDomainTests` & `WinNestInfrastructureTests`: đúng UTI `com.winnest.wapp`, kế thừa `public.zip-archive`, `!isPackageBundle`, biểu tượng mặc định, 0 "Wine" (`AC-01`); xác nhận Finder/"Open With" trên gói `.app` sau `embed-wine/T001` |
| REQ-002, NFR-02 | `FileOpenFlowController`, `ValidateAndHandoffWappUseCase`, `WindowActivationPort` | Warm launch 1 tệp `.wapp`/`.Wapp`/`.WAPP` → đưa cửa sổ ra trước, ở T003 đo **phần xử lý của C4** (nhận URL tới kích hoạt bàn giao, không tính giải nén/UI của `C3`/`D3`) ≤ 300 ms, không tự chạy mã thực thi (`AC-02`) |
| REQ-003, 006, NFR-02 | `FileOpenFlowController` (`ColdLaunchBuffer`) | Cold launch 1 sự kiện hợp lệ → giữ tạm 1 lượt, xử lý ≤ 500 ms sau `markStartupCompleted()`; sự kiện thứ 2 riêng rẽ đến trước khởi tạo → giữ sự kiện 1, từ chối sự kiện 2 (`AC-03`) |
| REQ-004 | `WappFileAssociationPolicy`, `FileOpenFlowController`, `WappFileAssociationAssembly` (`application(_:open:)`) | 1 sự kiện đơn lẻ chứa ≥ 2 URL (warm, cold, hoặc đang xử lý kể cả chứa tệp trùng) → ưu tiên cao nhất, không giữ tệp nào, báo `"Mỗi lần chỉ mở một tệp .wapp"` (`AC-04`) |
| REQ-005, W-01 | `WappPathNormalizer`, `WappFileAssociationPolicy`, `FileOpenFlowController` | Mảng `0 URL` là `no-op`; URL non-`file://` (`https://`, scheme lạ, sai định dạng) bị từ chối ngay sau `REQ-004`, không truy cập mạng/đĩa, không sập (`AC-05`) |
| REQ-007, 017 | `WappFileAssociationPolicy`, `FileOpenFlowController`, `SystemIntakeBlockAdapter`, `PackageIntakePort` | D5 `Deleting`, D1 `DATA-01`, runtime chưa sẵn sàng (cả sau cold launch), hoặc `C3`/`D3` bận tệp khác (kiểm bằng port giả sau `HandedOff` → `Idle` tức thời) → từ chối kèm lý do rõ, không xếp hàng (`AC-06`) |
| REQ-008, 017, W-01 | `WappPathNormalizer`, `WappFileAssociationPolicy`, `FileOpenFlowController` | Nhấp đúp trùng đúng 1 tệp ở `Validating`, khoảnh khắc `HandedOff`, hoặc `C3`/`D3` bận → ưu tiên **trước** `REQ-007`, so sánh Unicode NFC không I/O, đưa cửa sổ ra trước, bỏ qua im lặng; test giới hạn alias khác khi `Validating` rơi an toàn về `REQ-007` (`AC-07`) |
| REQ-009, 010, NFR-03, W-02 | `LocalWappFileValidator`, `ValidateAndHandoffWappUseCase` | Alias/symlink hợp lệ 1..8 hop → giải đúng đích (`AC-08`); hỏng/vòng lặp/> 8 hop/trỏ thư mục hoặc sai đuôi → `Rejected` (`AC-09`) |
| REQ-011 | `LocalWappFileValidator`, `WappFileAssociationPolicy` | Sai đuôi (`.exe`/`.zip`/`.txt`), thư mục/gói giả danh `.wapp`, hoặc tệp 0 byte → từng ca `Rejected`, không gọi `wine-run-exe` (`AC-10`) |
| REQ-012, NFR-01, W-02 | `LocalWappFileValidator`, `ValidateAndHandoffWappUseCase`, `WappAssociationClockPort` | Không tồn tại, thiếu quyền đọc, Finder Alias trên ổ chưa gắn (`.withoutMounting` → báo không truy cập được, không báo nhầm liên kết hỏng), chậm > 3 giây → `Rejected` → `Idle`, không treo UI, `requestID` huỷ sạch kết quả muộn; lượt thứ 2 đến khi lượt đầu đang treo bị từ chối, không sinh thêm tác vụ nền (`AC-11`) |
| REQ-013 | `LocalWappFileValidator` | Không gọi API gỡ/sửa xattr; integration test T004 dùng xattr giả chỉ chứng minh C4 không xoá hay chỉnh sửa xattr trên đĩa sau bàn giao/từ chối (`AC-12`), còn hành vi Gatekeeper thật với cờ quarantine của macOS được kiểm chứng ở T008 |
| REQ-014, 015 | `ValidateAndHandoffWappUseCase`, `LocalWappFileValidator` | Xoá/tráo thành thư mục ngay giữa `validatePreliminary` và `revalidateBeforeHandoff` → không gọi `PackageIntakePort.acceptPackage`, chuyển `Rejected` → `Idle` (`AC-13`) |
| REQ-016, 017 | `ValidateAndHandoffWappUseCase`, `UnavailablePackageIntakeAdapter` | Stub `.unavailable` hoặc port giả `.declined` → `Rejected` → `Idle` kèm thông báo an toàn; port giả trả `.busy` nguyên tử khi C3/D3 vừa chuyển sang bận (chống TOCTOU giữa `currentStatus()` và `acceptPackage`) → xử lý theo `REQ-007`; `.accepted` → `HandedOff` → `Idle` tức thời (`AC-06`, `AC-14`) |
| REQ-018, 019, W-03 | `WappFileAssociationMessages`, `WappInfoPlistDeclaration`, SwiftUI Views | `swift test`: 0 "Wine"/logo (`wine-run-exe#REQ-011`), 0 stack trace/PII/đường dẫn tuyệt đối nhạy cảm, `maskPathForLog` che username (`AC-15`) |
| NFR-04, W-03 | `WappPathNormalizer`, `LocalWappFileValidator` | Đường dẫn & tên tệp `.wapp` có khoảng trắng, tiếng Việt NFD/NFC (`wine-run-exe#NFR-04`, `AC-16`) |

---

## 5. Data Flow

1. **Tiếp nhận sự kiện & phân luồng ưu tiên (`REQ-002`–`008`, `W-01`):**
   `macOS LaunchServices` → `WappFileAssociationAssembly` (`NSApplicationDelegate.application(_:open urls: [URL])`) → `FileOpenIntakeViewModel.handleIncomingURLs` → `FileOpenFlowController`:
   - `urls.isEmpty` → `no-op` (`W-01`).
   - `urls.count > 1` → `WindowActivationPort.activateMainWindow()` (khi UI sẵn sàng) + `Rejected(.multipleFiles)` → `Idle` (`REQ-004`, ưu tiên cao nhất, không giữ tệp nào).
   - 1 URL qua `WappPathNormalizer`: nếu non-`file://` hoặc sai định dạng → `Rejected(.invalidURLScheme)` → `Idle` (`REQ-005`, trước truy vấn bận).
   - Nếu cold launch chưa `markStartupCompleted()`: buffer trống → lưu 1 lượt vào `ColdLaunchBuffer` (`REQ-003`); buffer đã đầy → giữ nguyên sự kiện 1, trả `Rejected(.coldLaunchBufferFull)` cho sự kiện 2 (`REQ-006`).
   - Nếu đã khởi tạo: kiểm tra đang `Validating` / khoảnh khắc `HandedOff` / `PackageIntakePort.currentStatus().isBusy`:
     - Trùng đường dẫn (so sánh NFC không I/O) → `activateMainWindow()` + bỏ qua im lặng (`REQ-008`, **trước** `REQ-007`).
     - Không trùng hoặc `SystemIntakeBlockPort` báo `Deleting` / `DATA-01` / runtime chưa sẵn sàng → `activateMainWindow()` + `Rejected(...)` → `Idle`, không ngắt lượt đang chạy (`REQ-007`).
   - Khi sẵn sàng → `activateMainWindow()` → chuyển `Validating(normalizedInputPath)` (`REQ-002`).
2. **Xác thực bất đồng bộ, chống TOCTOU & bàn giao (`REQ-009`–`017`, `NFR-01`–`04`, `W-02`):**
   `FileOpenFlowController` → `ValidateAndHandoffWappUseCase` (gắn `requestID` + timeout 3s + dedup/giới hạn tác vụ nền đang dở) → `LocalWappFileValidator.validatePreliminary(maxLinkHops: 8)` (chạy nền tách biệt, giải symlink/Finder Alias `.withoutUI`/`.withoutMounting` — ổ chưa gắn ánh xạ `AC-11`, đọc chung `resourceValues` kiểm regular file / `!isDirectory` / `!isPackage` / `> 0 byte`, kiểm đọc `O_RDONLY` không chạm xattr quarantine, đuôi `.wapp`) → lỗi hoặc quá 3s → huỷ `requestID`, chuyển `Rejected` → `Idle` (`REQ-010`–`012`). Đạt → `revalidateBeforeHandoff` (`REQ-014`/`015`): lỗi TOCTOU → `Rejected` → `Idle`; đạt → `HandedOff(resolvedPath)` → `PackageIntakePort.acceptPackage(resolvedCanonicalPath:)` (tự kiểm tra và từ chối nguyên tử nếu C3/D3 vừa chuyển sang bận): `.accepted` → chuyển tức thời về `Idle` (`REQ-017`, lượt sau truy vấn `currentStatus()`), `.busy` → `Rejected` theo `REQ-007` (chống TOCTOU giữa `currentStatus()` và `acceptPackage`), `.unavailable`/`.declined` → `Rejected` → `Idle` (`REQ-016`).
3. **Thông báo người dùng (`REQ-018`, `REQ-019`):**
   `FileOpenFlowController` xuất `WappRejectionReason` → `WappFileAssociationMessages` sinh thông điệp tiếng Việt tĩnh an toàn → `FileOpenIntakeViewModel` → `FileOpenNoticeView` (0 "Wine"/logo, 0 stack trace/PII).

---

## 6. State-change classification & Shared-contract impact

| Luồng | Category | Checkpoint yêu cầu |
| :--- | :--- | :--- |
| Nhận URL, chuẩn hoá đường dẫn, kiểm tra bận/chặn, giải liên kết, xác thực tệp (chỉ đọc `O_RDONLY`, không đụng xattr) | `none` (read-only trên đĩa; state chỉ trong RAM) | Unit + integration test đầy đủ (`REQ-002`–`019`, `AC-02`–`16`); post-code review chuẩn |
| Cập nhật `UTExportedTypeDeclarations` & `CFBundleDocumentTypes` trong `project.yml` (sau `embed-wine/T001`) | `permission / security / runtime configuration` (đăng ký định dạng tệp với macOS LaunchServices) | Unit test `WappInfoPlistDeclaration` (`AC-01`); chỉ thực thi sau `embed-wine/T001` + Human re-approval Architecture Profile; post-code review bắt buộc |
| Kiểm thử tay mở/đăng ký tệp `.wapp` thật và cờ quarantine trên gói `.app` macOS | `external / irreversible side effect` (tương tác LaunchServices cục bộ) | **Bắt buộc Human checkpoint trước khi chạy; chỉ dùng tệp `.wapp` mẫu thử nghiệm an toàn** (tuyệt đối không dùng tệp chứa mã thực thi/dữ liệu người dùng) |

- **Shared-contract impact:**
  1. **D1 (`app-list`), D5 (`delete-app`), `embed-wine`:** Compatible (C4 chỉ đọc trạng thái `DATA-01`, `Deleting`, runtime readiness qua `SystemIntakeBlockAdapter`, không sửa file nguồn hay schema của D1/D5/`embed-wine`). Owner đồng bộ: **Người 3 (`hyy04`)**.
  2. **C1/C2/C3 (`wapp` format & `PackageIntakePort`) & D3:** `pending decision` (`Q4 APPROVED ASSUMPTION`: tệp nén đơn lẻ kế thừa `public.zip-archive`, biểu tượng mặc định; `PackageIntakePort` dùng stub `UnavailablePackageIntakeAdapter` đến khi Người 2 chốt SDD C1–C3). Khi Người 2 chốt C1/C2/C3, đối chiếu và cập nhật `.sdd/shared_context.md` qua `/sdd-sync`. Owner đồng bộ phía C4: **Người 3 (`hyy04`)**.

---

## 7. Xử lý các điểm từ Context & Lint (`Q6`, `W-01`..`W-03`)

| Mã | Quyết định kỹ thuật áp dụng trong PLAN | Component |
| :--- | :--- | :--- |
| Q6 / Q1–Q4 | Chốt UTI `com.winnest.wapp` (`public.zip-archive`, `public.data`, `!isPackageBundle`, `Viewer`/`Owner`, biểu tượng mặc định), cầu nối `NSApplicationDelegate.application(_:open:)` trong `WinNestApp`, hợp đồng `PackageIntakePort` + stub `UnavailablePackageIntakeAdapter`, và tách task `project.yml`/thử tay macOS sau `embed-wine/T001`. | `WappDocumentTypeSpec`, `WappInfoPlistDeclaration`, `WappFileAssociationPorts`, `WappFileAssociationAssembly`, `project.yml` |
| W-01 | Mảng `0 URL` là `no-op`; kiểm tra non-`file://` (`REQ-005`) ngay sau `REQ-004` (trước `REQ-008`/`REQ-007`); chuẩn hoá đường dẫn bằng `standardizedFileURL.path` + Unicode NFC (`precomposedStringWithCanonicalMapping`) không I/O cho `REQ-008`. | `WappPathNormalizer`, `WappFileAssociationPolicy`, `FileOpenFlowController` |
| W-02 | `LocalWappFileValidator` giải POSIX symlink & Finder Alias từng hop (≤ 8 cấp + `Set` chống vòng lặp) dùng `.withoutUI` & `.withoutMounting` trên hàng đợi nền tách biệt; `ValidateAndHandoffWappUseCase` gắn `requestID`/`generation` huỷ sạch kết quả về sau timeout 3s. | `LocalWappFileValidator`, `ValidateAndHandoffWappUseCase` |
| W-03 | Quy ước ghi đầy đủ `wine-run-exe#REQ-002`, `wine-run-exe#REQ-003`, `wine-run-exe#REQ-011`, `wine-run-exe#NFR-04` trong thiết kế, comment `@ears` và bộ test để không nhầm mã REQ nội bộ. | Toàn bộ `WappFileAssociation/` và tests |

---

## 8. Consistency Map

| REQ / NFR | Component | Task dự kiến | Exact approved command | Trace / test evidence | `/sdd-sync` | Post-code review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-001, 004..008, 018, 019 | `WappFileAssociationModels`, `WappFileAssociationPolicy`, `WappFileAssociationMessages`, `WappPathNormalizer` | T001 (Domain + Shared) | `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift` | `WinNestDomainTests`: ưu tiên `0 URL` → `REQ-004` → `REQ-005` → `REQ-008` → `REQ-007`, biến thể `.wapp`/`.Wapp`/`.WAPP`, `WappDocumentTypeSpec`, 0 "Wine"/PII, chuẩn hoá NFC (`AC-01`, `04`, `05`, `15`, `16`) | Không | Có |
| REQ-009..017, NFR-01, 03, W-02 | `WappFileAssociationPorts`, `ValidateAndHandoffWappUseCase` | T002 (Ports + Fakes + Validate/TOCTOU/Timeout 3s/Handoff) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: timeout 3s + `requestID` chống bàn giao muộn, ổ chưa gắn ánh xạ `AC-11`, lượt 2 lúc đang treo không sinh thêm tác vụ nền + giới hạn nền đang dở, TOCTOU đĩa & `.busy` nguyên tử từ `acceptPackage`, `HandedOff` → `Idle` tức thời, stub/từ chối (`AC-06`, `08`–`14`) | Không | Có |
| REQ-002..008, 017, NFR-02, W-01 | `FileOpenFlowController` | T003 (4-State Machine + ColdLaunchBuffer + Priority/Duplicate) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: warm/cold launch (đo `NFR-02` ≤ 300 ms / 500 ms riêng phần xử lý C4), `REQ-004` vs `REQ-006`, `REQ-008` trước `REQ-007` (kể cả khi `C3`/`D3` bận sau `HandedOff`), lượt 2 khi lượt 1 đang treo bị từ chối không gọi lại validator, alias khác khi `Validating` rơi về `REQ-007` (`AC-02`–`07`, `11`) | Không | Có |
| REQ-009..015, NFR-01, 03, 04, W-02 | `LocalWappFileValidator` | T004 (Infra Validator: Symlink/Finder Alias 8 hop, Quarantine, TOCTOU) | 3 lệnh swift | `WinNestInfrastructureTests`: symlink/alias 1..8 hop, vòng lặp, > 8 hop, Finder Alias ổ chưa gắn (`.withoutMounting` → `AC-11` không phải `AC-09`), đọc chung `resourceValues` cho thư mục/gói `.wapp`, 0 byte, sai đuôi, thiếu quyền, xattr giả chứng minh không xoá/sửa xattr (Gatekeeper thật ở T008), tiếng Việt NFD/NFC (`AC-08`–`13`, `16`) | Không | Có |
| REQ-001, 007, 016, 018 | `UnavailablePackageIntakeAdapter`, `SystemIntakeBlockAdapter`, `WappInfoPlistDeclaration` | T005 (Infra Stub C3/D3 + Block Adapter + Info.plist Spec) | 3 lệnh swift | `WinNestInfrastructureTests`: kiểm chứng cấu trúc `UTExportedTypeDeclarations`/`CFBundleDocumentTypes` (`AC-01`, `15`), nối D1/D5/runtime (`AC-06`), stub `.unavailable` (`AC-14`) | Không | Có |
| REQ-002..008, 018, 019 | `FileOpenIntakeViewModel`, `FileOpenNoticeView`, `WappFileAssociationAssembly` | T006 (Interface ViewModel/View + App Assembly `NSApplicationDelegateAdaptor`) | 3 lệnh swift | Build/lint sạch + kiểm tra `NSApplicationDelegate.application(_:open:)` nối `FileOpenFlowController`, không import AppKit trong Usecase, 0 "Wine"/PII (`AC-02`–`07`, `15`) | Không | Có |
| REQ-001, NFR-02 | `project.yml` + gói `.app` macOS | T007 (`project.yml` UTI/DocumentTypes sau `embed-wine/T001` & re-approval profile) + T008 (Kiểm thử tay macOS trên tệp `.wapp` mẫu sau Human checkpoint) | 3 lệnh swift (và lệnh XcodeGen/build chỉ sau khi profile re-approved); checklist thử tay macOS (T008) | Báo cáo kiểm thử tay Finder/"Open With"/cold-warm launch/quarantine thật & đo lại `NFR-02` (`AC-01`–`16`) | Có | Có |

---

## 9. Dependencies & Sizing Signal

- **Phụ thuộc bên ngoài feature:** (1) Merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0 mở 5 path Swift); (2) `embed-wine/T001` tạo `Package.swift` + 6 target SPM + `project.yml` và Human duyệt lại `.sdd/architecture-profile.md` (`ENG-03` RFC-002); (3) trạng thái đọc từ D1 (`app-list`), D5 (`delete-app`) và `embed-wine` (`wine-run-exe#REQ-003`).
- **Thứ tự nội bộ:** `T001` → `T002` → `T003` (và `T004`, `T005` song song được sau `T002`) → `T006` → `T007` (cập nhật `project.yml`, chặn bởi `embed-wine/T001` + re-approval profile) → `T008` (kiểm thử tay macOS trên tệp `.wapp` mẫu sau Human checkpoint).
- **Sizing signal cho `/sdd-tasks`:** Chia thành 8 task mảnh (`T001`–`T008`), mỗi task dự kiến **2,0–3,5 giờ** (`≤ 3,5 giờ`, `sequential-handoff` cho Người 3 `hyy04`).

---

## 10. Risks & Mitigations

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| **SwiftUI `.onOpenURL` tách lẻ danh sách URL làm hỏng phân biệt `REQ-004` vs `REQ-006`:** | Cao | Dùng `NSApplicationDelegate.application(_:open urls: [URL])` qua `@NSApplicationDelegateAdaptor` trong `WinNestApp` để nhận nguyên batch `[URL]` ở cả cold/warm launch (`Q2`), cách ly hoàn toàn AppKit khỏi Domain/Usecase (`ARCH-01`). |
| **Ổ mạng/ổ rời chậm hoặc ổ chưa gắn làm treo cooperative pool, báo sai lỗi hay tích tụ thread nền (`NFR-01`, `W-02`):** | Cao | Chạy I/O kiểm tra tệp/alias trên hàng đợi nền tách biệt với `.withoutUI`/`.withoutMounting` (lỗi ổ chưa gắn → `AC-11`, không báo nhầm liên kết hỏng `AC-09`); gắn `requestID`/`generation` huỷ kết quả sau 3s; `REQ-007` đảm bảo lúc `Validating` chỉ có tối đa 1 lượt đang chạy (có test lượt 2 bị từ chối không sinh thêm tác vụ nền), và bảo vệ thêm bằng dedup đường dẫn / giới hạn số tác vụ nền đang dở (≤ 2) nếu người dùng thử lại sau khi timeout 3s đã quay về `Idle`. |
| **TOCTOU giữa `currentStatus()` và `acceptPackage` (ví dụ D3 kéo thả đồng thời khi C4 vừa xong `Validating`):** | Cao | Không coi `currentStatus()` là cổng kiểm tra duy nhất; `PackageIntakePort.acceptPackage` tự kiểm tra và từ chối nguyên tử trả `.busy`/`.declined` để C4 xử lý đúng `REQ-007` (có test ở T002). |
| **Người 2 sau này đổi định dạng `.wapp` (C1/C2) sang package/bundle, đổi hợp đồng `C3`/`D3`, hoặc xung đột đuôi `.wapp` với app khác:** | Trung bình | Đóng gói khai báo UTI tại `WappDocumentTypeSpec` / `WappInfoPlistDeclaration` (ghi nhận đánh đổi `LSHandlerRank: Owner` nếu app khác dùng trùng `.wapp`, đối chiếu Bundle ID sau `embed-wine/T001`) và ranh giới tiếp nhận tại `PackageIntakePort`; giữ stub an toàn ở bản dựng trung gian; đồng bộ qua `/sdd-sync` (và `/sdd-update` nếu đổi bản chất `Q4`). |
| **`XcodeGen` & `xcodebuild` đang `UNVERIFIED` trong Architecture Profile v2.0.0 (`ENG-03`):** | Trung bình | Tách toàn bộ logic & unit/integration test (`T001`–`T006`) chạy thuần bằng 3 lệnh `swift` đã `APPROVED`; khoá `T007` (`project.yml`) và `T008` (thử tay gói `.app`) sau `embed-wine/T001` + Human re-approval profile. |
| **Thử nghiệm tay với tệp `.wapp` thật/quarantine gây tác dụng phụ ngoài ý muốn hoặc nhầm sang luồng `.exe`:** | Trung bình | `LocalWappFileValidator` chỉ mở `O_RDONLY`, không đụng xattr quarantine và không chuyển hướng sang `wine-run-exe`; `T008` bắt buộc Human checkpoint và chỉ dùng tệp `.wapp` mẫu thử nghiệm an toàn. |

---

## 11. Questions for Human reviewer

Human (`hyy04`) đã chốt Q1–Q4 ngày 2026-12-06. Không còn câu hỏi mở chặn `PLAN.md`:

| # | Quyết định đã chốt | Đánh đổi / Ghi chú thực thi / Nơi áp dụng |
| :--- | :--- | :--- |
| Q1 | Chốt UTI `com.winnest.wapp`, `UTTypeConformsTo: ["public.zip-archive", "public.data"]` (không thêm `com.apple.package` theo `Q4 APPROVED ASSUMPTION`), `UTTypeTagSpecification: wapp`, `CFBundleTypeRole: "Viewer"`, `LSHandlerRank: "Owner"`, dùng biểu tượng mặc định của app. | Đối chiếu khớp Bundle ID khi `embed-wine/T001` tạo `project.yml`. **Đánh đổi:** `LSHandlerRank: Owner` khiến macOS ưu tiên WinNest mở đuôi `.wapp` nếu trên máy có ứng dụng khác dùng trùng đuôi (người dùng vẫn đổi được trong Finder Get Info). Áp dụng: `WappDocumentTypeSpec`, `WappInfoPlistDeclaration`, `project.yml`. |
| Q2 | Chốt `@NSApplicationDelegateAdaptor` (`application(_:open urls: [URL])`) tại `WinNestApp` làm cầu nối nhận sự kiện mở tệp duy nhất (thay cho `.onOpenURL`). | Nhận nguyên batch `[URL]` từ LaunchServices ở cả cold/warm launch để phân biệt chính xác `REQ-004` vs `REQ-006`; `WinNestDomain`/`WinNestUsecase` tuyệt đối không import AppKit (`ARCH-01`). Áp dụng: `WappFileAssociationAssembly`. |
| Q3 | Chốt `PackageIntakePort` (`currentStatus()` + `acceptPackage(resolvedCanonicalPath:)`) và stub mặc định `UnavailablePackageIntakeAdapter` cho bản dựng trung gian đến khi C3/D3 có SDD. | **Chống TOCTOU:** `currentStatus()` chỉ là tiền kiểm nhanh; `acceptPackage` phải tự kiểm tra và từ chối nguyên tử trả `.busy`/`.declined` khi C3/D3 vừa chuyển sang bận (ví dụ do D3 kéo thả đồng thời) để C4 xử lý đúng theo `REQ-007` (có test ở T002/T005). |
| Q4 | Chốt tách `T007` (`project.yml`) và `T008` (kiểm thử tay gói `.app` trên macOS) phụ thuộc `embed-wine/T001` + Human re-approval Architecture Profile + Human checkpoint. | Giữ `T001`–`T006` chạy hoàn toàn bằng 3 lệnh `swift` đã `APPROVED` (xattr giả ở T004 chứng minh không xoá/sửa xattr; hành vi Gatekeeper/quarantine thật và đo `NFR-02` thực tế kiểm chứng ở T008 bằng tệp `.wapp` mẫu an toàn). |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/wapp-file-association/PLAN.md` v1.0.0 (`DRAFT`, đã ghi nhận chốt Q1–Q4 và 4 điểm gia cố kỹ thuật) cho `SPEC.md` v1.0.0 (`APPROVED & LOCKED`, 19 REQ, 4 NFR, 16 AC), `Depth: DETAILED`, `Risk posture: elevated`
- Recommendation: Người 3 (`hyy04`) phê duyệt `.sdd/features/wapp-file-association/PLAN.md` v1.0.0 bằng `/sdd-review --feature=wapp-file-association --artifact=plan --status=APPROVED ...` để mở khoá chuyển sang `/sdd-tasks --feature=wapp-file-association`.
- Evidence: `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-06T22:25:27+07:00`); `.sdd/features/wapp-file-association/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-wapp-file-association.md` (`PASS & APPROVED`, `W-01`–`W-03`); chỉ đạo chốt Q1–Q4 và 4 điểm chỉnh sửa ngày 2026-12-06; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0 (chờ merge PR `chore/approve-agents-edit` lên v2.1.0); `.sdd/features/{embed-wine,app-list,delete-app,run-stop-app}/PLAN.md`.
- Risks and assumptions: 6 rủi ro kỹ thuật và biện pháp giảm thiểu ở mục 10 (gồm chống TOCTOU nguyên tử tại `PackageIntakePort.acceptPackage`, ánh xạ lỗi ổ chưa gắn `.withoutMounting` → `AC-11`, chống tích tụ thread nền bằng `REQ-007` + dedup/giới hạn tác vụ nền đang dở, đọc chung `resourceValues` cho `!isPackage`, đánh đổi `LSHandlerRank: Owner` và giới hạn kiểm chứng xattr giả T004 vs Gatekeeper thật T008); thực thi code phụ thuộc merge PR `chore/approve-agents-edit`, `embed-wine/T001` + duyệt lại Architecture Profile, và nguồn trạng thái D1/D5/`embed-wine`; đồng bộ lại `Q4` và `PackageIntakePort` qua `/sdd-sync` khi Người 2 chốt C1–C3.
- Alternatives considered: (1) Dùng SwiftUI `.onOpenURL` — bị loại vì tách lẻ URL làm sai `REQ-004` vs `REQ-006`; (2) Coi `currentStatus()` là cổng kiểm tra bận duy nhất — bị loại vì hở TOCTOU với D3 kéo thả đồng thời; (3) Báo lỗi ổ chưa gắn `.withoutMounting` chung với liên kết hỏng `AC-09` — bị loại để báo đúng nguyên nhân không truy cập được `AC-11`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` của `.sdd/features/wapp-file-association/PLAN.md` v1.0.0 qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet PLAN.md v1.0.0 cho wapp-file-association (C4): dong y Q1 (UTI com.winnest.wapp, public.zip-archive, doi chieu Bundle ID khi co project.yml), Q2 (NSApplicationDelegateAdaptor application(_:open:)), Q3 (PackageIntakePort + acceptPackage tu choi nguyen tu .busy khi ban + stub an toan), Q4 (tach T007/T008 sau embed-wine/T001); da bo sung anh xa .withoutMounting (AC-11), test chong tich tu thread (<=2 nen), shared resourceValues va ghi chu quarantine/NFR-02
- Reviewer: hyy04
- Reviewed at: 2026-12-06T22:36:08+07:00
- Follow-up: /sdd-tasks --feature=wapp-file-association
