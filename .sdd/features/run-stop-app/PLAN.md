# PLAN — run-stop-app

# Version: 1.0.0
# Status: DRAFT
# Spec: `.sdd/features/run-stop-app/SPEC.md` v1.0.0 APPROVED & LOCKED
# Feature: run-stop-app
# Owner: Người 3 (hyy04)
# Depth: DETAILED (kế thừa CONTEXT/SPEC) · Risk posture: elevated
# Ngày tạo: 2026-12-06

---

## 1. Architecture Profile Reference

- **Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.1.0 (đã mở 5 path Swift theo A-01); `.sdd/reviews/lint-run-stop-app.md` (`PASS & APPROVED`, `hyy04`, `2026-12-06T20:55:19+07:00`).
- **Binding sử dụng:** Swift 6 (`swift-tools-version: 6.0`), SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 SPM target + đúng 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), Foundation (`Codable` JSON ghi nguyên tử trong `Application Support`), Darwin/POSIX (`O_NOFOLLOW`, `fstat`, `lstat`, `realpath`), Swift Testing (`import Testing`).
- **Exact approved commands:** `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Không dùng / chưa kiểm chứng:** Không dùng HTTP server, DB, ORM, cache, message broker hay third-party package; không dùng công cụ `UNVERIFIED` (XcodeGen, `xcodebuild`, CI macOS, ký/notarize); không tạo test target ngoài 3 test target của profile.
- **Phụ thuộc khởi tạo & tích hợp:** Repository chưa có `Package.swift` và `Sources/WinNest*`. Mọi task triển khai code của `run-stop-app` chỉ thực thi sau khi: (1) `embed-wine/T001` hoàn tất tạo khung SPM và Human duyệt lại `.sdd/architecture-profile.md` (`ENG-03` RFC-002); (2) thành phần lõi của `app-list` (D1: `AppEntry`, `AppAvailability`), `delete-app` (D5: `InMemoryRunningAppRegistry`, trạng thái khoá xoá) và `wine-run-exe` (A2: `StartupCheckUseCase`, `FolderScanUseCase`, `RunSessionUseCase`, `PreferencesPort`) sẵn sàng.

---

## 2. Architectural Approach

Áp dụng Clean Architecture / Hexagonal (`ARCH-01`) ở mức `DETAILED` / `elevated`: toàn bộ luật vòng đời 7 trạng thái, bất biến tối đa 1 phiên/mục (`REQ-002`), chống bấm trùng (`REQ-023`), đồng bộ 1-1 trạng thái đang chạy sang D5 và ưu tiên nguồn A7 khi "Kiểm tra lại trạng thái" (`REQ-021`/`022`) nằm trong `WinNestDomain` và `WinNestUsecase`, giao tiếp với A2, A7, D1/D5 và filesystem qua **port** thuần dữ liệu. `WinNestInfrastructure` triển khai port; `WinNestInterface` (SwiftUI) bọc mỏng `RunStopFlowController`, cung cấp trình chọn UI và không bao giờ truy cập trực tiếp tiến trình hay filesystem.

- **Tách `RunStopFlowController` vào `WinNestUsecase` (testability không cần `WinNestInterfaceTests`):** Toàn bộ state machine 7 trạng thái theo từng `appId` (`Idle`, `Preparing`, `Running`, `Stopping`, `Exited`, `LaunchFailed`, `StopFailed`), cờ chống bấm trùng/hộp thoại mở và cờ `isRevalidatingStatus` đặt trong `RunStopFlowController` thuộc `WinNestUsecase` để unit-test 100% bằng `swift test`. **Sự kiện kết thúc phiên chủ động phát ra từ A2 (`wine-run-exe`, bên giữ tiến trình) là bằng chứng đủ để chuyển ngay sang `Exited`** (tự đóng hộp thoại dừng nếu mở, huỷ `isRevalidatingStatus` và gỡ cờ D5 — `REQ-013`, `W-03`); quy tắc ưu tiên kết quả kiểm tra mức OS của A7 chỉ áp dụng cho kết quả truy vấn chủ động ở nút "Kiểm tra lại trạng thái" (`REQ-021`/`022`).
- **Tệp ghi nhớ tệp chạy chính riêng của D2 (`Q6` / Q1, `W-02`, `NFR-03`):** Không sửa schema `library.json` của D1/D5. Lưu ánh xạ `appId -> relativeExecutablePath` (đường dẫn tương đối bên trong `bundlePath`) tại `~/Library/Application Support/WinNest/app-executables.json` (`schemaVersion: 1`) qua `JSONRememberedExecutableStore`: mở đọc bằng `O_NOFOLLOW` + `fstat` kiểm **≤ 1 MiB**, từ chối mọi symlink khi đọc/ghi, ghi tệp tạm cùng volume + thay thế nguyên tử; kiểm tra containment bằng `realpath` + `lstat` từng thành phần từ `bundlePath` qua `LocalExecutableContainmentValidator` (`REQ-006`). Chấp nhận chính sách `last-write-wins` cho tệp ghi nhớ phụ này khi hai cửa sổ cùng ghi.
- **Ranh giới sạch `ARCH-01` cho `AppLauncherPort` / trình chọn tệp:** `AppLauncherPort` (gồm `scanAndPickExecutable`) trong `WinNestUsecase` **chỉ trao đổi dữ liệu thuần** (đường dẫn tệp `.exe` đã chọn hoặc trạng thái hủy qua hàm `async`), tuyệt đối không kéo kiểu dữ liệu hay View SwiftUI/AppKit vào `WinNestUsecase`; tầng `WinNestInterface`/`RunStopAssembly` cung cấp trình chọn UI nối vào port.
- **Timeout bất đồng bộ & Stub A7 an toàn (`NFR-01`, `W-03`, Q2, Q3):** `StopTimeoutRunner` dùng single guarded `withCheckedContinuation` + `RunStopClockPort` cho 3 ngưỡng: **10 giây** dừng êm (`REQ-016`/`017`), **5 giây** dừng cưỡng bức (`REQ-019`/`020`) và **3 giây** cho `checkProcessAlive` ở "Kiểm tra lại trạng thái" (**3 giây** là chi tiết thực thi bổ sung theo `lint` `W-03` chống treo UI, không thay đổi hành vi đã khoá của `SPEC.md` và sẽ đồng bộ vào SPEC nếu sau này mở `/sdd-update`). Khi A7 chưa có SDD/triển khai thật, `UnavailableProcessStopService` trả `supportsForceStop = false` và `checkProcessAlive = .unknown` có chủ đích → giữ `StopFailed` và chặn D5 đến hết phiên nếu không có sự kiện thoát từ A2 (hành vi bảo vệ dữ liệu được chấp nhận ở bản đầu kèm hướng dẫn đóng thủ công / mở lại WinNest theo `REQ-020`, có test xác nhận ở T006).
- **Quy ước mã REQ (`W-01`):** Trong toàn bộ tài liệu thiết kế, comment `/// @ears` và test của D2, luôn viết tường minh `wine-run-exe#REQ-004` cho thông báo truy cập tệp một lần của A2 để không nhầm với `run-stop-app#REQ-004`.

