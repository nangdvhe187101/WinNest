# TASKS — delete-app

# Version: 1.0.0
# Status: DRAFT
# Plan: `.sdd/features/delete-app/PLAN.md` v1.0.0 APPROVED (`hyy04`, `2026-12-05T10:22:23+07:00`)
# Spec: `.sdd/features/delete-app/SPEC.md` v1.0.0 APPROVED & LOCKED (`hyy04`, `2026-12-05T10:08:04+07:00`)
# Feature: delete-app
# Owner: Người 3 (hyy04)
# Depth: FORMAL · Risk posture: high
# Ngày tạo: 2026-12-05

---

## 1. Quy ước chung

- **Exact approved verification commands** (`.sdd/architecture-profile.md` v2.0.0 mục 3.1, `APPROVED`): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. Gọi tắt là **"3 lệnh swift"**; chạy đủ cả 3 lệnh theo đúng thứ tự trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify).
- **Không dùng ngoại lệ khởi tạo `ENG-03`:** Theo `CONSTITUTION.md` v2.1.0 `ENG-03` (RFC-002), ngoại lệ khởi tạo chỉ áp dụng đúng một lần cho `embed-wine/T001`. Mọi task code của `delete-app` đều `blockedBy` mốc `embed-wine/T001` hoàn tất, Human duyệt lại `.sdd/architecture-profile.md` và các thành phần lõi của D1 (`app-list`).
- **Ownership & vận hành (`Project Ownership: team`, `Agent Execution: direct`):** Người 3 (`hyy04`) là Feature Owner chịu trách nhiệm trọn bộ các task `delete-app` (`T001`–`T009`); 3 lệnh swift và kiểm thử tay thực hiện trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify).
- **Traceability (`ENG-01`):** Mọi business method trong `WinNestUsecase` phải gắn `/// @ears .sdd/features/delete-app/SPEC.md#REQ-XXX`.
- **Ranh giới file & kích thước code:** Toàn bộ file đặt dưới thư mục con `DeleteApp/` và `DeleteAppAssembly.swift` (không chạm file của `embed-wine` hay artifact đã khoá của `app-list`); mỗi source file ≤ 200 dòng, function/method ≤ 50 dòng (`.sdd/constraints/global.md` §3). Không thêm test target mới ngoài 3 test target trong profile mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`).
- **High-risk review route (`DATA-01`, `Depth: FORMAL`, `Risk posture: high`):** `Human Final Review` bắt buộc qua `/sdd-review`; post-code review bắt buộc tại `.sdd/reviews/post-code-delete-app-<delivery>.md` cho mọi delivery thay đổi `Sources/` hoặc `Tests/`; **bắt buộc có Human checkpoint trước khi chạy kiểm thử tay T009 và chỉ chạy trên thư mục tạm/dữ liệu giả (tuyệt đối không chạy trên dữ liệu thật của người dùng)**.
- **Shared contract:** Không task code nào tự sửa `.sdd/shared_context.md`; các điểm `pending decision` (`Apps/` cho D3/D4, `RunningAppStatusPort` cho D2) do Người 3 (`hyy04`) đồng bộ qua `/sdd-sync` khi các feature liên quan chốt thiết kế.

---

## 2. Điều kiện tiên quyết trước khi chạy `/add-execute` (External Blockers)

1. `AGENTS.md` v2.1.0 đã mở 5 path Swift theo A-01 *(đã hoàn tất ngày 2026-12-05)*.
2. `embed-wine/T001` hoàn tất tạo `Package.swift`, 6 target SPM và 3 test target theo `.sdd/architecture-profile.md` mục 2.1, và Human đã duyệt lại `.sdd/architecture-profile.md` với evidence chạy thật trong repository.
3. Các thành phần lõi của D1 (`app-list`) sẵn sàng: `T001` (`AppEntry`, `AppLibraryDocument`, `AppAvailability`), `T002` (`AppLibraryCodec`), `T006` (`JSONAppLibraryStore` để đối chiếu integration test `DATA-01` ở `T007`), `T007` (`AppDiskProbePort`) và `T008` (`AppListViewModel` để gắn kết ở `T008a`).
4. `.sdd/features/delete-app/TASKS.md` này đạt `Human Final Review: APPROVED`.

---

## 3. Tasks

### T001 — Mô hình Domain, Luật an toàn (`INV-01`–`INV-07`), Kiểm trùng/lồng (`INV-04`) và Lỗi/Đường dẫn an toàn
- Intent reference: Intent Packet WHAT/DoD; `SPEC.md` mục 5; `REQ-002`, `REQ-003`, `REQ-004`, `REQ-021`, `REQ-022`, `INV-01`–`INV-07`; `PLAN.md` Q1, Q3.
- Input and expected outcome: Khung SPM + `app-list/T001` sẵn sàng → tạo `DeleteModels.swift` (`DeleteTarget`, `DeleteMode` mặc định `removeFromListOnly`, `StorageScope`, `DiskOutcome`, `DeleteFlowState`, `DeleteBlockedReason`), `DeletePathCollisionChecker.swift` (`FileIdentity` `(deviceId, inodeNumber)`, `PathDescriptor`, luật thuần `INV-04`: so sánh inode + `realpath` kèm case-sensitivity volume khi tồn tại; fallback chuẩn hóa chuỗi `..`/`/` bảo thủ không phân biệt hoa/thường theo Q3 khi không resolve được), `DeleteSafetyPolicy.swift` (quyết định bật/tắt `deleteAppData`, loại trừ cứng mọi vùng dùng chung `INV-03` và gốc `Apps/`), `DeleteAppError.swift` (thông điệp tĩnh không chứa "Wine"/logo/stack trace/PII) và `SafeDisplayPathFormatter.swift` (ẩn `/Users/<username>` thành `~/...` và mask PII log); unit test đạt `AC-02`, `AC-03`, `AC-08` (phần policy/vùng loại trừ), `AC-16`.
- Layer and file boundary: `Sources/WinNestDomain/DeleteApp/DeleteModels.swift`, `Sources/WinNestDomain/DeleteApp/DeletePathCollisionChecker.swift`, `Sources/WinNestDomain/DeleteApp/DeleteSafetyPolicy.swift`, `Sources/WinNestShared/DeleteApp/DeleteAppError.swift`, `Sources/WinNestShared/DeleteApp/SafeDisplayPathFormatter.swift`, `Tests/WinNestDomainTests/DeleteApp/DeletePathCollisionCheckerTests.swift`, `Tests/WinNestDomainTests/DeleteApp/DeleteSafetyPolicyTests.swift`, `Tests/WinNestDomainTests/DeleteApp/DeleteAppErrorFormatterTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: điều kiện mục 2 (`embed-wine/T001` + re-approval Architecture Profile + `app-list/T001`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`).
- Scope category: none (pure domain rules & safe error/path formatting).
- Human checkpoint: required; xác nhận luật `INV-02`–`INV-04`, đánh đổi bảo thủ Q3 và không lộ "Wine"/PII trong post-code review.
- Shared contract and sync-back: none (tái sử dụng `AppEntry`/`AppAvailability` read-only của D1); `/sdd-trace` N/A (Domain/Shared).
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: FORMAL`, `Risk posture: high`, `DATA-01`).
- Post-code review: required (thay đổi `Sources/`, `Tests/`).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T002 — Ports, Fake Ports và `PrepareDeleteTargetUseCase`
- Intent reference: `REQ-001`, `REQ-002`, `REQ-003`, `REQ-004`, `REQ-009`, `REQ-014`, `NFR-01`; `PLAN.md` mục 3, 5 (luồng 1), Q4.
- Input and expected outcome: Tạo `DeleteAppPorts.swift` (`DeleteAppLibraryPort`, `PathSafetyInspectorPort`, `TrashServicePort`, `RunningAppStatusPort`, `DeleteClockPort`, `DeleteDiskAvailabilityPort`), `PrepareDeleteTargetUseCase.swift` gắn `/// @ears` (kiểm tra khoá nền `REQ-014`, trạng thái chạy `REQ-009` → `Blocked`, gọi `PathSafetyInspectorPort` + `DeletePathCollisionChecker` + `DeleteSafetyPolicy`, tạo mô tả phạm vi ẩn PII qua `SafeDisplayPathFormatter`, tuyệt đối không gọi tính dung lượng đệ quy để đạt ≤ 150 ms theo `NFR-01`), bộ port giả `DeleteAppFakes.swift` và unit test đạt `AC-01`, `AC-02`, `AC-03`, `AC-09`.
- Layer and file boundary: `Sources/WinNestUsecase/DeleteApp/DeleteAppPorts.swift`, `Sources/WinNestUsecase/DeleteApp/PrepareDeleteTargetUseCase.swift`, `Tests/WinNestUsecaseTests/DeleteApp/DeleteAppFakes.swift`, `Tests/WinNestUsecaseTests/DeleteApp/PrepareDeleteTargetUseCaseTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T001.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (read-only preparation & ports).
- Human checkpoint: N/A.
- Shared contract and sync-back: định nghĩa `RunningAppStatusPort` (`pending decision` với D2, chưa mutate `.sdd/shared_context.md`); `/sdd-trace --feature=delete-app --diff`.
- High-risk review route: Human Final Review (`Depth: FORMAL`, `Risk posture: high`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003a — `ExecuteDeleteAppUseCase` — Nhánh `removeFromListOnly`, Read-Modify-Write & Benchmark 200 mục
- Intent reference: `REQ-007`, `REQ-009`, `REQ-010`, `REQ-019`, `INV-01`, `INV-07`, `NFR-01`, `NFR-03`; `PLAN.md` mục 5 (luồng 2), mục 8–9.
- Input and expected outcome: Tạo `ExecuteDeleteAppUseCase.swift` gắn `/// @ears` triển khai nhánh `removeFromListOnly`: kiểm tra lại trạng thái chạy (`REQ-009` → `Blocked`), đọc bản `library.json` mới nhất từ đĩa kèm rào `DATA-01` (`REQ-010` → `Blocked`, 0 ghi đè), lọc bỏ `id` (idempotent khi `id` đã biến mất — đồng bộ danh sách không báo lỗi), ghi nguyên tử không động vào đĩa (`REQ-019`: lỗi ghi → `Failed(diskOutcome: .notModified)`), trả `Completed` (`Empty` nếu còn 0 mục). Unit test qua port giả đạt `AC-06` (gồm benchmark 200 mục ≤ 500 ms gồm cả bước kiểm tra trạng thái chạy), `AC-09`, `AC-10`, `AC-15`.
- Layer and file boundary: `Sources/WinNestUsecase/DeleteApp/ExecuteDeleteAppUseCase.swift`, `Tests/WinNestUsecaseTests/DeleteApp/ExecuteRemoveFromListTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: persistence schema / business-data mutation (gỡ bản ghi `library.json`).
- Human checkpoint: required; xác nhận read-modify-write, idempotent và rào `DATA-01` trong post-code review.
- Shared contract and sync-back: compatible với `library.json` v1 của D1; `/sdd-trace --feature=delete-app --diff`.
- High-risk review route: Human Final Review (`Depth: FORMAL`, `Risk posture: high`, `DATA-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003b — `ExecuteDeleteAppUseCase` — Nhánh `deleteAppData` (Re-check `INV-02`–`INV-04`, Thùng rác 30s, `W-01`, `Failed(trashed)`)
- Intent reference: `REQ-008`, `REQ-009`, `REQ-010`, `REQ-011`, `REQ-012`, `REQ-013`, `REQ-016`, `INV-01`–`INV-07`, `NFR-02`, `NFR-03`, `W-01`; `PLAN.md` mục 5 (luồng 3), mục 8–9.
- Input and expected outcome: Tạo `ExecuteDeleteAppUseCase+DeleteData.swift` (extension riêng ≤ 200 dòng, không chạm nội dung file T003a) gắn `/// @ears` triển khai nhánh `deleteAppData`: kiểm tra lại trạng thái chạy (`REQ-009`), rào `DATA-01` (`REQ-010`), bản ghi còn trong danh sách + `Available` + `PathSafetyInspectorPort.verifyForTrash()` + `INV-04` trên cùng đường dẫn xác minh (mọi TOCTOU hoặc đích là symlink → `Blocked` + làm mới, `REQ-011`), gọi `TrashServicePort.moveToTrash(verifiedURL, timeout: 30s)` với xác minh kép `W-01` (lỗi ≤ 30s hoặc đích vẫn còn trên đĩa → `Blocked`, không xoá vĩnh viễn, `REQ-012`; quá 30s → `Failed(diskOutcome: .unknown)` kèm đánh dấu khoá nền, `REQ-013`), sau khi Thùng rác + xác minh OK mới đọc lại `library.json` mới nhất từ đĩa, lọc `id`, ghi nguyên tử (lỗi ghi hoặc vừa bị chặn `DATA-01` → `Failed(diskOutcome: .trashed)`, `REQ-016`). Unit test đạt `AC-07`, `AC-08` (usecase), `AC-09`–`AC-14`.
- Layer and file boundary: `Sources/WinNestUsecase/DeleteApp/ExecuteDeleteAppUseCase+DeleteData.swift`, `Tests/WinNestUsecaseTests/DeleteApp/ExecuteDeleteAppDataTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T003a.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: persistence schema / business-data mutation & external / high-risk side effect (điều phối thứ tự đĩa-trước-danh-sách `INV-06`).
- Human checkpoint: required; xác nhận đầy đủ thứ tự `INV-06`, TOCTOU `REQ-011`, xác minh kép `W-01` và nhánh `Failed(trashed|unknown)` trong post-code review.
- Shared contract and sync-back: compatible với `library.json` v1 của D1; `/sdd-trace --feature=delete-app --diff`.
- High-risk review route: Human Final Review (`Depth: FORMAL`, `Risk posture: high`, `DATA-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T004 — `RetryRemoveFromListUseCase` và `DeleteFlowController` (State Machine & Khoá nền `W-02`)
- Intent reference: `REQ-005`, `REQ-006`, `REQ-014`, `REQ-015`, `REQ-017`, `REQ-018`, `REQ-020`, `INV-01`, `W-02`, `W-03`; `PLAN.md` mục 2, 5 (luồng 4–5).
- Input and expected outcome: Tạo `RetryRemoveFromListUseCase.swift` gắn `/// @ears` (chỉ read-modify-write danh sách từ đĩa, tuyệt đối không động đĩa; `id` đã biến mất → idempotent `Completed` theo `W-03`; lỗi ghi hoặc rào `DATA-01` → quay lại `Failed(diskOutcome: .trashed)` theo `REQ-020`/`W-03`) và `DeleteFlowController.swift` gắn `/// @ears` (state machine `DeleteFlowState` đặt trong `WinNestUsecase` để unit-test 100% không cần `WinNestInterfaceTests`: huỷ `Confirming` → `Idle` `REQ-005`, khoá khởi phát xoá toàn danh sách khi `Deleting`/`Deleting(retryListOnly)` `REQ-006`, tách `pendingTimedOutTrashIds: Set<String>` khỏi `DeleteFlowState` theo `W-02`, xử lý `handleLateTrashCompletion` `REQ-015` gỡ khoá mục A và làm mới đĩa mà không ngắt `Confirming`/`Deleting` của mục B, Đóng từ `Failed(trashed)` đổi hiển thị `NotFoundOnDisk` `REQ-018`). Unit test đạt `AC-04`, `AC-05`, `AC-13`, `AC-14`, `AC-18` (gồm ca mục A xong muộn đúng lúc mục B đang `Confirming`/`Deleting`).
- Layer and file boundary: `Sources/WinNestUsecase/DeleteApp/RetryRemoveFromListUseCase.swift`, `Sources/WinNestUsecase/DeleteApp/DeleteFlowController.swift`, `Tests/WinNestUsecaseTests/DeleteApp/RetryRemoveFromListUseCaseTests.swift`, `Tests/WinNestUsecaseTests/DeleteApp/DeleteFlowControllerTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002, T003a, T003b.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: persistence schema / business-data mutation (điều phối retry danh sách và trạng thái phiên).
- Human checkpoint: required; xác nhận tách `pendingTimedOutTrashIds` (`W-02`), `W-03` và `AC-18` trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=delete-app --diff`.
- High-risk review route: Human Final Review (`Depth: FORMAL`, `Risk posture: high`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T005 — Infrastructure `LocalPathSafetyInspector` (`lstat`, `realpath`, Inode, Symlink & `INV-03`)
- Intent reference: `REQ-003`, `REQ-004`, `REQ-008`, `REQ-011`, `INV-02`, `INV-03`, `INV-04`, `PLAN.md` Q1, Q3.
- Input and expected outcome: Tạo `LocalPathSafetyInspector.swift` triển khai `PathSafetyInspectorPort`: walk từng thành phần đường dẫn từ `managedAppsRoot` (`~/Library/Application Support/WinNest/Apps/`) bằng POSIX `lstat` (từ chối đích là symlink `S_IFLNK`, từ chối symlink trung gian thoát phạm vi, từ chối trùng gốc `Apps/` hoặc cha, từ chối cứng mọi vùng `INV-03`: `Runtimes/`, `Prefixes/`, `Downloads/`, `Logs/`, `Backups/`, `library.json`, `state.json`, `download-config.json`), trích xuất `realpath` + `(st_dev, st_ino)` và `URLResourceKey.volumeSupportsCaseSensitiveNamesKey`, trả `VerifiedManagedTarget` chứa đúng `verifiedURL`. Integration test trên thư mục tạm đạt `AC-02`, `AC-03`, `AC-08`, `AC-11` (gồm các ca bắt buộc: đích là symlink, symlink trung gian trỏ ra ngoài, hard link, trùng gốc `Apps/`, vùng `INV-03`, đường dẫn `..`; test quyền `chmod` bỏ qua hoặc dùng giả lập khi `geteuid() == 0`).
- Layer and file boundary: `Sources/WinNestInfrastructure/DeleteApp/LocalPathSafetyInspector.swift`, `Tests/WinNestInfrastructureTests/DeleteApp/LocalPathSafetyInspectorTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation, Darwin/POSIX (`lstat`, `stat`, `realpath`), Swift Testing; 3 lệnh swift.
- Scope category: none (read-only filesystem inspection).
- Human checkpoint: required; kiểm chứng integration test symlink/hard link/`INV-03` trong post-code review.
- Shared contract and sync-back: áp dụng `managedAppsRoot` = `Apps/` (Q1, `pending decision` với D3/D4); `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: FORMAL`, `Risk posture: high`, `DATA-01`).
- Post-code review: required.
- Execution readiness: parallel-owned với T006, T007 (không trùng file); direct; exclusive boundary trên.

### T006 — Infrastructure `MacOSTrashService` (Thùng rác bất đồng bộ 30s, `W-01`, `INV-05` & Hoàn tất muộn)
- Intent reference: `REQ-008`, `REQ-012`, `REQ-013`, `REQ-014`, `REQ-015`, `INV-02`, `INV-05`, `INV-06`, `NFR-02`, `W-01`; `PLAN.md` mục 2, 10.
- Input and expected outcome: Tạo `MacOSTrashService.swift` triển khai `TrashServicePort`: kiểm `lstat` từ chối `S_IFLNK` lần cuối ngay trước khi gọi `FileManager.trashItem(at: verifiedURL, resultingItemURL:)` trên `DispatchQueue.global(qos: .utility)` (injectable executor để test timeout/race deterministically), áp dụng single guarded `withCheckedContinuation` + timer 30 giây (`DeleteClockPort`), xác minh kép `W-01` (`resultingItemURL != nil` **và** `lstat(verifiedPath) == -1 && errno == ENOENT`), tuyệt đối không fallback sang `removeItem` (xoá vĩnh viễn), phát kết quả muộn qua callback khi tác vụ nền quá hạn hoàn tất. Integration/unit test trên thư mục tạm đạt `AC-07`, `AC-08` (**symlink bên trong thư mục ứng dụng trỏ ra tệp thật ngoài — khẳng định tệp đích ngoài còn nguyên vẹn 100%**), `AC-12` (giả lập lỗi & thành công giả đích còn trên đĩa), `AC-13` (race timer 30s ở cả hai thứ tự + callback hoàn tất muộn).
- Layer and file boundary: `Sources/WinNestInfrastructure/DeleteApp/MacOSTrashService.swift`, `Tests/WinNestInfrastructureTests/DeleteApp/MacOSTrashServiceTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation (`FileManager.trashItem`), Darwin/POSIX (`lstat`), Swift Testing; 3 lệnh swift.
- Scope category: external / high-risk side effect (chuyển thư mục cục bộ vào Thùng rác macOS).
- Human checkpoint: required; kiểm chứng integration test trên thư mục tạm (`INV-05` đích ngoài nguyên vẹn 100%, `W-01`, không gọi `removeItem`) trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: FORMAL`, `Risk posture: high`, `DATA-01`).
- Post-code review: required.
- Execution readiness: parallel-owned với T005, T007 (không trùng file); direct; exclusive boundary trên.

### T007 — Infrastructure `JSONDeleteAppLibraryAdapter` (Đối chiếu `DATA-01` D1) và `InMemoryRunningAppRegistry`
- Intent reference: `REQ-007`–`REQ-010`, `REQ-016`–`REQ-020`, `INV-07`, `NFR-03`, `NFR-04`, `PLAN.md` Q2, Q4.
- Input and expected outcome: Tạo `JSONDeleteAppLibraryAdapter.swift` triển khai `DeleteAppLibraryPort` (tái sử dụng `AppLibraryCodec` 2 pha của D1; mở tệp với `O_NOFOLLOW` + `fstat` kiểm ≤ 5 MiB; chặn symlink, `schemaVersion > 1`, lỗi I/O và tệp hỏng theo `INV-07`; ghi tệp tạm cùng volume rồi thay thế nguyên tử) và `InMemoryRunningAppRegistry.swift` triển khai `RunningAppStatusPort` (theo dõi phiên đang chạy trong lần mở WinNest hiện tại theo `wine-run-exe` `REQ-010`, Q4). **Integration test bắt buộc đối chiếu hành vi `DATA-01` trên cùng bộ ca kiểm thử giữa `JSONDeleteAppLibraryAdapter` và `JSONAppLibraryStore` (D1)**: tệp > 5 MiB, `schemaVersion > 1`, symlink `O_NOFOLLOW`, tệp hỏng nội dung, ghi nguyên tử cùng volume, cộng kiểm thử `AC-06`, `AC-09`, `AC-10`, `AC-15`, `AC-17`.
- Layer and file boundary: `Sources/WinNestInfrastructure/DeleteApp/JSONDeleteAppLibraryAdapter.swift`, `Sources/WinNestInfrastructure/DeleteApp/InMemoryRunningAppRegistry.swift`, `Tests/WinNestInfrastructureTests/DeleteApp/JSONDeleteAppLibraryAdapterTests.swift`, `Tests/WinNestInfrastructureTests/DeleteApp/InMemoryRunningAppRegistryTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002, `app-list/T002` (`AppLibraryCodec`), `app-list/T006` (`JSONAppLibraryStore` cho bộ test đối chiếu `DATA-01`).
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation (`Codable`, `FileManager`), Darwin/POSIX (`O_NOFOLLOW`, `fstat`), Swift Testing; 3 lệnh swift.
- Scope category: persistence schema / business-data mutation (read-modify-write nguyên tử `library.json`).
- Human checkpoint: required; xác nhận bộ test đối chiếu `DATA-01` đồng nhất D1 và nợ kỹ thuật Q2 trong post-code review.
- Shared contract and sync-back: tương thích `library.json` v1 của D1 (nợ kỹ thuật có kiểm soát Q2 sẽ gộp chung khi mở `/sdd-update` D1); `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: FORMAL`, `Risk posture: high`, `DATA-01`).
- Post-code review: required.
- Execution readiness: parallel-owned với T005, T006 (không trùng file); direct; exclusive boundary trên.

