# PLAN — package-creator

# Version: 1.0.0
# Status: DRAFT
# Spec: `.sdd/features/package-creator/SPEC.md` v1.0.0 APPROVED & LOCKED
# Feature: package-creator
# Owner: Người 3 (hyy04)
# Depth: DETAILED (kế thừa CONTEXT/SPEC) · Risk posture: elevated
# Ngày tạo: 2026-12-07

---

## 1. Architecture Profile Reference

- **Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0 mở 5 path Swift theo A-01); `.sdd/reviews/lint-package-creator.md` (`PASS & APPROVED`, `hyy04`, `2026-12-07T14:24:04+07:00`).
- **Binding sử dụng:** Swift 6 (`swift-tools-version: 6.0`), SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 SPM target + đúng 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), Foundation (`URL`, `FileManager`), Darwin/POSIX (`lstat`, `realpath`), AppKit chỉ tại tầng `WinNestApp` (`NSSavePanel`), Swift Testing (`import Testing`).
- **Exact approved commands:** `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Không dùng / chưa kiểm chứng:** Không dùng HTTP server, DB, ORM, cache, message broker hay third-party package; không dùng công cụ `UNVERIFIED` (`XcodeGen`, `xcodebuild`, CI macOS, ký/notarize); không tạo test target ngoài 3 test target của profile.
- **Phụ thuộc khởi tạo & tích hợp:** Repository chưa có `Package.swift` và `Sources/WinNest*`. Triển khai code của D4 phụ thuộc: (1) merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0); (2) `embed-wine/T001` hoàn tất khung SPM và Human duyệt lại `.sdd/architecture-profile.md` (`ENG-03` RFC-002); (3) hợp đồng & thành phần dùng chung từ `drag-drop-import` (D3: `FolderPackageIntakePort`) và `wapp-file-association` (C4: `PackageIntakeStatus`, `PackageIntakeResult`, `WappAssociationClockPort`, `maskPathForLog`).

---

## 2. Architectural Approach

Áp dụng Clean Architecture / Hexagonal (`ARCH-01`) ở mức `DETAILED` / `elevated`: toàn bộ máy trạng thái 7 trạng thái (`Idle`, `Analyzing`, `Editing`, `Packaging`, `Completed`, `Failed`, `Unavailable`), luật kiểm tra biểu mẫu trong RAM (đếm grapheme clusters sau NFC+trim), sinh tên tệp `.wapp` gợi ý, điều phối timeout 30s / huỷ 5s / `sessionID` chống thay thế muộn và hợp đồng nối `FolderPackageIntakePort` nằm trong `WinNestDomain` và `WinNestUsecase`; `WinNestInfrastructure` triển khai kiểm tra containment/đích cấm/dung lượng và stub an toàn cho nhóm `B`/`C2`; `WinNestInterface` (SwiftUI) bọc mỏng màn hình tạo gói; `WinNestApp` lắp ghép `NSSavePanel` và thay thế stub `D4` của `DragDropImportAssembly` mà không sửa file nguồn đã khoá của D3/C4/D1/D2/D5.

- **Tách `PackageCreatorFlowController` vào `WinNestUsecase`:** Quản lý đủ 7 trạng thái, `activeSessionID`, cờ `isSavePanelOpen` và `isCancelling` (khoá chủ động chống bấm trùng `REQ-023` không dựa vào modal), hạn mức **dùng chung** `maxInFlightBackgroundTasks = 2` cho tổng số tác vụ nền đang dở (gồm cả `Analyzing` quá hạn 30s và `Packaging` quá 5s chờ huỷ — khi đã có 2 tác vụ nền đồng thời, lượt thứ 3 bị từ chối ngay; `W-02`), xử lý trung thực race huỷ-vừa-hoàn-tất (`REQ-020`) và luôn đối chiếu `sessionID == activeSessionID` trước khi cập nhật state UI (`REQ-021`) ngay trong `WinNestUsecase` để unit-test 100% trong `WinNestUsecaseTests` mà không cần `WinNestInterfaceTests`.
- **Nối trực tiếp `FolderPackageIntakePort` của D3 (`Q6` / Q1):** `PackageCreatorFolderIntakeAdapter` (hoặc bọc trên `PackageCreatorFlowController`) triển khai `FolderPackageIntakePort` đã khoá ở D3: `currentStatus()` xuất `PackageIntakeStatus(isBusy: state != .idle, activeResolvedPath: currentSourcePath)` khớp 100% `REQ-002`; `acceptFolder(resolvedCanonicalPath:)` kiểm tra nguyên tử (tuần tự hoá, nếu `state != .idle` trả `.busy(activeResolvedPath:)` theo `REQ-003`; nếu `state == .idle` lập tức mở phiên `Analyzing` ≤ 200 ms và trả `.accepted` theo `REQ-001`).
- **Cổng thuần dữ liệu cho nhóm `B`, `C2` & `NSSavePanel` (`Q6` / Q1–Q2, `W-02`, `W-03`):**
  - `AppFolderAnalyzerPort` (nhóm `B`): `isAvailable`, `analyze(sourceDirectoryPath:sessionID:) async`, `cancelAnalysis(sessionID:)`; trả `AppAnalysisDraft` gồm cả `estimatedSourceBytes: UInt64?` tùy chọn (D4 **không tự duyệt đệ quy thư mục nguồn** để tính dung lượng).
  - `WappPackageBuilderPort` (`C2`): `isAvailable`, `buildPackage(request:cancellationToken:onProgress:) async -> PackageBuildPortResult` (`.completed(outputFileName)` | `.cancelled` | `.unavailable` | `.failed(reason)`). Phòng vệ hai lớp (`W-02`, `REQ-020`/`021`): (1) yêu cầu hợp đồng với Người 2 (`pending decision`) là `C2` ghi tệp tạm cùng thư mục/volume (`.<name>.wapp.tmp-<sessionID>`, `W-03`) và kiểm tra nguyên tử `PackageBuildCancellationToken` ngay trước bước `rename`/replace tệp đích (đã kịp thay thế → `.completed`; token đã bật → dọn tệp tạm, trả `.cancelled`); (2) phía D4 luôn đối chiếu `sessionID == activeSessionID` trước khi cập nhật state UI để kết quả muộn tuyệt đối không ghi đè phiên mới. `PackageBuildRequest` mang payload độc lập schema sẽ được ánh xạ vào `manifest.json` khi Người 2 chốt `C1`.
  - `PackageSaveDestinationPort`: thuần dữ liệu (0 AppKit trong Usecase); `WinNestApp` triển khai `NSSavePanelDestinationAdapter` dùng `beginSheetModal` gắn cửa sổ chính, gợi ý tên `.wapp` sạch, tự gắn đuôi `.wapp` nếu thiếu và để macOS hiển thị hộp thoại xác nhận ghi đè chuẩn (`REQ-012`, `W-03`).
  - Bản dựng trung gian dùng 2 stub an toàn: `UnavailableAppFolderAnalyzerAdapter` (`isAvailable = false` → `Unavailable` ở `REQ-004`) và `UnavailableWappPackageBuilderAdapter` (`isAvailable = false` → vẫn vào `Editing` nếu có nhóm `B`, bấm "Tạo gói" mới chuyển `Unavailable` trước hộp thoại lưu theo `REQ-011`).
- **Kiểm tra containment, vị trí lưu cấm & dung lượng (`W-01`, `REQ-006`, `010`, `014`–`016`):** `PackageFormPolicy` (`WinNestDomain` + chuẩn hoá NFC) kiểm tra biểu mẫu hoàn toàn trong RAM (`≤ 100 ms`), đếm độ dài bằng `String.count` (Swift grapheme clusters sau NFC+trim). `LocalPackagePathValidator` (`WinNestInfrastructure`): (a) lọc containment ứng viên `.exe` của nhóm `B` bằng `realpath` + walk `lstat` từng thành phần từ `sourcePath` (không tự quét sâu/đọc PE — `REQ-006`); (b) kiểm tra TOCTOU nguồn & `.exe` trước nén (`REQ-016`); (c) resolve `realpath` trên **thư mục cha tồn tại gần nhất** của tệp `.wapp` đích rồi ghép lại tên tệp trước khi so sánh `lowercased()` theo ranh giới dấu `/` với `sourcePath` và vùng WinNest (`REQ-014`, `W-01`); (d) đọc `volumeAvailableCapacityForImportantUsage` (fallback `volumeAvailableCapacity`) cho `REQ-015` — dùng `estimatedSourceBytes` tùy chọn do nhóm `B` trả về (D4 không tự duyệt đệ quy nguồn); khi nhóm `B` trả `nil` hoặc ổ đích không báo dung lượng thì bỏ qua bước chặn sớm `REQ-015` (`W-01`) và dựa vào xử lý lỗi ghi ở `REQ-019`.

---

## 3. Components

Mọi file đặt dưới thư mục con `PackageCreator/` và `PackageCreatorAssembly.swift` (không chạm file nguồn đã khoá của `DragDropImport/`, `WappFileAssociation/`, `AppList/`, `RunStopApp/`, `DeleteApp/`, `embed-wine` hay `wine-run-exe`); mỗi file ≤ 200 dòng, method ≤ 50 dòng (`.sdd/constraints/global.md` §3); mọi business method trong `WinNestUsecase` gắn `/// @ears .sdd/features/package-creator/SPEC.md#REQ-XXX` (`ENG-01`).

