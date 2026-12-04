# TASKS — app-list

# Version: 1.0.0
# Status: DRAFT
# Plan: `.sdd/features/app-list/PLAN.md` v1.0.0 APPROVED (`hyy04`, `2026-12-04T21:53:12+07:00`)
# Spec: `.sdd/features/app-list/SPEC.md` v1.0.0 APPROVED & LOCKED (`hyy04`, `2026-12-04T21:42:17+07:00`)
# Feature: app-list
# Owner: Người 3 (hyy04)
# Depth: DETAILED · Risk posture: elevated
# Ngày tạo: 2026-12-04

---

## 1. Quy ước chung

- **Exact approved verification commands** (`.sdd/architecture-profile.md` v2.0.0 mục 3.1, `APPROVED`): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. Gọi tắt là **"3 lệnh swift"**; chạy đủ cả 3 lệnh theo đúng thứ tự trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify).
- **Không dùng ngoại lệ khởi tạo `ENG-03`:** Theo `CONSTITUTION.md` v2.1.0 `ENG-03` (RFC-002), ngoại lệ khởi tạo chỉ áp dụng đúng một lần cho `embed-wine/T001`. Mọi task code `T001`–`T009` của `app-list` đều `blockedBy` mốc `embed-wine/T001` hoàn tất và Human duyệt lại `.sdd/architecture-profile.md`.
- **Ownership & vận hành (`Project Ownership: team`, `Agent Execution: direct`):** Người 3 (`hyy04`) là Feature Owner tự chịu trách nhiệm trọn bộ các task `app-list` (`T001`–`T010`); 3 lệnh swift và kiểm thử tay thực hiện trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify), không gắn cứng tên cá nhân khác vào owner của task.
- **Traceability (`ENG-01`):** Mọi business method trong `WinNestUsecase` phải gắn `/// @ears .sdd/features/app-list/SPEC.md#REQ-XXX`.
- **Ranh giới file & kích thước code:** Toàn bộ file đặt dưới thư mục con `AppList/` và `AppListAssembly.swift` (không chạm file của `embed-wine`); mỗi source file ≤ 200 dòng, function/method ≤ 50 dòng (`.sdd/constraints/global.md` §3). Không thêm test target mới ngoài 3 test target trong profile mục 2.1.
- **Shared contract:** Không task code nào tự sửa `.sdd/shared_context.md`; chỉ đồng bộ `AppEntry` (`Q1 APPROVED ASSUMPTION`) qua `/sdd-sync` sau khi có đồng thuận của Người 2 và Tech Lead.
- **Post-code review:** Bắt buộc tại `.sdd/reviews/post-code-app-list-<delivery>.md` cho mọi delivery thay đổi `Sources/` hoặc `Tests/` trước `/git-validate`.

---

## 2. Điều kiện tiên quyết trước khi chạy `/add-execute` (External Blockers)

1. `.sdd/reviews/agents-edit.md` được duyệt có peer review và `AGENTS.md` đã cập nhật cho phép ghi `Sources/`, `Tests/`.
2. `embed-wine/T001` hoàn tất tạo `Package.swift`, 6 target SPM và 3 test target theo `.sdd/architecture-profile.md` mục 2.1, và Human đã duyệt lại `.sdd/architecture-profile.md` với evidence chạy thật trong repository.
3. `.sdd/features/app-list/TASKS.md` này đạt `Human Final Review: APPROVED`.

---

## 3. Tasks

