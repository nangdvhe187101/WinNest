# TASKS — per-app-settings

# Version: 1.0.0
# Status: DRAFT
# Plan: `.sdd/features/per-app-settings/PLAN.md` v1.0.0 APPROVED (`hyy04`, `2026-12-08T15:20:26+07:00`)
# Spec: `.sdd/features/per-app-settings/SPEC.md` v1.0.0 APPROVED & LOCKED (`hyy04`, `2026-12-08T14:55:38+07:00`)
# Feature: per-app-settings
# Owner: Người 3 (hyy04)
# Depth: DETAILED · Risk posture: elevated
# Ngày tạo: 2026-12-08

---

## 1. Quy ước chung

- **Exact approved verification commands** (`.sdd/architecture-profile.md` v2.0.0 mục 3.1, `APPROVED`): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. Gọi tắt là **"3 lệnh swift"**; chạy đủ cả 3 lệnh theo đúng thứ tự trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify). Không dùng lệnh `UNVERIFIED` (`XcodeGen`, `xcodebuild`).
- **Không dùng ngoại lệ khởi tạo `ENG-03`:** Theo `CONSTITUTION.md` v2.1.0 `ENG-03` (RFC-002), ngoại lệ khởi tạo chỉ áp dụng đúng một lần cho `embed-wine/T001`. Mọi task code của `per-app-settings` đều `blockedBy` mốc `embed-wine/T001` hoàn tất, Human duyệt lại `.sdd/architecture-profile.md` và các task dùng chung đã đối chiếu chính xác từ `embed-wine`, `wapp-file-association`, `app-list`, `run-stop-app` và `delete-app`.
- **Ownership & vận hành (`Project Ownership: team`, `Agent Execution: direct`):** Người 3 (`hyy04`) là Feature Owner chịu trách nhiệm trọn bộ `T001`–`T006` theo trình tự tuần tự `sequential-handoff`; 3 lệnh swift và kiểm thử tay thực hiện trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify).
- **Traceability (`ENG-01`) & quy ước mã chéo feature:** Mọi business method trong `WinNestUsecase` phải gắn `/// @ears .sdd/features/per-app-settings/SPEC.md#REQ-XXX`; mọi tham chiếu chéo ghi đầy đủ `wine-run-exe#REQ-011`, `embed-wine#REQ-025`, `app-list#NFR-05`, `run-stop-app#REQ-013`.
- **Ranh giới file & kích thước code (`ARCH-01`):** Toàn bộ file nguồn/test đặt dưới `PerAppSettings/` và `PerAppSettingsAssembly.swift` (không chạm file nguồn đã khoá của `AppList/`, `RunStopApp/`, `DeleteApp/`, `WappFileAssociation/`, `DragDropImport/`, `PackageCreator/`, `LogViewerDiagnostics/`, `embed-wine`, `wine-run-exe`); `WinNestDomain`/`WinNestUsecase` tuyệt đối không import SwiftUI hay AppKit; không cần AppKit cho D6; mỗi source file ≤ 200 dòng, function/method ≤ 50 dòng (`.sdd/constraints/global.md` §3). Không thêm test target ngoài 3 test target trong profile mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`).
- **High-risk review route (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`):** `Human Final Review` bắt buộc qua `/sdd-review`; post-code review bắt buộc tại `.sdd/reviews/post-code-per-app-settings-<delivery>.md` theo đúng phân mức ở `PLAN.md` mục 8 (**sâu** cho `T002`, `T003b`, `T004`; **chuẩn** cho `T001`, `T003a`, `T005a`, `T005b`); **kiểm thử tay `T006` chỉ dùng thư mục cấu hình mẫu cô lập (tuyệt đối không đụng tệp cấu hình thật của người dùng) và bắt buộc có Human checkpoint trước khi chạy**.
- **Shared contract & giới hạn đã biết:** Không task code nào tự sửa `.sdd/shared_context.md` và không có task nào trong D6 sửa file nguồn đã khoá của `D1`/`D2`/`D5`; tương thích read-only với `D1`/`D2`/`D5`/C4/`embed-wine`; hợp đồng mới `PerAppSettingsReadPort` (`PerAppLaunchConfiguration`) giữ `pending decision` để Người 3 (`hyy04`) đồng bộ qua `/sdd-sync` (kèm `/sdd-update` nhẹ cho `D2` hoặc giao `A5`) khi tích hợp. *Giới hạn đã biết (chung bài toán khoá tệp liên tiến trình của D1+D3+D4+D5):* `JSONPerAppSettingsStore` (`actor`) chỉ tuần tự hoá trong **1 tiến trình**; nhiều tiến trình WinNest chạy song song vẫn theo `last-write-wins` (có thể ghi đè cập nhật `appId` khác), và `revision` theo từng `appId` chỉ dùng truy vết quan sát với `D2`, không phát hiện/chặn xung đột đa tiến trình; bản ghi mồ côi sau khi `D5` xoá ứng dụng được bỏ qua vô hại ở bản đầu (~1–2 KiB/app dưới trần 2 MiB; chưa tự dọn để tránh xoá nhầm khi `D1` lỗi tạm). Trần phòng vệ `utf8.count <= 4_096` byte ở `T002` (theo `PLAN.md` Q2) là chi tiết thực thi bảo vệ bộ nhớ/hiệu năng, không thu hẹp hay thay đổi hành vi hợp lệ 1.024 grapheme clusters của `SPEC.md` `REQ-004`.

---

## 2. Điều kiện tiên quyết trước khi chạy `/add-execute` (External Blockers)