| Layer / Target | File (đề xuất) | Trách nhiệm & giao diện chính |
| :--- | :--- | :--- |
| `WinNestDomain` | `Sources/WinNestDomain/PackageCreator/PackageCreatorModels.swift` | Thuần Swift (0 dependency): `AppCategory` (`Unity`/`.NET`/`Electron`/`Win32`/`Khác`), `AppArchitecture` (`x86`/`x64`), `InstallerDetectionLevel` (`none`/`suspected`/`confirmed`), `RecommendedLibraryItem`, `AppAnalysisDraft` (gồm `estimatedSourceBytes: UInt64?` do nhóm `B` cung cấp), `PackageFormDraft`, `PackageBuildProgress`, `PackageCreatorState` (7 trạng thái), `PackageCreatorFailureReason` |
| `WinNestDomain` | `Sources/WinNestDomain/PackageCreator/PackageFormPolicy.swift` | Luật thuần: kiểm tra hợp lệ biểu mẫu 0 I/O (đếm grapheme clusters sau NFC+trim: tên 1..120, phiên bản ≤ 64, nhà phát triển ≤ 120, chặn ký tự điều khiển `\0`/xuống dòng, `.exe` thuộc danh sách hợp lệ), tạo tên tệp `.wapp` gợi ý an toàn (`/`, `:`, `\0` → `_`, fallback `"WinNestApp.wapp"`), kiểm tra kích thước ảnh biểu tượng ≤ 5 MiB (`NFR-03`), so sánh vị trí lưu cấm theo ranh giới `/` (`REQ-014`) |
| `WinNestShared` | `Sources/WinNestShared/PackageCreator/PackageCreatorMessages.swift` | Thông điệp tiếng Việt tĩnh theo từng trạng thái/lỗi (installer chắc chắn nêu `C5`, cảnh báo installer nghi ngờ, `Unavailable`, vị trí lưu cấm, thiếu dung lượng, thông báo trung thực race huỷ-vừa-hoàn-tất, 0 "Wine"/logo `wine-run-exe#REQ-011`, 0 stack trace/PII `REQ-025`, dùng chung `maskPathForLog`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/PackageCreator/PackageCreatorPorts.swift` | Protocol thuần dữ liệu (0 SwiftUI/AppKit): `AppFolderAnalyzerPort`, `WappPackageBuilderPort`, `PackageBuildCancellationToken`, `PackageSaveDestinationPort`, `PackagePathValidationPort` (containment `.exe`, TOCTOU, đích cấm, dung lượng trống); tái sử dụng `FolderPackageIntakePort` (D3) và `WappAssociationClockPort` (C4) |
| `WinNestUsecase` | `Sources/WinNestUsecase/PackageCreator/AnalyzeAppFolderUseCase.swift`, `BuildWappPackageUseCase.swift` | `AnalyzeAppFolderUseCase`: hạn **30 giây** gắn `sessionID`, lọc containment `.exe` (`REQ-006`), giữ `estimatedSourceBytes` tùy chọn từ nhóm `B` (không duyệt đệ quy nguồn), phân nhánh `Unavailable`/`Editing`/`Failed` (`REQ-004`–`008`); `BuildWappPackageUseCase`: kiểm `C2` sẵn sàng (`REQ-011`), mở lưu (`REQ-012`/`013`), kiểm `REQ-014`–`016` (bỏ qua `REQ-015` khi `estimatedSourceBytes == nil` hoặc dung lượng trống `nil`), chạy `C2` với `PackageBuildCancellationToken` & tiến trình (`REQ-017`–`019`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/PackageCreator/PackageCreatorFlowController.swift` | State machine đủ 7 trạng thái + `activeSessionID` + `isSavePanelOpen` + `isCancelling` + hạn mức dùng chung `maxInFlightBackgroundTasks = 2` (cả `Analyzing` quá hạn và `Packaging` quá 5s chờ huỷ; `REQ-001`–`023`): xuất `isBusy`/`activeResolvedPath` khớp D3, từ chối nguyên tử `.busy`, huỷ ≤ 5s xử lý trung thực race `REQ-020`, luôn đối chiếu `sessionID == activeSessionID` trước khi cập nhật state UI (`REQ-021`), chống bấm trùng `REQ-023` |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/PackageCreator/LocalPackagePathValidator.swift` | Triển khai `PackagePathValidationPort`: containment `realpath` + walk `lstat` cho ứng viên `.exe` (`REQ-006`), kiểm TOCTOU (`REQ-016`), resolve `realpath` thư mục cha tồn tại gần nhất của tệp `.wapp` đích (`REQ-014`, `W-01`), đọc dung lượng trống ổ đích (`REQ-015`, `W-01`; không duyệt đệ quy nguồn) |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/PackageCreator/PackageCreatorFolderIntakeAdapter.swift`, `UnavailablePackageCreatorAdapters.swift` | Hiện thực `FolderPackageIntakePort` của D3 nối thẳng `PackageCreatorFlowController` (không sửa file D3); 2 stub an toàn `UnavailableAppFolderAnalyzerAdapter` & `UnavailableWappPackageBuilderAdapter` |
| `WinNestInterface` | `Sources/WinNestInterface/PackageCreator/PackageCreatorViewModel.swift`, `PackageCreatorView.swift`, `PackageMetadataFormView.swift` | `@MainActor` Observable bọc mỏng `PackageCreatorFlowController`; SwiftUI sheet/màn hình hiển thị đủ 7 trạng thái (`Analyzing` + Huỷ, `Editing` biểu mẫu đúng quyền trường + biểu tượng rơi về mặc định, `Packaging` thanh tiến trình + Huỷ, `Completed`, `Failed`, `Unavailable`), 0 "Wine"/PII |
| `WinNestApp` | `Sources/WinNestApp/PackageCreatorAssembly.swift` | Composition root + `NSSavePanelDestinationAdapter` (`beginSheetModal`, tự gắn đuôi `.wapp` — `W-03`) nối `PackageCreatorFolderIntakeAdapter` thay stub D4 cho `DragDropImportAssembly` |

---

## 4. REQ-to-Component Mapping

| REQ / NFR | Component chính | Kiểm chứng (`swift test` trừ khi ghi khác) |
| :--- | :--- | :--- |
| REQ-001..003, NFR-02 | `PackageCreatorFlowController`, `PackageCreatorFolderIntakeAdapter` | Nhận bàn giao D3 ở `Idle` → `Analyzing` ≤ 200 ms; mọi trạng thái khác `Idle` xuất `isBusy = true` + `activeResolvedPath` khớp `FolderPackageIntakePort.currentStatus()` và từ chối nguyên tử `.busy` (`AC-01`) |
| REQ-004 | `AnalyzeAppFolderUseCase`, `UnavailableAppFolderAnalyzerAdapter` | Stub nhóm `B` `isAvailable = false` → `Unavailable` kèm thông báo an toàn, bấm "Đóng" về `Idle` (`AC-02`) |
| REQ-005..008, NFR-01 | `AnalyzeAppFolderUseCase`, `LocalPackagePathValidator` | Phân tích đạt trong 30s → `Editing` (+ cảnh báo nếu nghi ngờ installer, `AC-03`); lọc bỏ ứng viên `.exe` tuyệt đối/`..`/symlink thoát nguồn (`AC-04`); không có `.exe`/installer chắc chắn → `Failed` chỉ có "Đóng" (`AC-05`); lỗi/quá 30s → huỷ nền, bỏ kết quả muộn, `Failed` có "Thử lại"/"Đóng" (`AC-06`) |
| REQ-009, 010, NFR-02, 03 | `PackageFormPolicy`, `PackageMetadataFormView` | Đúng phân loại quyền trường (`Unity`/`.NET`/`Electron`/`Win32`/`Khác`, thư viện chỉ bật/tắt gợi ý chuẩn hoá, `AC-07`); ảnh biểu tượng thiếu/hỏng/> 5 MiB rơi về ảnh mặc định (`AC-08`); kiểm tra 0 I/O ≤ 100 ms theo grapheme clusters sau NFC+trim (`AC-09`) |
| REQ-011 | `BuildWappPackageUseCase`, `UnavailableWappPackageBuilderAdapter` | Có nhóm `B` nhưng thiếu `C2` → bấm "Tạo gói" chuyển `Unavailable` **trước** hộp thoại lưu; "Quay lại biểu mẫu" giữ dữ liệu đã sửa (bấm lại vẫn `Unavailable`) (`AC-10`) |
| REQ-012, 013, W-03 | `PackageFormPolicy`, `BuildWappPackageUseCase`, `NSSavePanelDestinationAdapter` | Gợi ý tên `.wapp` sạch (`/`, `:`, `\0` → `_`, fallback `"WinNestApp.wapp"`), xác nhận ghi đè qua `NSSavePanel`; Huỷ/Esc giữ nguyên `Editing` & dữ liệu (`AC-11`) |
| REQ-014, 015, W-01 | `PackageFormPolicy`, `LocalPackagePathValidator`, `BuildWappPackageUseCase` | Resolve `realpath` thư mục cha gần nhất → chặn lưu trong nguồn/vùng WinNest giữ `Editing`; chặn sớm khi `availableBytes < estimatedSourceBytes` giữ `Editing` (`AC-12`) |
| REQ-016 | `LocalPackagePathValidator`, `BuildWappPackageUseCase` | TOCTOU trước nén: nguồn mất → `Failed`; chỉ `.exe` mất còn ứng viên → quay lại `Editing` chọn lại (hết ứng viên → `Failed`) (`AC-13`) |
| REQ-017..019, NFR-02, W-03 | `BuildWappPackageUseCase`, `PackageCreatorFlowController` | Ghi tạm cùng volume (`.<name>.wapp.tmp-<sessionID>`) + thay thế nguyên tử, tiến trình bất đồng bộ, `Completed` giữ bận tới khi "Xong"/"Đóng" (`AC-14`); lỗi ghi/hết chỗ/ổ rút → dọn tạm, giữ tệp đích cũ, `Failed` cho quay lại `Editing` hoặc "Đóng" (`AC-15`) |
| REQ-020, 021, NFR-01, W-02 | `PackageCreatorFlowController`, `PackageBuildCancellationToken` | Huỷ/đóng/thoát phản hồi ≤ 200 ms, dọn tạm ≤ 5s; race `C2` vừa kịp thay thế đích → `Completed` trung thực (`AC-16`); `C2` treo > 5s kết thúc muộn sau khi đã về `Idle`/mở phiên mới → `sessionID` chỉ dọn tạm, không thay thế đích & không đè phiên mới (`AC-17`) |
| REQ-022, 023 | `PackageCreatorFlowController` | Đóng sạch từ `Completed`/`Failed`/`Unavailable` về `Idle` (`AC-01`); chống bấm trùng trên mọi nút & lúc `isSavePanelOpen`/`isCancelling` (`AC-18`) |
| REQ-024, 025, NFR-04 | `PackageCreatorMessages`, SwiftUI Views, `LocalPackagePathValidator` | 0 "Wine"/logo, 0 stack trace/PII/đường dẫn nhạy cảm; đường dẫn tiếng Việt/khoảng trắng (`AC-19`) |

---

## 5. Data Flow

1. **Tiếp nhận từ D3 & Phân tích (`REQ-001`–`008`, `NFR-01`, `NFR-02`):**
   `DragDropImport` (D3) gọi `FolderPackageIntakePort.acceptFolder(resolvedCanonicalPath)` → `PackageCreatorFolderIntakeAdapter` → `PackageCreatorFlowController` (nếu `state != .idle` trả `.busy(activeResolvedPath)` theo `REQ-003`; nếu `Idle` tạo `sessionID`, chuyển `Analyzing` ≤ 200 ms, trả `.accepted`) → `AnalyzeAppFolderUseCase` (kiểm `AppFolderAnalyzerPort.isAvailable`: `false` → `Unavailable` `REQ-004`; `true` → chạy hạn 30s): quá 30s/lỗi → huỷ nền, bỏ kết quả muộn, `Failed(canRetry=true)` (`REQ-008`); đạt → lọc ứng viên `.exe` qua `LocalPackagePathValidator.filterContainedExecutables` (`REQ-006`): hết `.exe` hoặc installer `confirmed` → `Failed(canRetry=false)` (`REQ-007`); đạt → `Editing` điền sẵn biểu mẫu (+ cảnh báo nếu `suspected`, `REQ-005`).
2. **Chỉnh sửa biểu mẫu, Chọn đích & Đóng gói (`REQ-009`–`023`, `W-01`–`W-03`):**
   `PackageMetadataFormView` → `PackageCreatorViewModel` → `PackageFormPolicy.validate` (0 I/O, grapheme clusters NFC+trim, ≤ 100 ms `REQ-010`) → người dùng bấm "Tạo gói" → `PackageCreatorFlowController` (chống bấm trùng `REQ-023` & kiểm hạn mức dùng chung `maxInFlightBackgroundTasks = 2`) → `BuildWappPackageUseCase`: kiểm `WappPackageBuilderPort.isAvailable` trước hộp thoại lưu (`false` → `Unavailable(canBackToEdit=true)` `REQ-011`) → bật `isSavePanelOpen = true` gọi `PackageSaveDestinationPort.chooseSaveDestination` (`NSSavePanel` `beginSheetModal` gợi ý tên sạch; Huỷ → giữ `Editing` `REQ-013`) → chạy `LocalPackagePathValidator` cho `REQ-014` (đích cấm trên `realpath` thư mục cha), `REQ-015` (so `estimatedSourceBytes` do nhóm `B` cung cấp với dung lượng trống ổ đích — D4 không duyệt đệ quy nguồn; nếu một trong hai là `nil` thì bỏ qua chặn sớm và dựa vào `REQ-019`) và `REQ-016` (TOCTOU nguồn/`.exe`) → đạt → `Packaging(sessionID)` gọi `WappPackageBuilderPort.buildPackage` với `PackageBuildCancellationToken` & tệp tạm cùng volume → đối chiếu `sessionID == activeSessionID` trước khi đổi state UI: `.completed` → `Completed` (`REQ-018`); lỗi → dọn tạm, `Failed(canBackToEdit=true)` (`REQ-019`); huỷ/đóng/thoát → phản hồi ≤ 200 ms, bật token huỷ & chờ tối đa 5s (`REQ-020`, `REQ-021`): nếu `C2` đã kịp thay thế đích trước khi giải phóng → `Completed` trung thực, ngược lại giải phóng về `Idle` và đối chiếu `sessionID` chặn tuyệt đối kết quả muộn ghi đè phiên mới.

---

## 6. State-change classification & Shared-contract impact

| Luồng | Category | Checkpoint yêu cầu |
| :--- | :--- | :--- |
| Đọc trạng thái bận, kiểm tra biểu mẫu trong RAM, lọc containment `.exe`, kiểm tra đích cấm/dung lượng | `none` (read-only trên đĩa; state chỉ trong RAM) | Unit + integration test đầy đủ (`REQ-001`–`025`, `AC-01`–`19`); post-code review chuẩn |
| Ghi tệp `.wapp` đích (ghi tạm cùng volume `.<name>.wapp.tmp-<sessionID>` + thay thế nguyên tử) & dọn tệp tạm khi huỷ/lỗi | `external / irreversible side effect` (ghi tệp cục bộ người dùng chọn; `DATA-01`) | Unit test chặt race huỷ-vừa-hoàn-tất (`AC-16`), `sessionID` sau 5s (`AC-17`), đích cấm & TOCTOU (`AC-12`/`13`), và **kiểm thử tay `T007` chỉ dùng thư mục mẫu thử nghiệm + vị trí lưu tạm an toàn sau Human checkpoint bắt buộc** |

- **Shared-contract impact:**
  1. **`drag-drop-import` (D3) `FolderPackageIntakePort`:** Compatible 1-1 (`PackageCreatorFolderIntakeAdapter` triển khai đúng `currentStatus()` trả `isBusy` + `activeResolvedPath` và `acceptFolder` từ chối nguyên tử `.busy` đã định nghĩa ở D3, không sửa file nguồn D3). Owner đồng bộ: **Người 3 (`hyy04`)**.
  2. **Nhóm `B` (`AppFolderAnalyzerPort`) & `C1`/`C2` (`WappPackageBuilderPort`, `PackageBuildRequest`, `PackageBuildCancellationToken`):** `pending decision` (nhóm `B` và `C1`–`C2` chưa có SDD trong repo; D4 định nghĩa port trừu tượng + 2 stub an toàn ở bản dựng trung gian. Riêng việc `C2` kiểm tra nguyên tử `PackageBuildCancellationToken` ngay trước `rename`/replace và nhóm `B` trả `estimatedSourceBytes` tùy chọn là yêu cầu hợp đồng với Người 2 (`pending decision`), đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` khi Người 2 chốt SDD; đồng thời phía D4 tự phòng vệ lớp 2 bằng đối chiếu `sessionID == activeSessionID` trước mọi cập nhật state UI). Owner đồng bộ phía D4: **Người 3 (`hyy04`)**.

---

## 7. Xử lý các điểm từ Context & Lint (`Q6`, `W-01`..`W-03`)

| Mã | Quyết định kỹ thuật áp dụng trong PLAN | Component |
| :--- | :--- | :--- |
| Q6 / Q1–Q4 | Định nghĩa `AppFolderAnalyzerPort`, `WappPackageBuilderPort` (+ `PackageBuildCancellationToken`), `PackageSaveDestinationPort`, hiện thực `FolderPackageIntakePort` nối D3, 2 stub an toàn cho nhóm `B`/`C2`, và tách 9 task ≤ 3,5 giờ (tách sẵn `T002a`/`T002b`). | `PackageCreatorPorts`, `PackageCreatorFolderIntakeAdapter`, `UnavailablePackageCreatorAdapters`, `PackageCreatorAssembly` |
| W-01 | `LocalPackagePathValidator` resolve `realpath` trên **thư mục cha tồn tại gần nhất** của tệp `.wapp` đích rồi ghép tên tệp trước khi so sánh ranh giới `/` (`REQ-014`); `estimatedSourceBytes` tùy chọn hoàn toàn do nhóm `B` trả về (D4 **không tự duyệt đệ quy thư mục nguồn**), chỉ chặn sớm `REQ-015` khi cả hai giá trị dung lượng đều xác định (khi `nil` bỏ qua và dựa vào `REQ-019`). | `LocalPackagePathValidator`, `PackageFormPolicy`, `BuildWappPackageUseCase` |
| W-02 | Phòng vệ hai lớp: (1) yêu cầu hợp đồng Người 2 (`pending decision`) là `C2` kiểm tra nguyên tử `PackageBuildCancellationToken` ngay trước `rename`/replace (trả `.completed` vs `.cancelled` cho `REQ-020`/`021`); (2) D4 luôn đối chiếu `sessionID == activeSessionID` trước khi đổi state UI. Đặt hạn mức **dùng chung** `maxInFlightBackgroundTasks = 2` cho tổng tác vụ nền đang dở (cả `Analyzing` quá hạn và `Packaging` quá 5s chờ huỷ); lượt 3 bị từ chối ngay kèm test biên ở `TASKS.md`. | `PackageCreatorPorts`, `AnalyzeAppFolderUseCase`, `BuildWappPackageUseCase`, `PackageCreatorFlowController` |
| W-03 | `PackageSaveDestinationPort` thuần dữ liệu (`WinNestApp` triển khai `NSSavePanel` `beginSheetModal`, tự gắn `.wapp`, khoá chủ động bằng `isSavePanelOpen` không dựa vào modal); tệp tạm của `C2` luôn tạo cùng thư mục/volume với tệp đích (`.<name>.wapp.tmp-<sessionID>`). | `PackageCreatorPorts`, `PackageCreatorFlowController`, `PackageCreatorAssembly` |

---

## 8. Consistency Map

| REQ / NFR | Component | Task dự kiến | Exact approved command | Trace / test evidence | `/sdd-sync` | Post-code review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-009, 010, 012, 014, 024, 025, NFR-02, 03 | `PackageCreatorModels`, `PackageFormPolicy`, `PackageCreatorMessages` | T001 (Domain + Shared) | `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift` | `WinNestDomainTests`: grapheme clusters NFC+trim (1..120 / ≤ 64 / ≤ 120), ký tự điều khiển, `AppCategory` cố định, tên `.wapp` sạch, ảnh ≤ 5 MiB, ranh giới `/` đích cấm, 0 "Wine"/PII (`AC-07`–`09`, `11`, `12`, `19`) | Không | Có |
| REQ-004..008, NFR-01 | `PackageCreatorPorts`, `AnalyzeAppFolderUseCase` | T002a (Ports + Fakes + `AnalyzeAppFolderUseCase` 30s) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: stub `B`, hạn 30s, lọc containment `.exe`, installer chắc chắn vs nghi ngờ, `estimatedSourceBytes` tùy chọn từ nhóm `B` (không duyệt đệ quy) (`AC-02`–`06`) | Không | Có |
| REQ-011..019, NFR-01, W-01, W-02 | `BuildWappPackageUseCase` | T002b (`BuildWappPackageUseCase` + TOCTOU/Quota + `PackageBuildCancellationToken`) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: kiểm `C2` trước hộp thoại lưu, đích cấm/thiếu dung lượng (và bỏ qua khi `estimatedSourceBytes == nil`)/TOCTOU, ghi tạm + thay thế nguyên tử (`AC-10`–`15`) | Không | Có |
| REQ-001..003, 018..023, NFR-01, 02, W-02 | `PackageCreatorFlowController` | T003 (7-State Machine + `activeSessionID` + Cancel Race + Shared In-Flight Cap) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: bảng chuyển đủ 7 trạng thái, `isBusy`/`activeResolvedPath` & `.busy` nguyên tử, `isSavePanelOpen` chống bấm trùng, huỷ ≤ 5s + race `C2` vừa kịp thay thế → `Completed` trung thực, đối chiếu `sessionID == activeSessionID` chặn kết quả muộn, test biên hạn mức dùng chung `maxInFlightBackgroundTasks = 2` (lượt 3 bị từ chối ngay) (`AC-01`, `14`, `16`–`18`) | Không | Có |
| REQ-006, 014..016, NFR-04, W-01 | `LocalPackagePathValidator` | T004 (Infra Path Validator: Containment `.exe`, Parent `realpath`, Disk Capacity, TOCTOU) | 3 lệnh swift | `WinNestInfrastructureTests`: symlink/`..` thoát nguồn, thư mục cha gần nhất cho tệp `.wapp` chưa tồn tại (trong nguồn / vùng WinNest vs ngoài), TOCTOU nguồn/`.exe`, dung lượng đĩa xác định vs không xác định (không duyệt đệ quy nguồn), tiếng Việt NFD/NFC (`AC-04`, `12`, `13`, `19`) | Không | Có |
| REQ-001..004, 011 | `PackageCreatorFolderIntakeAdapter`, `UnavailablePackageCreatorAdapters` | T005 (Infra `FolderPackageIntakePort` Adapter nối D3 + Stubs `B`/`C2`) | 3 lệnh swift | `WinNestInfrastructureTests`: khớp `FolderPackageIntakePort.currentStatus()` (`isBusy` + `activeResolvedPath`) & `.busy` nguyên tử không sửa file D3; stub `B` & `C2` (`AC-01`, `02`, `10`) | Không | Có |
| REQ-009..013, 017..025 | `PackageCreatorViewModel`, `PackageMetadataFormView` | T006a (Interface ViewModel + Biểu mẫu `Editing`) | 3 lệnh swift | Build/lint sạch + kiểm đúng phân loại quyền trường, biểu tượng rơi mặc định, 0 "Wine"/PII (`AC-07`–`09`, `19`) | Không | Có |
| REQ-001..025, W-03 | `PackageCreatorView`, `PackageCreatorAssembly` | T006b (SwiftUI 7-State Screen + `NSSavePanel` `beginSheetModal` Assembly) | 3 lệnh swift | Build/lint sạch + `NSSavePanel` `beginSheetModal` tự gắn `.wapp`, nối `PackageCreatorFolderIntakeAdapter` thay stub D4 cho D3, 0 AppKit trong Usecase (`AC-01`–`19`) | Có | Có |
| REQ-001..025, NFR-01..04 | Màn hình tạo gói WinNest (macOS) | T007 (Kiểm thử tay macOS trên thư mục mẫu sau Human checkpoint) | Checklist thử tay macOS (sau Human checkpoint) | Báo cáo thử tay đủ 7 trạng thái, `NSSavePanel`, ghi tạm/huỷ, đo `NFR-01`/`02`, tương tác khoá `Locked` với D3, 0 "Wine"/PII (`AC-01`–`19`) | Có | N/A |

---

## 9. Dependencies & Sizing Signal

- **Phụ thuộc bên ngoài feature:** (1) Merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0); (2) `embed-wine/T001` tạo khung SPM + Human duyệt lại `.sdd/architecture-profile.md`; (3) hợp đồng & thành phần dùng chung từ `drag-drop-import` (D3: `T002` `FolderPackageIntakePort`) và `wapp-file-association` (C4: `T001` `PackageIntakeStatus`/`PackageIntakeResult`, `T002` `WappAssociationClockPort`, `T001` `maskPathForLog`).
- **Thứ tự nội bộ:** `T001` → `T002a` → `T002b` → `T003` (và `T004`, `T005` song song được sau `T002a`) → `T006a` → `T006b` → `T007` (kiểm thử tay macOS chỉ dùng thư mục mẫu sau Human checkpoint).
- **Sizing signal cho `/sdd-tasks`:** Chia thành **9 task mảnh** (`T001`, `T002a`, `T002b`, `T003`, `T004`, `T005`, `T006a`, `T006b`, `T007`), mỗi task dự kiến **2,0–3,5 giờ** (`≤ 3,5 giờ` `within-guideline`, `sequential-handoff` cho Người 3 `hyy04`).

---

## 10. Risks & Mitigations

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| **Race khi bấm Huỷ đúng lúc `C2` vừa thay thế tệp đích, hoặc `C2` kết thúc muộn sau quá 5 giây (`DATA-01`, `W-02`):** | Cao | Phòng vệ hai lớp: (1) yêu cầu hợp đồng với Người 2 (`pending decision`) là `C2` kiểm tra nguyên tử `PackageBuildCancellationToken` ngay trước bước `rename`/replace tệp tạm cùng volume (`.<name>.wapp.tmp-<sessionID>`) và trả phân biệt `.completed` vs `.cancelled` (`REQ-020`); (2) phía D4 luôn đối chiếu `sessionID == activeSessionID` trước mọi cập nhật state UI để tác vụ cũ tuyệt đối không ghi đè phiên mới sau 5s (`REQ-021`, test ở T002b/T003). |
| **Lưu tệp `.wapp` đích vào bên trong thư mục nguồn (gây tự nén vô hạn) hoặc vùng lưu trữ nội bộ WinNest (`DATA-01`, `W-01`):** | Cao | `LocalPackagePathValidator` resolve `realpath` trên thư mục cha tồn tại gần nhất rồi ghép tên tệp và kiểm tra ranh giới `/` `lowercased()` trước khi gọi `C2` (`REQ-014`, test ở T001/T004). |
| **Tích tụ tác vụ nền khi bộ phân tích (`B`) hoặc đóng gói (`C2`) bị treo sau 30s / huỷ 5s (`W-02`):** | Trung bình | Áp dụng hạn mức **dùng chung** `maxInFlightBackgroundTasks = 2` cho tổng số tác vụ nền đang dở (cả `Analyzing` quá hạn và `Packaging` quá 5s chờ huỷ); khi đang có 2 tác vụ nền đồng thời thì lượt thứ 3 bị từ chối ngay không sinh thêm tác vụ nền, có test biên bắt buộc ở T003. |
| **Nhóm `B` (`B1`–`B8`) và `C1`/`C2` chưa có SDD khi D4 triển khai:** | Trung bình | Ship 2 stub an toàn (`UnavailableAppFolderAnalyzerAdapter`, `UnavailableWappPackageBuilderAdapter`) có test `AC-02`/`AC-10`; nếu nhóm `B` trả `estimatedSourceBytes == nil` thì bỏ qua `REQ-015` và dựa vào `REQ-019` (D4 không tự duyệt đệ quy nguồn); toàn bộ luồng thật kiểm chứng 100% qua port giả ở T002a/T002b/T003; đồng bộ hợp đồng khi Người 2 chốt SDD. |
| **Rủi ro ghi đè tệp thật của người dùng khi thử tay `T007` (`DATA-01`):** | Trung bình | Bắt buộc Human checkpoint trước khi chạy `T007`; chỉ dùng thư mục ứng dụng mẫu thử nghiệm và thư mục lưu tạm cô lập. |

---

## 11. Các quyết định kỹ thuật đã chốt (Q1–Q4 — Người 3 `hyy04`)

| Mã | Trạng thái | Quyết định đã chốt áp dụng cho `PLAN.md` & `/sdd-tasks` |
| :--- | :--- | :--- |
| Q1 | RESOLVED | Chốt `AppFolderAnalyzerPort`, `WappPackageBuilderPort` + `PackageBuildCancellationToken` (tệp tạm cùng volume `.<name>.wapp.tmp-<sessionID>`) kèm 2 stub an toàn và `PackageCreatorFolderIntakeAdapter` nối `FolderPackageIntakePort` của D3 không sửa file D3. Ghi rõ `C2` tôn trọng token trước `rename`/replace là yêu cầu hợp đồng Người 2 (`pending decision`), đồng thời D4 phòng vệ lớp 2 bằng đối chiếu `sessionID == activeSessionID` trước mọi cập nhật state UI (`REQ-021`). |
| Q2 | RESOLVED | Chốt `PackageSaveDestinationPort` thuần dữ liệu (`WinNestApp` triển khai `NSSavePanel` `beginSheetModal` tự gắn `.wapp`, khoá chủ động bằng `isSavePanelOpen` cho `REQ-023`) và `PackageBuildRequest` trung lập schema (ánh xạ vào `manifest.json` khi Người 2 chốt `C1`). |
| Q3 | RESOLVED | Chốt `W-01`/`W-02`: (1) `realpath` trên thư mục cha tồn tại gần nhất cho `REQ-014`; (2) D4 **không tự duyệt đệ quy thư mục nguồn**, `estimatedSourceBytes` tùy chọn do nhóm `B` trả về (nếu `nil` hoặc dung lượng trống `nil` thì bỏ qua chặn sớm `REQ-015` và dựa vào `REQ-019`); (3) hạn mức **dùng chung** `maxInFlightBackgroundTasks = 2` cho cả `Analyzing` quá hạn và `Packaging` quá 5s chờ huỷ — lượt thứ 3 bị từ chối ngay kèm test biên ở `TASKS.md`. |
| Q4 | RESOLVED | Chốt tách luôn `T002` thành `T002a` (Ports + Fakes + `AnalyzeAppFolderUseCase`) và `T002b` (`BuildWappPackageUseCase`) khi sang `/sdd-tasks` (tổng **9 task**: `T001`, `T002a`, `T002b`, `T003`, `T004`, `T005`, `T006a`, `T006b`, `T007`) để mọi task ≤ 3,5 giờ (`within-guideline`), `T007` chỉ dùng thư mục mẫu sau Human checkpoint. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/package-creator/PLAN.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`) cho `SPEC.md` v1.0.0 (`APPROVED & LOCKED`, 25 REQ, 4 NFR, 7 trạng thái, 19 AC) — đã chốt Q1–Q4
- Recommendation: Người 3 (`hyy04`) kiểm tra lại 4 điểm đã chốt/vá trong `.sdd/features/package-creator/PLAN.md` v1.0.0 và ghi phê duyệt bằng `/sdd-review --feature=package-creator --artifact=plan --status=APPROVED ...` trước khi chạy `/sdd-tasks --feature=package-creator`.
- Evidence: `.sdd/features/package-creator/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-07T14:26:26+07:00`); `.sdd/features/package-creator/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-package-creator.md` (`PASS & APPROVED`, `W-01`–`W-03`); quyết định chốt Q1–Q4 của Người 3 (`hyy04`); `.sdd/features/drag-drop-import/PLAN.md` v1.0.0 (`APPROVED`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0 (chờ merge PR `chore/approve-agents-edit` lên v2.1.0).
- Risks and assumptions: 5 rủi ro kỹ thuật và biện pháp giảm thiểu hai lớp ở mục 10; Q1–Q4 đã RESOLVED tại mục 11; thực thi code phụ thuộc merge PR `chore/approve-agents-edit`, `embed-wine/T001` + re-approval Architecture Profile và thành phần dùng chung từ D3/C4; đồng bộ hợp đồng nhóm `B` (`estimatedSourceBytes`) và `C1`/`C2` (`PackageBuildCancellationToken`) qua `/sdd-sync` khi Người 2 chốt SDD.
- Alternatives considered: (1) Để D4 tự duyệt đệ quy thư mục nguồn tính dung lượng — bị loại vì mâu thuẫn phạm vi D4 không tự quét sâu và gây trễ I/O trước hộp thoại lưu; (2) Tách riêng hạn mức in-flight cho `Analyzing` và `Packaging` — bị loại để tránh tổng tác vụ treo vượt quá 2; (3) Gộp `AnalyzeAppFolderUseCase` và `BuildWappPackageUseCase` trong một task `T002` — đã tách `T002a`/`T002b` theo Q4 để mọi task ≤ 3,5 giờ.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` của `.sdd/features/package-creator/PLAN.md`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet PLAN.md v1.0.0 cho package-creator (D4): dong y Q1 (PackageCreatorFolderIntakeAdapter + 2 stub B/C2 + yeu cau hop dong C2 ton trong cancellation token + doi chieu sessionID phia D4), Q2 (NSSavePanel beginSheetModal + isSavePanelOpen + tep tam cung volume), Q3 (maxInFlightBackgroundTasks=2 dung chung + estimatedSourceBytes tu nhom B + realpath thu muc cha gan nhat), Q4 (tach T002a/T002b va T006a/T006b <=3,5 gio o TASKS)
- Reviewer: hyy04
- Reviewed at: 2026-12-07T14:43:01+07:00
- Follow-up: /sdd-tasks --feature=package-creator
