# PLAN — delete-app

# Version: 1.0.0
# Status: DRAFT
# Spec: `.sdd/features/delete-app/SPEC.md` v1.0.0 APPROVED & LOCKED
# Feature: delete-app
# Owner: Người 3 (hyy04)
# Depth: FORMAL (kế thừa CONTEXT/SPEC) · Risk posture: high
# Ngày tạo: 2026-12-05

---

## 1. Architecture Profile Reference

- **Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.1.0 (đã mở 5 path Swift theo A-01); `.sdd/reviews/lint-delete-app.md` (`PASS & APPROVED`, `hyy04`, `2026-12-05T10:06:27+07:00`).
- **Binding sử dụng:** Swift 6 (`swift-tools-version: 6.0`), SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 SPM target + 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), Foundation (`FileManager.trashItem(at:resultingItemURL:)`, `Codable` JSON ghi nguyên tử trong `Application Support`), Darwin/POSIX (`lstat`, `stat`, `realpath`, `O_NOFOLLOW`), Swift Testing (`import Testing`).
- **Exact approved commands:** `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Không dùng / chưa kiểm chứng:** Không dùng HTTP server, DB, ORM, cache, message broker hay third-party package; không dùng công cụ `UNVERIFIED` (XcodeGen, `xcodebuild`, CI macOS, ký/notarize); không tạo test target ngoài 3 test target của profile.
- **Phụ thuộc khởi tạo & tích hợp:** Repository chưa có `Package.swift` và `Sources/WinNest*`. Mọi task triển khai code của `delete-app` chỉ thực thi sau khi: (1) `embed-wine/T001` hoàn tất tạo khung SPM và Human duyệt lại `.sdd/architecture-profile.md` (`ENG-03` RFC-002), và (2) các thành phần lõi D1 (`app-list` `AppEntry`, `AppLibraryDocument`, `AppAvailability`, `AppLibraryCodec`, `AppEntryNormalizer`, `AppDiskProbePort`) sẵn sàng.

---

## 2. Architectural Approach

Áp dụng Clean Architecture / Hexagonal (`ARCH-01`) ở mức `FORMAL` / `high`: toàn bộ luật an toàn `INV-01`–`INV-07`, phát hiện trùng/lồng đường dẫn, điều phối state machine xoá và tách khoá nền quá hạn (`W-02`) nằm trong `WinNestDomain` và `WinNestUsecase`, giao tiếp với hệ thống tệp, Thùng rác, đồng hồ và trạng thái phiên chạy qua **port** (Swift protocol). `WinNestInfrastructure` triển khai port bằng Foundation/POSIX; `WinNestInterface` (SwiftUI) chỉ bọc mỏng `DeleteFlowController` và không bao giờ truy cập trực tiếp filesystem hay `library.json`.

- **Tách `DeleteFlowController` vào `WinNestUsecase` (`W-02`, testability):** Vì profile chỉ có 3 test target (không có `WinNestInterfaceTests`), toàn bộ state machine (`DeleteFlowState`) và tập khoá nền độc lập theo từng mục (`pendingTimedOutTrashIds: Set<String>`) đặt trong `DeleteFlowController` trong `WinNestUsecase`. Khi tác vụ Thùng rác quá hạn của mục A kết thúc muộn (`REQ-015`), controller chỉ gỡ `appId` A khỏi `pendingTimedOutTrashIds` và phát sự kiện làm mới đĩa cho riêng mục A mà **không** ngắt hay reset `DeleteFlowState` đang mở cho mục B (`AC-18`).
- **Xác minh đường dẫn, chống symlink & xác minh sau Thùng rác (`INV-02`–`INV-06`, `W-01`):** `LocalPathSafetyInspector` đi từng thành phần từ `managedAppsRoot` bằng `lstat` (từ chối symlink ở đích hoặc symlink trung gian thoát phạm vi, từ chối trùng gốc/cha và vùng dùng chung `INV-03`), trích xuất `realpath` + `(st_dev, st_ino)` để phát hiện trùng/lồng qua hard link/APFS firmlink (`INV-04`), rồi trả `VerifiedManagedTarget` chứa đúng `verifiedURL`. Khi thực thi `deleteAppData`, `MacOSTrashService` kiểm `lstat` từ chối `S_IFLNK` lần cuối trên chính `verifiedURL`, gọi `FileManager.trashItem(at:resultingItemURL:)` trên `DispatchQueue.global(qos: .utility)` và chỉ xác nhận thành công khi **cả hai** tín hiệu cùng đạt (`W-01`): `resultingItemURL != nil` **và** `lstat(verifiedPath)` trả `-1` với `errno == ENOENT`.
- **Timeout 30 giây không treo UI & trường hợp treo vĩnh viễn (`REQ-013`–`REQ-015`, `NFR-02`):** Dùng mẫu single guarded `withCheckedContinuation` (khoá chống resume 2 lần) + timer 30 giây qua `DeleteClockPort` (nhất quán `app-list`). Hết 30 giây → trả ngay `.timedOut` để chuyển `Failed(diskOutcome: .unknown)` và thêm `appId` vào `pendingTimedOutTrashIds`; tác vụ nền vẫn chờ lời gọi OS kết thúc, chạy kiểm chứng `W-01` rồi gọi callback hoàn tất muộn vào `DeleteFlowController`. Nếu `trashItem` treo vĩnh viễn ở mức OS, khoá nền `pendingTimedOutTrashIds` cho mục đó tồn tại đến hết phiên WinNest hiện tại (hành vi được chấp nhận); khi thoát và mở lại WinNest, hệ thống kiểm tra lại trạng thái đĩa thực tế từ đầu theo `SPEC.md` mục 1.
- **Đồng nhất rào `DATA-01` & không phá vỡ hợp đồng D1 (Q2):** D5 tái sử dụng entity/codec/normalizer của D1 và định nghĩa `DeleteAppLibraryPort` (`JSONDeleteAppLibraryAdapter`) riêng trong `DeleteApp/` thao tác read-modify-write nguyên tử trên cùng `library.json` với integration test đối chiếu hành vi `DATA-01` đồng nhất với `JSONAppLibraryStore` của D1 (tệp > 5 MiB, `schemaVersion > 1`, symlink `O_NOFOLLOW`, tệp hỏng nội dung, ghi nguyên tử cùng volume). Đây là nợ kỹ thuật có kiểm soát để giữ nguyên artifact D1 đã khoá và sẽ gộp chung khi mở `/sdd-update` cho D1.

---

## 3. Components

Mọi file đặt dưới thư mục con `DeleteApp/` để tách biệt sở hữu file với `AppList/` và `embed-wine`; mỗi file ≤ 200 dòng, method ≤ 50 dòng (`.sdd/constraints/global.md` §3); mọi business method trong `WinNestUsecase` gắn `/// @ears .sdd/features/delete-app/SPEC.md#REQ-XXX` (`ENG-01`).