---

## 3. Components

Mọi file đặt dưới thư mục con `RunStopApp/` và `RunStopAssembly.swift` (không chạm file `AppList/`, `DeleteApp/`, `embed-wine` hay `wine-run-exe`); mỗi file ≤ 200 dòng, method ≤ 50 dòng (`.sdd/constraints/global.md` §3); mọi business method trong `WinNestUsecase` gắn `/// @ears .sdd/features/run-stop-app/SPEC.md#REQ-XXX` (`ENG-01`).

| Layer / Target | File (đề xuất) | Trách nhiệm & giao diện chính |
| :--- | :--- | :--- |
| `WinNestDomain` | `Sources/WinNestDomain/RunStopApp/RunStopModels.swift` | `RunLifecycleState` (7 trạng thái), `AppRunControlState`, `StopConfirmationKind` (`graceful` \| `force`), `RunDisabledReason`, `ProcessLivenessResult` (`alive` \| `exited` \| `unknown`), `ExecutablePickOutcome` (`selected(relativePath)` \| `cancelled`) |
| `WinNestDomain` | `Sources/WinNestDomain/RunStopApp/RunStopPolicy.swift` | Luật thuần: bất biến `isAppRunning` cho D5 (`true` ⇔ `{Preparing, Running, Stopping, StopFailed}`), điều kiện bật/tắt nút Chạy (`REQ-003`), chống bấm trùng ở `StopFailed` (`REQ-023`), ưu tiên A7 khi truy vấn "Kiểm tra lại trạng thái" (`REQ-021`/`022`) |
| `WinNestShared` | `Sources/WinNestShared/RunStopApp/RunStopMessages.swift` | `RunStopError` & thông điệp tiếng Việt tĩnh an toàn (0 "Wine"/logo, 0 stack trace/PII — `REQ-024`, `REQ-025`; kế thừa câu chuẩn `wine-run-exe` `REQ-007` cho `LaunchFailed`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/RunStopApp/RunStopPorts.swift` | Protocol thuần dữ liệu (0 SwiftUI/AppKit): `RememberedExecutableStorePort`, `ExecutableContainmentPort`, `AppLauncherPort` (`scanAndPickExecutable` trả `ExecutablePickOutcome` qua `async`), `ProcessStopServicePort` (A7), `RunningAppSyncPort` (D5), `AppDeleteLockStatusPort` (D5), `RunStopClockPort` |
| `WinNestUsecase` | `Sources/WinNestUsecase/RunStopApp/ResolveExecutableUseCase.swift` | Điều phối `REQ-004`–`008`: kiểm tra tệp thẳng hay thư mục, đọc bản ghi nhớ (`REQ-006` lỗi đọc/thoát thư mục → chọn lại), gọi `AppLauncherPort.scanAndPickExecutable`, lưu ghi nhớ riêng (`REQ-007` lỗi ghi vẫn chạy + cảnh báo nhẹ) |
| `WinNestUsecase` | `Sources/WinNestUsecase/RunStopApp/LaunchAppFromListUseCase.swift` | Điều phối `REQ-002`–`004`, `008`–`012`: kiểm tra `wine-run-exe#REQ-004`, kiểm tra lại TOCTOU (`REQ-009`), chuyển `Preparing`, đồng bộ D5, gọi A2 và xử lý sự kiện `Running`/`LaunchFailed`/`Exited` |
| `WinNestUsecase` | `Sources/WinNestUsecase/RunStopApp/StopAppFromListUseCase.swift` | Điều phối `REQ-014`–`022`, `NFR-01`, `W-03`: dừng êm 10s, dừng cưỡng bức 5s, "Kiểm tra lại trạng thái" timeout 3s (chi tiết thực thi W-03) ưu tiên A7 (`REQ-021`/`022`), giữ cờ đang chạy với D5 khi `StopFailed` |
| `WinNestUsecase` | `Sources/WinNestUsecase/RunStopApp/RunStopFlowController.swift` | State machine 7 trạng thái theo từng `appId` (`REQ-001`, `002`, `010`–`015`, `023`, `W-03`): chống bấm trùng, ưu tiên sự kiện kết thúc chủ động từ A2 chuyển ngay `Exited` (đóng hộp thoại dừng & huỷ `isRevalidatingStatus`), đồng bộ 1-1 D5 |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/RunStopApp/JSONRememberedExecutableStore.swift` | Triển khai `RememberedExecutableStorePort` trên `~/Library/Application Support/WinNest/app-executables.json`: `O_NOFOLLOW` + `fstat` ≤ 1 MiB, từ chối symlink khi đọc/ghi, ghi tệp tạm cùng volume + replace nguyên tử (`W-02`, `NFR-03`) |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/RunStopApp/LocalExecutableContainmentValidator.swift` | Triển khai `ExecutableContainmentPort`: `realpath` + walk `lstat` từng thành phần từ `bundlePath`, từ chối `..`, symlink thoát thư mục, gói `.app`, tệp không phải `.exe` hoặc không đọc được (`W-02`, `REQ-006`) |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/RunStopApp/WineRunExeLauncherAdapter.swift` | Triển khai `AppLauncherPort`: nối `StartupCheckUseCase`, `PreferencesPort` (`wine-run-exe#REQ-004`), `FolderScanUseCase` và `RunSessionUseCase` của A2; ủy quyền trình chọn UI cho closure/presenter từ Interface/Assembly (`ARCH-01`) |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/RunStopApp/DeleteLockSyncAdapter.swift`, `UnavailableProcessStopService.swift` | Nối `RunningAppSyncPort` vào `InMemoryRunningAppRegistry` (D5) & đọc khoá `Deleting`/`pendingTimedOutTrashIds` (D5); stub A7 trả `supportsForceStop = false`, `checkProcessAlive = .unknown` có chủ đích (có test xác nhận giữ `StopFailed` & chặn D5) |
| `WinNestInterface` | `Sources/WinNestInterface/RunStopApp/RunStopViewModel.swift` | `@MainActor` Observable bọc mỏng `RunStopFlowController`, xuất trạng thái từng `appId`, điều phối trình chọn tệp UI, hộp thoại xác nhận dừng êm/cưỡng bức, liên kết log phiên `Exited` |
| `WinNestInterface` | `Sources/WinNestInterface/RunStopApp/AppRunControlsView.swift`, `StopConfirmationDialog.swift` | SwiftUI nút Chạy/Dừng/Thử dừng lại/Dừng cưỡng bức/Kiểm tra lại trạng thái, nhãn 7 trạng thái, hộp thoại xác nhận dừng êm (lần 1) & dừng cưỡng bức (lần 2), hướng dẫn đóng thủ công, 0 "Wine"/logo/PII |
| `WinNestApp` | `Sources/WinNestApp/RunStopAssembly.swift` | Composition root riêng nối adapter D2, trình chọn UI, A2, D1, D5 và stub/adapter A7 |

**Bố cục đĩa đã chốt (`Q6` / Q1):** `~/Library/Application Support/WinNest/app-executables.json` (`schemaVersion: 1`, ánh xạ `appId -> relativeExecutablePath`), tách biệt hoàn toàn với `library.json` (D1), `state.json`/`download-config.json` (`embed-wine`), `preferences.json` (`wine-run-exe`) và `Apps/` (D5).

---

## 4. REQ-to-Component Mapping

| REQ / NFR | Component chính | Kiểm chứng (`swift test` trừ khi ghi khác) |
| :--- | :--- | :--- |
| REQ-001, 002 | `RunStopModels`, `RunStopPolicy`, `RunStopFlowController`, `AppRunControlsView` | 7 trạng thái tách bạch; 2 app khác nhau chạy song song, 1 app tối đa 1 phiên + đồng bộ 1-1 D5 (AC-01, AC-02) |
| REQ-003 | `RunStopPolicy`, `AppRunControlsView` | Vô hiệu Chạy kèm lý do khi `NotFoundOnDisk`/`Inaccessible`/D5 khoá/runtime chưa sẵn sàng + đường tới luồng runtime (AC-03) |
| REQ-004, 011, NFR-02 | `LaunchAppFromListUseCase`, `RunStopFlowController`, `WineRunExeLauncherAdapter` | Chạy tệp thẳng / tệp đã nhớ, qua `wine-run-exe#REQ-004`, phản hồi ≤ 200 ms sang `Preparing`, nhận A2 sang `Running` ≤ 500 ms (AC-04) |
| REQ-005 | `ResolveExecutableUseCase`, `RunStopFlowController` | Giữ `Idle` & chưa báo D5 khi mở chọn tệp/`wine-run-exe#REQ-004`; lưu ghi nhớ riêng không sửa `library.json` D1/D5 (AC-05) |
| REQ-006, 007, NFR-03, W-02 | `ResolveExecutableUseCase`, `JSONRememberedExecutableStore`, `LocalExecutableContainmentValidator` | Đọc `> 1 MiB`/symlink/hỏng hoặc tệp mất/thoát `bundlePath` (`..`/symlink) → bỏ qua & chọn lại; lỗi ghi → vẫn chạy lượt hợp lệ + cảnh báo nhẹ; ghi nguyên tử `O_NOFOLLOW` (AC-06, AC-07) |
| REQ-008, 009 | `ResolveExecutableUseCase`, `LaunchAppFromListUseCase`, `DeleteLockSyncAdapter` | Huỷ chọn/huỷ `wine-run-exe#REQ-004` hoặc D5 xoá giữa chừng → đóng hộp thoại về `Idle`; TOCTOU trước khởi chạy → không chạy, vô hiệu nút (AC-08, AC-09) |
| REQ-010 | `RunStopFlowController`, `AppRunControlsView` | Khi `Preparing`: hiện "Đang chuẩn bị" (+ "Lần đầu có thể mất vài phút"), không có nút hủy/Dừng, khoá Chạy, báo đang chạy sang D5 (AC-10) |
| REQ-012 | `LaunchAppFromListUseCase`, `RunStopMessages` | Không tạo được tiến trình → `LaunchFailed`, gỡ cờ D5, thông báo chuẩn không chứa "Wine", cho chạy lại/đóng về `Idle` (AC-11) |
| REQ-013, W-03 | `RunStopFlowController`, `WineRunExeLauncherAdapter` | Sự kiện kết thúc chủ động từ A2 là bằng chứng đủ chuyển ngay `Exited` (kể cả lúc đang kiểm tra lại, đóng hộp thoại dừng, huỷ `isRevalidatingStatus`, gỡ cờ D5); mọi mã thoát/không có mã thoát/kết thúc sớm/thoát muộn (AC-12) |
| REQ-014..017, NFR-01, NFR-02 | `StopAppFromListUseCase`, `RunStopFlowController`, `StopConfirmationDialog` | Hộp thoại xác nhận dừng êm ≤ 200 ms; Huỷ giữ `Running`; Xác nhận → `Stopping` (timeout 10s); lỗi/quá 10s → `StopFailed` (vẫn báo đang chạy sang D5), hiện "Thử dừng lại", "Kiểm tra lại trạng thái" và "Dừng cưỡng bức" nếu A7 hỗ trợ (AC-13) |
| REQ-018..020, NFR-01 | `StopAppFromListUseCase`, `StopConfirmationDialog`, `UnavailableProcessStopService` | Dừng cưỡng bức (A7 hỗ trợ) → hộp thoại lần 2 cảnh báo mất dữ liệu ngay; Huỷ giữ `StopFailed`; Xác nhận → `Stopping` (timeout 5s); lỗi/quá 5s hoặc stub A7 (`supportsForceStop = false`) → giữ `StopFailed` (vẫn chặn D5) + hướng dẫn đóng thủ công (AC-14) |
| REQ-021, 022, W-03 | `StopAppFromListUseCase`, `RunStopPolicy`, `RunStopFlowController` | "Kiểm tra lại trạng thái" (timeout thực thi 3s theo W-03): chỉ áp dụng quy tắc ưu tiên kết quả OS từ A7 cho truy vấn chủ động này — A7 `.exited` → `Exited` + gỡ cờ D5; A7 `.alive`/`.unknown`/quá 3s → giữ `StopFailed` (AC-15) |
| REQ-023 | `RunStopPolicy`, `RunStopFlowController` | Chặn bấm Chạy trùng lặp; tại `StopFailed` cho bấm nhóm nút dừng/kiểm tra nhưng bỏ qua bấm trùng khi hộp thoại mở/`Stopping`/`isRevalidatingStatus` (AC-16) |
| REQ-024, 025 | `RunStopMessages`, SwiftUI Views | 0 "Wine"/logo, 0 stack trace/PII/đường dẫn nhạy cảm trừ đường dẫn log phiên kết thúc (AC-17) |
| NFR-04 | `WineRunExeLauncherAdapter`, `LocalExecutableContainmentValidator` | Đường dẫn tiếng Việt/khoảng trắng; thoát WinNest không dừng phiên (`wine-run-exe` `REQ-009`), mở lại không hiện phiên cũ (`wine-run-exe` `REQ-010`) (AC-18) |

---

## 5. Data Flow

1. **Khởi chạy từ danh sách (`REQ-001`–`012`, `023`, `W-01`, `W-02`):**
   `AppRunControlsView` (bấm Chạy) → `RunStopViewModel` → `RunStopFlowController` (chặn bấm trùng theo `REQ-023`) → `ResolveExecutableUseCase` (tệp thẳng hay đọc `JSONRememberedExecutableStore` + kiểm `LocalExecutableContainmentValidator`; nếu chưa có hoặc lỗi đọc `REQ-006` thì giữ `Idle`, gọi `AppLauncherPort.scanAndPickExecutable` trao đổi dữ liệu thuần qua trình chọn UI ở Interface/Assembly, nếu D5 xoá lúc đang chọn thì đóng hộp thoại `REQ-008`, chọn hợp lệ thì lưu ghi nhớ riêng `REQ-007`) → `LaunchAppFromListUseCase` → `AppLauncherPort.ensureFileAccessNoticeAccepted` (`wine-run-exe#REQ-004`, Huỷ hoặc D5 xoá → `Idle`) → kiểm tra lại TOCTOU (`REQ-009`: runtime, đĩa, `AppDeleteLockStatusPort`, 1 phiên/mục) → `RunStopFlowController` chuyển `Preparing` + `RunningAppSyncPort.markRunning(appId)` → `AppLauncherPort.startSession` → sự kiện A2 đưa sang `Running` (`REQ-011`), `LaunchFailed` (`REQ-012`, gỡ cờ D5) hoặc `Exited` (`REQ-013`, gỡ cờ D5).
2. **Dừng êm & Dừng cưỡng bức dự phòng (`REQ-013`–`020`, `NFR-01`):**
   `AppRunControlsView` (bấm Dừng ở `Running` hoặc "Thử dừng lại" ở `StopFailed`) → `RunStopFlowController` mở `StopConfirmationDialog` lần 1 (Huỷ → giữ trạng thái cũ `REQ-015`) → Xác nhận → `Stopping` (giữ `markRunning(appId)`) → `StopAppFromListUseCase` gọi `ProcessStopServicePort.requestGracefulStop` timeout **10 giây**: tiến trình thoát → `Exited` + `markStopped(appId)` (`REQ-013`); lỗi/quá 10s (hoặc stub `UnavailableProcessStopService`) → `StopFailed` (giữ `markRunning(appId)`). Nếu `supportsForceStop == true`, bấm "Dừng cưỡng bức" mở hộp thoại lần 2 (`REQ-018`) → Xác nhận → `Stopping` gọi `requestForceStop` timeout **5 giây** (`REQ-019`/`020`).
3. **Kiểm tra lại trạng thái & Sự kiện kết thúc chủ động từ A2 (`REQ-013`, `021`, `022`, `W-03`):**
   Sự kiện kết thúc phiên chủ động phát ra từ A2 (`wine-run-exe`, bên giữ tiến trình) luôn là bằng chứng đủ để chuyển ngay sang `Exited` (đóng hộp thoại dừng nếu mở, huỷ `isRevalidatingStatus`, gọi `markStopped(appId)`). Khi người dùng bấm "Kiểm tra lại trạng thái" ở `StopFailed`, `StopAppFromListUseCase` truy vấn trạng thái A2 và `ProcessStopServicePort.checkProcessAlive` với timeout thực thi **3 giây** (bổ sung theo `lint` `W-03`, không đổi hành vi SPEC) và áp dụng quy tắc ưu tiên kết quả OS từ A7: `.exited` → `Exited` (lấy mã thoát/log từ A2 nếu có) + `markStopped(appId)`; `.alive`/`.unknown`/quá 3s → giữ `StopFailed` (vẫn chặn D5).

---

## 6. State-change classification & Shared-contract impact

| Luồng | Category | Checkpoint yêu cầu |
| :--- | :--- | :--- |
| Kiểm tra điều kiện nút Chạy, kiểm tra containment, đọc `app-executables.json`, truy vấn A2/A7 | `none` (read-only) | Post-code review chuẩn |
| Ghi `~/Library/Application Support/WinNest/app-executables.json` (`last-write-wins` được chấp nhận ở Q1) | `persistence schema / business-data mutation` (cục bộ riêng D2) | Integration test `O_NOFOLLOW`, `≤ 1 MiB`, ghi nguyên tử cùng volume, containment `W-02`; post-code review bắt buộc |
| Khởi chạy ứng dụng Windows (A2) và gửi yêu cầu dừng êm/cưỡng bức (A7) | `external / irreversible side effect` (nguy cơ mất dữ liệu chưa lưu khi dừng) | Unit test đầy đủ xác nhận 2 lớp, timeout 10s/5s/3s, stub A7 & `StopFailed` chặn D5; **T008 chỉ dùng ứng dụng mẫu thử nghiệm (tuyệt đối không thử dừng cưỡng bức trên ứng dụng chứa dữ liệu thật của người dùng) và bắt buộc có Human checkpoint trước khi chạy** |

- **Shared-contract impact:**
  1. **D1 (`app-list`) `library.json` / `AppEntry`:** Compatible (read-only từ phía D2, không sửa schema D1/D5). Owner đồng bộ: **Người 3 (`hyy04`)**.
  2. **D5 (`delete-app`) `RunningAppStatusPort` (`InMemoryRunningAppRegistry`) & trạng thái khoá xoá (`Deleting`/`pendingTimedOutTrashIds`):** Compatible (khớp trực tiếp 1-1 Q2 của D2 và Q4 của D5; kết nối trong `RunStopAssembly.swift` không sửa file nguồn D5). Owner đồng bộ: **Người 3 (`hyy04`)** qua `/sdd-sync`.
  3. **A2 (`wine-run-exe`) `RunSessionUseCase` / `FolderScanUseCase` & A7 `ProcessStopServicePort`:** `pending decision` (A7 chưa có SDD trong repo; D2 giữ port trừu tượng và stub `UnavailableProcessStopService`, đồng bộ adapter khi A7 chốt thiết kế). Owner đồng bộ: **Người 3 (`hyy04`)**.

---

## 7. Xử lý các điểm từ Lint & Context (`Q6`, `W-01`..`W-03`)

| Mã | Quyết định kỹ thuật áp dụng trong PLAN | Component |
| :--- | :--- | :--- |
| Q6 / Q1 | Chốt tệp ghi nhớ riêng của D2 tại `~/Library/Application Support/WinNest/app-executables.json` (`schemaVersion: 1`, lưu đường dẫn tương đối theo `appId`, chấp nhận `last-write-wins` cho tệp ghi nhớ phụ); định nghĩa port thuần dữ liệu (`ARCH-01`) không kéo SwiftUI/AppKit vào `WinNestUsecase`. | `JSONRememberedExecutableStore`, `RunStopPorts`, `RunStopAssembly` |
| W-01 | Quy ước ghi tường minh `wine-run-exe#REQ-004` cho thông báo truy cập tệp một lần trong toàn bộ `PLAN`, `TASKS`, comment `@ears` và test để không nhầm với `run-stop-app#REQ-004`. | `LaunchAppFromListUseCase`, `WineRunExeLauncherAdapter`, tests |
| W-02 | Dùng `O_NOFOLLOW` + `fstat` (≤ 1 MiB) + ghi tệp tạm cùng volume + replace nguyên tử cho `app-executables.json`; dùng `realpath` + walk `lstat` từng thành phần từ `bundlePath` kiểm tra containment. | `JSONRememberedExecutableStore`, `LocalExecutableContainmentValidator` |
| W-03 | Đặt timeout thực thi **3 giây** cho `checkProcessAlive` ở "Kiểm tra lại trạng thái" (bổ sung chống treo UI, không thay đổi SPEC đã khoá; sẽ đồng bộ nếu sau này mở `/sdd-update`; quá 3s → `.unknown` → giữ `StopFailed`); sự kiện kết thúc chủ động từ A2 luôn chuyển ngay `Exited` và huỷ `isRevalidatingStatus`. | `StopAppFromListUseCase`, `RunStopFlowController` |

---

## 8. Consistency Map

| REQ / NFR | Component | Task dự kiến | Exact approved command | Trace / test evidence | `/sdd-sync` | Post-code review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-001..003, 021..025 | `RunStopModels`, `RunStopPolicy`, `RunStopMessages` | T001 (Domain + Shared) | `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift` | `WinNestDomainTests`: 7 trạng thái, bất biến `isAppRunning` D5, ưu tiên A7 ở truy vấn chủ động, chống bấm trùng `StopFailed`, 0 "Wine"/PII (`AC-01`–`03`, `16`, `17`) | Không | Có |
| REQ-004..008, NFR-03 | `RunStopPorts`, `ResolveExecutableUseCase` | T002 (Ports thuần dữ liệu + Fakes + Resolve/Remember Exe) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `AC-04`–`08` (tệp thẳng, chọn lần đầu, lỗi đọc/thoát thư mục, lỗi ghi vẫn chạy, huỷ/D5 xoá lúc chọn) | Không | Có |
| REQ-002..004, 008..012, NFR-02, W-01 | `LaunchAppFromListUseCase` | T003a (Launch + TOCTOU + `wine-run-exe#REQ-004` + D5 Sync) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `AC-02`, `04`, `08`–`11` (TOCTOU, `Preparing` không hủy, `LaunchFailed` gỡ cờ D5) | Không | Có |
| REQ-013..022, NFR-01, W-03 | `StopAppFromListUseCase` | T003b (Graceful 10s + Force 5s + Revalidate 3s) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `AC-12`–`15` (xác nhận 2 lớp, timeout 10s/5s/3s, `StopFailed` chặn D5, ưu tiên A7 ở `REQ-021`/`022`) | Không | Có |
| REQ-001, 002, 010..015, 023, W-03 | `RunStopFlowController` | T004 (7-State Machine + Chống bấm trùng + Race A2/A7/D5) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `AC-01`, `02`, `10`–`16` (2 app song song, sự kiện thoát chủ động A2 cắt ngang `isRevalidatingStatus` → `Exited`) | Không | Có |
| REQ-006, 007, NFR-03, 04, W-02 | `JSONRememberedExecutableStore`, `LocalExecutableContainmentValidator` | T005 (Infra Store `O_NOFOLLOW` + Containment `realpath`/`lstat`) | 3 lệnh swift | `WinNestInfrastructureTests`: > 1 MiB, symlink đọc/ghi, tệp hỏng, ghi nguyên tử cùng volume, `..`/symlink thoát `bundlePath`, đường dẫn tiếng Việt (`AC-06`, `07`, `18`) | Không | Có |
| REQ-003..022, NFR-04 | `WineRunExeLauncherAdapter`, `DeleteLockSyncAdapter`, `UnavailableProcessStopService` | T006 (Infra Adapters A2/D5 + Stub A7) | 3 lệnh swift | `WinNestInfrastructureTests`: nối sự kiện A2, đồng bộ `InMemoryRunningAppRegistry` & khoá xoá D5, **test xác nhận `UnavailableProcessStopService` (`supportsForceStop = false`, `.unknown`) giữ `StopFailed` và chặn D5** (`AC-02`, `04`, `12`, `14`, `18`) | Không | Có |
| REQ-001..025, NFR-01..04 | `RunStopViewModel`, `AppRunControlsView`, `StopConfirmationDialog`, `RunStopAssembly` | T007a (`RunStopViewModel`) & T007b (SwiftUI Views + `RunStopAssembly`) + T008 (Kiểm thử tay macOS trên ứng dụng mẫu thử nghiệm sau Human checkpoint) | 3 lệnh swift (T007a/b); checklist thử tay macOS ứng dụng mẫu (T008) | Build/lint sạch + báo cáo thử tay macOS trên ứng dụng mẫu (`AC-01`–`18`, đo lại `NFR-01`/`02`, 0 "Wine"/PII) | Có | Có |

---

## 9. Dependencies & Sizing Signal

- **Phụ thuộc bên ngoài feature:** (1) `embed-wine/T001` hoàn tất khung `Package.swift` + 6 target SPM + Human duyệt lại `.sdd/architecture-profile.md` (`ENG-03` RFC-002); (2) thành phần lõi của `app-list` (D1), `delete-app` (D5: `InMemoryRunningAppRegistry`, trạng thái khoá xoá) và `wine-run-exe` (A2: `StartupCheckUseCase`, `FolderScanUseCase`, `RunSessionUseCase`, `PreferencesPort`). (`AGENTS.md` v2.1.0 theo A-01 đã hoàn tất).
- **Thứ tự nội bộ:** `T001` → `T002` → `T003a`, `T003b` (song song được) → `T004` → `T005`, `T006` (song song được sau `T002`) → `T007a` (`RunStopViewModel`) → `T007b` (SwiftUI Views + `RunStopAssembly`) → `T008` (kiểm thử tay macOS chỉ dùng ứng dụng mẫu thử nghiệm sau Human checkpoint).
- **Sizing signal cho `/sdd-tasks`:** Đã chủ động tách `T003a` (Launch) khỏi `T003b` (Stop & Revalidate), tách 2 nhóm Infra (`T005` Store/Containment vs `T006` Adapters A2/D5/A7), và **tách riêng T007 thành 2 task (`T007a`: `RunStopViewModel`; `T007b`: SwiftUI Views + `RunStopAssembly`)** khi lập `TASKS.md` để giữ mọi task **≤ 3,5 giờ**.

---

## 10. Risks & Mitigations

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| **A7 chưa có SDD / chưa triển khai thật khi D2 hoàn tất code:** Không dừng êm/cưỡng bức được mức hệ điều hành từ stub mặc định. | Cao | `UnavailableProcessStopService` trả `supportsForceStop = false` và `checkProcessAlive = .unknown` có chủ đích → giữ `StopFailed` và chặn D5 đến hết phiên nếu không có sự kiện thoát từ A2 (hành vi bảo vệ dữ liệu được chấp nhận kèm hướng dẫn đóng thủ công/mở lại WinNest theo `REQ-020`, có test xác nhận ở T006); test đầy đủ nhánh A7 thật bằng port giả trong `swift test`. |
| **Mất dữ liệu chưa lưu khi dừng hoặc D5 xoá dữ liệu khi tiến trình Windows còn sống (`DATA-01`):** | Cao | Xác nhận 2 lớp (dừng êm lần 1, dừng cưỡng bức lần 2 chỉ sau `StopFailed` khi A7 hỗ trợ); bất biến `StopFailed` luôn báo `isAppRunning = true` sang D5 tới khi nhận sự kiện thoát chủ động từ A2 hoặc A7 xác nhận `.exited` ở `REQ-021`. |
| **Tệp ghi nhớ `app-executables.json` bị chỉnh thoát thư mục, symlink, phình to hoặc ghi đồng thời 2 cửa sổ (`SEC-01`, `DATA-01`):** | Trung bình | Lưu đường dẫn tương đối + xác minh containment `realpath`/`lstat` (`W-02`); đọc/ghi `O_NOFOLLOW` + `fstat` ≤ 1 MiB + ghi nguyên tử cùng volume; chấp nhận `last-write-wins` cho tệp ghi nhớ phụ này (rủi ro thấp: chỉ mất ghi nhớ tệp chính và người dùng chọn lại, không ảnh hưởng dữ liệu ứng dụng hay `library.json`). |
| **Race giữa sự kiện A2, truy vấn "Kiểm tra lại trạng thái" A7 và thao tác xoá D5:** | Trung bình | Guarded continuation timeout 10s/5s/3s (`W-03`); `RunStopFlowController` tuần tự hoá theo `appId`, luôn ưu tiên sự kiện kết thúc chủ động từ A2 chuyển ngay `Exited` (huỷ `isRevalidatingStatus`), và kiểm tra lại TOCTOU ngay trước lúc khởi chạy (`REQ-009`). |
| **Treo ở `Preparing` (`wine-run-exe` `REQ-005`), đa cửa sổ (`REQ-010`) & rủi ro thử tay T008:** | Trung bình | Ghi rõ giới hạn kế thừa tại `SPEC.md` mục 1; **T008 chỉ dùng ứng dụng mẫu thử nghiệm, tuyệt đối không thử dừng cưỡng bức trên ứng dụng đang chứa dữ liệu thật của người dùng**, và bắt buộc có Human checkpoint trước khi chạy. |

---

## 11. Questions for Human reviewer

Human (`hyy04`) đã chốt Q1–Q4 ngày 2026-12-06. Không còn câu hỏi mở chặn `PLAN.md`:

| # | Quyết định đã chốt | Đánh đổi / Ghi chú thực thi / Nơi áp dụng |
| :--- | :--- | :--- |
| Q1 | Chốt tệp ghi nhớ riêng của D2 tại `~/Library/Application Support/WinNest/app-executables.json` (`schemaVersion: 1`, lưu đường dẫn tương đối bên trong `bundlePath` theo `appId`, ≤ 1 MiB, `O_NOFOLLOW`, ghi nguyên tử cùng volume). | **Chấp nhận `last-write-wins`** khi hai cửa sổ cùng ghi tệp ghi nhớ phụ này (rủi ro thấp: chỉ mất ghi nhớ tệp chính, người dùng chọn lại, không ảnh hưởng dữ liệu ứng dụng hay `library.json`). Áp dụng: `JSONRememberedExecutableStore`, `RunStopAssembly`. |
| Q2 | Định nghĩa `ProcessStopServicePort` trừu tượng + stub mặc định `UnavailableProcessStopService` (`supportsForceStop = false`, `checkProcessAlive = .unknown`). | **Hành vi bảo vệ dữ liệu được chấp nhận ở bản đầu:** khi A7 chưa triển khai thật và không có sự kiện thoát từ A2, stub giữ `StopFailed` và chặn D5 đến hết phiên kèm hướng dẫn đóng thủ công / mở lại WinNest (`REQ-020`); **có test xác nhận hành vi này ở T006**. |
| Q3 | Chốt timeout **3 giây** cho truy vấn `checkProcessAlive` ở nút "Kiểm tra lại trạng thái" (`W-03`) và làm rõ thứ tự ưu tiên A2 vs A7 nhất quán `SPEC.md`. | **3 giây** là chi tiết thực thi bổ sung theo `lint` `W-03` để chống treo UI, không đổi hành vi đã khoá của `SPEC.md` (sẽ đồng bộ vào SPEC nếu sau này mở `/sdd-update`). Sự kiện kết thúc chủ động từ A2 là bằng chứng đủ chuyển ngay `Exited` (kể cả khi đang kiểm tra lại); ưu tiên kết quả OS của A7 chỉ áp dụng cho truy vấn chủ động ở `REQ-021`/`022`. |
| Q4 | Giữ toàn bộ adapter tích hợp D1/D5/A2 tách biệt trong `RunStopApp/` + `RunStopAssembly.swift` không sửa artifact đã khoá; tách `T007a`/`T007b` khi sang `/sdd-tasks`. | `AppLauncherPort` / `scanAndPickExecutable` trong `WinNestUsecase` chỉ trao đổi dữ liệu thuần qua hàm `async`, tuyệt đối không kéo SwiftUI/AppKit vào Usecase (`ARCH-01`); tầng Interface/Assembly cung cấp trình chọn UI. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/run-stop-app/PLAN.md` v1.0.0 (`DRAFT`, cập nhật chốt Q1–Q4 và 5 điểm review kỹ thuật) cho `SPEC.md` v1.0.0 (`APPROVED & LOCKED`, 25 REQ, 4 NFR, bảng chuyển 7 trạng thái, 18 AC), `Depth: DETAILED`, `Risk posture: elevated`
- Recommendation: Người 3 (`hyy04`) phê duyệt `.sdd/features/run-stop-app/PLAN.md` v1.0.0 bằng `/sdd-review --feature=run-stop-app --artifact=plan --status=APPROVED ...` để mở khoá chuyển sang `/sdd-tasks --feature=run-stop-app`.
- Evidence: `.sdd/features/run-stop-app/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-06T20:56:20+07:00`); `.sdd/features/run-stop-app/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-run-stop-app.md` (`PASS & APPROVED`, `W-01`–`W-03`); chỉ đạo chốt Q1–Q4 và 5 điểm chỉnh sửa ngày 2026-12-06; `.sdd/features/wine-run-exe/PLAN.md` v0.2.0 (`APPROVED`); `.sdd/features/app-list/PLAN.md` v1.0.0 (`APPROVED`); `.sdd/features/delete-app/PLAN.md` v1.0.0 (`APPROVED`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.1.0.
- Risks and assumptions: 5 rủi ro kỹ thuật và biện pháp giảm thiểu ở mục 10 (gồm chấp nhận hành vi bảo vệ dữ liệu của stub `UnavailableProcessStopService` có test ở T006, chấp nhận `last-write-wins` cho tệp ghi nhớ phụ `app-executables.json`, timeout 3s là chi tiết thực thi W-03 không đổi SPEC, ranh giới `ARCH-01` thuần dữ liệu cho `AppLauncherPort`, và ràng buộc T008 chỉ dùng ứng dụng mẫu thử nghiệm sau Human checkpoint); thực thi code vẫn phụ thuộc `embed-wine/T001` (SPM + duyệt lại Architecture Profile) và thành phần lõi D1/D5/A2.
- Alternatives considered: (1) Sửa trực tiếp `library.json` của D1 để lưu tệp chạy chính — bị loại để giữ nguyên schema đã khoá D1/D5; (2) Cho stub A7 trả `.exited` để tránh kẹt `StopFailed` — bị loại vì có thể mở nhầm khoá D5 khi tiến trình Windows vẫn đang chạy (`DATA-01`); (3) Để `AppLauncherPort` nhận kiểu View SwiftUI — bị loại để giữ sạch `ARCH-01`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/run-stop-app/PLAN.md` v1.0.0 qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet PLAN.md v1.0.0 cho run-stop-app (D2): dong y Q1 (app-executables.json tach rieng, chap nhan last-write-wins), Q2 (port + stub A7 tra .unknown co chu dich giu StopFailed bao ve D5), Q3 (timeout 3s chi tiet thuc thi W-03, su kien chu dong A2 la bang chung du con truy van uu tien A7), Q4 (adapter rieng khong sua D1/D5/A2); da khoa ranh gioi ARCH-01 cho AppLauncherPort, tach T007 o TASKS va rang buoc T008 chi dung ung dung mau
- Reviewer: hyy04
- Reviewed at: 2026-12-06T21:04:40+07:00
- Follow-up: /sdd-tasks --feature=run-stop-app
