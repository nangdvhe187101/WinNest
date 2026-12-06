# TASKS — run-stop-app

# Version: 1.0.0
# Status: DRAFT
# Plan: `.sdd/features/run-stop-app/PLAN.md` v1.0.0 APPROVED (`hyy04`, `2026-12-06T21:04:40+07:00`)
# Spec: `.sdd/features/run-stop-app/SPEC.md` v1.0.0 APPROVED & LOCKED (`hyy04`, `2026-12-06T20:56:20+07:00`)
# Feature: run-stop-app
# Owner: Người 3 (hyy04)
# Depth: DETAILED · Risk posture: elevated
# Ngày tạo: 2026-12-06

---

## 1. Quy ước chung

- **Exact approved verification commands** (`.sdd/architecture-profile.md` v2.0.0 mục 3.1, `APPROVED`): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. Gọi tắt là **"3 lệnh swift"**; chạy đủ cả 3 lệnh theo đúng thứ tự trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify).
- **Không dùng ngoại lệ khởi tạo `ENG-03`:** Theo `CONSTITUTION.md` v2.1.0 `ENG-03` (RFC-002), ngoại lệ khởi tạo chỉ áp dụng đúng một lần cho `embed-wine/T001`. Mọi task code của `run-stop-app` đều `blockedBy` mốc `embed-wine/T001` hoàn tất, Human duyệt lại `.sdd/architecture-profile.md` và các thành phần lõi của D1, D5 và A2.
- **Ownership & vận hành (`Project Ownership: team`, `Agent Execution: direct`):** Người 3 (`hyy04`) là Feature Owner chịu trách nhiệm trọn bộ các task `run-stop-app` (`T001`–`T008`); 3 lệnh swift và kiểm thử tay thực hiện trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify).
- **Traceability (`ENG-01`) & quy ước `W-01`:** Mọi business method trong `WinNestUsecase` phải gắn `/// @ears .sdd/features/run-stop-app/SPEC.md#REQ-XXX`; mọi tham chiếu tới thông báo truy cập tệp một lần của A2 phải ghi tường minh `wine-run-exe#REQ-004` để không nhầm với `run-stop-app#REQ-004`.
- **Ranh giới file & kích thước code (`ARCH-01`):** Toàn bộ file đặt dưới thư mục con `RunStopApp/` và `RunStopAssembly.swift` (không chạm file đã khoá của `AppList/`, `DeleteApp/`, `embed-wine` hay `wine-run-exe`); `WinNestUsecase` chỉ trao đổi dữ liệu thuần (tuyệt đối 0 SwiftUI/AppKit); mỗi source file ≤ 200 dòng, function/method ≤ 50 dòng (`.sdd/constraints/global.md` §3). Không thêm test target ngoài 3 test target trong profile mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`).
- **High-risk review route (`Depth: DETAILED`, `Risk posture: elevated`, `DATA-01`):** `Human Final Review` bắt buộc qua `/sdd-review`; post-code review bắt buộc tại `.sdd/reviews/post-code-run-stop-app-<delivery>.md` cho mọi delivery thay đổi `Sources/` hoặc `Tests/`; **kiểm thử tay T008 chỉ dùng ứng dụng mẫu thử nghiệm (tuyệt đối không thử dừng cưỡng bức trên ứng dụng đang chứa dữ liệu thật của người dùng) và bắt buộc có Human checkpoint trước khi chạy**.
- **Shared contract:** Không task code nào tự sửa `.sdd/shared_context.md`; các điểm `pending decision` (adapter A7 khi A7 có SDD) do Người 3 (`hyy04`) đồng bộ qua `/sdd-sync`.

---

## 2. Điều kiện tiên quyết trước khi chạy `/add-execute` (External Blockers)

1. Merge PR `chore/approve-agents-edit` để cập nhật `AGENTS.md` trên `main` từ v2.0.0 lên v2.1.0 (mở 5 path Swift theo A-01).
2. `embed-wine/T001` hoàn tất tạo `Package.swift`, 6 target SPM và 3 test target theo `.sdd/architecture-profile.md` mục 2.1, và Human đã duyệt lại `.sdd/architecture-profile.md` với evidence chạy thật trong repository.
3. Các thành phần lõi của feature phụ thuộc sẵn sàng: D1 `app-list` (`T001` `AppEntry`/`AppAvailability`, `T008` `AppListViewModel`), D5 `delete-app` (`T007` `InMemoryRunningAppRegistry`, trạng thái khoá xoá), và A2 `wine-run-exe` (`StartupCheckUseCase`, `FolderScanUseCase`, `RunSessionUseCase`, `PreferencesPort`).
4. `.sdd/features/run-stop-app/TASKS.md` này đạt `Human Final Review: APPROVED`.

---

## 3. Tasks

### T001 — Mô hình Domain 7 trạng thái, Luật `RunStopPolicy` và Thông điệp an toàn `RunStopMessages`
- Intent reference: Intent Packet WHAT/DoD; `SPEC.md` mục 5; `REQ-001`, `REQ-002`, `REQ-003`, `REQ-021`, `REQ-022`, `REQ-023`, `REQ-024`, `REQ-025`; `PLAN.md` Q2, Q3.
- Input and expected outcome: Khung SPM + `app-list/T001` sẵn sàng → tạo `RunStopModels.swift` (`RunLifecycleState` 7 trạng thái tách bạch, `AppRunControlState`, `StopConfirmationKind`, `RunDisabledReason`, `ProcessLivenessResult`, `ExecutablePickOutcome`), `RunStopPolicy.swift` (bất biến `isAppRunning` cho D5 `true` ⇔ `{Preparing, Running, Stopping, StopFailed}`, điều kiện vô hiệu nút Chạy kèm lý do `REQ-003`, quy tắc chống bấm trùng tại `StopFailed` `REQ-023`, quy tắc ưu tiên kết quả OS của A7 cho truy vấn chủ động `REQ-021`/`022`) và `RunStopMessages.swift` (`RunStopError` & thông điệp tiếng Việt tĩnh an toàn, kế thừa câu chuẩn `wine-run-exe` `REQ-007` cho `LaunchFailed`, tuyệt đối 0 "Wine"/logo/stack trace/PII); unit test đạt `AC-01`, `AC-02`, `AC-03`, `AC-16` (phần policy), `AC-17`.
- Layer and file boundary: `Sources/WinNestDomain/RunStopApp/RunStopModels.swift`, `Sources/WinNestDomain/RunStopApp/RunStopPolicy.swift`, `Sources/WinNestShared/RunStopApp/RunStopMessages.swift`, `Tests/WinNestDomainTests/RunStopApp/RunStopPolicyTests.swift`, `Tests/WinNestDomainTests/RunStopApp/RunStopMessagesTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: điều kiện mục 2 (`embed-wine/T001` + re-approval Architecture Profile + `app-list/T001`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`).
- Scope category: none (pure domain rules & safe messages).
- Human checkpoint: required; xác nhận bất biến `isAppRunning` cho `StopFailed`, ưu tiên A7 và không lộ "Wine"/PII trong post-code review.
- Shared contract and sync-back: none (chỉ đọc `AppEntry`/`AppAvailability` của D1); `/sdd-trace` N/A (Domain/Shared).
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required (thay đổi `Sources/`, `Tests/`).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T002 — Ports thuần dữ liệu (`ARCH-01`), Fake Ports và `ResolveExecutableUseCase`
- Intent reference: `REQ-004`, `REQ-005`, `REQ-006`, `REQ-007`, `REQ-008`, `NFR-03`; `PLAN.md` mục 2, 3, Q1, Q4, `W-02`.
- Input and expected outcome: Tạo `RunStopPorts.swift` hoàn toàn thuần dữ liệu (tuyệt đối 0 SwiftUI/AppKit theo `ARCH-01`: `RememberedExecutableStorePort`, `ExecutableContainmentPort`, `AppLauncherPort` với `scanAndPickExecutable` trả `ExecutablePickOutcome.selected(relativePath)` — **đường dẫn tương đối tính từ `bundlePath`** — hoặc `.cancelled` qua `async`, `ProcessStopServicePort`, `RunningAppSyncPort`, `AppDeleteLockStatusPort`, `RunStopClockPort`), `ResolveExecutableUseCase.swift` gắn `/// @ears` (xử lý mục trỏ thẳng `.exe` vs mục thư mục, đọc tệp ghi nhớ riêng theo `appId`, `REQ-006` lỗi đọc/> 1 MiB/symlink/hỏng/thoát `bundlePath` → bỏ qua & mở chọn lại, giữ `Idle` khi chọn tệp, lưu ghi nhớ không sửa `library.json` D1/D5, `REQ-007` lỗi ghi vẫn tiếp tục chạy + cảnh báo nhẹ, `REQ-008` huỷ chọn hoặc D5 xoá lúc đang chọn → `Idle`), bộ port giả `RunStopFakes.swift` và unit test đạt `AC-04` (phần resolve), `AC-05`, `AC-06`, `AC-07`, `AC-08` (**bắt buộc có unit test từ chối khi trình chọn trả đường dẫn tuyệt đối hoặc đường dẫn thoát ra ngoài thư mục ứng dụng `bundlePath`**).
- Layer and file boundary: `Sources/WinNestUsecase/RunStopApp/RunStopPorts.swift`, `Sources/WinNestUsecase/RunStopApp/ResolveExecutableUseCase.swift`, `Tests/WinNestUsecaseTests/RunStopApp/RunStopFakes.swift`, `Tests/WinNestUsecaseTests/RunStopApp/ResolveExecutableUseCaseTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T001.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: persistence schema / business-data mutation (quy tắc đọc/ghi tệp ghi nhớ riêng `app-executables.json`).
- Human checkpoint: required; xác nhận ranh giới thuần dữ liệu `ARCH-01` và tách lỗi đọc/ghi (`REQ-006`/`007`) trong post-code review.
- Shared contract and sync-back: định nghĩa `ProcessStopServicePort` (`pending decision` với A7, chưa mutate `.sdd/shared_context.md`); `/sdd-trace --feature=run-stop-app --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003a — `LaunchAppFromListUseCase` (Khởi chạy, `wine-run-exe#REQ-004`, TOCTOU & Đồng bộ D5)
- Intent reference: `REQ-002`, `REQ-003`, `REQ-004`, `REQ-008`, `REQ-009`, `REQ-010`, `REQ-011`, `REQ-012`, `NFR-02`, `W-01`; `PLAN.md` mục 5 (luồng 1).
- Input and expected outcome: Tạo `LaunchAppFromListUseCase.swift` gắn `/// @ears` (ghi tường minh `wine-run-exe#REQ-004` theo `W-01`): đảm bảo đường dẫn tệp chạy đã chọn là đường dẫn tương đối hợp lệ bên trong `bundlePath` (`ExecutablePickOutcome.selected(relativePath)` — từ chối đường dẫn tuyệt đối hoặc thoát `bundlePath`), hoàn tất thông báo truy cập tệp một lần (`wine-run-exe#REQ-004`; huỷ hoặc D5 xoá lúc mở → `Idle`, `REQ-008`), kiểm tra lại toàn bộ điều kiện ngay trước lúc khởi chạy chống TOCTOU (`REQ-009`: runtime sẵn sàng, đĩa khả dụng, không bị D5 khoá, tối đa 1 phiên/mục), chuyển `Preparing` (không có nút hủy/dừng, `REQ-010`) kèm `RunningAppSyncPort.markRunning(appId)`, gọi `AppLauncherPort.startSession`, xử lý tín hiệu `Running` (`REQ-011`) và `LaunchFailed` (`REQ-012`, gỡ cờ D5, thông báo chuẩn không "Wine"). Unit test đạt `AC-02`, `AC-04` (ngưỡng ≤ 200 ms qua port giả chỉ kiểm phần logic điều phối; số đo phản hồi UI thật thực hiện ở T008), `AC-08`, `AC-09`, `AC-10`, `AC-11`, **gồm unit test từ chối đường dẫn tuyệt đối/thoát `bundlePath`**.
- Layer and file boundary: `Sources/WinNestUsecase/RunStopApp/LaunchAppFromListUseCase.swift`, `Tests/WinNestUsecaseTests/RunStopApp/LaunchAppFromListUseCaseTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: external / irreversible side effect (điều phối khởi chạy ứng dụng Windows và đồng bộ D5).
- Human checkpoint: required; xác nhận chống TOCTOU `REQ-009` và đồng bộ D5 trong post-code review.
- Shared contract and sync-back: tương thích `RunningAppStatusPort` của D5; `/sdd-trace --feature=run-stop-app --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff (không trùng file boundary với T003b); direct; exclusive boundary trên.

### T003b — `StopAppFromListUseCase` và `StopTimeoutRunner` (Dừng êm 10s, Cưỡng bức 5s & Kiểm tra lại 3s)
- Intent reference: `REQ-013`, `REQ-014`, `REQ-015`, `REQ-016`, `REQ-017`, `REQ-018`, `REQ-019`, `REQ-020`, `REQ-021`, `REQ-022`, `NFR-01`, `W-03`; `PLAN.md` mục 2, 5 (luồng 2–3), Q3.
- Input and expected outcome: Tạo `StopTimeoutRunner.swift` (single guarded `withCheckedContinuation` + `RunStopClockPort` cho 3 ngưỡng bất đồng bộ không đơ UI: **10 giây** dừng êm, **5 giây** dừng cưỡng bức, **3 giây** truy vấn chủ động `checkProcessAlive` theo chi tiết thực thi `W-03`) và `StopAppFromListUseCase.swift` gắn `/// @ears`: thực thi dừng êm/cưỡng bức qua `ProcessStopServicePort`, lỗi/quá hạn → `StopFailed` (giữ `markRunning(appId)` chặn D5), chỉ mở dừng cưỡng bức khi `supportsForceStop == true`, và "Kiểm tra lại trạng thái" ưu tiên kết quả kiểm tra mức OS từ A7 (`.exited` → `Exited` + gỡ cờ D5; `.alive`/`.unknown`/quá 3s → giữ `StopFailed` + hướng dẫn đóng thủ công). Unit test (gồm race giữa timer và kết quả A7 ở cả 2 thứ tự, **và unit test bấm "Kiểm tra lại trạng thái" nhiều lần liên tiếp với stub/port trả `.unknown` hoặc quá hạn 3 giây bảo đảm mỗi lượt tự dọn sạch, không để tác vụ tồn đọng**) đạt `AC-12` (phần dừng), `AC-13`, `AC-14`, `AC-15`.
- Layer and file boundary: `Sources/WinNestUsecase/RunStopApp/StopTimeoutRunner.swift`, `Sources/WinNestUsecase/RunStopApp/StopAppFromListUseCase.swift`, `Tests/WinNestUsecaseTests/RunStopApp/StopAppFromListUseCaseTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: external / irreversible side effect (điều phối dừng êm/cưỡng bức ứng dụng Windows).
- Human checkpoint: required; xác nhận xác nhận 2 lớp, bất biến `StopFailed` chặn D5 và ưu tiên A7 ở `REQ-021`/`022` trong post-code review.
- Shared contract and sync-back: tiêu thụ `ProcessStopServicePort` (A7 `pending decision`); `/sdd-trace --feature=run-stop-app --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `DATA-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff (không trùng file boundary với T003a); direct; exclusive boundary trên.

### T004 — `RunStopFlowController` (State Machine 7 trạng thái, Chống bấm trùng & Race A2/A7/D5)
- Intent reference: `REQ-001`, `REQ-002`, `REQ-010`–`REQ-015`, `REQ-021`–`REQ-023`, `NFR-02`, `W-03`; `PLAN.md` mục 2, 5, Q3.
- Input and expected outcome: Tạo `RunStopFlowController.swift` gắn `/// @ears` (đặt trong `WinNestUsecase` để unit-test 100% không cần `WinNestInterfaceTests`): quản lý state machine 7 trạng thái độc lập cho từng `appId` (chạy song song nhiều ứng dụng khác nhau, tối đa 1 phiên/mục), giữ `Idle` khi chọn tệp/`wine-run-exe#REQ-004`, quản lý hộp thoại xác nhận dừng lần 1 & lần 2 (`REQ-014`/`015`/`018`), chống bấm trùng nút Chạy và cho phép nhóm nút dừng/kiểm tra tại `StopFailed` nhưng bỏ qua bấm trùng khi hộp thoại mở/`Stopping`/`isRevalidatingStatus` (`REQ-023`), **xử lý sự kiện kết thúc chủ động từ A2 là bằng chứng đủ chuyển ngay sang `Exited`** (tự đóng hộp thoại dừng nếu mở, huỷ `isRevalidatingStatus` theo `W-03`, gỡ cờ D5 — kể cả từ `Preparing`, `Stopping` hoặc thoát muộn ở `StopFailed`, `REQ-013`). Unit test đạt `AC-01`, `AC-02`, `AC-04` (ngưỡng 200 ms qua port giả chỉ kiểm phần logic điều phối; số đo phản hồi UI thật thực hiện ở T008), `AC-10`, `AC-12`, `AC-13`, `AC-14`, `AC-15` (race sự kiện A2 cắt ngang `isRevalidatingStatus`), `AC-16`.
- Layer and file boundary: `Sources/WinNestUsecase/RunStopApp/RunStopFlowController.swift`, `Tests/WinNestUsecaseTests/RunStopApp/RunStopFlowControllerTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T003a, T003b.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: persistence schema / business-data mutation (đồng bộ trạng thái phiên và cờ đang chạy D5).
- Human checkpoint: required; xác nhận đầy đủ bảng chuyển 7 trạng thái, race A2 cắt ngang `W-03` và `REQ-023` trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=run-stop-app --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T005 — Infrastructure `JSONRememberedExecutableStore` (`O_NOFOLLOW` ≤ 1 MiB) & `LocalExecutableContainmentValidator`
- Intent reference: `REQ-005`, `REQ-006`, `REQ-007`, `NFR-03`, `NFR-04`, `PLAN.md` Q1, `W-02`.
- Input and expected outcome: Tạo `JSONRememberedExecutableStore.swift` trên `~/Library/Application Support/WinNest/app-executables.json` (`schemaVersion: 1`, `last-write-wins` cho tệp ghi nhớ phụ Q1: mở bằng `O_NOFOLLOW` + `fstat` kiểm ≤ 1 MiB, từ chối mọi symlink khi đọc/ghi, ghi tệp tạm cùng volume + thay thế nguyên tử, lỗi đọc/hỏng trả rỗng không sập) và `LocalExecutableContainmentValidator.swift` (`realpath` + walk `lstat` từng thành phần từ `bundlePath`, từ chối `..`, symlink thoát thư mục, gói `.app`, tệp không phải `.exe`, hỗ trợ đường dẫn có dấu tiếng Việt và khoảng trắng). Integration test trên thư mục tạm đạt `AC-06`, `AC-07`, `AC-18` (đường dẫn tiếng Việt/khoảng trắng; ca test quyền `chmod` bỏ qua hoặc dùng giả lập khi `geteuid() == 0`).
- Layer and file boundary: `Sources/WinNestInfrastructure/RunStopApp/JSONRememberedExecutableStore.swift`, `Sources/WinNestInfrastructure/RunStopApp/LocalExecutableContainmentValidator.swift`, `Tests/WinNestInfrastructureTests/RunStopApp/JSONRememberedExecutableStoreTests.swift`, `Tests/WinNestInfrastructureTests/RunStopApp/LocalExecutableContainmentValidatorTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation (`Codable`, `FileManager`), Darwin/POSIX (`O_NOFOLLOW`, `fstat`, `lstat`, `realpath`), Swift Testing; 3 lệnh swift.
- Scope category: persistence schema / business-data mutation (đọc/ghi cục bộ `app-executables.json`).
- Human checkpoint: required; kiểm chứng integration test symlink, > 1 MiB, containment `realpath`/`lstat` và ghi nguyên tử trong post-code review.
- Shared contract and sync-back: chốt định dạng cục bộ riêng của D2 (không chạm `library.json`); `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `DATA-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff (không trùng file boundary với T006); direct; exclusive boundary trên.

### T006 — Infrastructure Adapters A2/D5 (`WineRunExeLauncherAdapter`, `DeleteLockSyncAdapter`) & Stub A7 (`UnavailableProcessStopService`)
- Intent reference: `REQ-002`–`REQ-004`, `REQ-008`–`REQ-022`, `NFR-04`, `PLAN.md` Q2, Q4.
- Input and expected outcome: Tạo `WineRunExeLauncherAdapter.swift` (nối `StartupCheckUseCase`, `PreferencesPort`, `FolderScanUseCase`, `RunSessionUseCase` của A2; ủy quyền trình chọn UI cho closure thuần dữ liệu từ Interface/Assembly theo `ARCH-01`), `DeleteLockSyncAdapter.swift` (ghi/gỡ trạng thái đang chạy 1-1 vào `InMemoryRunningAppRegistry` của D5 & đọc khoá `Deleting`/`pendingTimedOutTrashIds` của D5 mà không sửa file nguồn D5) và `UnavailableProcessStopService.swift` (stub mặc định A7 trả `supportsForceStop = false` và `checkProcessAlive = .unknown` có chủ đích). Integration/unit test trong `WinNestInfrastructureTests` đạt `AC-02`, `AC-04`, `AC-12`, `AC-14`, `AC-18`, **bắt buộc có test xác nhận `UnavailableProcessStopService` giữ `StopFailed` và tiếp tục chặn D5 đến hết phiên khi không có sự kiện thoát từ A2 (`REQ-020`, Q2), cùng unit test bấm "Kiểm tra lại trạng thái" nhiều lần liên tiếp với stub A7 bảo đảm mỗi lượt timeout 3 giây tự dọn sạch, không để tác vụ tồn đọng**.
- Layer and file boundary: `Sources/WinNestInfrastructure/RunStopApp/WineRunExeLauncherAdapter.swift`, `Sources/WinNestInfrastructure/RunStopApp/DeleteLockSyncAdapter.swift`, `Sources/WinNestInfrastructure/RunStopApp/UnavailableProcessStopService.swift`, `Tests/WinNestInfrastructureTests/RunStopApp/RunStopAdaptersTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002, `delete-app/T007` (`InMemoryRunningAppRegistry`), `wine-run-exe` core (`RunSessionUseCase`, `FolderScanUseCase`, `StartupCheckUseCase`, `PreferencesPort`).
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation, Swift Testing; 3 lệnh swift.
- Scope category: external / irreversible side effect (adapter kết nối khởi chạy A2, đồng bộ D5 và stub A7).
- Human checkpoint: required; xác nhận test stub A7 giữ `StopFailed` chặn D5 và không sửa file nguồn D5/A2 trong post-code review.
- Shared contract and sync-back: tương thích `InMemoryRunningAppRegistry` (D5); A7 giữ `pending decision`; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff (không trùng file boundary với T005); direct; exclusive boundary trên.

### T007a — `RunStopViewModel` (`@MainActor` Wrapper gắn kết `RunStopFlowController`, Trình chọn UI & D1/D5)
- Intent reference: `REQ-001`–`REQ-025`, `NFR-02`, `PLAN.md` mục 3, 8, 9 (tách riêng T007 giữ mọi task ≤ 3,5 giờ).
- Input and expected outcome: Tạo `RunStopViewModel.swift` (`@MainActor` Observable bọc mỏng `RunStopFlowController` — tuyệt đối không truy cập filesystem hay tiến trình trực tiếp theo `ARCH-01`), xuất trạng thái 7 vòng đời theo từng `appId`, cung cấp trình chọn tệp UI (trả `ExecutablePickOutcome` thuần về `AppLauncherPort`), điều phối hộp thoại xác nhận dừng êm/cưỡng bức, trạng thái `isRevalidatingStatus` và liên kết mở đường dẫn nhật ký phiên `Exited`. Biên dịch và lint sạch bằng 3 lệnh swift.
- Layer and file boundary: `Sources/WinNestInterface/RunStopApp/RunStopViewModel.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T004, `app-list/T008` (`AppListViewModel`).
- Estimated effort: 2,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI/Observation; 3 lệnh swift.
- Scope category: none (thin UI state binding).
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=run-stop-app --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T007b — SwiftUI Views (`AppRunControlsView`, `StopConfirmationDialog`) và `RunStopAssembly`
- Intent reference: `REQ-001`–`REQ-025`, `PLAN.md` Q1, Q2, Q4.
- Input and expected outcome: Tạo `AppRunControlsView.swift` (nút Chạy/Dừng/Thử dừng lại/Dừng cưỡng bức/Kiểm tra lại trạng thái, nhãn 7 trạng thái tách bạch, lý do vô hiệu nút Chạy + đường tới luồng chuẩn bị runtime khi chưa sẵn sàng, "Đang chuẩn bị" + "Lần đầu có thể mất vài phút" và ẩn/vô hiệu nút hủy/Dừng khi `Preparing`, liên kết mở log phiên `Exited` trung tính), `StopConfirmationDialog.swift` (hộp thoại lần 1 cảnh báo mất dữ liệu chưa lưu cho dừng êm; hộp thoại lần 2 cảnh báo rõ hơn mất dữ liệu ngay lập tức cho dừng cưỡng bức; hướng dẫn đóng thủ công qua cửa sổ ứng dụng / Activity Monitor / mở lại WinNest; tuyệt đối 0 chữ "Wine"/logo, 0 stack trace/PII theo `REQ-024`/`025`), và `RunStopAssembly.swift` (composition root riêng nối `app-executables.json`, adapter T005–T006, trình chọn UI, A2, D1, D5 và stub/adapter A7). Không chạm file `AppList/`, `DeleteApp/`, `embed-wine` hay `wine-run-exe`.
- Layer and file boundary: `Sources/WinNestInterface/RunStopApp/AppRunControlsView.swift`, `Sources/WinNestInterface/RunStopApp/StopConfirmationDialog.swift`, `Sources/WinNestApp/RunStopAssembly.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T005, T006, T007a.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI; 3 lệnh swift.
- Scope category: none (UI presentation & composition root wiring).
- Human checkpoint: required; xác nhận không lộ "Wine"/logo/PII và đầy đủ cảnh báo 2 lớp trong post-code review.
- Shared contract and sync-back: chạy `/sdd-trace --feature=run-stop-app` và `/sdd-sync --feature=run-stop-app` sau T007b.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T008 — Kiểm thử tay trên macOS (Chỉ ứng dụng mẫu thử nghiệm, Human Checkpoint bắt buộc)
- Intent reference: `AC-01`–`AC-18`, `NFR-01` (đo thực tế dừng êm 10s / cưỡng bức 5s khi có A7), `NFR-02` (đo phản hồi ≤ 200 ms & cập nhật ≤ 500 ms), `NFR-04` (đường dẫn tiếng Việt/khoảng trắng, `wine-run-exe` `REQ-009`/`010`), `REQ-024`, `REQ-025`.
- Input and expected outcome: **Chỉ dùng ứng dụng mẫu thử nghiệm cô lập (ví dụ ứng dụng portable mẫu) — tuyệt đối không thử dừng cưỡng bức trên ứng dụng đang chứa dữ liệu thật của người dùng.** Sau khi nhận Human checkpoint cho phép rõ ràng, chạy checklist trực quan trên macOS kiểm chứng toàn bộ `AC-01`–`AC-18` (2 ứng dụng chạy song song vs tối đa 1 phiên/mục, chọn & ghi nhớ tệp chính lần đầu, `Preparing` không có nút hủy, xác nhận dừng êm/cưỡng bức 2 lớp, `StopFailed` chặn D5 và nút "Kiểm tra lại trạng thái", không "Wine"/logo/PII, đường dẫn có dấu, thoát WinNest không dừng phiên & mở lại không hiện phiên cũ), ghi kết quả và số đo vào `.sdd/reviews/manual-test-run-stop-app-<ngày>.md` để Human duyệt.
- Layer and file boundary: `.sdd/reviews/manual-test-run-stop-app-<ngày>.md` (không sửa source code).
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T007b.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: N/A (kiểm thử tay trên ứng dụng mẫu thử nghiệm với Human checkpoint bắt buộc; automated tests đã chạy đủ ở T001–T007b bằng 3 lệnh swift).
- Scope category: external / irreversible side effect (chạy/dừng ứng dụng mẫu thử nghiệm trên macOS).
- Human checkpoint: required; **bắt buộc Human cho phép rõ ràng trước khi bắt đầu T008** và duyệt báo cáo sau khi chạy.
- Shared contract and sync-back: `/sdd-sync --feature=run-stop-app` sau T008; đồng bộ adapter A7 khi A7 có SDD.
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`, `DATA-01`).
- Post-code review: N/A (không đổi source code; post-code review của T001–T007b lập riêng tại `.sdd/reviews/post-code-run-stop-app-<delivery>.md`).
- Execution readiness: single-owned; Human.