### T001 — Mô hình Domain, chuẩn hóa, sắp xếp và lỗi an toàn
- Intent reference: Intent Packet WHAT/DoD; `SPEC.md` mục 5; `REQ-004`, `REQ-014`, `REQ-015`, `REQ-017`, `NFR-06`.
- Input and expected outcome: Khung SPM sẵn sàng → tạo `AppEntry`, `AppLibraryDocument`, `AppAvailability`, `AppListItem`, `AppLibraryViewState`, `AppListBlockedReason`, `AppIconSource`, `AppEntryNormalizer` (cắt khoảng trắng đầu/cuối `id`/`name`/`version`, giữ nguyên chuỗi gốc `bundlePath`/`iconPath`, validate `addedAt` UTC, kiểm trùng `id` sau cắt, comparator `localizedStandardCompare` → `addedAt` → `id` UTF-8 byte) và `AppListError` (thông điệp tĩnh không lộ stack trace/username/PII); unit test đạt `AC-03`, `AC-14`, `AC-17`.
- Layer and file boundary: `Sources/WinNestDomain/AppList/AppEntry.swift`, `Sources/WinNestDomain/AppList/AppListState.swift`, `Sources/WinNestDomain/AppList/AppEntryNormalizer.swift`, `Sources/WinNestShared/AppList/AppListError.swift`, `Tests/WinNestDomainTests/AppList/AppEntryNormalizerTests.swift`, `Tests/WinNestDomainTests/AppList/AppListErrorTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: điều kiện mục 2 (`embed-wine/T001` + re-approval Architecture Profile + `AGENTS.md` A-01).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`).
- Scope category: persistence schema (hình dạng dữ liệu nghiệp vụ `AppLibraryDocument` / `AppEntry`).
- Human checkpoint: required; Human duyệt hình dạng schema trong post-code review.
- Shared contract and sync-back: `AppEntry` kế thừa `Q1 APPROVED ASSUMPTION` (chưa mutate `.sdd/shared_context.md`); `/sdd-trace` N/A (Domain/Shared).
- High-risk review route: Human Final Review theo `Project Ownership: team`.
- Post-code review: required (thay đổi `Sources/`, `Tests/`).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T002 — Ports, Fake Ports và Giải mã 2 pha `AppLibraryCodec`
- Intent reference: `REQ-010`, `REQ-011`, `W-02`; `PLAN.md` mục 2, 3.
- Input and expected outcome: Có `AppListPorts.swift` (`AppLibraryStorePort`, `AppDiskProbePort`, `AppIconLoaderPort`, `AppListClockPort`), `AppLibraryCodec.swift` (pha 1 đọc và kiểm `schemaVersion` trước khi phân tích `apps` — `> 1` trả `IncompatibleVersion`, thiếu/sai kiểu/`<= 0` trả hỏng; pha 2 giải mã `apps`, chuẩn hóa đọc `W-02`, kiểm trùng `id` sau cắt khoảng trắng) kèm `/// @ears`; bộ port giả `AppListFakes.swift` và unit test đạt `AC-09`, phần giải mã `AC-10`.
- Layer and file boundary: `Sources/WinNestUsecase/AppList/AppListPorts.swift`, `Sources/WinNestUsecase/AppList/AppLibraryCodec.swift`, `Tests/WinNestUsecaseTests/AppList/AppLibraryCodecTests.swift`, `Tests/WinNestUsecaseTests/AppList/AppListFakes.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T001.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=app-list --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003 — Hàng đợi kiểm tra đĩa song song & Timeout 3 giây (`ParallelDiskProbeRunner`)
- Intent reference: `REQ-001`, `REQ-005`, `REQ-006`, `REQ-007`, `NFR-01`; `PLAN.md` mục 2, 10.
- Input and expected outcome: Tạo `ParallelDiskProbeRunner.swift` gắn `/// @ears` chạy tối đa 16 probe song song, timeout 3 giây tính từ lúc từng probe bắt đầu chạy qua single guarded `withCheckedContinuation` (khóa chống resume 2 lần) + `DispatchQueue` + timer (`AppListClockPort`) để trả `Inaccessible` ngay sau 3 giây mà không để `withTaskGroup` đợi syscall treo; **dedup theo đường dẫn** (không tạo probe mới cho cùng đường dẫn khi probe cũ chưa kết thúc, và lượt probe mới không phụ thuộc thread đang kẹt của probe cũ). Unit test qua port giả đạt `AC-01`, `AC-04`, `AC-05`, `AC-06`, gồm các ca bắt buộc: **> 16 mục cùng treo song song**, **bấm "Thử lại" liên tục (dedup không tích tụ probe)**, và **race giữa timer 3 giây với kết quả probe ở cả hai thứ tự (kết quả về ngay trước và ngay sau khi timer nổ)**.
- Layer and file boundary: `Sources/WinNestUsecase/AppList/ParallelDiskProbeRunner.swift`, `Tests/WinNestUsecaseTests/AppList/ParallelDiskProbeRunnerTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=app-list --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T004 (không trùng file); direct; exclusive boundary trên.

### T004 — `SaveAppEntryUseCase` (Upsert giữ `addedAt` & Chặn ghi đè `DATA-01`)
- Intent reference: `REQ-014`, `REQ-015`, `REQ-016`, `REQ-017`, `NFR-05`, `W-03`.
- Input and expected outcome: Tạo `SaveAppEntryUseCase.swift` gắn `/// @ears`: validate/chuẩn hóa qua `AppEntryNormalizer`, tạo mới `AppLibraryDocument(schemaVersion: 1)` khi chưa có tệp (`W-03`), từ chối ghi đè khi tệp hiện có đang bị chặn hoặc hỏng dù `< 5` bản sao lưu (`DATA-01`, `W-03`), upsert cùng `id` giữ nguyên `addedAt` ban đầu (chỉ dùng `addedAt` mới khi thêm mới), gọi ghi nguyên tử qua port; unit test đạt `AC-13`, `AC-14`, `AC-15`, `AC-17`.
- Layer and file boundary: `Sources/WinNestUsecase/AppList/SaveAppEntryUseCase.swift`, `Tests/WinNestUsecaseTests/AppList/SaveAppEntryUseCaseTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: persistence schema / business-data mutation (quy tắc ghi `library.json`).
- Human checkpoint: required; xác nhận quy tắc bảo vệ `DATA-01` và `W-03` trong post-code review.
- Shared contract and sync-back: none (chưa mutate `.sdd/shared_context.md`); `/sdd-trace --feature=app-list --diff`.
- High-risk review route: Human Final Review theo `Project Ownership: team`.
- Post-code review: required.
- Execution readiness: parallel-owned với T003 (không trùng file); direct; exclusive boundary trên.

### T005 — `LoadAppListUseCase` (Tải danh sách, Phục hồi tệp hỏng & Sắp xếp)
- Intent reference: `REQ-001`–`REQ-013`, `REQ-017`, `NFR-01`, `NFR-02`, `NFR-04`, `NFR-06`.
- Input and expected outcome: Tạo `LoadAppListUseCase.swift` (và tách thêm `AppLibraryRecovery.swift` trong cùng boundary nếu cần giữ mỗi file ≤ 200 dòng theo `.sdd/constraints/global.md` §3) gắn `/// @ears`: kiểm tra 5 MiB (`REQ-009`), tách lỗi quyền/I/O (`REQ-013`), giải mã 2 pha (`REQ-010`, `REQ-011`), kiểm trần 5 bản sao lưu (`REQ-012`), sao lưu nguyên trạng trước khi ghi tệp rỗng hợp lệ (`CorruptedRecovered`, lần sau `Empty`; nếu ghi tệp rỗng lỗi → giữ bản sao lưu và trả `LoadBlockedError`), chạy `ParallelDiskProbeRunner`, sắp xếp `NFR-06`; unit test đạt `AC-01`–`AC-12`, `AC-16` (200 mục ≤ 500 ms qua port giả), `AC-17`.
- Layer and file boundary: `Sources/WinNestUsecase/AppList/LoadAppListUseCase.swift`, `Sources/WinNestUsecase/AppList/AppLibraryRecovery.swift` (tùy chọn tách file ≤ 200 dòng), `Tests/WinNestUsecaseTests/AppList/LoadAppListUseCaseTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002, T003.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: persistence schema / business-data mutation & external side effect (điều phối sao lưu và khởi tạo tệp rỗng sau hỏng).
- Human checkpoint: required; xác nhận nhánh phục hồi `DATA-01` (`REQ-011`, `REQ-012`) trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=app-list --diff`.
- High-risk review route: Human Final Review theo `Project Ownership: team`.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T006 — Infrastructure `JSONAppLibraryStore` (Lưu nguyên tử, Symlink & `Backups/`)
- Intent reference: `REQ-009`–`REQ-016`, `NFR-02`, `NFR-04`, `NFR-05`, `PLAN.md` Q1/Q6; `AC-08`, `AC-10`, `AC-11`, `AC-12`, `AC-13`, `AC-15`.
- Input and expected outcome: Tạo `JSONAppLibraryStore.swift` triển khai `AppLibraryStorePort` trên `library.json` và `Backups/`: **từ chối mọi symlink đối với `library.json` và `Backups/`** (`REQ-013`/`REQ-016`, `DATA-01`), **ưu tiên mở file descriptor với `O_NOFOLLOW` rồi `fstat` để kiểm kích thước ≤ 5 MiB (tránh TOCTOU race)**, phân biệt không tồn tại vs quyền/I/O, `countCorruptBackups()` chỉ đếm tệp khớp mẫu `library-corrupt-<yyyyMMdd-HHmmss>-<shortUUID>.json` (bỏ qua `.DS_Store` và tệp lạ; trả 0 khi chưa có `Backups/` và chỉ tạo thư mục khi sao lưu), ghi tệp tạm cùng volume rồi thay thế nguyên tử; integration test trong thư mục tạm phủ `AC-08`, `AC-10`, `AC-11`, `AC-12`, `AC-13`, `AC-15` với 3 ca riêng bắt buộc: **`library.json` là symlink**, **`Backups/` là symlink**, **ghi tệp tạm cùng volume + replace nguyên tử**, cùng lọc `.DS_Store` và biên 5 MiB.
- Layer and file boundary: `Sources/WinNestInfrastructure/AppList/JSONAppLibraryStore.swift`, `Tests/WinNestInfrastructureTests/AppList/JSONAppLibraryStoreTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation (`Codable`, `FileManager`), Swift Testing; 3 lệnh swift.
- Scope category: persistence schema / business-data mutation & external side effect (đọc/ghi/sao lưu tệp cục bộ).
- Human checkpoint: required; kiểm chứng test symlink và ghi nguyên tử trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review theo `Project Ownership: team`.
- Post-code review: required.
- Execution readiness: parallel-owned với T007 (không trùng file); direct; exclusive boundary trên.

### T007 — Infrastructure `LocalAppDiskProbe` và `MacOSAppIconLoader`
- Intent reference: `REQ-005`, `REQ-006`, `REQ-007`, `REQ-008`, `NFR-03`, `PLAN.md` Q2/Q3/`W-01`.
- Input and expected outcome: Tạo `LocalAppDiskProbe.swift` (hỗ trợ đường dẫn UTF-8, khoảng trắng đầu/cuối, symlink hợp lệ/gãy; phân biệt `NotFoundOnDisk` vs `Inaccessible` kèm heuristic mount point `/Volumes/<volumeName>` có ghi chú giới hạn D1) và `MacOSAppIconLoader.swift` (kiểm kích thước ≤ 10 MiB trước khi giải mã, hỗ trợ định dạng ảnh gốc macOS qua ImageIO/`NSImage`, timeout 3 giây/ảnh, lỗi/quá hạn trả `nil`, **giới hạn tối đa 16 lượt tải biểu tượng đồng thời**). Integration/unit test trong thư mục tạm đạt `AC-04`, `AC-05`, `AC-06` (quyền & `/Volumes/` — **lưu ý test quyền dùng `chmod` phải bỏ qua hoặc dùng port giả khi môi trường chạy bằng `root` với `geteuid() == 0`**), `AC-07` (**kèm unit test kiểm chứng không mở hàng trăm tác vụ cùng lúc khi có 200 mục**).
- Layer and file boundary: `Sources/WinNestInfrastructure/AppList/LocalAppDiskProbe.swift`, `Sources/WinNestInfrastructure/AppList/MacOSAppIconLoader.swift`, `Tests/WinNestInfrastructureTests/AppList/LocalAppDiskProbeTests.swift`, `Tests/WinNestInfrastructureTests/AppList/MacOSAppIconLoaderTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation/ImageIO/AppKit, Swift Testing; 3 lệnh swift.
- Scope category: none (read-only filesystem/image).
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T006 (không trùng file); direct; exclusive boundary trên.

