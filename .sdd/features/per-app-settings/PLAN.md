# PLAN — per-app-settings

# Version: 1.0.0
# Status: DRAFT
# Spec: `.sdd/features/per-app-settings/SPEC.md` v1.0.0 APPROVED & LOCKED
# Feature: per-app-settings
# Owner: Người 3 (hyy04)
# Depth: DETAILED (kế thừa CONTEXT/SPEC) · Risk posture: elevated
# Ngày tạo: 2026-12-08

---

## 1. Architecture Profile Reference

- **Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0 mở 5 path Swift theo A-01); `.sdd/reviews/lint-per-app-settings.md` (`PASS & APPROVED`, `hyy04`, `2026-12-08T14:54:52+07:00`).
- **Binding sử dụng:** Swift 6 (`swift-tools-version: 6.0`), SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 SPM target + đúng 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), Foundation (`URL`, `FileManager`, `JSONEncoder`/`JSONDecoder`), Darwin/POSIX (`open(O_RDONLY | O_NOFOLLOW | O_NONBLOCK)`, `fstat`, `lstat`, `pread`, `fsync`, `rename`), Swift Testing (`import Testing`). Không cần AppKit cho D6.
- **Exact approved commands:** `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Không dùng / chưa kiểm chứng:** Không dùng HTTP server, DB, ORM, cache, message broker hay third-party package; không dùng lệnh `UNVERIFIED` (`XcodeGen`, `xcodebuild`, CI macOS, ký/notarize); không tạo test target ngoài 3 test target của profile.
- **Phụ thuộc khởi tạo & tích hợp:** Repository chưa có `Package.swift` và `Sources/WinNest*`. Triển khai code của D6 phụ thuộc: (1) merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0); (2) `embed-wine/T001` hoàn tất khung SPM + Human duyệt lại `.sdd/architecture-profile.md` (`ENG-03` RFC-002); (3) thành phần dùng chung từ `embed-wine` (`ClockPort`), `wapp-file-association` (`maskPathForLog`) và trạng thái đọc từ `app-list` (D1), `run-stop-app` (D2), `delete-app` (D5). *(Lưu ý cho `/sdd-tasks`: đối chiếu chính xác mã task `blockedBy` từ các `TASKS.md` đã duyệt.)*

---

## 2. Architectural Approach

Áp dụng Clean Architecture / Hexagonal (`ARCH-01`) ở mức `DETAILED` / `elevated`: toàn bộ mô hình khoá/giá trị trung lập, chuẩn hoá hồ sơ, finite-state tokenizer tách `argv` thân thiện đường dẫn Windows và máy trạng thái 6 trạng thái (`Idle`, `Loading`, `Editing`, `Saving`, `Blocked`, `Failed`) nằm trong `WinNestDomain` và `WinNestUsecase`; `WinNestInfrastructure` triển khai kho lưu JSON cô lập (`actor`, `O_NOFOLLOW | O_NONBLOCK`, `fsync` + `rename` nguyên tử, phục hồi trần 2 bản sao lưu) và adapter đọc trạng thái `D1`/`D2`/`D5`; `WinNestInterface` (SwiftUI) bọc mỏng `@MainActor`; `WinNestApp` nối dây điểm vào "Cài đặt" từ `D1` và cổng đọc `PerAppSettingsReadPort` mà không sửa file nguồn đã khoá của D1/D2/D5/C4/`embed-wine`.

- **Kho JSON cô lập, phân loại lỗi & đọc/ghi nguyên tử (`Q1`, `W-01`, `W-03`, `DATA-01`):**
  - Lưu cô lập tại `~/Library/Application Support/WinNest/per-app-settings.json` (tách biệt hoàn toàn `library.json` của D1/D5 và tệp ghi nhớ `.exe` của D2; khoá bản ghi chỉ dùng `appId`, chỉ lưu chuỗi gốc `launchArgumentsRaw` khớp Data Model của `SPEC.md`). `revision` (`UInt64`, bắt đầu từ `1` khi tuỳ chỉnh lần đầu) tăng đơn điệu **theo từng `appId`**, chỉ dùng cho truy vết/quan sát với `D2`, không dùng để từ chối ghi.
  - `JSONPerAppSettingsStore` là Swift `actor` tuần tự hoá mọi lượt đọc & đọc-sửa-ghi trong **1 tiến trình** (hoàn tất nguyên tử kể cả khi đóng màn hình giữa `Saving` — `REQ-019`). *Giới hạn đã biết (đồng bộ D1/D3/D4/D5):* nhiều tiến trình WinNest chạy song song cùng ghi vẫn chịu `last-write-wins` (có thể ghi đè cập nhật của `appId` khác giữa 2 tiến trình — thuộc bài toán khoá tệp liên tiến trình chung của dự án).
  - Đọc nguyên tử: `open(path, O_RDONLY | O_NOFOLLOW | O_NONBLOCK)` → `fstat(fd)` (`S_ISREG` loại symlink/FIFO, `st_size <= 2_097_152` tức 2 MiB) → `pread` trên cùng `fd`.
  - **Phân loại rạch ròi 2 nhóm sự cố tệp:**
    - **`Blocked` ngay không đụng tệp (`REQ-013`):** tệp `> 2 MiB`, `schemaVersion > 1`, symlink/FIFO/không phải tệp thường, lỗi đọc quyền/I/O/quá 3s.
    - **Hỏng cú pháp/dữ liệu kích hoạt phục hồi trần 2 bản (`REQ-014`/`015`):** JSON sai cú pháp, thiếu `schemaVersion` hoặc `schemaVersion <= 0`/sai kiểu, `profiles` sai kiểu, `appId` rỗng hoặc trùng lặp. Đếm các tệp cùng thư mục khớp mẫu cố định **`per-app-settings.corrupt.<yyyyMMddTHHmmssZ>(-<n>)?.json`**: khi `< 2` bản → `rename` bản hỏng rồi ghi tệp rỗng hợp lệ mới (`fsync` + `rename`); khi `>= 2` bản hoặc lỗi sao lưu/tạo tệp mới → `.blocked` kèm hướng dẫn xoá/di chuyển bớt tệp `per-app-settings.corrupt.*.json` tại `~/Library/Application Support/WinNest/` trước khi bấm "Thử lại". *Cửa sổ crash nhỏ:* nếu app thoát ngay giữa bước `rename` bản hỏng và tạo tệp rỗng mới thì tệp chính tạm vắng — lần mở sau nạp mặc định (`REQ-002`) và `D2` rơi mặc định (`REQ-017`) trong khi bản gốc hỏng vẫn được giữ nguyên.
  - Ghi nguyên tử (`REQ-011`): đọc lại bản mới nhất trong `actor`, cập nhật đúng `appId` (`updatedAt` UTC, tăng `revision`), kiểm đích không phải symlink qua `lstat`, ghi tệp tạm `.per-app-settings.json.tmp-<uuid>` cùng thư mục → `fsync` → `rename` nguyên tử.
- **Finite-state tokenizer `argv` tuyến tính `O(n)` (`Q2`, `W-02`, `REQ-004`, `SEC-01`):**
  - `LaunchArgumentsPolicy` (`WinNestDomain`, ≤ 100 ms): NFC + trim, kiểm `String.count <= 1_024` (grapheme clusters) **và trần phòng vệ `utf8.count <= 4_096` byte**, chặn mọi ký tự điều khiển ngoài khoảng trắng/`\t` (`\0`, `\r`, `\n`, bidi `U+202A`–`U+202E`, `U+2066`–`U+2069`, `U+200E`, `U+200F`), chặn `argv.count > 64`.
  - Quy ước tách `argv` riêng của D6 (tối ưu đường dẫn Windows, không áp quy tắc `2n` backslash của `CommandLineToArgvW`, 0 shell): `'`/`"` chỉ mở trích dẫn ở đầu đối số hoặc ngay sau `=` (nên `'tis` mở trích dẫn và báo lỗi nếu chưa đóng; còn `'`/`"` giữa từ như `don't`, `C:\Users\O'Brien\app.cfg`, `a"b` là ký tự thường); trích dẫn nối liền ký tự (`--file="a b"`, `x='a b'`, `"abc"def`) tạo **1 đối số**; giữ nguyên `\` thường (kể cả `\` đứng cuối chuỗi ngoài ngoặc kép); trong `"..."` xử lý `\"` → `"` và `\\"` → `\` + đóng chuỗi; `""` tạo 1 đối số rỗng hợp lệ; gộp khoảng trắng/tab ngoài trích dẫn.