---

## 4. Thứ tự phụ thuộc và ước lượng

```text
[External: Merge PR chore/approve-agents-edit (AGENTS.md v2.1.0) + embed-wine/T001 + Re-approve Architecture Profile + core D1/D5/A2]
  └→ T001 (Domain + Shared: Models, Policy, Messages)
       └→ T002 (Ports thuần dữ liệu + Fakes + ResolveExecutableUseCase)
            ├─→ T003a (LaunchAppFromListUseCase) ──┐
            ├─→ T003b (Stop + Timeout + Revalidate)┴→ T004 (RunStopFlowController) → T007a (RunStopViewModel) ──┐
            ├─→ T005 (JSONRememberedExecutableStore + Containment) ─────────────────────────────────────────────┼→ T007b (Views + Assembly) → T008 (Manual macOS Test)
            └─→ T006 (Adapters A2/D5 + Stub A7) ───────────────────────────────────────────────────────────────┘
```

| Nhóm | Task | Ước lượng |
| :--- | :--- | :--- |
| Domain & Shared | T001 (3) | 3 giờ |
| Usecase (Ports, Resolve, Launch, Stop/Revalidate, Controller) | T002 (3), T003a (3), T003b (3,5), T004 (3,5) | 13 giờ |
| Infrastructure (Store + Containment, Adapters A2/D5 + Stub A7) | T005 (3,5), T006 (3,5) | 7 giờ |
| Interface & Assembly (đã tách ViewModel vs Views/Assembly) | T007a (2,5), T007b (3,5) | 6 giờ |
| Manual macOS test (chỉ ứng dụng mẫu thử nghiệm) | T008 (3) | 3 giờ |
| **Tổng 10 task** | **Tất cả ≤ 3,5 giờ (`within-guideline`)** | **32 giờ** |