### T008 — `AppListSessionCoordinator` (State Machine) và `AppListViewModel` (`@MainActor`)
- Intent reference: `REQ-001`, `REQ-002`, `REQ-003`, `REQ-004`, `REQ-008`, `REQ-009`–`REQ-013`, `REQ-017`, `W-04`, `PLAN.md` Q2.
- Input and expected outcome: Chọn Phương án A (không sửa Architecture Profile để thêm `WinNestInterfaceTests`): tách state machine tải danh sách (`Loading`, không phát `Empty` khi đang tải `REQ-002`, hủy lượt tải cũ khi tải/"Thử lại" chồng lấn `W-04`) sang `AppListSessionCoordinator.swift` trong `WinNestUsecase` (gắn `/// @ears`) kèm unit test đầy đủ trong `AppListSessionCoordinatorTests.swift`; `AppListViewModel.swift` trong `WinNestInterface` giữ vai trò lớp bọc `@MainActor` siêu mỏng gọi `AppListSessionCoordinator` và `AppIconLoaderPort` (tải icon bất đồng bộ theo dòng qua giới hạn tối đa 16 lượt song song của T007, không truy cập filesystem trực tiếp theo `ARCH-01`). Đạt unit test `AC-01`, `AC-02`, `AC-07` và biên dịch/lint sạch qua 3 lệnh swift.
- Layer and file boundary: `Sources/WinNestUsecase/AppList/AppListSessionCoordinator.swift`, `Tests/WinNestUsecaseTests/AppList/AppListSessionCoordinatorTests.swift`, `Sources/WinNestInterface/AppList/AppListViewModel.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T005.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI/Observation, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=app-list --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T009 — SwiftUI Views và `AppListAssembly` (Composition Root tách riêng)
- Intent reference: `REQ-001`–`REQ-013`, `REQ-017`, `PLAN.md` mục 3, Q1, Q2.
- Input and expected outcome: Tạo `AppListView.swift` (chuyển mạch `Loading`, `Empty`, `Populated` List A → Z, cảnh báo `CorruptedRecovered`, màn hình chặn `IncompatibleVersion` & `LoadBlockedError` không hiện List/`Empty`), `AppListRowView.swift` (icon/ảnh mặc định tải theo dòng, tên, phiên bản khi khác rỗng, badge phân biệt rõ `NotFoundOnDisk` vs `Inaccessible`), `AppListBlockedView.swift` (nút "Thử lại", `REQ-012` trỏ thẳng đường dẫn tương đối `~/Library/Application Support/WinNest/Backups/` không lộ PII), và `AppListAssembly.swift` (nối `JSONAppLibraryStore`, `LocalAppDiskProbe`, `MacOSAppIconLoader`, `LoadAppListUseCase`, `SaveAppEntryUseCase`, `AppListViewModel`). Không chạm file `embed-wine`.
- Layer and file boundary: `Sources/WinNestInterface/AppList/AppListView.swift`, `Sources/WinNestInterface/AppList/AppListRowView.swift`, `Sources/WinNestInterface/AppList/AppListBlockedView.swift`, `Sources/WinNestApp/AppListAssembly.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T004, T006, T007, T008.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: `/sdd-trace --feature=app-list` và `/sdd-sync --feature=app-list` sau T009.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T010 — Kiểm thử tay, đo hiệu năng thật trên macOS và báo cáo xác nhận
- Intent reference: `AC-01`–`AC-17`, `NFR-01` (đo thực tế 200 mục ≤ 500 ms trên ổ nội bộ và độ trễ ổ rời), `REQ-017` (kiểm soát không lộ PII trên UI thật).
- Input and expected outcome: Bộ tệp `library.json` mẫu (rỗng, 200 mục hợp lệ, hỏng cú pháp, `schemaVersion = 2`, > 5 MiB, đủ 5 bản trong `Backups/`, mục mất tệp vs mục thiếu quyền/ổ rời) chạy kiểm chứng trực quan trên macOS thật; ghi kết quả đo thời gian thực tế và minh chứng từng AC vào `.sdd/reviews/manual-test-app-list-<ngày>.md` để Human duyệt.
- Layer and file boundary: `.sdd/reviews/manual-test-app-list-<ngày>.md` (không sửa code).
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T009.
- Estimated effort: 2,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: N/A (kiểm thử tay và đo hiệu năng thật trên macOS với Human cho phép; automated tests đã chạy đủ ở T001–T009).
- Scope category: external side effect (tạo tệp mẫu trong môi trường thử cục bộ trên macOS).
- Human checkpoint: required; Human cho phép trước khi chạy thử tay và duyệt báo cáo.
- Shared contract and sync-back: `/sdd-sync --feature=app-list` sau T010; đồng bộ `AppEntry` Q1 vào `.sdd/shared_context.md` khi có đồng thuận của Người 2 và Tech Lead.
- High-risk review route: Human Final Review theo `Project Ownership: team`.
- Post-code review: N/A (không đổi code; post-code review của T001–T009 lập riêng tại `.sdd/reviews/post-code-app-list-<delivery>.md`).
- Execution readiness: single-owned; Human.