1. Merge PR `chore/approve-agents-edit` để cập nhật `AGENTS.md` trên `main` từ v2.0.0 lên v2.1.0 (mở 5 path Swift theo A-01).
2. `embed-wine/T001` hoàn tất tạo `Package.swift`, 6 target SPM và 3 test target theo `.sdd/architecture-profile.md` mục 2.1, và Human đã duyệt lại `.sdd/architecture-profile.md` với evidence chạy thật trong repository (`ENG-03` RFC-002).
3. Các task dùng chung đã đối chiếu sẵn sàng: `embed-wine/T003` (`ClockPort`), `embed-wine/T013d` (`SystemClock`), `wapp-file-association/T001` (`maskPathForLog`), `app-list/T008` (`AppListSessionCoordinator`/`AppListViewModel`), `app-list/T009` (`AppListView`/`AppListAssembly`), `delete-app/T002` (`RunningAppStatusPort`), `delete-app/T004` (`DeleteFlowController`) và `run-stop-app/T004` (`RunStopFlowController` — trạng thái đang chạy gồm `StopFailed`).
4. `.sdd/features/per-app-settings/TASKS.md` này đạt `Human Final Review: APPROVED`.

---

## 3. Tasks

### T001 — Domain Models, `PerAppSettingsPolicy` & Thông điệp an toàn `PerAppSettingsMessages`
- Intent reference: `SPEC.md` mục 3, 5, 6; `REQ-003`, `REQ-005`, `REQ-007`, `REQ-010`, `REQ-013`–`REQ-015`, `REQ-020`, `REQ-021`, `NFR-02`; `PLAN.md` Q1, Q3.
- Input and expected outcome: Khung SPM + `wapp-file-association/T001` sẵn sàng → tạo `PerAppSettingsModels.swift` thuần Swift 0 dependency (tên kiểu và `rawValue` JSON trung lập 0 "Wine": `SimulatedWindowsVersion`, `AppDisplayMode`, `VirtualDesktopResolution`, `HiDPIMode`, `GraphicsRenderMode`, `PerAppSettingsProfile` chỉ lưu `launchArgumentsRaw` & `revision` bắt đầu từ `1` theo từng `appId`, `PerAppLaunchConfiguration` kèm `launchArguments: [String]`, `PerAppSettingsState` 6 trạng thái, `PerAppSettingsBlockedReason` + `canRetry`, `PerAppDiskStatus`), `PerAppSettingsPolicy.swift` thuần RAM 0 I/O ≤ 100 ms (chuẩn hoá `nativeWindow` → `virtualDesktopResolution = nil`, tính `hasUnsavedChanges` chuẩn hoá `REQ-005`, `isDefaultProfile`, `canSave`/`canReset` gồm chủ ý vô hiệu khi `NotFoundOnDisk`/`Inaccessible` `REQ-007`/`010`, phân loại rạch ròi `Blocked` `schemaVersion > 1` vs hỏng cú pháp `schemaVersion <= 0`/sai kiểu/`appId` rỗng hoặc trùng), và `PerAppSettingsMessages.swift` (toàn bộ nhãn, tooltip, menu, nhãn trợ năng, hộp thoại xác nhận Huỷ/Đặt lại/Đổi app, biểu ngữ đang chạy `"Thay đổi sẽ có hiệu lực ở lần khởi chạy tiếp theo"`, cảnh báo chỉ đọc, ghi chú bản dựng trung gian `REQ-018`, **thông điệp đạt trần 2 bản sao lưu nêu rõ đường dẫn tương đối `~/Library/Application Support/WinNest/` và hướng dẫn xoá/di chuyển bớt tệp `per-app-settings.corrupt.*.json` trước khi bấm "Thử lại"**, 0 "Wine"/logo `REQ-020`, 0 stack trace/PII `REQ-021`, dùng `maskPathForLog`). Unit test đạt `AC-03`, `AC-05`, `AC-19`.
- Layer and file boundary: `Sources/WinNestDomain/PerAppSettings/PerAppSettingsModels.swift`, `Sources/WinNestDomain/PerAppSettings/PerAppSettingsPolicy.swift`, `Sources/WinNestShared/PerAppSettings/PerAppSettingsMessages.swift`, `Tests/WinNestDomainTests/PerAppSettings/PerAppSettingsPolicyTests.swift`, `Tests/WinNestDomainTests/PerAppSettings/PerAppSettingsMessagesTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: điều kiện mục 2 (`embed-wine/T001` + re-approval Architecture Profile + `wapp-file-association/T001`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`).
- Scope category: none (pure domain models, normalization policy & static messages).
- Human checkpoint: required; xác nhận khoá/giá trị trung lập 0 "Wine", chuẩn hoá `nativeWindow` → `nil`, phân loại `Blocked` vs hỏng cú pháp và hướng dẫn dọn bản sao lưu trong post-code review.
- Shared contract and sync-back: tái sử dụng `maskPathForLog` của C4 (không sửa file C4); `/sdd-trace` N/A (Domain/Shared).
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required (chuẩn — thay đổi `Sources/`, `Tests/`).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T002 — Domain `LaunchArgumentsPolicy` (Finite-State `argv` Tokenizer `O(n)` Quy ước riêng D6)
- Intent reference: `REQ-004`, `REQ-022`, `NFR-02`, `NFR-03`, `NFR-04`, `W-02`; `PLAN.md` mục 2, 3, Q2.
- Input and expected outcome: Tạo `LaunchArgumentsPolicy.swift` thuần RAM tuyến tính `O(n)` (0 shell, 0 backtracking, ≤ 100 ms): chuẩn hoá NFC + trim, kiểm **`String.count <= 1_024` (grapheme clusters) và trần phòng vệ `utf8.count <= 4_096` byte** *(chi tiết thực thi bảo vệ bộ nhớ/hiệu năng theo `PLAN.md` Q2, không thu hẹp hay thay đổi hành vi hợp lệ 1.024 grapheme clusters của `SPEC.md` `REQ-004`)*, chặn toàn bộ ký tự điều khiển không in được ngoài khoảng trắng và `\t` (`\0`, `\r`, `\n`, bidi `U+202A`–`U+202E`, `U+2066`–`U+2069`, `U+200E`, `U+200F`), chặn `argv.count > 64`; cài quy ước tách `argv` riêng của D6 (tối ưu đường dẫn Windows, không áp quy tắc `2n` backslash của `CommandLineToArgvW`): `'`/`"` chỉ mở chuỗi trích dẫn ở đầu đối số hoặc ngay sau `=`; trích dẫn nối liền ký tự (`--file="a b"`, `x='a b'`, `"abc"def`) tạo **1 đối số**; dấu `'`/`"` giữa từ (`don't`, `C:\Users\O'Brien\app.cfg`, `a"b`) là ký tự thường; dấu `'` đầu đối số (`'tis`) mở trích dẫn (báo lỗi nếu chưa đóng); giữ nguyên `\` thường kể cả `\` đứng cuối chuỗi ngoài ngoặc kép; trong `"..."` xử lý `\"` → `"` và `\\"` → `\` + đóng chuỗi; `""` tạo 1 đối số rỗng hợp lệ; gộp khoảng trắng/tab ngoài trích dẫn. Unit test trong `LaunchArgumentsPolicyTests.swift` đạt `AC-04`, `AC-19` (**bắt buộc bảng test đầy đủ mọi ca biên trên + ca đối kháng 1.024 ký tự / 4.096 byte đạt ngưỡng `<= 100 ms` khớp `NFR-02`**).
- Layer and file boundary: `Sources/WinNestDomain/PerAppSettings/LaunchArgumentsPolicy.swift`, `Tests/WinNestDomainTests/PerAppSettings/LaunchArgumentsPolicyTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T001.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (pure in-memory linear-time argument validation & `argv` tokenizer).
- Human checkpoint: required; rà soát sâu quy ước tokenizer D6, trần `utf8.count <= 4_096`, chặn điều khiển/bidi và bảng test ca biên trong post-code review.
- Shared contract and sync-back: 1 nguồn chân lý duy nhất cho `ReadPerAppLaunchConfigUseCase` (`D2`); `/sdd-trace` N/A (Domain).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`).
- Post-code review: required (**sâu** — bảo mật tách `argv` 0 shell & đường dẫn Windows).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003a — Ports thuần dữ liệu (`ARCH-01`), Fakes, `LoadPerAppSettingsUseCase`, `SavePerAppSettingsUseCase` & `ReadPerAppLaunchConfigUseCase`
- Intent reference: `REQ-002`, `REQ-008`, `REQ-010`–`REQ-018`, `NFR-01`, `W-03`; `PLAN.md` mục 2, 3, Q3.
- Input and expected outcome: Tạo `PerAppSettingsPorts.swift` thuần dữ liệu (0 SwiftUI/AppKit: `PerAppSettingsStorePort`, `PerAppSettingsReadPort`, `PerAppStatusQueryPort`; tái sử dụng `ClockPort` của `embed-wine/T003`), `LoadPerAppSettingsUseCase.swift` gắn `/// @ears` (**tổng thời hạn 3 giây** cho đọc tệp D6 + đọc trạng thái `D1`/`D2`/`D5`; tệp chưa tồn tại → hồ sơ mặc định không ghi đĩa; phân biệt `Blocked(canRetry)` cho `D5`/mất khỏi `D1`/`DATA-01`), `SavePerAppSettingsUseCase.swift` gắn `/// @ears` (kiểm TOCTOU `REQ-012` ngay trước ghi; đặt lại mặc định không ghi đĩa thừa nếu đĩa vốn mặc định `REQ-010`; đọc-sửa-ghi nguyên tử hạn 3s `REQ-011`/`016`), `ReadPerAppLaunchConfigUseCase.swift` gắn `/// @ears` (hiện thực `PerAppSettingsReadPort` cho `D2` tại `Preparing`: đọc `launchArgumentsRaw` và tách sẵn `argv` bằng `LaunchArgumentsPolicy`, fallback mặc định + cảnh báo nhẹ nếu tệp lỗi/`Blocked`/sửa tay sai `launchArgumentsRaw` — `REQ-017`), bộ port giả `PerAppSettingsFakes.swift` và unit test trong `PerAppSettingsUseCasesTests.swift` đạt `AC-02`, `AC-08`, `AC-10`–`AC-17` (**nêu tường minh ca test riêng: tệp JSON bị sửa tay chứa `launchArgumentsRaw` không hợp lệ khiến `LaunchArgumentsPolicy` lỗi → `ReadPerAppLaunchConfigUseCase` rơi an toàn về cấu hình mặc định + cảnh báo nhẹ, không chặn `D2` khởi chạy**).
- Layer and file boundary: `Sources/WinNestUsecase/PerAppSettings/PerAppSettingsPorts.swift`, `Sources/WinNestUsecase/PerAppSettings/LoadPerAppSettingsUseCase.swift`, `Sources/WinNestUsecase/PerAppSettings/SavePerAppSettingsUseCase.swift`, `Sources/WinNestUsecase/PerAppSettings/ReadPerAppLaunchConfigUseCase.swift`, `Tests/WinNestUsecaseTests/PerAppSettings/PerAppSettingsFakes.swift`, `Tests/WinNestUsecaseTests/PerAppSettings/PerAppSettingsUseCasesTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002 *(vì `ReadPerAppLaunchConfigUseCase` gọi `LaunchArgumentsPolicy`)*, `embed-wine/T003` (`ClockPort`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (usecase orchestration over pure ports).
- Human checkpoint: required; xác nhận tổng timeout nạp 3s, TOCTOU trước ghi, đặt lại không ghi thừa và fallback mặc định khi JSON bị sửa tay sai `launchArgumentsRaw` trong post-code review.
- Shared contract and sync-back: định nghĩa `PerAppSettingsReadPort` (`pending decision` chờ đồng bộ nối `D2`/`A5`, chưa mutate `.sdd/shared_context.md`); `/sdd-trace --feature=per-app-settings --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `DATA-01`).
- Post-code review: required (chuẩn).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003b — `PerAppSettingsFlowController` (6-State Machine, Single-Session, Switch Confirm, `loadRequestID` & Close During Saving)
- Intent reference: `REQ-001`, `REQ-002`, `REQ-005`–`REQ-012`, `REQ-016`, `REQ-019`, `NFR-02`; `PLAN.md` mục 2, 3, Q4.
- Input and expected outcome: Tạo `PerAppSettingsFlowController.swift` (≤ 200 dòng, gắn `/// @ears` trong `WinNestUsecase`): quản lý đủ 6 trạng thái (`Idle`, `Loading`, `Editing`, `Saving`, `Blocked`, `Failed`); 1 phiên/cửa sổ duy nhất mỗi `appId` trong cùng tiến trình (`REQ-001`, bấm lại đưa lên trước); hỏi xác nhận bỏ thay đổi khi mở `B` lúc `A` có `hasUnsavedChanges`; gắn `loadRequestID` bỏ hoàn toàn kết quả nạp về muộn (`REQ-002`); tính `hasUnsavedChanges` chuẩn hoá bật/tắt "Lưu" (`REQ-005`); hiển thị biểu ngữ đang chạy `D2` (`REQ-006`) và chế độ chỉ đọc khi `NotFoundOnDisk`/`Inaccessible` (`REQ-007`); hộp thoại xác nhận Huỷ/đóng (`REQ-009` ở cả `Editing` & `Failed`) và Đặt lại mặc định (`REQ-010`); chống bấm trùng khi `Loading`/`Saving`/hộp thoại mở và bảo đảm đóng màn hình lúc `Saving` để lượt ghi nguyên tử hoàn tất gọn rồi bỏ cập nhật UI (`REQ-019`). *(Điều kiện tách dự phòng: nếu trong `/add-execute` khối lượng vượt 3,5 giờ hoặc `PerAppSettingsFlowController.swift` sát 200 dòng thì tách riêng phần điều phối hộp thoại xác nhận & chuyển ứng dụng sang file/task con riêng.)* Unit test đạt `AC-01`, `AC-02`, `AC-05`–`AC-10`, `AC-12`, `AC-16`, `AC-18` (**bắt buộc dùng `@Test(arguments:)` table-driven test cho 6 trạng thái vòng đời; lưu ý mốc `NFR-02 ≤ 200 ms` qua port giả chỉ kiểm phần logic, số đo UI thật thực hiện ở T006**).
- Layer and file boundary: `Sources/WinNestUsecase/PerAppSettings/PerAppSettingsFlowController.swift`, `Tests/WinNestUsecaseTests/PerAppSettings/PerAppSettingsFlowControllerTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T003a.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (in-memory 6-state machine & dialog coordination).
- Human checkpoint: required; rà soát sâu table-driven test 6 trạng thái, xác nhận đổi ứng dụng A → B, `loadRequestID` và đóng màn hình lúc `Saving` trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=per-app-settings --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `DATA-01`).
- Post-code review: required (**sâu** — máy trạng thái 6 trạng thái & đồng thời khi đóng lúc `Saving`).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T004 — Infrastructure `JSONPerAppSettingsStore` (`actor`, `O_NOFOLLOW | O_NONBLOCK`, Trần 2 Bản Sao Lưu, `fsync`/`rename`) & `AppStatusQueryAdapter`
- Intent reference: `REQ-003`, `REQ-006`–`REQ-008`, `REQ-011`, `REQ-013`–`REQ-017`, `REQ-020`, `NFR-03`, `NFR-04`, `W-01`, `W-03`; `PLAN.md` mục 2, 3, Q1, Q3, Q4.
- Input and expected outcome: Tạo `JSONPerAppSettingsStore.swift` (Swift `actor` tuần tự hoá 1 tiến trình trên `~/Library/Application Support/WinNest/per-app-settings.json`, tách biệt `library.json` và tệp `.exe` của D2, khoá JSON chỉ dùng `appId`, chỉ lưu `launchArgumentsRaw`, `revision` tăng theo từng `appId`, 0 "Wine" ở khoá/giá trị): đọc bằng `open(O_RDONLY | O_NOFOLLOW | O_NONBLOCK)` → `fstat` (`S_ISREG` chống symlink/FIFO, `st_size <= 2_097_152`) → `pread`; phân loại rạch ròi `Blocked` (`> 2 MiB`/`schemaVersion > 1`/symlink/FIFO/lỗi đọc) vs hỏng cú pháp (`< 2` bản khớp mẫu `per-app-settings.corrupt.<yyyyMMddTHHmmssZ>(-<n>)?.json` → `rename` giữ bản hỏng + tạo tệp mới; `>= 2` bản hoặc lỗi sao lưu/tạo tệp → `.blocked`); ghi đọc-sửa-ghi nguyên tử qua `.per-app-settings.json.tmp-<uuid>` + `fsync` + `rename` (kiểm đích không phải symlink bằng `lstat`); và tạo `AppStatusQueryAdapter.swift` (đọc read-only trạng thái `D1`, `RunningAppStatusPort` của `D2` gồm `Preparing`/`Running`/`Stopping`/`StopFailed`, và `D5` không sửa file nguồn D1/D2/D5). *(Điều kiện tách dự phòng: nếu trong `/add-execute` khối lượng vượt 3,5 giờ thì tách `AppStatusQueryAdapter` sang task con riêng.)* Integration test trong `WinNestInfrastructureTests` đạt `AC-03`, `AC-06`–`AC-08`, `AC-11`, `AC-13`–`AC-17`, `AC-19` (**bắt buộc có ca test symlink, FIFO tạo bằng `mkfifo` trong thư mục tạm cô lập — skip có điều kiện nếu môi trường không cho tạo, `chmod 000` bỏ qua khi `geteuid() == 0`, > 2 MiB, `schemaVersion > 1`, phục hồi `< 2` bản gồm hậu tố chống trùng cùng giây `(-<n>)?` vs đạt trần 2 bản, giữ nguyên 200 `appId` khác, kiểm chuỗi JSON lưu ra có 0 "Wine" và khoá chỉ dùng `appId`, và test `AppStatusQueryAdapter` coi `StopFailed` là đang chạy**).
- Layer and file boundary: `Sources/WinNestInfrastructure/PerAppSettings/JSONPerAppSettingsStore.swift`, `Sources/WinNestInfrastructure/PerAppSettings/AppStatusQueryAdapter.swift`, `Tests/WinNestInfrastructureTests/PerAppSettings/JSONPerAppSettingsStoreTests.swift`, `Tests/WinNestInfrastructureTests/PerAppSettings/AppStatusQueryAdapterTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T003a, `app-list/T008`, `delete-app/T002` (`RunningAppStatusPort`), `delete-app/T004` (`DeleteFlowController`), `run-stop-app/T004` (`RunStopFlowController` — trạng thái đang chạy gồm `StopFailed`).
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation (`URL`, `FileManager`, `JSONEncoder`/`JSONDecoder`), Darwin/POSIX (`open`, `O_RDONLY`, `O_NOFOLLOW`, `O_NONBLOCK`, `fstat`, `lstat`, `pread`, `fsync`, `rename`), Swift Testing; 3 lệnh swift (POSIX test chỉ có giá trị trên macOS).
- Scope category: persistence business-data mutation (cục bộ riêng D6 trên thư mục tạm khi test; 0 chạm `library.json`).
- Human checkpoint: required; rà soát sâu integration test `O_NOFOLLOW | O_NONBLOCK` (symlink/FIFO/`chmod 000`), mẫu sao lưu trần 2 bản (+ hậu tố trùng giây), `fsync` + `rename` và parity `StopFailed` trong post-code review.
- Shared contract and sync-back: tương thích read-only D1/D2/D5; không mutate `.sdd/shared_context.md`; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`).
- Post-code review: required (**sâu** — lưu trữ nguyên tử `DATA-01` & POSIX bảo mật).
- Execution readiness: sequential-handoff (file boundary độc lập với `T003b` nhưng vẫn thực thi tuần tự sau `T003b` ở chế độ `direct` cho 1 người `hyy04`); direct; exclusive boundary trên.

### T005a — Interface `PerAppSettingsViewModel` & `PerAppSettingsFormView` (3 Nhóm Tuỳ Chọn)
- Intent reference: `REQ-003`–`REQ-007`, `REQ-018`, `REQ-020`–`REQ-022`, `NFR-02`; `PLAN.md` mục 2, 3, Q4.
- Input and expected outcome: Tạo `PerAppSettingsViewModel.swift` (`@MainActor` Observable bọc mỏng `PerAppSettingsFlowController`, 0 truy cập filesystem/AppKit trực tiếp) và `PerAppSettingsFormView.swift` (biểu mẫu 3 nhóm tuỳ chọn chuẩn `REQ-003`: Phiên bản Windows mô phỏng, Đồ hoạ 3 nhóm ẩn/vô hiệu độ phân giải khi `nativeWindow`, Tham số khởi chạy có gợi ý lỗi hợp lệ inline `≤ 100 ms`; chế độ chỉ đọc kèm cảnh báo khi `NotFoundOnDisk`/`Inaccessible` vô hiệu cả "Lưu" và "Đặt lại mặc định"; biểu ngữ `"Thay đổi sẽ có hiệu lực ở lần khởi chạy tiếp theo"` khi `D2` đang chạy; ghi chú minh bạch bản dựng trung gian `REQ-018`; 0 "Wine"/logo trên 100% nhãn, tuỳ chọn, tooltip, menu và accessibility label). Biên dịch và lint sạch bằng 3 lệnh swift.
- Layer and file boundary: `Sources/WinNestInterface/PerAppSettings/PerAppSettingsViewModel.swift`, `Sources/WinNestInterface/PerAppSettings/PerAppSettingsFormView.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T003b.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI/Observation; 3 lệnh swift.
- Scope category: none (thin view model & settings form UI).
- Human checkpoint: required; xác nhận ẩn độ phân giải ở `nativeWindow`, chỉ đọc khi mất đĩa, biểu ngữ đang chạy và 0 "Wine"/logo ở tooltip/menu/accessibility trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=per-app-settings --diff`.
- High-risk review route: N/A.
- Post-code review: required (chuẩn).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T005b — Interface `PerAppSettingsView` (Hộp thoại Xác nhận/`Blocked`/`Failed`) & `PerAppSettingsAssembly`
- Intent reference: `REQ-001`, `REQ-008`–`REQ-010`, `REQ-013`–`REQ-022`, `W-03`; `PLAN.md` mục 2, 3, 6, Q3, Q4.
- Input and expected outcome: Tạo `PerAppSettingsView.swift` (tiêu đề giữ tên app người dùng đặt, nhúng `PerAppSettingsFormView`, nút "Lưu"/"Huỷ"/"Đặt lại mặc định", hộp thoại xác nhận bỏ thay đổi chưa lưu khi Huỷ/đóng/chuyển app A → B, hộp thoại xác nhận "Đặt lại mặc định", màn hình `Blocked` phân tách nút "Thử lại" theo `canRetry` và màn hình `Failed` giữ nguyên bản nháp để "Lưu" lại/"Huỷ", gọi đóng an toàn lúc `Saving`, 0 "Wine"/logo ở 100% UI/tooltip/menu/accessibility) và `PerAppSettingsAssembly.swift` (composition root tại `WinNestApp`: nối nút/menu ngữ cảnh "Cài đặt" từ `D1`, nối sẵn `ReadPerAppLaunchConfigUseCase` cho `PerAppSettingsReadPort` và `AppStatusQueryAdapter` đọc `D1`/`D2`/`D5` mà không sửa file nguồn đã khoá của D1/D2/D5). **Kiểm biên dịch và lint sạch bằng 3 lệnh swift; hành vi tương tác UI thật (hộp thoại, chuyển ứng dụng, đo phản hồi ≤ 200 ms) kiểm trực quan tại `T006` (logic cốt lõi đã unit-test ở `T003a`/`T003b`).**
- Layer and file boundary: `Sources/WinNestInterface/PerAppSettings/PerAppSettingsView.swift`, `Sources/WinNestApp/PerAppSettingsAssembly.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T004, T005a, `embed-wine/T013d` (`SystemClock`), `app-list/T009` (`AppListView`/`AppListAssembly`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI; 3 lệnh swift.
- Scope category: none (UI presentation & composition root wiring).
- Human checkpoint: required; xác nhận hộp thoại xác nhận, phân tách "Thử lại" ở `Blocked`/`Failed`, không chạm file nguồn D1/D2/D5 và 0 "Wine"/logo trong post-code review.
- Shared contract and sync-back: chạy `/sdd-trace --feature=per-app-settings` và `/sdd-sync --feature=per-app-settings` sau T005b; đồng bộ nối `D2`/`A5` qua `/sdd-sync` (kèm `/sdd-update` nhẹ cho `D2` hoặc giao `A5`) khi tích hợp.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required (chuẩn).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T006 — Kiểm thử tay trên macOS (Thư mục cấu hình mẫu cô lập, ghi nhận macOS & APFS, Human Checkpoint bắt buộc)
- Intent reference: `AC-01`–`AC-19`, `NFR-01` (tổng nạp 3s, ghi 3s), `NFR-02` (đo thực tế ≤ 200 ms & kiểm biểu mẫu ≤ 100 ms), `NFR-03` (2 MiB, trần 2 bản sao lưu, ≥ 200 app), `NFR-04` (tiếng Việt NFC/NFD & `\` Windows), `REQ-020`, `REQ-021`.
- Input and expected outcome: **Chỉ dùng thư mục cấu hình mẫu cô lập (tệp JSON hợp lệ, tệp hỏng cú pháp với 0/1/2 bản sao lưu, tệp `schemaVersion: 2`, tệp > 2 MiB, symlink thử nghiệm) — tuyệt đối không đụng tệp cấu hình thật hay `library.json` thật của người dùng.** Sau khi nhận Human checkpoint cho phép rõ ràng, chạy checklist trực quan trên macOS kiểm chứng toàn bộ `AC-01`–`AC-19`, **ghi nhận đầy đủ môi trường kiểm thử (phiên bản macOS, APFS case-sensitive hay case-insensitive)**, kiểm lưu & đóng/mở lại WinNest giữ nguyên cấu hình, kiểm tham số đường dẫn Windows `C:\Users\O'Brien\app.cfg`, kiểm biểu ngữ đang chạy `D2`, kiểm VoiceOver/tooltip/menu & nội dung JSON xác nhận 0 "Wine"/logo. **Giới hạn phạm vi `AC-17` ở `T006`:** không có task nào trong D6 sửa file nguồn `D2` đã khoá nên `AC-17` (đọc nhất quán tại `Preparing`, trả mảng `argv` tách sẵn, fallback mặc định khi tệp D6 lỗi) đã kiểm chứng tự động mức usecase/adapter ở `T003a`/`T004` và nối sẵn ở `PerAppSettingsAssembly` (`T005b`); **kiểm thử đầu-cuối (end-to-end) `D2` thực sự truyền `argv` từ D6 sang tiến trình Windows nằm ngoài `T006` và chỉ thực hiện sau khi đồng bộ nối `D2`/`A5` qua `/sdd-sync`**. Ghi báo cáo vào `.sdd/reviews/manual-test-per-app-settings-<ngày>.md` để Human duyệt.
- Layer and file boundary: `.sdd/reviews/manual-test-per-app-settings-<ngày>.md` (không sửa source code).
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T005b.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: N/A (kiểm thử tay trên thư mục cấu hình mẫu cô lập với Human checkpoint bắt buộc; automated tests đã chạy đủ ở T001–T005b bằng 3 lệnh swift).
- Scope category: persistence business-data mutation (chỉ trên thư mục mẫu cô lập; 0 chạm dữ liệu thật).
- Human checkpoint: required; **bắt buộc Human cho phép rõ ràng trước khi bắt đầu T006** và duyệt báo cáo sau khi chạy.
- Shared contract and sync-back: `/sdd-sync --feature=per-app-settings` sau T006; đồng bộ hợp đồng `PerAppSettingsReadPort` với `D2`/`A5`.
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`).
- Post-code review: N/A (không đổi source code; post-code review của T001–T005b lập riêng tại `.sdd/reviews/post-code-per-app-settings-<delivery>.md`).
- Execution readiness: single-owned; Human.

---

## 4. Thứ tự phụ thuộc và ước lượng

```text
[External: Merge PR chore/approve-agents-edit (AGENTS.md v2.1.0) + embed-wine/T001 + Re-approve Architecture Profile + embed-wine/T003,T013d + wapp-file-association/T001 + app-list/T008,T009 + delete-app/T002,T004 + run-stop-app/T004]
  └→ T001 (Domain Models, PerAppSettingsPolicy & Messages)
       └→ T002 (LaunchArgumentsPolicy: O(n) argv Tokenizer + utf8 <= 4_096)
            └→ T003a (Ports + Fakes + Load/Save 3s & ReadPerAppLaunchConfigUseCase; cần T002 vì dùng LaunchArgumentsPolicy)
                 ├─→ T003b (PerAppSettingsFlowController: 6-State, Switch Confirm, Close Saving) → T005a (ViewModel + FormView) ──┐
                 └─→ T004 (JSONPerAppSettingsStore actor O_NOFOLLOW/2-Backup/fsync+rename & AppStatusQueryAdapter) ───────────────┼→ T005b (Dialogs/Blocked View + Assembly) → T006 (Manual macOS Test)
  (T004 có file boundary độc lập với T003b nhưng ở chế độ direct sequential-handoff cho 1 người hyy04 vẫn thực thi tuần tự: T001 → T002 → T003a → T003b → T004 → T005a → T005b → T006; T005b phụ thuộc đồng thời T004 + T005a + embed-wine/T013d + app-list/T009)
```

| Nhóm | Task | Ước lượng | Post-code review |
| :--- | :--- | :--- | :--- |
| Domain & Shared (Models, Normalization Policy, Messages) | T001 (3) | 3 giờ | Có (chuẩn) |
| Domain Linear-Time `argv` Tokenizer & Validator | T002 (3) | 3 giờ | Có (sâu) |
| Usecase (Ports/UseCases/Read-for-D2 & 6-State FlowController) | T003a (3), T003b (3,5) | 6,5 giờ | T003a: chuẩn; T003b: sâu |
| Infrastructure (`actor` POSIX JSON Store & D1/D2/D5 Adapter) | T004 (3,5) | 3,5 giờ | Có (sâu) |
| Interface & App Assembly (`T005a`/`T005b`) | T005a (3), T005b (3) | 6 giờ | Có (chuẩn) |
| Manual macOS test (thư mục cấu hình mẫu cô lập, macOS/APFS) | T006 (3) | 3 giờ | N/A |
| **Tổng 8 task** | **Tất cả ≤ 3,5 giờ (`within-guideline`)** | **25 giờ** | **3 sâu / 4 chuẩn / 1 N/A** |

*(Ước lượng là sizing signal chưa tính thời gian review; không có task nào vượt 3,5 giờ và không cần sizing exception; đã ghi rõ điều kiện tách dự phòng cho `T003b` và `T004` nếu sát/vượt 3,5 giờ trong `/add-execute`.)*

### Bảng ánh xạ `AC-01`–`AC-19` → Task (19/19 AC)

| AC | Task kiểm chứng | AC | Task kiểm chứng | AC | Task kiểm chứng | AC | Task kiểm chứng |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| AC-01 | T003b, T005b, T006 | AC-06 | T003b, T004, T005a, T006 | AC-11 | T003a, T004, T006 | AC-16 | T003a, T003b, T004, T005b, T006 |
| AC-02 | T003a, T003b, T006 | AC-07 | T003b, T004, T005a, T006 | AC-12 | T003a, T003b, T006 | AC-17 | T003a, T004, T005a, T005b, T006 |
| AC-03 | T001, T004, T005a, T006 | AC-08 | T003a, T003b, T004, T005b, T006 | AC-13 | T003a, T004, T005b, T006 | AC-18 | T003b, T005b, T006 |
| AC-04 | T002, T005a, T006 | AC-09 | T003b, T005b, T006 | AC-14 | T003a, T004, T005b, T006 | AC-19 | T001, T002, T004, T005a, T005b, T006 |
| AC-05 | T001, T003b, T005a, T006 | AC-10 | T003a, T003b, T005b, T006 | AC-15 | T003a, T004, T005b, T006 | | |

---

## 5. Rủi ro giao hàng

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| `embed-wine/T001`, merge PR `chore/approve-agents-edit` hoặc các task dùng chung (`embed-wine/T003`, `T013d`, `wapp-file-association/T001`, `app-list/T008`, `T009`, `delete-app/T002`, `T004`, `run-stop-app/T004`) chậm hoàn tất | Cao | Đóng băng sẵn trọn bộ `CONTEXT`, `SPEC`, `PLAN`, `TASKS` của D6; chuẩn bị trước bộ tệp JSON mẫu cô lập cho T006 trong lúc chờ. |
| Lỗi tách `argv` làm hỏng đường dẫn Windows (`\`) hoặc lỗi `O_NOFOLLOW`/trần 2 bản sao lưu làm mất cấu hình (`SEC-01`, `DATA-01`) | Cao | Bắt buộc post-code review mức **sâu** cho `T002`, `T003b`, `T004` với bảng test tokenizer đầy đủ, test JSON sửa tay sai `launchArgumentsRaw` ở `T003a`, và integration test POSIX trên macOS ở `T004`. |
| Khoá liên tiến trình & bản ghi mồ côi sau xoá ở `D5` (giới hạn đã biết đồng bộ D1+D3+D4+D5) | Trung bình | `JSONPerAppSettingsStore` (`actor`) chỉ tuần tự hoá trong **1 tiến trình**; nhiều tiến trình WinNest chạy song song vẫn chịu `last-write-wins` (có thể ghi đè cập nhật `appId` khác), `revision` chỉ dùng truy vết quan sát với `D2` không chặn xung đột đa tiến trình; bản ghi mồ côi (~1–2 KiB/app dưới trần 2 MiB) bỏ qua vô hại ở bản đầu (không tự dọn để tránh xoá nhầm khi `D1` lỗi tạm). |
| `D2` đã khoá SDD và `A5` chưa có SDD khi D6 triển khai | Trung bình | Không task nào trong D6 sửa file nguồn D1/D2/D5; `AC-17` kiểm chứng tự động ở `T003a`/`T004` và nối sẵn `PerAppSettingsReadPort` ở `T005b` kèm ghi chú minh bạch (`REQ-018`); kiểm thử đầu-cuối (end-to-end) `D2` truyền `argv` sang tiến trình Windows thực hiện sau khi đồng bộ nối `D2`/`A5` qua `/sdd-sync`. |
| Phụ thuộc máy macOS có Swift 6 để chạy 3 lệnh swift và test POSIX `O_NOFOLLOW`/`fsync`/`rename` (`ENG-03`) | Cao | **Kết quả `swift test` POSIX ở `T004` chỉ có giá trị trên macOS (tuyệt đối không dùng kết quả chạy thử trên Linux để đánh dấu đạt)**; **chủ động lên lịch mượn/chạy máy Mac sớm cho `T006` vì chỉ 1/4 thành viên có máy Mac**; T006 ghi rõ phiên bản macOS + APFS case-sensitive/insensitive. |

---

## Current Handoff State

Chưa có Execution Record hoặc Action Record. `/add-execute` ghi tại đây sau khi `TASKS.md` được `APPROVED` và các điều kiện mục 2 hoàn tất.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/per-app-settings/TASKS.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`) — 8 task atomic (`T001`, `T002`, `T003a`, `T003b`, `T004`, `T005a`, `T005b`, `T006`), tổng ước lượng 25 giờ, mọi task ≤ 3,5 giờ (`within-guideline`), phủ đủ 19/19 AC
- Recommendation: Người 3 (`hyy04`) xem xét và duyệt `.sdd/features/per-app-settings/TASKS.md` v1.0.0 bằng `/sdd-review --feature=per-app-settings --artifact=tasks --status=APPROVED ...`; sau đó hoàn tất chuỗi kiểm định `/sdd-audit --feature=per-app-settings`, `/sdd-trace --feature=per-app-settings --diff`, `/sdd-sync --feature=per-app-settings` và `/git-validate --scope=commit --feature=per-app-settings`. Chỉ chạy `/add-execute --feature=per-app-settings --task=T001` sau khi `TASKS.md` đạt `APPROVED` **và** các điều kiện mục 2 hoàn tất.
- Evidence: `.sdd/features/per-app-settings/PLAN.md` v1.0.0 (`APPROVED`, `hyy04`, `2026-12-08T15:20:26+07:00`); `.sdd/features/per-app-settings/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-08T14:55:38+07:00`); `.sdd/features/per-app-settings/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-per-app-settings.md` (`PASS & APPROVED`, `W-01`–`W-03`); đối chiếu trực tiếp mã task `blockedBy` từ `.sdd/features/embed-wine/TASKS.md` (`T001`, `T003`, `T013d`), `.sdd/features/wapp-file-association/TASKS.md` (`T001`), `.sdd/features/app-list/TASKS.md` (`T008`, `T009`), `.sdd/features/delete-app/TASKS.md` (`T002`, `T004`) và `.sdd/features/run-stop-app/TASKS.md` (`T004`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0).
- Risks and assumptions: Toàn bộ task code `T001`–`T005b` đang bị chặn bởi mục 2 (không áp ngoại lệ `ENG-03` và không dùng lệnh `UNVERIFIED`); áp dụng post-code review mức **sâu** cho `T002`/`T003b`/`T004` kèm điều kiện tách dự phòng cho `T003b`/`T004`; POSIX test chỉ có giá trị trên macOS; `T006` chỉ dùng thư mục cấu hình mẫu cô lập sau Human checkpoint và ghi nhận macOS + APFS; chưa mutate `.sdd/shared_context.md`.
- Alternatives considered: (1) Gộp `T003a`+`T003b` hoặc `T005a`+`T005b` — bị loại theo Q4 để giữ mọi task ≤ 3,5 giờ; (2) Tạo `WinNestInterfaceTests` — bị loại vì ngoài 3 test target trong profile mục 2.1; (3) Sửa trực tiếp file nguồn D1/D2/D5 — bị loại để bảo toàn artifact đã khoá.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/per-app-settings/TASKS.md` v1.0.0 qua `/sdd-review` (lưu ý: phê duyệt `TASKS.md` chưa cấp execution grant; `/add-execute` chỉ chạy sau khi các điều kiện mục 2 hoàn tất).

## Human Final Review

- Status: APPROVED
- Decision: Duyet TASKS.md v1.0.0 (8 task <= 3.5h, 19/19 AC, da doi chieu dung toan bo ma blockedBy cheo feature va ghi ro gioi han da tien trinh cung pham vi AC-17 o T006)
- Reviewer: hyy04
- Reviewed at: 2026-12-08T15:36:03+07:00
- Follow-up: Chay /sdd-audit, /sdd-trace --diff va /sdd-sync cho per-app-settings