*(Ước lượng là sizing signal chưa tính thời gian review; không có task nào vượt 3,5 giờ và không cần sizing exception. Toàn bộ task code dùng `sequential-handoff` nhất quán với D5 cho 1 người phụ trách `hyy04` ở chế độ `direct`, riêng các cặp `T003a`/`T003b` và `T005`/`T006` vẫn giữ ranh giới file hoàn toàn không trùng nhau.)*

### Bảng ánh xạ `AC-01`–`AC-18` → Task (18/18 AC)

| AC | Task kiểm chứng | AC | Task kiểm chứng | AC | Task kiểm chứng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AC-01 | T001, T004, T007b, T008 | AC-07 | T002, T005, T008 | AC-13 | T003b, T004, T007b, T008 |
| AC-02 | T001, T003a, T004, T006, T008 | AC-08 | T002, T003a, T007b, T008 | AC-14 | T003b, T004, T006, T007b, T008 |
| AC-03 | T001, T007b, T008 | AC-09 | T003a, T008 | AC-15 | T003b, T004, T007b, T008 |
| AC-04 | T002, T003a, T004 *(≤ 200 ms port giả = logic điều phối)*, T006, T007b, T008 *(đo UI thật)* | AC-10 | T003a, T004, T007b, T008 | AC-16 | T001, T004, T008 |
| AC-05 | T002, T007a, T007b, T008 | AC-11 | T003a, T007b, T008 | AC-17 | T001, T007b, T008 |
| AC-06 | T002, T005, T008 | AC-12 | T003b, T004, T006, T008 | AC-18 | T005, T006, T008 |