---

## 4. Thứ tự phụ thuộc và ước lượng

```text
[External: AGENTS.md A-01 + embed-wine/T001 + Re-approve Architecture Profile]
  └→ T001 (Domain + Shared)
       └→ T002 (Ports + Codec 2 pha + Fakes)
            ├─→ T003 (ParallelDiskProbeRunner) ──→ T005 (LoadAppListUseCase) ──→ T008 (Coordinator + ViewModel) ──┐
            ├─→ T004 (SaveAppEntryUseCase) ───────────────────────────────────────────────────────────────────────┼→ T009 (Views + Assembly) → T010 (Manual macOS Test)
            ├─→ T006 (JSONAppLibraryStore) ───────────────────────────────────────────────────────────────────────┤
            └─→ T007 (LocalAppDiskProbe + MacOSAppIconLoader) ────────────────────────────────────────────────────┘
```

| Nhóm | Task | Ước lượng |
| :--- | :--- | :--- |
| Domain & Shared | T001 | 3 giờ |
| Usecase (Ports, Codec, Probe, Save, Load) | T002 (3), T003 (3), T004 (3), T005 (3,5) | 12,5 giờ |
| Infrastructure (Store, Probe, Icon) | T006 (3,5), T007 (3,5) | 7 giờ |
| Interface & Assembly (gồm `AppListSessionCoordinator`) | T008 (3,5), T009 (3,5) | 7 giờ |
| Manual test & benchmark macOS | T010 | 2,5 giờ |
| **Tổng 10 task** | **Tất cả ≤ 3,5 giờ (`within-guideline`)** | **32 giờ** |