### T008a — `DeleteAppViewModel` (`@MainActor` Wrapper gắn kết `DeleteFlowController` & D1)
- Intent reference: `REQ-001`–`REQ-022`, `W-02`; `PLAN.md` mục 3, 8, 9 (tách T008 giữ mọi task ≤ 3,5 giờ).
- Input and expected outcome: Tạo `DeleteAppViewModel.swift` (`@MainActor`, lớp bọc siêu mỏng gọi `DeleteFlowController` trong `WinNestUsecase` — tuyệt đối không truy cập filesystem hay `library.json` trực tiếp theo `ARCH-01`), xuất `flowState`, `pendingTimedOutTrashIds`, điều phối cập nhật/làm mới danh sách và trạng thái đĩa từng mục (`NotFoundOnDisk` cho `REQ-015`/`REQ-018`, `Empty` khi còn 0 mục) với `AppListViewModel` qua callback/closure tách lỏng (không sửa file `AppListViewModel.swift` đã khoá của D1). Biên dịch và lint sạch bằng 3 lệnh swift.
- Layer and file boundary: `Sources/WinNestInterface/DeleteApp/DeleteAppViewModel.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T004, `app-list/T008` (`AppListViewModel`).
- Estimated effort: 2,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI/Observation; 3 lệnh swift.
- Scope category: none (thin UI state binding).
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=delete-app --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T008b — SwiftUI Views (`DeleteConfirmationView`, `DeleteOutcomeAlert`) và `DeleteAppAssembly`
- Intent reference: `REQ-001`–`REQ-006`, `REQ-009`–`REQ-022`, `PLAN.md` Q1, Q4.
- Input and expected outcome: Tạo `DeleteConfirmationView.swift` (hộp thoại xác nhận nêu tên ứng dụng, chọn mặc định `removeFromListOnly`, chỉ bật `deleteAppData` khi đủ điều kiện, mô tả phạm vi ẩn username, nút Huỷ/Xác nhận; **khi chọn `deleteAppData` hiển thị thêm dòng nhắc nhẹ *"Hãy chắc chắn ứng dụng đã đóng hoàn toàn trước khi xoá dữ liệu"* theo Q4**; trạng thái đang xoá và khoá nút xoá khi `Deleting` hoặc mục thuộc `pendingTimedOutTrashIds`), `DeleteOutcomeAlert.swift` (thông báo an toàn tách rõ `Blocked`, `Failed(notModified)`, `Failed(unknown)`, `Failed(trashed)` kèm nút "Thử gỡ lại khỏi danh sách" và nút Đóng; tuyệt đối không chứa chữ "Wine"/logo, stack trace hay PII theo `REQ-021`/`REQ-022`), và `DeleteAppAssembly.swift` (composition root riêng nối `managedAppsRoot` = `~/Library/Application Support/WinNest/Apps/`, các adapter T005–T007, Usecases và `DeleteAppViewModel`). Không chạm file `AppList/` hay `embed-wine`.
- Layer and file boundary: `Sources/WinNestInterface/DeleteApp/DeleteConfirmationView.swift`, `Sources/WinNestInterface/DeleteApp/DeleteOutcomeAlert.swift`, `Sources/WinNestApp/DeleteAppAssembly.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T005, T006, T007, T008a.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI; 3 lệnh swift.
- Scope category: none (UI presentation & composition root wiring).
- Human checkpoint: required; xác nhận không lộ "Wine"/logo/PII và dòng nhắc Q4 trong post-code review.
- Shared contract and sync-back: chạy `/sdd-trace --feature=delete-app` và `/sdd-sync --feature=delete-app` sau T008b.
- High-risk review route: Human Final Review (`Depth: FORMAL`, `Risk posture: high`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T009 — Kiểm thử tay trên macOS (Chỉ thư mục tạm & dữ liệu giả, Human Checkpoint bắt buộc)
- Intent reference: `AC-01`–`AC-18`, `NFR-01` (đo thực tế ≤ 150 ms mở hộp thoại, ≤ 500 ms `removeFromListOnly` 200 mục), `NFR-02` (30s async Trash không đơ UI), `NFR-04` (khôi phục thủ công từ Thùng rác không tự tái tạo bản ghi), `REQ-021`, `REQ-022`, `PLAN.md` Q4.
- Input and expected outcome: **Chỉ chạy trên thư mục tạm và dữ liệu giả trong môi trường thử cô lập — tuyệt đối không bao giờ chạy trên thư mục ứng dụng hay dữ liệu thật của người dùng.** Sau khi nhận Human checkpoint cho phép rõ ràng, chạy checklist trực quan trên macOS kiểm chứng toàn bộ `AC-01`–`AC-18` (2 mức xoá, dòng nhắc đóng app Q4, huỷ không đổi, symlink trong thư mục giả bảo toàn đích ngoài, Thùng rác thật + tự khôi phục từ Thùng rác macOS không tự tái tạo bản ghi, `Failed(trashed)` thử gỡ lại & Đóng thành `NotFoundOnDisk`, không "Wine"/logo/PII, đo lại `NFR-01`/`NFR-02`), ghi đầy đủ kết quả và minh chứng vào `.sdd/reviews/manual-test-delete-app-<ngày>.md` để Human duyệt.
- Layer and file boundary: `.sdd/reviews/manual-test-delete-app-<ngày>.md` (không sửa source code).
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T008b.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: N/A (kiểm thử tay trên thư mục tạm và dữ liệu giả với Human checkpoint bắt buộc; automated tests đã chạy đủ ở T001–T008b bằng 3 lệnh swift).
- Scope category: external / high-risk side effect (thao tác Thùng rác macOS trên thư mục tạm và dữ liệu giả cô lập).
- Human checkpoint: required; **bắt buộc Human cho phép rõ ràng trước khi bắt đầu T009** và duyệt báo cáo sau khi chạy.
- Shared contract and sync-back: `/sdd-sync --feature=delete-app` sau T009; đồng bộ `Apps/` (Q1) và `RunningAppStatusPort` (Q4) vào `.sdd/shared_context.md` khi D2/D3/D4 chốt thiết kế.
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: FORMAL`, `Risk posture: high`, `DATA-01`).
- Post-code review: N/A (không đổi source code; post-code review của T001–T008b lập riêng tại `.sdd/reviews/post-code-delete-app-<delivery>.md`).
- Execution readiness: single-owned; Human.

---

## 4. Thứ tự phụ thuộc và ước lượng

```text
[External: AGENTS.md v2.1.0 (DONE) + embed-wine/T001 + Re-approve Architecture Profile + app-list core]
  └→ T001 (Domain + Shared: Models, CollisionChecker, SafetyPolicy, Error, PathFormatter)
       └→ T002 (Ports + Fakes + PrepareDeleteTargetUseCase)
            ├─→ T003a (Execute removeFromListOnly) → T003b (Execute deleteAppData) → T004 (Retry + FlowController) → T008a (ViewModel) ──┐
            ├─→ T005 (LocalPathSafetyInspector) ────────────────────────────────────────────────────────────────────────────────────────────┼→ T008b (Views + Assembly) → T009 (Manual macOS Test trên thư mục tạm)
            ├─→ T006 (MacOSTrashService) ──────────────────────────────────────────────────────────────────────────────────────────────────┤
            └─→ T007 (JSONDeleteAppLibraryAdapter + Parity DATA-01 + RunningRegistry) ─────────────────────────────────────────────────────┘
```

| Nhóm | Task | Ước lượng |
| :--- | :--- | :--- |
| Domain & Shared | T001 (3) | 3 giờ |
| Usecase (Ports, Prepare, Execute a/b, Retry + Controller) | T002 (3), T003a (3), T003b (3,5), T004 (3,5) | 13 giờ |
| Infrastructure (Inspector, Trash, Library RMW + Running) | T005 (3,5), T006 (3,5), T007 (3,5) | 10,5 giờ |
| Interface & Assembly (đã tách ViewModel vs Views/Assembly) | T008a (2,5), T008b (3,5) | 6 giờ |
| Manual macOS test (chỉ thư mục tạm & dữ liệu giả) | T009 (3) | 3 giờ |
| **Tổng 11 task** | **Tất cả ≤ 3,5 giờ (`within-guideline`)** | **35,5 giờ** |

*(Ước lượng là sizing signal chưa tính thời gian review; không có task nào vượt 3,5 giờ và không cần sizing exception. Nhãn `parallel-owned` ở T005–T007 chỉ thể hiện không trùng file về mặt kỹ thuật; với `Agent Execution: direct` và 1 người phụ trách `hyy04`, thực tế triển khai tuần tự.)*

### Bảng ánh xạ `AC-01`–`AC-18` → Task (18/18 AC)

| AC | Task kiểm chứng | AC | Task kiểm chứng | AC | Task kiểm chứng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AC-01 | T002, T008a, T008b, T009 | AC-07 | T003b, T006, T008b, T009 | AC-13 | T003b, T004, T006, T008b, T009 |
| AC-02 | T001, T002, T005, T009 | AC-08 | T001, T003b, T005, T006, T009 | AC-14 | T003b, T004, T008b, T009 |
| AC-03 | T001, T002, T005, T009 | AC-09 | T002, T003a, T003b, T007, T009 | AC-15 | T003a, T007, T008b, T009 |
| AC-04 | T004, T008b, T009 | AC-10 | T003a, T003b, T007, T009 | AC-16 | T001, T008b, T009 |
| AC-05 | T004, T008a, T008b, T009 | AC-11 | T003b, T005, T009 | AC-17 | T007, T009 |
| AC-06 | T003a, T007, T008b, T009 | AC-12 | T003b, T006, T009 | AC-18 | T004, T008a, T009 |

---

## 5. Rủi ro giao hàng

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| `embed-wine/T001` hoặc thành phần lõi D1 (`app-list` T001/T002/T006/T008) chậm hoàn tất | Cao | Đóng băng sẵn toàn bộ `CONTEXT`, `SPEC`, `PLAN`, `TASKS` của `delete-app`; chuẩn bị sẵn kịch bản và dữ liệu giả cô lập cho T009 trong lúc chờ. |
| Rủi ro xoá nhầm dữ liệu thật khi kiểm thử T006/T009 (`DATA-01`) | Cao | T006 chỉ chạy trong thư mục tạm sinh mới của test; T009 bắt buộc có Human checkpoint trước khi chạy và tuyệt đối chỉ chạy trên thư mục tạm/dữ liệu giả. |
| Lệch hành vi `DATA-01` giữa `JSONDeleteAppLibraryAdapter` (D5) và `JSONAppLibraryStore` (D1) | Trung bình | Bắt buộc bộ integration test đối chiếu `DATA-01` trong T007 trên cùng fixture; ghi nợ kỹ thuật có kiểm soát để gộp chung khi mở `/sdd-update` D1. |
| Phụ thuộc máy macOS có Swift 6 để chạy 3 lệnh swift và test POSIX/Trash thật (`ENG-03`) | Cao | Chỉ đánh dấu hoàn tất task khi có kết quả chạy thật 3 lệnh swift trên macOS hoặc CI macOS đã verify; gom review gọn trên nhánh `feature/delete-app`. |

---

## Current Handoff State

Chưa có Execution Record hoặc Action Record. `/add-execute` ghi tại đây sau khi `TASKS.md` được `APPROVED` và các điều kiện mục 2 hoàn tất.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/delete-app/TASKS.md` v1.0.0 (`DRAFT`, `Depth: FORMAL`, `Risk posture: high`) — 11 task atomic (`T001`, `T002`, `T003a`, `T003b`, `T004`, `T005`, `T006`, `T007`, `T008a`, `T008b`, `T009`), tổng ước lượng 35,5 giờ, mọi task đều ≤ 3,5 giờ (`within-guideline`), phủ đủ 18/18 AC
- Recommendation: Người 3 (`hyy04`) xem xét và duyệt `.sdd/features/delete-app/TASKS.md` v1.0.0 bằng `/sdd-review --feature=delete-app --artifact=tasks --status=APPROVED ...`; sau đó chạy `/sdd-sync --feature=delete-app`, `/sdd-audit --feature=delete-app`, `/sdd-trace --feature=delete-app --diff`. Chỉ bắt đầu `/add-execute --feature=delete-app --task=T001` sau khi `TASKS.md` được `APPROVED` **và** các điều kiện mục 2 (`embed-wine/T001`, Human duyệt lại `.sdd/architecture-profile.md`, các thành phần lõi `app-list`) hoàn tất.
- Evidence: `.sdd/features/delete-app/PLAN.md` v1.0.0 (`APPROVED`, `hyy04`, `2026-12-05T10:22:23+07:00`); `.sdd/features/delete-app/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-05T10:08:04+07:00`); `.sdd/features/delete-app/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-delete-app.md` (`PASS & APPROVED`, `W-01`–`W-03`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`, `nang`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.1.0; `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`); `.sdd/features/app-list/TASKS.md` (`APPROVED`).
- Risks and assumptions: Toàn bộ task code `T001`–`T008b` đang bị chặn bởi `embed-wine/T001`, re-approval Architecture Profile và thành phần lõi D1 (`app-list`) — không áp dụng ngoại lệ `ENG-03` cho `delete-app`; đã tách `T003a`/`T003b` (file extension riêng không trùng ranh giới) và `T008a`/`T008b` để mọi task ≤ 3,5 giờ; T007 có integration test đối chiếu `DATA-01` đồng nhất D1; T009 bắt buộc có Human checkpoint trước khi chạy và chỉ chạy trên thư mục tạm/dữ liệu giả; các điểm `pending decision` (`Apps/`, `RunningAppStatusPort`) chưa mutate `.sdd/shared_context.md`.
- Alternatives considered: (1) Gộp `T003a`+`T003b` hoặc `T008a`+`T008b` — bị loại vì vượt ngưỡng 3,5–4 giờ và khó review riêng từng invariant `DATA-01`; (2) Thêm `WinNestInterfaceTests` — bị loại để giữ nguyên 3 test target trong Architecture Profile mục 2.1, thay bằng đặt `DeleteFlowController` trong `WinNestUsecase` (T004); (3) Sửa trực tiếp `AppListViewModel.swift` / `AppLibraryStorePort` của D1 — bị loại để bảo toàn artifact D1 đã khoá (ghi nợ kỹ thuật có kiểm soát ở Q2).
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/delete-app/TASKS.md` v1.0.0 qua `/sdd-review` (lưu ý: phê duyệt `TASKS.md` chưa cấp execution grant; `/add-execute` chỉ chạy sau khi các điều kiện mục 2 hoàn tất).

## Human Final Review

- Status: APPROVED
- Decision: Duyet TASKS.md v1.0.0 muc FORMAL cho delete-app (D5): 11 task atomic T001-T009 (tong 35,5 gio, moi task <= 3,5 gio within-guideline), phu 18/18 AC; da tach T003a/T003b va T008a/T008b, co test doi chieu DATA-01 voi D1 o T007 va rang buoc thu tay T009 chi tren thu muc tam sau Human checkpoint
- Reviewer: hyy04
- Reviewed at: 2026-12-05T10:33:38+07:00
- Follow-up: /sdd-audit --feature=delete-app