---

## 5. Rủi ro giao hàng

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| `embed-wine/T001` hoặc thành phần lõi D1/D5/A2 chậm hoàn tất | Cao | Đóng băng sẵn toàn bộ `CONTEXT`, `SPEC`, `PLAN`, `TASKS` của `run-stop-app`; chuẩn bị trước kịch bản thử tay T008 với ứng dụng portable mẫu trong lúc chờ. |
| A7 chưa có SDD/triển khai thật tại thời điểm D2 chạy thử | Cao | T006 ship stub `UnavailableProcessStopService` (`supportsForceStop = false`, `.unknown`) có test xác nhận giữ `StopFailed` chặn D5 an toàn; mọi nhánh A7 thật kiểm chứng 100% bằng port giả ở T003b/T004 và gắn adapter thật khi A7 sẵn sàng. |
| Rủi ro mất dữ liệu chưa lưu khi thử tay T008 (`DATA-01`) | Trung bình | Ràng buộc cứng T008 chỉ dùng ứng dụng mẫu thử nghiệm, tuyệt đối cấm thử dừng cưỡng bức trên ứng dụng chứa dữ liệu thật, và bắt buộc có Human checkpoint trước khi chạy. |
| Phụ thuộc máy macOS có Swift 6 để chạy 3 lệnh swift và test POSIX (`ENG-03`) | Cao | Chỉ đánh dấu hoàn tất task khi có kết quả chạy thật 3 lệnh swift trên macOS hoặc CI macOS đã verify; gom review gọn trên nhánh `feature/run-stop-app`. |