*(Ước lượng là sizing signal chưa tính thời gian review; không có task nào vượt 4 giờ và không cần sizing exception. Lưu ý: nhãn `parallel-owned` chỉ thể hiện không trùng file về mặt kỹ thuật, thực tế 1 người phụ trách `hyy04` sẽ triển khai tuần tự.)*

### Bảng ánh xạ `AC-01`–`AC-17` → Task (17/17 AC)

| AC | Task kiểm chứng | AC | Task kiểm chứng | AC | Task kiểm chứng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AC-01 | T003, T005, T008, T009, T010 | AC-07 | T007, T008, T009, T010 | AC-13 | T001, T004, T006, T010 |
| AC-02 | T005, T008, T009, T010 | AC-08 | T005, T006, T009, T010 | AC-14 | T001, T004 |
| AC-03 | T001, T005, T009, T010 | AC-09 | T002, T005, T009, T010 | AC-15 | T004, T006 |
| AC-04 | T003, T007, T010 | AC-10 | T002, T005, T006, T009, T010 | AC-16 | T005, T010 |
| AC-05 | T003, T005, T007, T009, T010 | AC-11 | T005, T006, T009, T010 | AC-17 | T001, T004, T005, T009, T010 |
| AC-06 | T003, T005, T007, T009, T010 | AC-12 | T005, T006, T009, T010 | | |