- **Máy trạng thái 6 trạng thái & 3 port thuần dữ liệu (`Q3`, `W-03`, `Q6`):**
  - Đặt `PerAppSettingsFlowController` trong `WinNestUsecase` để unit-test 100% 6 trạng thái trong `WinNestUsecaseTests` không cần `WinNestInterfaceTests`.
  - `ReadPerAppLaunchConfigUseCase` hiện thực `PerAppSettingsReadPort` cho `D2` tại `Preparing`: đọc `launchArgumentsRaw` từ `JSONPerAppSettingsStore` và tách `argv` bằng cùng `LaunchArgumentsPolicy` (1 nguồn chân lý duy nhất); **nếu tệp JSON bị sửa tay chứa `launchArgumentsRaw` không hợp lệ khiến `LaunchArgumentsPolicy` báo lỗi → rơi an toàn về cấu hình mặc định + cảnh báo nhẹ, tuyệt đối không chặn `D2` khởi chạy** (`REQ-017`). `AppStatusQueryAdapter` đọc trạng thái đang chạy của `D2` nhất quán với `RunningAppStatusPort` (`Preparing`/`Running`/`Stopping`/`StopFailed`).

---

## 3. Components

Toàn bộ file đặt dưới `PerAppSettings/` và `PerAppSettingsAssembly.swift` (không chạm file nguồn đã khoá của `AppList/`, `RunStopApp/`, `DeleteApp/`, `WappFileAssociation/`, `DragDropImport/`, `PackageCreator/`, `LogViewerDiagnostics/`, `embed-wine`, `wine-run-exe`); mỗi source file ≤ 200 dòng, method ≤ 50 dòng (`.sdd/constraints/global.md` §3); mọi business method trong `WinNestUsecase` gắn `/// @ears .sdd/features/per-app-settings/SPEC.md#REQ-XXX` (`ENG-01`).