| Layer / Target | File (đề xuất) | Trách nhiệm & giao diện chính |
| :--- | :--- | :--- |
| `WinNestDomain` | `Sources/WinNestDomain/DeleteApp/DeleteModels.swift` | `DeleteTarget`, `DeleteMode` (`removeFromListOnly` mặc định \| `deleteAppData`), `StorageScope` (`managed` \| `unmanaged`), `DiskOutcome` (`trashed` \| `notModified` \| `unknown`), `DeleteFlowState`, `DeleteBlockedReason` |
| `WinNestDomain` | `Sources/WinNestDomain/DeleteApp/DeletePathCollisionChecker.swift` | `FileIdentity` (`deviceId`, `inodeNumber`), `PathDescriptor`, luật thuần `INV-04`: so sánh `(st_dev, st_ino)` + `realpath` khi tồn tại; fallback chuẩn hóa chuỗi bảo thủ không phân biệt hoa/thường khi không resolve được (Q3) |
| `WinNestDomain` | `Sources/WinNestDomain/DeleteApp/DeleteSafetyPolicy.swift` | Luật thuần quyết định đủ điều kiện `deleteAppData` (`REQ-003`/`004`), danh mục vùng loại trừ `INV-03`, đánh giá `INV-01`–`INV-07` |
| `WinNestShared` | `Sources/WinNestShared/DeleteApp/DeleteAppError.swift` | Typed error `DeleteAppError` ánh xạ sang thông báo tiếng Việt tĩnh an toàn (không "Wine"/logo, không stack trace/PII — `REQ-021`, `REQ-022`) |
| `WinNestShared` | `Sources/WinNestShared/DeleteApp/SafeDisplayPathFormatter.swift` | Tiện ích thuần ẩn `/Users/<username>` thành `~/...` hoặc đường dẫn tương đối an toàn cho hộp thoại xác nhận và mask PII khi ghi log (`REQ-002`, `REQ-022`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/DeleteApp/DeleteAppPorts.swift` | Protocol `DeleteAppLibraryPort`, `PathSafetyInspectorPort`, `TrashServicePort`, `RunningAppStatusPort`, `DeleteClockPort`, `DeleteDiskAvailabilityPort` |
| `WinNestUsecase` | `Sources/WinNestUsecase/DeleteApp/PrepareDeleteTargetUseCase.swift` | Điều phối `REQ-001`–`REQ-004`, `REQ-009`, `REQ-014`: kiểm tra khoá nền, trạng thái chạy, vùng quản lý + `INV-04`, không tính dung lượng đệ quy (`NFR-01` ≤ 150 ms) |
| `WinNestUsecase` | `Sources/WinNestUsecase/DeleteApp/ExecuteDeleteAppUseCase.swift` | Điều phối `REQ-007`–`REQ-013`, `REQ-016`, `REQ-019`: nhánh `removeFromListOnly` (T003a) và nhánh `deleteAppData` (T003b: kiểm lại trên `verifiedURL` → Thùng rác 30s → xác minh kép `W-01` → read-modify-write nguyên tử `NFR-03`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/DeleteApp/RetryRemoveFromListUseCase.swift` | Điều phối `REQ-017`, `REQ-020`, `W-03`: chỉ đọc-sửa-ghi nguyên tử danh sách từ đĩa (không động đĩa); idempotent khi `id` đã mất; lỗi/`DATA-01` quay lại `Failed(trashed)` |
| `WinNestUsecase` | `Sources/WinNestUsecase/DeleteApp/DeleteFlowController.swift` | State machine `DeleteFlowState` (`REQ-005`, `006`, `014`, `015`, `018`, `W-02`): khoá toàn danh sách khi `Deleting`, giữ `pendingTimedOutTrashIds` tách biệt theo `appId`, xử lý callback hoàn tất muộn `REQ-015` |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/DeleteApp/LocalPathSafetyInspector.swift` | Triển khai `PathSafetyInspectorPort`: `lstat` từng thành phần chống symlink, `realpath`, `stat` (`st_dev`/`st_ino`), đọc cờ case-sensitivity của volume, từ chối mọi vùng `INV-03` và gốc `Apps/` |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/DeleteApp/MacOSTrashService.swift` | Triển khai `TrashServicePort`: kiểm `lstat` từ chối `S_IFLNK` lần cuối trên `verifiedURL`, chạy `FileManager.trashItem(at:resultingItemURL:)` bất đồng bộ trên utility queue, timeout 30s guarded continuation, xác minh kép `W-01` (`resultingItemURL != nil` + `lstat == ENOENT`), phát kết quả muộn |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/DeleteApp/JSONDeleteAppLibraryAdapter.swift` | Triển khai `DeleteAppLibraryPort`: read-modify-write nguyên tử trên `library.json` (tái sử dụng `AppLibraryCodec` 2 pha, rào `DATA-01` đồng nhất D1: 5 MiB, symlink `O_NOFOLLOW`, `schemaVersion == 1`, chặn tệp hỏng `INV-07`, ghi tệp tạm cùng volume + replace) |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/DeleteApp/InMemoryRunningAppRegistry.swift` | Triển khai `RunningAppStatusPort`: lưu tập phiên đang chạy trong lần mở WinNest hiện tại (`wine-run-exe` `REQ-010`, Q4), sẵn sàng nối D2 |
| `WinNestInterface` | `Sources/WinNestInterface/DeleteApp/DeleteAppViewModel.swift` | `@MainActor` Observable bọc mỏng `DeleteFlowController`, xuất `flowState`, `pendingTimedOutTrashIds`, gắn kết làm mới danh sách/trạng thái mục với `AppListViewModel` |
| `WinNestInterface` | `Sources/WinNestInterface/DeleteApp/DeleteConfirmationView.swift`, `DeleteOutcomeAlert.swift` | SwiftUI hộp thoại xác nhận 2 mức (mặc định `removeFromListOnly`, nút Huỷ/Xác nhận, mô tả phạm vi an toàn; khi chọn `deleteAppData` hiển thị thêm dòng nhắc nhẹ *"Hãy chắc chắn ứng dụng đã đóng hoàn toàn trước khi xoá dữ liệu"* theo Q4), trạng thái đang xoá trên dòng, cảnh báo `Blocked` / `Failed(trashed|notModified|unknown)`, không "Wine"/logo/PII |
| `WinNestApp` | `Sources/WinNestApp/DeleteAppAssembly.swift` | Composition root riêng nối adapter D5, `managedAppsRoot` (`Apps/`) và `InMemoryRunningAppRegistry` vào Usecase và ViewModel |

**Bố cục đĩa đã chốt (`Q6` / Q1):** Vùng quản lý riêng của từng ứng dụng là hậu duệ nghiêm ngặt bên trong `~/Library/Application Support/WinNest/Apps/`. Mọi vùng dùng chung của WinNest bị loại trừ cứng theo `INV-03`: `Runtimes/`, `Prefixes/`, `Downloads/`, `Logs/`, `Backups/`, `library.json`, `state.json`, `download-config.json` và chính thư mục gốc `Apps/`.

---

## 4. REQ-to-Component Mapping

| REQ / NFR / INV | Component chính | Kiểm chứng (`swift test` trừ khi ghi khác) |
| :--- | :--- | :--- |
| REQ-001, 002, NFR-01 | `PrepareDeleteTargetUseCase`, `SafeDisplayPathFormatter`, `DeleteConfirmationView` | Mở hộp thoại ≤ 150 ms, mặc định `removeFromListOnly`, ẩn username, không gọi đệ quy tính dung lượng; khi chọn `deleteAppData` hiện dòng nhắc đóng ứng dụng hoàn toàn (AC-01, Q4) |
| REQ-003, 004, INV-02..04 | `DeleteSafetyPolicy`, `DeletePathCollisionChecker`, `LocalPathSafetyInspector` | Bật `deleteAppData` khi đủ điều kiện; vô hiệu khi ngoài `Apps/`, `NotFoundOnDisk`, `Inaccessible`, symlink, vùng `INV-03`, trùng/lồng `realpath`+inode hoặc fallback chuỗi bảo thủ Q3 (AC-02, AC-03, AC-08) |
| REQ-005, INV-01 | `DeleteFlowController`, `DeleteConfirmationView` | Huỷ/đóng ở `Confirming` → `Idle`, 0 gọi store/trash (AC-04) |
| REQ-006 | `DeleteFlowController`, `DeleteAppViewModel` | Khi `Deleting`, khoá mọi khởi phát xoá mới toàn danh sách (AC-05) |
| REQ-007, NFR-01, NFR-03 | `ExecuteDeleteAppUseCase`, `JSONDeleteAppLibraryAdapter` | Kiểm lại đang chạy + `DATA-01`, đọc mới nhất từ đĩa, lọc `id` (idempotent nếu đã mất), ghi nguyên tử ≤ 500 ms (200 mục), đĩa nguyên vẹn, còn 0 mục → `Empty` (AC-06) |
| REQ-008, INV-02, 05, 06, W-01 | `ExecuteDeleteAppUseCase`, `LocalPathSafetyInspector`, `MacOSTrashService` | Kiểm lại + từ chối symlink trên cùng `verifiedURL`, Thùng rác bất đồng bộ 30s bảo toàn đích symlink ngoài 100%, xác minh kép `resultingItemURL != nil` + `lstat ENOENT`, mới read-modify-write danh sách (AC-07, AC-08) |
| REQ-009, INV-01 | `PrepareDeleteTargetUseCase`, `ExecuteDeleteAppUseCase`, `InMemoryRunningAppRegistry` | Đang chạy lúc mở hoặc lúc kiểm lại → `Blocked`, 0 thay đổi (AC-09) |
| REQ-010, INV-01, 07 | `ExecuteDeleteAppUseCase`, `JSONDeleteAppLibraryAdapter` | Tệp danh sách > 5 MiB / `schemaVersion > 1` / symlink `O_NOFOLLOW` / I/O / hỏng → `Blocked`, 0 thay đổi, không ghi đè tệp gốc (AC-10) |
| REQ-011, INV-01 | `ExecuteDeleteAppUseCase`, `LocalPathSafetyInspector` | TOCTOU trước `deleteAppData` (mất bản ghi, `NotFoundOnDisk`, `Inaccessible`, tráo symlink/mất `INV-02`–`04`) → `Blocked`, 0 thay đổi, làm mới mục/danh sách (AC-11) |
| REQ-012, INV-01, 06, W-01 | `ExecuteDeleteAppUseCase`, `MacOSTrashService` | Lỗi Thùng rác ≤ 30s hoặc `lstat` gốc vẫn tồn tại / `resultingItemURL == nil` → `Blocked`, không xoá vĩnh viễn, đĩa & danh sách nguyên vẹn (AC-12) |
| REQ-013..015, NFR-02, W-02 | `MacOSTrashService`, `DeleteFlowController`, `DeleteAppViewModel` | Quá 30s → `Failed(unknown)`, thêm `appId` vào `pendingTimedOutTrashIds` (nếu OS treo vĩnh viễn giữ khoá hết phiên hiện tại), giữ bản ghi; Đóng → `Idle` vẫn khoá mục đó (mục khác xoá bình thường, AC-18); xong muộn → gỡ khoá, không tự gỡ bản ghi, đổi `NotFoundOnDisk` nếu OK hoặc làm mới đĩa nếu lỗi (AC-13, AC-18) |
| REQ-016..018, 020, W-03 | `ExecuteDeleteAppUseCase`, `RetryRemoveFromListUseCase`, `DeleteFlowController` | Thùng rác + xác minh OK nhưng ghi danh sách lỗi → `Failed(trashed)`; "Thử gỡ lại" chạy `Deleting(retryListOnly)` không động đĩa (idempotent nếu `id` đã mất; lỗi/`DATA-01` → quay lại `Failed(trashed)`); Đóng → `Idle` + làm mới mục thành `NotFoundOnDisk` (AC-14) |
| REQ-019 | `ExecuteDeleteAppUseCase`, `JSONDeleteAppLibraryAdapter` | Lỗi ghi ở `removeFromListOnly` → `Failed(notModified)`, tệp danh sách cũ nguyên vẹn (AC-15) |
| REQ-021, 022 | `DeleteAppError`, `SafeDisplayPathFormatter`, SwiftUI Views | Không "Wine"/logo, không stack trace, không `/Users/<name>` hay PII trong mọi text/log WinNest kể cả dòng nhắc Q4 (AC-16) |
| NFR-04 | `JSONDeleteAppLibraryAdapter`, `MacOSTrashService` | Crash giữa `Deleting` không hỏng `library.json` (tệp tạm + replace nguyên tử), không để rác mồ côi ẩn; khôi phục từ Thùng rác không tự tái tạo bản ghi (AC-17) |

---

## 5. Data Flow

1. **Chuẩn bị & mở hộp thoại xác nhận (`REQ-001`–`005`, `009`, `014`, `021`, `022`, `NFR-01`):**
   `AppListRowView` (người dùng chọn Xoá 1 mục) → `DeleteAppViewModel` → `DeleteFlowController` (từ chối nếu đang `Deleting` theo `REQ-006`; bỏ qua nếu `appId ∈ pendingTimedOutTrashIds` theo `REQ-014`) → `PrepareDeleteTargetUseCase` → `RunningAppStatusPort` (đang chạy → `Blocked`, `REQ-009`) → `PathSafetyInspectorPort` (`INV-02`/`03`, lấy `realpath`+inode cho mục và các bản ghi hiện có) → `DeletePathCollisionChecker` (`INV-04`, Q3) → `DeleteSafetyPolicy` → trả `Confirming(target, mode: .removeFromListOnly)` hiển thị trên `DeleteConfirmationView` (mô tả ẩn PII từ `SafeDisplayPathFormatter`, 0 tính dung lượng đệ quy; khi người dùng chuyển sang `deleteAppData` hiện thêm dòng nhắc đóng ứng dụng hoàn toàn theo Q4). Huỷ/Đóng → `Idle` (`REQ-005`).
2. **Thực thi `removeFromListOnly` (`REQ-006`, `007`, `009`, `010`, `019`, `NFR-01`, `NFR-03`):**
   `DeleteConfirmationView` (Xác nhận) → `DeleteFlowController` (`Deleting(target, .removeFromListOnly)`) → `ExecuteDeleteAppUseCase` → `RunningAppStatusPort` (đang chạy → `Blocked`) → `DeleteAppLibraryPort.readValidatedDocument()` (`DATA-01` guard lỗi → `Blocked`, `INV-07`) → lọc `id` (nếu không còn `id` thì đồng bộ danh sách không lỗi) → `DeleteAppLibraryPort.writeAtomic(updatedDoc)` (lỗi ghi → `Failed(.listWriteFailed, .notModified)`, `REQ-019`) → `Completed` → đồng bộ UI (`Empty` nếu 0 mục) → `Idle`.
3. **Thực thi `deleteAppData` (`REQ-006`, `008`–`013`, `016`, `INV-02`–`07`, `W-01`, `NFR-02`, `NFR-03`):**
   `DeleteConfirmationView` (Xác nhận `deleteAppData`) → `DeleteFlowController` (`Deleting(target, .deleteAppData)`) → `ExecuteDeleteAppUseCase`:
   - Kiểm tra lại: `RunningAppStatusPort` (`REQ-009`) → `DeleteAppLibraryPort.readValidatedDocument()` (`REQ-010`, xác nhận `id` còn trong danh sách theo `REQ-011`) → `DeleteDiskAvailabilityPort` (`Available`) → `PathSafetyInspectorPort.verifyForTrash()` + `DeletePathCollisionChecker` (mọi sai lệch hoặc đích là symlink → `Blocked` + làm mới mục/danh sách, `REQ-011`).
   - Gọi `TrashServicePort.moveToTrash(verifiedURL, timeout: 30s)` (cùng `verifiedURL`, kiểm `lstat` từ chối `S_IFLNK` lần cuối, chạy bất đồng bộ trên utility queue, xác minh kép `W-01`: `resultingItemURL != nil && lstat == ENOENT`): lỗi hoặc xác minh sai → `Blocked` (`REQ-012`); quá 30s → thêm `appId` vào `pendingTimedOutTrashIds`, chuyển `Failed(.trashTimedOut, .unknown)` (`REQ-013`).
   - Sau khi Thùng rác + xác minh `W-01` đạt: đọc lại `library.json` mới nhất từ đĩa (`NFR-03`), lọc `id`, `writeAtomic(updatedDoc)` (lỗi ghi hoặc vừa bị chặn `DATA-01` → `Failed(.listWriteAfterTrashFailed, .trashed)`, `REQ-016`) → `Completed` (`Empty` nếu 0 mục) → `Idle`.
4. **Hoàn tất muộn tác vụ Thùng rác quá hạn (`REQ-014`, `015`, `W-02`, `AC-18`):**
   Khi tác vụ nền của `MacOSTrashService` kết thúc → chạy kiểm chứng `W-01` → gửi `(appId, lateOutcome)` vào `DeleteFlowController.handleLateTrashCompletion` → gỡ `appId` khỏi `pendingTimedOutTrashIds` mà không đổi `flowState` hiện hành của mục khác → phát yêu cầu làm mới riêng mục `appId` (nếu thành công → cập nhật hiển thị `NotFoundOnDisk`, không tự gỡ bản ghi; nếu thất bại → gọi `DeleteDiskAvailabilityPort` cập nhật thực tế đĩa).
5. **Xử lý `Failed(diskOutcome: trashed)` (`REQ-017`, `018`, `020`, `W-03`):**
   - Bấm "Thử gỡ lại khỏi danh sách" → `DeleteFlowController` (`Deleting(target, .retryListOnly)`) → `RetryRemoveFromListUseCase` → `DeleteAppLibraryPort.readValidatedDocument()` (`DATA-01` guard lỗi → quay lại `Failed(trashed)`, `W-03`) → lọc `id` (idempotent nếu đã mất) → `writeAtomic` (lỗi → quay lại `Failed(trashed)`, `REQ-020`; OK → `Completed` → `Idle`).
   - Bấm Đóng → `DeleteFlowController` về `Idle` + cập nhật trạng thái hiển thị mục đó thành `NotFoundOnDisk` (`REQ-018`).

---

## 6. State-change classification & Shared-contract impact

| Luồng | Category | Checkpoint yêu cầu |
| :--- | :--- | :--- |
| Chuẩn bị xác nhận (`PrepareDeleteTargetUseCase`), kiểm tra đường dẫn/inode, kiểm trạng thái chạy | `none` (read-only) | Post-code review chuẩn |
| Gỡ bản ghi trong `library.json` (`removeFromListOnly`, bước cuối `deleteAppData`, `retryListOnly`) | `persistence schema / business-data mutation` (cục bộ) | Kế thừa schema `library.json` v1 đã duyệt ở D1; integration test đối chiếu `DATA-01` đồng nhất D1; post-code review bắt buộc |
| Chuyển thư mục ứng dụng trong `Apps/` vào Thùng rác macOS (`MacOSTrashService`) | `external / high-risk side effect` (filesystem cục bộ, khôi phục qua Thùng rác) | Integration test trên thư mục tạm (`INV-02`–`06`, symlink trỏ ra ngoài nguyên vẹn 100%, `W-01`); **kiểm thử tay T009 chỉ chạy trên thư mục tạm và dữ liệu giả (tuyệt đối không chạy trên dữ liệu thật của người dùng) và bắt buộc có Human checkpoint trước khi chạy** |

- **Shared-contract impact:**
  1. **`library.json` & `AppEntry` (với D1 `app-list`):** Compatible (read-modify-write đúng `schemaVersion == 1`, không thêm/đổi trường `AppEntry`, không sửa hành vi đọc/upsert của D1; có integration test đối chiếu `DATA-01` đồng nhất D1; nợ kỹ thuật tách adapter sẽ gộp chung khi mở `/sdd-update` cho D1). Owner đồng bộ: **Người 3 (`hyy04`)** qua `/sdd-sync --feature=delete-app`.
  2. **Đường dẫn vùng quản lý `~/Library/Application Support/WinNest/Apps/` (`Q6` / Q1, với D3/D4 tương lai):** `pending decision` (đã chốt cho D5 ở Q1 mục 11; khi Người 2 chốt `.wapp`/D3/D4 sẽ đồng bộ vào `.sdd/shared_context.md`). Owner đồng bộ: **Người 3 (`hyy04`)** qua `/sdd-sync`.
  3. **`RunningAppStatusPort` (với `wine-run-exe` / D2 tương lai):** `pending decision` (định nghĩa port tối thiểu `(appId, bundlePath) -> Bool` trong D5, compatibility mở rộng không phá vỡ khi nối D2). Owner đồng bộ: **Người 3 (`hyy04`)** khi D2 có `PLAN.md`.

---

## 7. Xử lý các điểm từ Lint & Context (`Q6`, `W-01`..`W-03`)

| Mã | Quyết định kỹ thuật áp dụng trong PLAN | Component |
| :--- | :--- | :--- |
| Q6 / Q1 | Chốt vùng quản lý là `~/Library/Application Support/WinNest/Apps/` (tách biệt hoàn toàn vùng `embed-wine` và `app-list`, loại trừ cứng mọi vùng `INV-03` và chính gốc `Apps/`). | `LocalPathSafetyInspector`, `DeleteSafetyPolicy`, `DeleteAppAssembly` |
| W-01 | Xác minh sau Thùng rác yêu cầu **cả hai** tín hiệu: `FileManager.trashItem` không throw với `resultingItemURL != nil` **và** `lstat(verifiedPath)` trả `-1` (`errno == ENOENT`). | `MacOSTrashService`, `ExecuteDeleteAppUseCase` |
| W-02 | Tách `pendingTimedOutTrashIds: Set<String>` khỏi `DeleteFlowState` trong `DeleteFlowController` để hoàn tất muộn của mục A không làm gián đoạn `Confirming`/`Deleting` của mục B (`AC-18`). | `DeleteFlowController`, `DeleteAppViewModel` |
| W-03 | `RetryRemoveFromListUseCase` xử lý `id` đã biến mất một cách idempotent (`Completed`), còn lỗi `DATA-01` hoặc lỗi ghi quay lại `Failed(diskOutcome: .trashed)` để giữ cả nút "Thử gỡ lại" lẫn nút Đóng. | `RetryRemoveFromListUseCase`, `DeleteFlowController` |

---

## 8. Consistency Map

| REQ / NFR / INV | Component | Task dự kiến | Exact approved command | Trace / test evidence | `/sdd-sync` | Post-code review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-002..004, 021, 022, INV-02..04 | `DeleteModels`, `DeletePathCollisionChecker`, `DeleteSafetyPolicy`, `DeleteAppError`, `SafeDisplayPathFormatter` | T001 (Domain + Shared) | `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift` | Unit test `WinNestDomainTests`: `INV-02`–`04` (inode/realpath/case-folding Q3), `AC-03`, `AC-16` | Không | Có |
| REQ-001..004, 009, 014, NFR-01 | `DeleteAppPorts`, `PrepareDeleteTargetUseCase` | T002 (Ports + Prepare) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `AC-01`–`03`, `AC-09`, 0 đệ quy ≤ 150 ms | Không | Có |
| REQ-007, 009, 010, 019, NFR-01, NFR-03 | `ExecuteDeleteAppUseCase` (nhánh `removeFromListOnly`) | T003a (`removeFromListOnly` + RMW + benchmark 200 mục) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `AC-06`, `AC-09`, `AC-10`, `AC-15`, benchmark 200 mục ≤ 500 ms | Không | Có |
| REQ-008..013, 016, INV-02..07, NFR-02, 03, W-01 | `ExecuteDeleteAppUseCase` (nhánh `deleteAppData`) | T003b (`deleteAppData` + re-check `INV-02`–`04` + Trash 30s + `W-01` + `Failed(trashed)`) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `AC-07`–`14`, TOCTOU, xác minh kép `W-01` | Không | Có |
| REQ-005, 006, 014, 015, 017, 018, 020, W-02, W-03 | `RetryRemoveFromListUseCase`, `DeleteFlowController` | T004 (Retry + State Machine + Late Timeout) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `AC-04`, `05`, `13`, `14`, `18` (A quá hạn không cản B) | Không | Có |
| INV-02..05, REQ-004, 008, 011 | `LocalPathSafetyInspector` | T005 (Infra Path/Inode/Symlink) | 3 lệnh swift | `WinNestInfrastructureTests`: symlink đích, symlink trung gian, hard link, `INV-03`, gốc `Apps/` | Không | Có |
| REQ-008, 012..015, INV-05, 06, NFR-02, W-01 | `MacOSTrashService` | T006 (Infra Trash + 30s Timeout + `W-01`) | 3 lệnh swift | `WinNestInfrastructureTests`: symlink bên trong không hỏng đích ngoài 100%, `W-01`, timeout 30s + late callback | Không | Có |
| REQ-007..010, 016..020, INV-07, NFR-03, 04 | `JSONDeleteAppLibraryAdapter`, `InMemoryRunningAppRegistry` | T007 (Infra Library RMW + đối chiếu `DATA-01` D1 + Running Registry) | 3 lệnh swift | `WinNestInfrastructureTests`: bộ ca đối chiếu `DATA-01` đồng nhất `JSONAppLibraryStore` (> 5 MiB, `schemaVersion > 1`, symlink `O_NOFOLLOW`, tệp hỏng, ghi nguyên tử cùng volume), crash-safe | Không | Có |
| REQ-001..022, NFR-01..04, Q4 | `DeleteAppViewModel`, `DeleteConfirmationView`, `DeleteOutcomeAlert`, `DeleteAppAssembly` | T008 (Interface + Assembly — cân nhắc tách `ViewModel` khỏi Views/Assembly ở `/sdd-tasks`) + T009 (Kiểm thử tay macOS trên thư mục tạm/dữ liệu giả sau Human checkpoint) | 3 lệnh swift (T008); checklist kiểm thử tay macOS trên thư mục tạm/dữ liệu giả (T009) | Build/lint sạch + báo cáo thử tay macOS trên dữ liệu giả (`AC-01`–`18`, dòng nhắc Q4, đo lại `NFR-01`/`02`) | Có | Có |

---

## 9. Dependencies & Sizing Signal

- **Phụ thuộc bên ngoài feature:** (1) `embed-wine/T001` hoàn tất khung `Package.swift` + 6 target SPM + Human duyệt lại `.sdd/architecture-profile.md` (`ENG-03` RFC-002); (2) Các thành phần lõi của D1 (`app-list` T001, T002, T005, T006) có mặt để D5 tái sử dụng `AppEntry`, `AppLibraryDocument`, `AppLibraryCodec`, `AppDiskProbePort` và đối chiếu integration test `DATA-01` với `JSONAppLibraryStore`. (`AGENTS.md` v2.1.0 theo A-01 đã hoàn tất).
- **Thứ tự nội bộ:** `T001` → `T002` → `T003a`, `T003b`, `T004` (song song được sau `T002`) → `T005`, `T006`, `T007` (song song được sau `T002`) → `T008` (Interface + Assembly) → `T009` (kiểm thử tay trên macOS chỉ dùng thư mục tạm/dữ liệu giả sau Human checkpoint).
- **Sizing signal cho `/sdd-tasks`:** Đã chủ động tách `T003` thành **T003a** (`removeFromListOnly` + read-modify-write + benchmark 200 mục) và **T003b** (`deleteAppData` + kiểm tra lại `INV-02`–`INV-04` + Thùng rác 30s + xác minh kép `W-01` + phục hồi `Failed(trashed)`), đồng thời tách 3 adapter Infra (`T005`, `T006`, `T007`). Khi sang `/sdd-tasks`, tiếp tục cân nhắc tách **T008** (`DeleteAppViewModel` tách khỏi `DeleteConfirmationView`/`DeleteOutcomeAlert` + `DeleteAppAssembly`) để giữ mọi task **≤ 3,5 giờ**.

---

## 10. Risks & Mitigations

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| **Xoá nhầm ngoài vùng quản lý qua symlink / hard link / APFS firmlink / kernel TOCTOU (`DATA-01`, `INV-02`–`05`):** Kẻ tấn công hoặc tiến trình ngoài đổi đường dẫn ngay trước Thùng rác. | Cao | Walk `lstat` từng thành phần từ `Apps/`, so sánh `(st_dev, st_ino)` + `realpath`, truyền duy nhất `verifiedURL` và `lstat` lần cuối từ chối `S_IFLNK` ngay trước `trashItem`; integration test xác minh đích symlink ngoài nguyên vẹn 100%; ghi nhận giới hạn kernel-level race POSIX ngoài user-space. |
| **Tác vụ Thùng rác treo > 30s hoặc treo vĩnh viễn ở mức OS (`NFR-02`, `W-02`):** Syscall OS không huỷ được ở user-space, nguy cơ race nếu xoá lại hoặc ngắt luồng mục khác. | Cao | Guarded continuation + timer 30s trên utility queue; tách `pendingTimedOutTrashIds` theo `appId` khỏi `DeleteFlowState`; chấp nhận giữ khoá nền cho mục treo vĩnh viễn đến hết phiên WinNest hiện tại (mở lại WinNest kiểm tra thực tế đĩa theo `SPEC.md` mục 1); test đồng thời mục A quá hạn + xoá mục B (`AC-18`). |
| **Lệch rào `DATA-01` giữa D1/D5 hoặc mất đồng bộ đĩa–danh sách (`INV-06`, `INV-07`, `NFR-04`):** Tách adapter có nguy cơ trôi hành vi hoặc Thùng rác trả thành công giả. | Cao | Integration test T007 đối chiếu cùng bộ ca `DATA-01` giữa `JSONDeleteAppLibraryAdapter` và `JSONAppLibraryStore` (> 5 MiB, `schemaVersion > 1`, `O_NOFOLLOW`, tệp hỏng, ghi nguyên tử cùng volume); gộp chung khi mở `/sdd-update` D1; xác minh kép `W-01` trước khi ghi danh sách. |
| **Phiên chạy từ lần mở trước (`wine-run-exe` `REQ-010`, Q4) & mở 2 cửa sổ đồng thời (`NFR-03`):** Tiến trình cũ không bị chặn hoặc ghi đè `last-write-wins`. | Trung bình | Luôn read-modify-write từ đĩa, xử lý idempotent khi `id` đã biến mất; trên `DeleteConfirmationView` khi chọn `deleteAppData` hiện dòng nhắc nhẹ *"Hãy chắc chắn ứng dụng đã đóng hoàn toàn trước khi xoá dữ liệu"* (không lộ "Wine"/PII); khoá tệp liên tiến trình toàn cục chuyển sang đợt tích hợp D1+D3+D4+D5. |
| **Chặn quá bảo thủ trên volume case-sensitive (Q3) & rủi ro kiểm thử tay xoá nhầm dữ liệu thật (T009):** | Trung bình | Q3 là đánh đổi có chủ đích ưu tiên `DATA-01` (vẫn cho `removeFromListOnly`). T009 bắt buộc chỉ chạy trên thư mục tạm và dữ liệu giả, tuyệt đối cấm chạy trên dữ liệu thật của người dùng, và bắt buộc có Human checkpoint trước khi chạy. |
| **Rò rỉ PII / tên "Wine", lệch `NFR-01` trên máy thật & rollback (`SEC-01`, `REQ-021`, `022`):** | Thấp | Toàn bộ thông báo đi qua `DeleteAppError` tĩnh + `SafeDisplayPathFormatter` (test không chứa `NSHomeDirectory()` hay "Wine"); đo lại `NFR-01`/`02` trên dữ liệu giả ở T009; code D5 tách hoàn toàn trong `DeleteApp/` nên rollback không ảnh hưởng D1 hay `embed-wine`. |

---

## 11. Questions for Human reviewer

Human (`hyy04`) đã chốt Q1–Q4 ngày 2026-12-05. Không còn câu hỏi mở chặn `PLAN.md`:

| # | Quyết định đã chốt | Đánh đổi / Nợ kỹ thuật / Nơi áp dụng |
| :--- | :--- | :--- |
| Q1 | Chốt `~/Library/Application Support/WinNest/Apps/` làm `managedAppsRoot` (`Q6` từ `CONTEXT.md`), tách biệt hoàn toàn với `Runtimes/`, `Prefixes/`, `Downloads/`, `Logs/`, `Backups/`, `library.json`, `state.json`, `download-config.json` và chính gốc `Apps/`. | `pending decision` mức cross-feature để Người 3 (`hyy04`) đồng bộ vào `.sdd/shared_context.md` khi Người 2 chốt D3/D4. Áp dụng: `LocalPathSafetyInspector`, `DeleteSafetyPolicy`, `DeleteAppAssembly`. |
| Q2 | Chọn phương án (A): tách `DeleteAppLibraryPort` / `JSONDeleteAppLibraryAdapter` riêng trong `DeleteApp/` (tái sử dụng `AppEntry` + `AppLibraryCodec` của D1) thay vì sửa artifact D1 đã khoá. | **Nợ kỹ thuật có kiểm soát:** giữ hai adapter riêng để không chạm D1 đã khoá; bắt buộc integration test T007 đối chiếu `DATA-01` đồng nhất với `JSONAppLibraryStore` (> 5 MiB, `schemaVersion > 1`, `O_NOFOLLOW`, tệp hỏng, ghi nguyên tử cùng volume) và **gộp chung khi mở `/sdd-update` cho D1**. |
| Q3 | Khi đích tồn tại dùng `(st_dev, st_ino)` + `realpath` + thuộc tính case-sensitivity của volume; khi fallback chuỗi cho mục `Inaccessible`/`NotFoundOnDisk`, dùng so sánh bảo thủ **không phân biệt hoa/thường**. | **Đánh đổi có chủ đích (`DATA-01`):** trên volume case-sensitive, nếu mục còn truy cập được trùng tên khác hoa/thường với một mục không resolve được thì chấp nhận chặn `deleteAppData` của mục còn truy cập được (ưu tiên an toàn hơn tiện lợi; vẫn cho `removeFromListOnly`). Áp dụng: `DeletePathCollisionChecker`. |
| Q4 | Định nghĩa `RunningAppStatusPort` + `InMemoryRunningAppRegistry` trong `DeleteApp/` theo giới hạn phiên lần mở hiện tại (`wine-run-exe` `REQ-010`), sẵn sàng nối D2 sau này. | **Biện pháp giảm thiểu bổ sung:** trên `DeleteConfirmationView` khi chọn `deleteAppData`, hiển thị thêm dòng nhắc nhẹ *"Hãy chắc chắn ứng dụng đã đóng hoàn toàn trước khi xoá dữ liệu"* (không lộ "Wine"/PII). Owner đồng bộ khi D2 có `PLAN.md`: Người 3 (`hyy04`). |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/delete-app/PLAN.md` v1.0.0 (`DRAFT`, cập nhật chốt Q1–Q4 và 6 bổ sung review kỹ thuật) cho `SPEC.md` v1.0.0 (`APPROVED & LOCKED`, 22 REQ, 4 NFR, 7 Safety Invariants, 18 AC), `Depth: FORMAL`, `Risk posture: high`
- Recommendation: Người 3 (`hyy04`) phê duyệt `.sdd/features/delete-app/PLAN.md` v1.0.0 bằng `/sdd-review --feature=delete-app --artifact=plan --status=APPROVED ...` để mở khoá chuyển sang `/sdd-tasks --feature=delete-app`.
- Evidence: `.sdd/features/delete-app/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-05T10:08:04+07:00`); `.sdd/features/delete-app/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-delete-app.md` (`PASS & APPROVED`, `W-01`–`W-03`); chỉ đạo chốt Q1–Q4 và 6 bổ sung kỹ thuật ngày 2026-12-05; `.sdd/features/app-list/PLAN.md` v1.0.0 (`APPROVED`); `.sdd/features/embed-wine/PLAN.md` v1.0.0 (`APPROVED`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.1.0.
- Risks and assumptions: 6 nhóm rủi ro & biện pháp giảm thiểu ở mục 10 (gồm chấp nhận giữ khoá `pendingTimedOutTrashIds` đến hết phiên khi OS treo vĩnh viễn, nợ kỹ thuật có kiểm soát Q2 kèm integration test đối chiếu `DATA-01` với D1, đánh đổi bảo thủ Q3, dòng nhắc đóng app Q4, và ràng buộc T009 chỉ chạy trên thư mục tạm/dữ liệu giả sau Human checkpoint); thực thi code vẫn phụ thuộc `embed-wine/T001` (SPM + duyệt lại Architecture Profile) và thành phần lõi D1 (`app-list`).
- Alternatives considered: (1) Sửa trực tiếp `AppLibraryStorePort` của D1 ngay bây giờ — bị loại ở Q2 để không mở `/sdd-update` D1 ngoài nhu cầu, ghi nhận nợ kỹ thuật gộp chung sau; (2) Gộp toàn bộ `ExecuteDeleteAppUseCase` vào một task `T003` — đã tách `T003a`/`T003b` để giảm rủi ro và giữ task ≤ 3,5 giờ; (3) Đặt state machine và `pendingTimedOutTrashIds` trong `WinNestInterface` — đặt `DeleteFlowController` trong `WinNestUsecase` để unit-test 100% qua `swift test`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/delete-app/PLAN.md` v1.0.0 qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet PLAN.md v1.0.0 muc FORMAL cho delete-app (D5): dong y Q1 (Apps/, pending decision voi D3/D4), Q2 (adapter rieng + test doi chieu DATA-01 va ghi no ky thuat gop sau), Q3 (so sanh bao thu case-insensitive uu tien an toan), Q4 (RunningAppStatusPort + dong nhac dong ung dung khi deleteAppData); da tach T003a/T003b va khoa quy tac thu tay chi tren thu muc tam
- Reviewer: hyy04
- Reviewed at: 2026-12-05T10:22:23+07:00
- Follow-up: /sdd-tasks --feature=delete-app