---

## 5. Rủi ro giao hàng

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| `embed-wine/T001` hoặc `AGENTS.md` (A-01) chậm mở khóa khung SPM | Cao | Đóng băng sẵn toàn bộ `CONTEXT`, `SPEC`, `PLAN`, `TASKS` của `app-list`; chuẩn bị trước dữ liệu mẫu và kịch bản T010 trong lúc chờ T001. |
| Phụ thuộc môi trường macOS có toolchain Swift 6 khi chạy 3 lệnh swift (`ENG-03`) | Cao | Chỉ gọi hoàn tất task khi đã có kết quả chạy thật 3 lệnh swift trên môi trường macOS có toolchain Swift 6 hoặc CI macOS đã verify; gom batch review gọn theo nhánh `feature/app-list`. |
| Profile mục 2.1 không có target `WinNestInterfaceTests` | Thấp | Đã chọn Phương án A ở T008: tách state machine tải danh sách (`Loading`, `W-04`) sang `AppListSessionCoordinator` trong `WinNestUsecase` có unit test đầy đủ; `AppListViewModel` chỉ là lớp bọc `@MainActor` siêu mỏng, kiểm thêm ở T010. |
| Lệch schema `AppEntry` (`Q1`) với `manifest.json` của Người 2 | Trung bình | Tách gọn `AppLibraryCodec` và `AppEntryNormalizer`; đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` ngay khi Người 2 + Tech Lead chốt `manifest.json`. |

---

## Current Handoff State

Chưa có Execution Record hoặc Action Record. `/add-execute` ghi tại đây sau khi `TASKS.md` được `APPROVED` và các điều kiện mục 2 hoàn tất.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/app-list/TASKS.md` v1.0.0 (`DRAFT`) — 10 task atomic (`T001`–`T010`), tổng ước lượng 32 giờ, mọi task đều `within-guideline` (≤ 3,5 giờ), phủ 17/17 AC
- Recommendation: Human reviewer xem xét và duyệt `.sdd/features/app-list/TASKS.md` v1.0.0 bằng `/sdd-review --feature=app-list --artifact=tasks --status=APPROVED ...`; sau khi `TASKS.md` được duyệt **và** điều kiện mục 2 (`AGENTS.md` A-01, `embed-wine/T001`, Human duyệt lại `.sdd/architecture-profile.md`) hoàn tất, bắt đầu thực thi bằng `/add-execute --feature=app-list --task=T001` (hoặc `--all`).
- Evidence: `.sdd/features/app-list/PLAN.md` v1.0.0 (`APPROVED`, `hyy04`, `2026-12-04T21:53:12+07:00`); `.sdd/features/app-list/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-04T21:42:17+07:00`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`, `nang`); `CONSTITUTION.md` v2.1.0 (`ENG-01`, `ENG-03`, `ARCH-01`, `DATA-01`, `SEC-01`, `ENG-02`); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`); `.sdd/features/embed-wine/TASKS.md` (ranh giới T001).
- Risks and assumptions: Toàn bộ `T001`–`T009` đang bị chặn bởi `embed-wine/T001` và re-approval Architecture Profile (không mở rộng ngoại lệ `ENG-03` sang `app-list`); T008 chọn Phương án A tách `AppListSessionCoordinator` vào `WinNestUsecase` để có unit test đầy đủ mà không sửa profile mục 2.1; `T006` dùng `O_NOFOLLOW` + `fstat` tránh TOCTOU race; `T007` giới hạn 16 lượt tải icon đồng thời và xử lý môi trường `root` khi test `chmod`; các task `parallel-owned` chỉ thể hiện không trùng file (1 người làm sẽ chạy tuần tự); `Q1 APPROVED ASSUMPTION` chưa mutate `.sdd/shared_context.md` cho tới khi Người 2 và Tech Lead đồng thuận.
- Alternatives considered: (1) Gộp `T003`+`T005` hoặc `T008`+`T009` — bị loại vì vượt ngưỡng ~4 giờ và khó kiểm chứng nguyên tử; (2) Tự thêm `WinNestInterfaceTests` vào `Package.swift` — bị loại vì thay đổi layout ngoài `.sdd/architecture-profile.md` mục 2.1 chưa được duyệt; (3) Áp ngoại lệ khởi tạo `ENG-03` cho `app-list` — bị loại vì `CONSTITUTION.md` chỉ cho phép đúng một task khởi tạo toàn repo (`embed-wine/T001`).
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/app-list/TASKS.md` v1.0.0 qua `/sdd-review` (lưu ý: phê duyệt `TASKS.md` chưa cấp execution grant; `/add-execute` chỉ chạy sau khi điều kiện mục 2 hoàn tất).

## Human Final Review

- Status: APPROVED
- Decision: Duyet TASKS.md v1.0.0 cho app-list (D1): 10 task atomic T001-T010 (tong 32 gio, moi task <= 3,5 gio within-guideline), phu du 17/17 AC; da chot Phuong an A cho T008 (AppListSessionCoordinator trong WinNestUsecase), dedup + test race timer 3s o T003, O_NOFOLLOW + fstat o T006, gioi han 16 icon loader dong thoi o T007, ownership doc lap cho hyy04 va giu dung external blockers ENG-03 o muc 2
- Reviewer: hyy04
- Reviewed at: 2026-12-04T22:25:26+07:00
- Follow-up: /add-execute --feature=app-list --task=T001 (sau khi hoan tat AGENTS.md A-01, embed-wine/T001 va duyet lai .sdd/architecture-profile.md)