| Layer / Target | File (đề xuất) | Trách nhiệm & giao diện chính |
| :--- | :--- | :--- |
| `WinNestDomain` | `Sources/WinNestDomain/PerAppSettings/PerAppSettingsModels.swift` | Thuần Swift (0 dependency, 0 "Wine" ở tên/rawValue): `SimulatedWindowsVersion`, `AppDisplayMode`, `VirtualDesktopResolution`, `HiDPIMode`, `GraphicsRenderMode`, `PerAppSettingsProfile` (chỉ lưu `launchArgumentsRaw`, `revision` bắt đầu từ `1` theo từng `appId`), `PerAppLaunchConfiguration` (kèm `launchArguments: [String]` tách sẵn cho `D2`), `PerAppSettingsState` (6), `PerAppSettingsBlockedReason` + `canRetry`, `PerAppDiskStatus` |
| `WinNestDomain` | `Sources/WinNestDomain/PerAppSettings/PerAppSettingsPolicy.swift` | Chuẩn hoá hồ sơ (`nativeWindow` → `virtualDesktopResolution = nil`), tính `hasUnsavedChanges` chuẩn hoá (`REQ-005`), kiểm `isDefaultProfile`, `canSave`/`canReset` (`REQ-007`/`010`), phân loại schema `Blocked` (`schemaVersion > 1`) vs hỏng cú pháp (`schemaVersion <= 0`/sai kiểu/`appId` rỗng-trùng) |
| `WinNestDomain` | `Sources/WinNestDomain/PerAppSettings/LaunchArgumentsPolicy.swift` | Finite-state tokenizer tuyến tính `O(n)` ≤ 100 ms (`REQ-004`, `W-02`): NFC+trim, ≤ 1.024 grapheme clusters & `utf8.count <= 4_096`, ≤ 64 đối số, chặn điều khiển/bidi, `'`/`"` chỉ mở đầu đối số/sau `=`, nối liền 1 đối số, giữ `\` Windows kể cả cuối chuỗi, `\"` & `\\"` trong `"..."`, `""`, 0 shell |
| `WinNestShared` | `Sources/WinNestShared/PerAppSettings/PerAppSettingsMessages.swift` | Thông điệp, nhãn trường, tooltip, menu, accessibility, xác nhận Huỷ/Đặt lại, biểu ngữ đang chạy (`REQ-006`), cảnh báo chỉ đọc (`REQ-007`), ghi chú bản dựng trung gian (`REQ-018`), thông điệp đạt trần 2 bản nêu rõ `~/Library/Application Support/WinNest/` và xoá/di chuyển `per-app-settings.corrupt.*.json` trước khi thử lại, 0 "Wine"/logo (`REQ-020`), 0 stack trace/PII (`REQ-021`, dùng `maskPathForLog`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/PerAppSettings/PerAppSettingsPorts.swift` | 3 protocol thuần dữ liệu (0 SwiftUI/AppKit): `PerAppSettingsStorePort`, `PerAppSettingsReadPort` (cho `D2` tại `Preparing`), `PerAppStatusQueryPort` (đọc `D1`/`D2`/`D5`); tái sử dụng `ClockPort` (`embed-wine`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/PerAppSettings/LoadPerAppSettingsUseCase.swift`, `SavePerAppSettingsUseCase.swift`, `ReadPerAppLaunchConfigUseCase.swift` | `LoadPerAppSettingsUseCase` (tổng **3 giây**, tệp chưa có → mặc định 0 ghi đĩa); `SavePerAppSettingsUseCase` (TOCTOU `REQ-012`, đặt lại không ghi thừa `REQ-010`, đọc-sửa-ghi nguyên tử 3s `REQ-011`/`016`); `ReadPerAppLaunchConfigUseCase` (tách `argv` bằng `LaunchArgumentsPolicy`, fallback mặc định + cảnh báo nhẹ cả khi JSON bị sửa tay làm `launchArgumentsRaw` không hợp lệ — `REQ-017`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/PerAppSettings/PerAppSettingsFlowController.swift` | Máy trạng thái 6 trạng thái (`REQ-001`–`019`): 1 phiên/`appId` trong cùng tiến trình, xác nhận đổi A → B khi có nháp, `loadRequestID` bỏ kết quả muộn, `hasUnsavedChanges`, chế độ chỉ đọc/đang chạy, xác nhận Huỷ/Đặt lại, chống bấm trùng & đóng an toàn lúc `Saving` |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/PerAppSettings/JSONPerAppSettingsStore.swift`, `AppStatusQueryAdapter.swift` | `JSONPerAppSettingsStore` (`actor`, `per-app-settings.json`, `O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK` + `fstat` 2 MiB + `pread`, mẫu sao lưu `per-app-settings.corrupt.<yyyyMMddTHHmmssZ>(-<n>)?.json` trần 2 bản, `fsync` + `rename`, khoá JSON chỉ dùng `appId`, 0 "Wine"); `AppStatusQueryAdapter` (đọc `D1`, `RunningAppStatusPort` của `D2` gồm `StopFailed`, và `D5` không sửa file nguồn) |
| `WinNestInterface` | `Sources/WinNestInterface/PerAppSettings/PerAppSettingsViewModel.swift`, `PerAppSettingsFormView.swift`, `PerAppSettingsView.swift` | `@MainActor` Observable bọc mỏng; biểu mẫu 3 nhóm tuỳ chọn (ẩn độ phân giải khi `nativeWindow`), chỉ đọc khi `NotFoundOnDisk`/`Inaccessible`, biểu ngữ đang chạy & ghi chú bản dựng trung gian, hộp thoại xác nhận Huỷ/Đặt lại/Đổi app, `Blocked`/`Failed` phân tách "Thử lại", 0 "Wine"/logo ở cả tooltip/menu/accessibility |
| `WinNestApp` | `Sources/WinNestApp/PerAppSettingsAssembly.swift` | Composition root: nối nút/menu ngữ cảnh "Cài đặt" từ `D1`, nối sẵn `ReadPerAppLaunchConfigUseCase` (`PerAppSettingsReadPort`, không sửa file nguồn `D2` đã khoá) và `AppStatusQueryAdapter` đọc `D1`/`D2`/`D5` |

---

## 4. REQ-to-Component Mapping

| REQ / NFR | Component chính | Kiểm chứng (`swift test` trừ khi ghi khác) |
| :--- | :--- | :--- |
| REQ-001, 002, NFR-01, 02 | `PerAppSettingsFlowController`, `LoadPerAppSettingsUseCase` | 1 phiên/`appId` trong cùng tiến trình; đổi A → B lúc A có nháp hỏi xác nhận (`AC-01`); lần đầu tệp chưa có nạp mặc định 0 ghi đĩa, tổng nạp ≤ 3s, `loadRequestID` bỏ kết quả muộn (`AC-02`) |
| REQ-003, 020 | `PerAppSettingsModels`, `PerAppSettingsPolicy`, `JSONPerAppSettingsStore` | Đủ 3 nhóm tuỳ chọn cố định, `nativeWindow` ẩn/chuẩn hoá `nil`, khoá/giá trị JSON chỉ dùng `appId` & tên trung lập 0 "Wine" (`AC-03`, `AC-19`) |
| REQ-004, NFR-02, 03, W-02 | `LaunchArgumentsPolicy` | Thuần RAM ≤ 100 ms: ≤ 1.024 grapheme clusters & `utf8.count <= 4_096`, ≤ 64 đối số, chặn điều khiển/bidi, nối liền 1 đối số (`--file="a b"`, `x='a b'`, `"abc"def`), giữa từ (`don't`, `C:\Users\O'Brien\app.cfg`, `a"b`), đầu từ (`'tis` lỗi chưa đóng), `\` cuối chuỗi & `\"`/`\\"` trong `"..."`, `""`, 0 shell (`AC-04`) |
| REQ-005..008 | `PerAppSettingsPolicy`, `PerAppSettingsFlowController`, `AppStatusQueryAdapter` | `hasUnsavedChanges` chuẩn hoá (`AC-05`); đang chạy `D2` (gồm `StopFailed`) hiện biểu ngữ & vẫn Lưu/Đặt lại (`AC-06`); `NotFoundOnDisk`/`Inaccessible` mở chỉ đọc chủ ý bảo toàn (`AC-07`); `D5` khoá/mất khỏi `D1` → `Blocked` (`AC-08`) |
| REQ-009, 010 | `PerAppSettingsFlowController`, `SavePerAppSettingsUseCase` | Huỷ/đóng hỏi xác nhận khi có nháp (`AC-09`); Đặt lại mặc định hỏi xác nhận, không ghi đĩa thừa nếu đĩa vốn mặc định, tăng `revision` nếu đĩa tuỳ chỉnh (`AC-10`) |
| REQ-011, 012, NFR-03, W-01 | `SavePerAppSettingsUseCase`, `JSONPerAppSettingsStore` | Đọc-sửa-ghi `fsync` + `rename` nguyên tử cô lập khỏi `library.json`/D2, `updatedAt`/`revision` theo từng `appId`, bảo toàn 200 `appId` khác (`AC-11`); TOCTOU trước ghi → `Blocked` (`AC-12`) |
| REQ-013..016, NFR-01, 03, W-01 | `JSONPerAppSettingsStore`, `LoadPerAppSettingsUseCase`, `SavePerAppSettingsUseCase` | > 2 MiB/`schemaVersion > 1`/symlink/FIFO (`mkfifo`)/`chmod 000`/3s → `Blocked` (`AC-13`); hỏng `< 2` bản (gồm hậu tố chống trùng `(-<n>)?`) → đổi tên + tạo tệp mới (`AC-14`); đạt trần 2 bản/lỗi sao lưu-tạo tệp → `Blocked` kèm hướng dẫn dọn `per-app-settings.corrupt.*.json` (`AC-15`); lỗi ghi 3s → `Failed` giữ nháp (`AC-16`) |
| REQ-017, 018, W-03 | `ReadPerAppLaunchConfigUseCase`, `JSONPerAppSettingsStore`, `PerAppSettingsFormView` | Đọc nhất quán 1 lần tại `Preparing`, tách `argv` từ `launchArgumentsRaw` bằng `LaunchArgumentsPolicy` (rơi mặc định + cảnh báo nhẹ cả khi JSON bị sửa tay làm `launchArgumentsRaw` lỗi), bản ghi mồ côi vô hại; ghi chú minh bạch bản dựng trung gian (`AC-17`) |
| REQ-019 | `PerAppSettingsFlowController`, `JSONPerAppSettingsStore` | Chống bấm trùng lúc `Loading`/`Saving`/hộp thoại mở; đóng màn hình lúc `Saving` để `actor` hoàn tất nguyên tử và bỏ cập nhật UI sau đóng (`AC-18`) |
| REQ-020..022, NFR-04 | `PerAppSettingsMessages`, `PerAppSettingsView`, `LaunchArgumentsPolicy` | 0 "Wine"/logo ở 100% UI (tooltip, menu, accessibility) & JSON (tên app người dùng chỉ ở tiêu đề UI), 0 stack trace/PII, hỗ trợ khoảng trắng, `\` Windows & tiếng Việt NFC/NFD (`AC-19`) |

---

## 5. Data Flow

1. **Mở màn hình & Nạp cấu hình (`REQ-001`–`008`, `REQ-013`–`015`, `W-01`):**
   Nút/menu "Cài đặt" ở `D1` → `PerAppSettingsViewModel` → `PerAppSettingsFlowController` (kiểm 1 phiên/`appId`; đổi A → B lúc A có nháp hỏi xác nhận; tăng `loadRequestID`, `Loading` ≤ 200 ms) → `LoadPerAppSettingsUseCase` (tổng **3 giây**) gọi `AppStatusQueryPort` (`D1`/`D2`/`D5`) và `PerAppSettingsStorePort.loadDocument()` (`JSONPerAppSettingsStore` `actor`: `O_RDONLY | O_NOFOLLOW | O_NONBLOCK` + `fstat` 2 MiB + `pread`, phân loại rạch ròi `Blocked` vs hỏng cú pháp `< 2` bản khớp `per-app-settings.corrupt.<yyyyMMddTHHmmssZ>(-<n>)?.json`) → đối chiếu `loadRequestID` → `Editing` hoặc `Blocked(canRetry)`.
2. **Chỉnh sửa, Lưu nguyên tử & Đọc từ `D2` (`REQ-004`–`019`, `W-02`, `W-03`):**
   - *Chỉnh sửa:* `PerAppSettingsFormView` → `PerAppSettingsPolicy` + `LaunchArgumentsPolicy` (0 I/O ≤ 100 ms) tính hợp lệ & `hasUnsavedChanges`.
   - *Lưu / Đặt lại:* Bấm "Lưu" (hoặc xác nhận Đặt lại có thay đổi trên đĩa) → `PerAppSettingsFlowController` → `Saving` → `SavePerAppSettingsUseCase` (kiểm TOCTOU `REQ-012` → `JSONPerAppSettingsStore` `actor` đọc-sửa-ghi đúng `appId`, tăng `revision`, `fsync` + `rename` trong 3s) → nếu còn mở cập nhật `Editing`/`Blocked`/`Failed` (giữ nháp); nếu đã đóng vẫn hoàn tất nguyên tử và bỏ cập nhật UI.
   - *Đọc từ `D2` tại `Preparing`:* `D2` gọi `PerAppSettingsReadPort.readLaunchConfiguration(forAppId:)` → `ReadPerAppLaunchConfigUseCase` đọc 1 lần nguyên tử → tách `argv` từ `launchArgumentsRaw` bằng `LaunchArgumentsPolicy` (rơi mặc định + cảnh báo nhẹ nếu tệp lỗi/`Blocked`/sửa tay sai cú pháp `launchArgumentsRaw`) → trả `PerAppLaunchConfiguration`.

---

## 6. State-change classification & Shared-contract impact

| Luồng | Category | Checkpoint yêu cầu |
| :--- | :--- | :--- |
| Đọc cấu hình/trạng thái `D1`/`D2`/`D5`, kiểm tra biểu mẫu & tách `argv` trong RAM | `none` (read-only; state chỉ trong RAM) | Unit + integration test đầy đủ (`AC-01`–`19`); post-code review theo mức ở Mục 8 |
| Ghi `per-app-settings.json` nguyên tử & đổi tên sao lưu tệp hỏng (`DATA-01`) | `persistence business-data mutation` (cục bộ riêng D6, không chạm `library.json`) | Unit + integration test chặt `JSONPerAppSettingsStore` (`AC-11`–`16`), post-code review mức **sâu** cho `T004`, và **kiểm thử tay `T006` chỉ dùng thư mục cấu hình mẫu cô lập sau Human checkpoint bắt buộc** |

- **Shared-contract impact:**
  1. **`app-list` (D1) & `delete-app` (D5):** Compatible read-only (không sửa `library.json` hay file nguồn D1/D5; đọc trạng thái qua `AppStatusQueryAdapter`; bản ghi mồ côi sau xoá ở `D5` bỏ qua vô hại ở bản đầu).
  2. **`run-stop-app` (D2) & `wine-run-exe` (A2) / `app-environment` (A5 tương lai):** Vì `D2` đã khoá `SPEC`/`PLAN`/`TASKS`, D6 chỉ định nghĩa hợp đồng `PerAppSettingsReadPort` (`PerAppLaunchConfiguration`) ở trạng thái `pending decision` và nối sẵn trong `PerAppSettingsAssembly` (**không sửa file nguồn `D2`**); việc `D2`/`A2`/`A5` gọi cổng này sẽ đồng bộ qua `/sdd-sync` (kèm `/sdd-update` nhẹ cho `D2` hoặc giao `A5` khi tích hợp). Owner đồng bộ: **Người 3 (`hyy04`)**.

---

## 7. Xử lý các điểm từ Context & Lint (`Q6`, `W-01`..`W-03`)

| Mã | Quyết định kỹ thuật áp dụng trong PLAN | Component |
| :--- | :--- | :--- |
| Q6 / Q1–Q4 | Tệp JSON cô lập `per-app-settings.json` (chỉ lưu `launchArgumentsRaw`, khoá `appId`), 3 port thuần dữ liệu, `actor` tuần tự hoá 1 tiến trình, tách 8 task ≤ 3,5 giờ kèm điều kiện tách dự phòng. | `PerAppSettingsPorts`, `JSONPerAppSettingsStore`, `AppStatusQueryAdapter`, `PerAppSettingsAssembly` |
| W-01 | Phân loại rạch ròi `Blocked` (`> 2 MiB`/`schemaVersion > 1`/symlink/FIFO/lỗi đọc) vs hỏng cú pháp (`< 2` bản khớp `per-app-settings.corrupt.<yyyyMMddTHHmmssZ>(-<n>)?.json`); đọc `O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK` + `fstat` + `pread`; ghi tệp tạm + `fsync` + `rename`; thông điệp đạt trần nêu đường dẫn tương đối và xoá bớt `per-app-settings.corrupt.*.json`. | `JSONPerAppSettingsStore`, `PerAppSettingsPolicy`, `PerAppSettingsMessages` |
| W-02 | Finite-state tokenizer `O(n)` quy ước riêng D6 (không áp `2n` backslash của `CommandLineToArgvW`), trần `utf8.count <= 4_096`, đầy đủ ca biên nối liền/giữa từ/đầu từ/`\` cuối chuỗi/`\"`/`\\"`/`""` kèm bảng test ở `T002`. | `LaunchArgumentsPolicy` |
| W-03 | `actor` tuần tự hoá trong 1 tiến trình; `ReadPerAppLaunchConfigUseCase` tách `argv` bằng `LaunchArgumentsPolicy` và rơi mặc định + cảnh báo nhẹ cả khi JSON bị sửa tay sai `launchArgumentsRaw`; `AppStatusQueryAdapter` đọc `RunningAppStatusPort` gồm `StopFailed`. | `PerAppSettingsPorts`, `ReadPerAppLaunchConfigUseCase`, `AppStatusQueryAdapter`, `JSONPerAppSettingsStore` |

---

## 8. Consistency Map

| REQ / NFR | Component | Task dự kiến | Exact approved command | Trace / test evidence | `/sdd-sync` | Post-code review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-003, 005, 007, 010, 020, 021, NFR-02 | `PerAppSettingsModels`, `PerAppSettingsPolicy`, `PerAppSettingsMessages` | T001 (Domain Models, Policy & Safe Messages) | `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift` | `WinNestDomainTests`: 3 nhóm tuỳ chọn, `nativeWindow` → `nil`, `hasUnsavedChanges`, phân loại `Blocked` vs hỏng cú pháp, thông điệp trần 2 bản nêu `~/Library/Application Support/WinNest/` + `per-app-settings.corrupt.*.json`, 0 "Wine"/PII (`AC-03`, `05`, `19`) | Không | Có (chuẩn) |
| REQ-004, 022, NFR-02, 03, 04, W-02 | `LaunchArgumentsPolicy` | T002 (Domain Linear-Time `argv` Tokenizer & Validator) | 3 lệnh swift | `WinNestDomainTests`: bảng test đầy đủ ≤ 1.024 grapheme clusters & `utf8.count <= 4_096`, ≤ 64 đối số, chặn điều khiển/bidi, nối liền 1 đối số (`--file="a b"`, `x='a b'`, `"abc"def`), giữa từ (`don't`, `C:\Users\O'Brien\app.cfg`, `a"b`), đầu từ (`'tis` lỗi), `\` cuối chuỗi, `\"`/`\\"`, `""`, tiếng Việt NFC/NFD, ≤ 100 ms (`AC-04`, `19`) | Không | Có (sâu) |
| REQ-002, 008, 010..018, NFR-01, W-03 | `PerAppSettingsPorts`, `LoadPerAppSettingsUseCase`, `SavePerAppSettingsUseCase`, `ReadPerAppLaunchConfigUseCase` | T003a (Ports + Fakes + Load/Save 3s & Read-for-D2 UseCases) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: tổng nạp 3s, tệp chưa có 0 ghi đĩa, TOCTOU, đặt lại không ghi thừa, `ReadPerAppLaunchConfigUseCase` tách `argv` từ `launchArgumentsRaw` + **test riêng JSON sửa tay sai `launchArgumentsRaw` rơi mặc định + cảnh báo nhẹ không chặn `D2`** (`AC-02`, `08`, `10`–`17`) | Không | Có (chuẩn) |
| REQ-001, 002, 005..012, 016, 019, NFR-02 | `PerAppSettingsFlowController` | T003b (6-State Machine, Single-Session, Switch Confirm, `loadRequestID` & Close During Saving) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: `@Test(arguments:)` 6 trạng thái, 1 phiên/`appId`, xác nhận A→B khi có nháp, `loadRequestID`, đang chạy `D2`, chỉ đọc `D1`, xác nhận Huỷ/Đặt lại, chống bấm trùng & đóng lúc `Saving` (`AC-01`, `02`, `05`–`10`, `12`, `16`, `18`) | Không | Có (sâu) |
| REQ-003, 006..008, 011, 013..017, 020, NFR-03, 04, W-01 | `JSONPerAppSettingsStore`, `AppStatusQueryAdapter` | T004 (Infra `actor` JSON Store `O_NOFOLLOW`/2 MiB/2-Backup/`fsync`+`rename` & D1/D2/D5 Adapter) | 3 lệnh swift | `WinNestInfrastructureTests` *(POSIX chỉ có giá trị trên macOS)*: symlink, FIFO `mkfifo` (skip nếu môi trường không cho tạo), `chmod 000` (skip khi `geteuid() == 0`), > 2 MiB, `schemaVersion > 1`, hỏng `< 2` bản (gồm hậu tố chống trùng `(-<n>)?`) vs đạt trần 2 bản, giữ 200 `appId`, khoá JSON chỉ dùng `appId` & 0 "Wine", `RunningAppStatusPort` gồm `StopFailed` (`AC-03`, `06`–`08`, `11`, `13`–`17`, `19`) | Không | Có (sâu) |
| REQ-003..007, 018, 020..022 | `PerAppSettingsViewModel`, `PerAppSettingsFormView` | T005a (Interface ViewModel + 3-Group Settings Form UI) | 3 lệnh swift | Build/lint sạch + ẩn độ phân giải khi `nativeWindow`, chỉ đọc khi mất đĩa, biểu ngữ đang chạy & ghi chú bản dựng trung gian, 0 "Wine"/logo ở tooltip/menu/accessibility (`AC-03`–`07`, `17`, `19`) | Không | Có (chuẩn) |
| REQ-001, 008..010, 013..022 | `PerAppSettingsView`, `PerAppSettingsAssembly` | T005b (Interface Dialogs/Blocked/Failed View + Assembly nối D1/D2/D5) | 3 lệnh swift | Build/lint sạch + hộp thoại xác nhận Huỷ/Đặt lại/Đổi app, phân tách "Thử lại" ở `Blocked`/`Failed`, nối nút/menu "Cài đặt" từ D1 & nối sẵn `PerAppSettingsReadPort` không sửa file nguồn D1/D2/D5 (`AC-01`–`19`) | Có | Có (chuẩn) |
| REQ-001..022, NFR-01..04 | Màn hình cài đặt từng app (macOS) | T006 (Kiểm thử tay macOS trên thư mục cấu hình mẫu cô lập sau Human checkpoint) | Checklist thử tay macOS (sau Human checkpoint) | Báo cáo thử tay ghi nhận macOS + APFS, đủ 6 trạng thái, lưu/tải lại sau mở lại WinNest, tệp hỏng 2 bản, đang chạy `D2`, đo thực tế `NFR-01`/`02`, 0 "Wine"/logo ở UI/VoiceOver & JSON (`AC-01`–`19`) | Có | N/A |

---

## 9. Dependencies & Sizing Signal

- **Phụ thuộc bên ngoài feature:** (1) Merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0); (2) `embed-wine/T001` tạo khung SPM + Human duyệt lại `.sdd/architecture-profile.md`; (3) thành phần dùng chung của `embed-wine` (`ClockPort`), `wapp-file-association` (`maskPathForLog`) và trạng thái đọc/điểm gắn từ `app-list` (D1), `run-stop-app` (D2), `delete-app` (D5). *(Lưu ý cho `/sdd-tasks`: đối chiếu chính xác mã task `blockedBy` từ các `TASKS.md` đã duyệt.)*
- **Thứ tự nội bộ:** Dù `T002`/`T003a` và `T003b`/`T004` có file boundary độc lập, toàn bộ thực hiện **tuần tự (`sequential-handoff`)** cho 1 người (`hyy04`) ở chế độ `direct`: `T001` → `T002` → `T003a` → `T003b` → `T004` → `T005a` → `T005b` → `T006`.
- **Sizing signal & điều kiện tách dự phòng cho `/sdd-tasks`:** 8 task mảnh (`T001`, `T002`, `T003a`, `T003b`, `T004`, `T005a`, `T005b`, `T006`), mỗi task 3,0–3,5 giờ (`≤ 3,5 giờ` `within-guideline`, review **3 sâu / 4 chuẩn / 1 N/A**). *Điều kiện tách dự phòng:* nếu khi lập `/sdd-tasks` hoặc chạy `/add-execute` thấy `T003b` hoặc `T004` sát/vượt 3,5 giờ (hoặc file sát 200 dòng), tách `AppStatusQueryAdapter` ra khỏi `T004` hoặc tách điều phối hộp thoại/đổi ứng dụng ra khỏi `T003b`.

---

## 10. Risks & Mitigations

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| **Lệch cú pháp tách `argv` làm hỏng đường dẫn Windows (`\`) hoặc chặn oan dấu `'` giữa từ (`SEC-01`, `W-02`):** | Cao | `LaunchArgumentsPolicy` dùng quy ước tách riêng của D6 (`O(n)`, `utf8.count <= 4_096`, xử lý đủ ca biên nối liền/giữa từ/đầu từ/`\` cuối chuỗi/`\"`/`\\"`/`""`), `ReadPerAppLaunchConfigUseCase` dùng chung 1 parser & rơi mặc định nếu tệp bị sửa tay lỗi (test sâu ở T002/T003a). |
| **Ghi đè tệp tương lai (`schemaVersion > 1`), đẻ vô hạn bản sao lưu, hoặc cửa sổ crash lúc phục hồi (`DATA-01`, `W-01`):** | Cao | Phân loại rạch ròi `Blocked` vs hỏng cú pháp; mẫu sao lưu cố định `per-app-settings.corrupt.<yyyyMMddTHHmmssZ>(-<n>)?.json` trần 2 bản (thông điệp nêu đường dẫn tương đối & cách dọn); nếu crash giữa `rename` bản hỏng và tạo tệp mới thì lần sau nạp mặc định an toàn còn bản hỏng đã được giữ nguyên (test sâu ở T004). |
| **Nhiều tiến trình WinNest chạy song song, khe hở TOCTOU trước `rename`, hoặc bản ghi mồ côi sau xoá `D5`:** | Trung bình | Ghi nhận rõ giới hạn `actor` chỉ tuần tự hoá 1 tiến trình (đa tiến trình theo `last-write-wins`, `revision` chỉ để truy vết quan sát với `D2`); khe hở nhỏ giữa TOCTOU (`REQ-012`) và `rename` chấp nhận được vì ghi chỉ chạm `per-app-settings.json` cô lập; bản ghi mồ côi (~1–2 KiB/app dưới trần 2 MiB) bỏ qua vô hại ở bản đầu tránh xoá nhầm khi `D1` lỗi tạm. |
| **`D2` đã khoá SDD và `A5` chưa có SDD khi D6 triển khai:** | Trung bình | D6 không sửa file nguồn `D2`; chỉ định nghĩa `PerAppSettingsReadPort` (`pending decision`) + nối sẵn trong `PerAppSettingsAssembly` và hiện ghi chú minh bạch (`REQ-018`); đồng bộ qua `/sdd-sync` (kèm `/sdd-update` nhẹ cho `D2` hoặc giao `A5`) khi tích hợp. |
| **Đụng tệp cấu hình thật khi kiểm thử tay `T006` (`DATA-01`) hoặc chạy POSIX test sai HĐH:** | Trung bình | Kết quả `swift test` POSIX (`T004`) chỉ có giá trị trên macOS; bắt buộc Human checkpoint trước `T006`, chỉ dùng thư mục cấu hình mẫu cô lập và ghi nhận phiên bản macOS + APFS. |

---

## 11. Các quyết định kỹ thuật đã chốt (Q1–Q4 — RESOLVED bởi Người 3 `hyy04`)

| Mã | Trạng thái | Quyết định đã chốt áp dụng cho `PLAN.md` & `/sdd-tasks` |
| :--- | :--- | :--- |
| Q1 | RESOLVED | Chốt `~/Library/Application Support/WinNest/per-app-settings.json` (khoá `appId`, chỉ lưu `launchArgumentsRaw`, `revision` tăng theo từng `appId` chỉ để truy vết), mẫu sao lưu cố định `per-app-settings.corrupt.<yyyyMMddTHHmmssZ>(-<n>)?.json` trần 2 bản (thông điệp nêu rõ đường dẫn tương đối & cách dọn), phân loại rạch ròi `Blocked` vs hỏng cú pháp, `actor` tuần tự hoá 1 tiến trình (ghi rõ giới hạn đa tiến trình `last-write-wins` & cửa sổ crash), `open(O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK)` + `fstat` + `pread` + `fsync`/`rename` nguyên tử, và test POSIX `mkfifo`/`chmod 000`/hậu tố trùng giây trên macOS. |
| Q2 | RESOLVED | Chốt finite-state tokenizer `O(n)` quy ước riêng của D6 (`LaunchArgumentsPolicy`, không áp `2n` backslash của `CommandLineToArgvW`) với `utf8.count <= 4_096`, ca biên nối liền 1 đối số, giữa từ (`don't`, `C:\Users\O'Brien\app.cfg`, `a"b`), đầu từ (`'tis` lỗi chưa đóng), `\` cuối chuỗi, `\"`/`\\"` trong `"..."` và `""` có bảng test đầy đủ ở `T002`. |
| Q3 | RESOLVED | Chốt 3 port thuần dữ liệu (`PerAppSettingsStorePort`, `PerAppSettingsReadPort`, `PerAppStatusQueryPort`); `ReadPerAppLaunchConfigUseCase` tách `argv` từ `launchArgumentsRaw` bằng `LaunchArgumentsPolicy` và rơi mặc định + cảnh báo nhẹ cả khi JSON bị sửa tay sai `launchArgumentsRaw`; `AppStatusQueryAdapter` đọc `RunningAppStatusPort` của `D2` gồm `StopFailed`; không sửa file nguồn D1/D2/D5 (đồng bộ nối `D2`/`A5` qua `/sdd-sync`). |
| Q4 | RESOLVED | Chốt khung 8 task tuần tự (`sequential-handoff`, `direct`, mọi task ≤ 3,5 giờ `within-guideline`, phân mức review 3 sâu `T002`/`T003b`/`T004`, 4 chuẩn `T001`/`T003a`/`T005a`/`T005b`, 1 N/A `T006`) kèm điều kiện tách dự phòng `T003b`/`T004` nếu sát/vượt 3,5 giờ và đối chiếu chính xác mã task `blockedBy` ở `/sdd-tasks`. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/per-app-settings/PLAN.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`) cho `SPEC.md` v1.0.0 (`APPROVED & LOCKED`, 22 REQ, 4 NFR, 6 trạng thái, 19 AC) — đã chốt Q1–Q4
- Recommendation: Người 3 (`hyy04`) kiểm tra lại 6 nhóm bổ sung kỹ thuật đã chốt Q1–Q4 trong `.sdd/features/per-app-settings/PLAN.md` v1.0.0 và ghi phê duyệt bằng `/sdd-review --feature=per-app-settings --artifact=plan --status=APPROVED ...` trước khi chạy `/sdd-tasks --feature=per-app-settings`.
- Evidence: `.sdd/features/per-app-settings/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-08T14:55:38+07:00`); `.sdd/features/per-app-settings/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-per-app-settings.md` (`PASS & APPROVED`, `W-01`–`W-03`); chỉ đạo chốt Q1–Q4 ngày 2026-12-08; `.sdd/features/{app-list,run-stop-app,delete-app}/PLAN.md` v1.0.0; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0 (chờ merge PR `chore/approve-agents-edit` lên v2.1.0).
- Risks and assumptions: 5 rủi ro kỹ thuật và biện pháp giảm thiểu ở mục 10; Q1–Q4 đã RESOLVED tại mục 11; thực thi code phụ thuộc merge PR `chore/approve-agents-edit`, `embed-wine/T001` + re-approval Architecture Profile và thành phần dùng chung từ `embed-wine`/C4/D1/D2/D5 (đối chiếu chính xác mã task `blockedBy` ở `/sdd-tasks`); đồng bộ hợp đồng `PerAppSettingsReadPort` qua `/sdd-sync` khi tích hợp `D2`/`A5`.
- Alternatives considered: (1) Lưu thêm mảng `argv` đã tách trong JSON — bị loại để khớp Data Model `SPEC.md` và tránh lệch giữa chuỗi gốc với mảng đã tách khi tệp bị sửa tay; (2) Tự xoá bản ghi mồ côi ngay khi đọc — bị loại để tránh xoá nhầm cài đặt của người dùng khi `D1` lỗi tạm.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` của `.sdd/features/per-app-settings/PLAN.md`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet PLAN.md v1.0.0 (da chot Q1-Q4, bo sung quy uoc tokenizer D6 + tran UTF-8, fallback loi sua tay JSON, phan loai Blocked vs hong cu phap va dieu kien tach du phong T003b/T004)
- Reviewer: hyy04
- Reviewed at: 2026-12-08T15:20:26+07:00
- Follow-up: Chay /sdd-tasks --feature=per-app-settings