---

## Current Handoff State

Chưa có Execution Record hoặc Action Record. `/add-execute` ghi tại đây sau khi `TASKS.md` được `APPROVED` và các điều kiện mục 2 hoàn tất.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/run-stop-app/TASKS.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`) — 10 task atomic (`T001`, `T002`, `T003a`, `T003b`, `T004`, `T005`, `T006`, `T007a`, `T007b`, `T008`), tổng ước lượng 32 giờ, mọi task đều ≤ 3,5 giờ (`within-guideline`), phủ đủ 18/18 AC
- Recommendation: Người 3 (`hyy04`) xem xét và duyệt `.sdd/features/run-stop-app/TASKS.md` v1.0.0 bằng `/sdd-review --feature=run-stop-app --artifact=tasks --status=APPROVED ...`; sau đó hoàn tất chuỗi kiểm định `/sdd-audit --feature=run-stop-app`, `/sdd-trace --feature=run-stop-app --diff`, `/sdd-sync --feature=run-stop-app` và `/git-validate --scope=commit --feature=run-stop-app`. Chỉ chạy `/add-execute --feature=run-stop-app --task=T001` sau khi `TASKS.md` đạt `APPROVED` **và** các điều kiện mục 2 hoàn tất.
- Evidence: `.sdd/features/run-stop-app/PLAN.md` v1.0.0 (`APPROVED`, `hyy04`, `2026-12-06T21:04:40+07:00`); `.sdd/features/run-stop-app/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-06T20:56:20+07:00`); `.sdd/features/run-stop-app/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-run-stop-app.md` (`PASS & APPROVED`, `W-01`–`W-03`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`, `nang`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0 trên `main` (chờ merge PR `chore/approve-agents-edit` lên v2.1.0); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`).
- Risks and assumptions: Toàn bộ task code `T001`–`T007b` đang bị chặn bởi merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), `embed-wine/T001`, re-approval Architecture Profile và các thành phần lõi D1/D5/A2 (không áp ngoại lệ `ENG-03` cho `run-stop-app`); đã tách `T003a`/`T003b` và `T007a`/`T007b` để mọi task ≤ 3,5 giờ và không trùng file boundary; T002/T003a kiểm chặt `ExecutablePickOutcome.selected(relativePath)` (từ chối đường dẫn tuyệt đối/thoát `bundlePath`); T003b/T006 kiểm dọn sạch tác vụ sau nhiều lượt timeout 3s với stub A7; ngưỡng 200 ms ở T003a/T004 chỉ kiểm logic điều phối (số đo UI thật ở T008); T008 chỉ dùng ứng dụng mẫu thử nghiệm sau Human checkpoint; chưa mutate `.sdd/shared_context.md`.
- Alternatives considered: (1) Gộp `T003a`+`T003b` hoặc `T007a`+`T007b` — bị loại vì vượt ngưỡng 3,5–4 giờ; (2) Thêm `WinNestInterfaceTests` — bị loại để giữ nguyên 3 test target trong Architecture Profile mục 2.1, thay bằng đặt `RunStopFlowController` trong `WinNestUsecase` (T004); (3) Sửa trực tiếp file D1/D5/A2 — bị loại để bảo toàn artifact đã khoá.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/run-stop-app/TASKS.md` v1.0.0 qua `/sdd-review` (lưu ý: phê duyệt `TASKS.md` chưa cấp execution grant; `/add-execute` chỉ chạy sau khi các điều kiện mục 2 hoàn tất).

## Human Final Review

- Status: APPROVED
- Decision: Duyet TASKS.md v1.0.0 cho run-stop-app (D2): 10 task atomic T001-T008 (moi task <= 3,5 gio within-guideline), phu 18/18 AC; da bo sung test relativePath va test kiem tra lai nhieu lan voi stub A7, dong nhat sequential-handoff, sua trang thai AGENTS.md v2.0.0 cho dung evidence va rang buoc T008 chi dung ung dung mau
- Reviewer: hyy04
- Reviewed at: 2026-12-06T21:12:40+07:00
- Follow-up: /sdd-audit --feature=run-stop-app
