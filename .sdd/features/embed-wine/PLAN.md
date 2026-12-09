# PLAN — embed-wine

# Version: 1.1.0 (DRAFT)
# Status: APPROVED
# Spec: `.sdd/features/embed-wine/SPEC.md` v1.2.2 (trạng thái xem header của SPEC)
# Depth: DETAILED (kế thừa CONTEXT/SPEC) · Risk posture: elevated
# Ngày tạo: 2026-12-04 · Cập nhật: 2026-12-05

---

## 1. Architecture Profile Reference

- Profile: `.sdd/architecture-profile.md` `Status: APPROVED` (nang, 2026-12-04T04:10:57+07:00); `CONSTITUTION.md` v2.1.0.
- Dùng: Swift 6, SwiftUI, SPM 6 target (profile mục 2.1), `URLSession`, `Process`, `CryptoKit`, lưu trạng thái bằng file JSON (`Codable`) ghi nguyên tử trong Application Support, Swift Testing, deployment target macOS 26.0.
- Lệnh xác minh (APPROVED): `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- Không dùng trong PLAN này: mọi điều ghi `UNVERIFIED` (XcodeGen chỉ chạy trong T001 theo RFC-002; `xcodebuild`, CI macOS, `codesign`, `notarytool`), thời hạn link tải, hành vi V5 trên repo WinNest, exit code Notepad khi đóng bình thường.
- Không có HTTP server, database, cache, message broker. Không thêm package bên thứ ba.
- Dùng thêm API có sẵn của macOS: `flock` để giữ file log. Profile chưa nêu; Human quyết cùng audit W-03 của `wine-run-exe` khi duyệt lại profile sau T001.

## 2. Architectural Approach

Clean Architecture theo `ARCH-01`: logic quyết định (khi nào chặn, thử lại, coi runtime hỏng, phiên bản nào được dùng) nằm trong `WinNestUsecase` và chỉ nói chuyện với thế giới ngoài qua **port** (protocol Swift). `WinNestInfrastructure` hiện thực port bằng framework Apple. Nhờ vậy mọi AC, kể cả AC-01, AC-33 đến AC-37 (macOS giả), được kiểm bằng `swift test` với port giả, không cần mạng, máy macOS cũ hay Wine thật.

Nguồn giá trị ghim: file `Sources/WinNestApp/Resources/wine-releases.json` đóng gói trong app (phiên bản, SHA-256, dung lượng tải, dung lượng giải nén, macOS tối thiểu, macOS nhóm đã thử, đường dẫn gốc Wine trong gói, danh sách file bắt buộc, thư viện kèm **tên hiển thị không chứa "Wine"**). Địa chỉ tải đọc từ file cấu hình trong Application Support, ghi đè được không cần build lại (NFR-05); SHA-256 vẫn lấy từ bản ghim trong app nên đổi địa chỉ không làm yếu kiểm tra toàn vẹn.

## 3. Components

Đường dẫn theo profile mục 2.1. Mỗi business method trong Usecase mang `/// @ears .sdd/features/embed-wine/SPEC.md#REQ-XXX`.

| Layer / target | File (đề xuất) | Trách nhiệm |
| :--- | :--- | :--- |
| Domain | `Sources/WinNestDomain/WineRelease.swift` | Giá trị ghim của một phiên bản (mục 2) |
| Domain | `Sources/WinNestDomain/WineRuntimeRecord.swift` | Trạng thái runtime, cờ "đã từng cài thành công", bản sao giá trị ghim (W-16) |
| Domain | `Sources/WinNestDomain/DownloadSessionRecord.swift` | Byte đã nhận, ETag/Last-Modified, số lần thử, trạng thái |
| Domain | `Sources/WinNestDomain/MacOSVersion.swift`, `LogSession.swift` | So sánh phiên bản macOS; thông tin một phiên log |
| Shared | `Sources/WinNestShared/UserFacingError.swift`, `RuntimeMessages.swift` | Lỗi hiển thị an toàn theo loại, không lấy câu chữ thô của hệ thống (`ENG-02`, `SEC-01`); mọi câu chữ người dùng thấy của feature ở một chỗ, có câu "WinNest chưa khởi chạy được phần mềm Windows" (REQ-025) |
| Usecase | `Sources/WinNestUsecase/Ports/*.swift` | `SystemInfoPort`, `RosettaPort`, `DiskSpacePort`, `ReleaseCatalogPort`, `DownloadPort`, `FileStorePort`, `HashPort`, `ArchivePort`, `StateStorePort`, `ProcessPort`, `LogStorePort`, `ClockPort` |
| Usecase | `RuntimeEligibility.swift` | Định nghĩa "còn dùng được" và "đủ điều kiện tải lại" (SPEC mục 5) |
| Usecase | `StartupCheckUseCase.swift` | Thứ tự kiểm tra khi mở app; REQ-001/023, 002, 003, 014, 015 rồi 020 |
| Usecase | `FailurePolicy.swift` | Phân loại lỗi tải: tự hết / không tự hết / giới hạn tần suất; lịch chờ 5-10-20 giây; đếm 3 lần |
| Usecase | `DownloadRuntimeUseCase.swift` | Dung lượng, đĩa, tải, tiến trình, hủy, tiếp tục, SHA-256 |
| Usecase | `InstallRuntimeUseCase.swift` | Cài nguyên tử, ghi thông tin toàn vẹn, xử lý cài thất bại |
| Usecase | `RuntimeHealthUseCase.swift` | Kiểm tra nhanh và kiểm tra toàn vẹn đầy đủ |
| Usecase | `LaunchUseCase.swift`, `LogPolicy.swift` | Nhận yêu cầu chạy (file, đối số, **thư mục làm việc**), trả **phiên đang chạy**: mã tiến trình, đường tới log, cảnh báo log, sự kiện kết thúc (mã thoát hoặc bị signal). Xoay vòng log, bỏ qua file đang bị giữ |
| Usecase | `RollbackUseCase.swift`, `ReloadUseCase.swift` | Giữ bản cũ, đề nghị quay về, tải lại theo REQ-024 |
| Infrastructure | `URLSessionDownloader.swift` | Range request, `If-Range`, đọc status và header, timeout 30 giây không nhận byte |
| Infrastructure | `JSONStateStore.swift` | Đọc/ghi JSON bằng ghi file tạm rồi thay thế nguyên tử |
| Infrastructure | `LocalFileStore.swift` | Thư mục staging, đổi tên nguyên tử, **xóa không đi theo symlink** |
| Infrastructure | `CryptoKitHasher.swift`, `ProcessRunner.swift`, `SystemInfo.swift` | Hash, đọc macOS/chip/Rosetta. `ProcessRunner` có hai kiểu: **ngắn** (thu output, thời hạn tùy chọn, cho phép không giới hạn) và **dài** (không thời hạn, stdout/stderr trỏ vào file, nhận thư mục làm việc, không dừng tiến trình con khi app thoát) |
| Infrastructure | `ArchiveExtractor.swift` | Gọi `/usr/bin/tar` giải nén file đã khớp SHA-256 vào staging (Q2) |
| Infrastructure | `RosettaInstaller.swift` | Gọi `softwareupdate --install-rosetta --agree-to-license` sau khi người dùng đồng ý giấy phép (Q3) |
| Infrastructure | `FileLogStore.swift` | Hiện thực `LogStorePort`: tạo file phiên, ghi phần đầu, giữ khóa `flock`, trả file để gắn vào tiến trình; liệt kê log kèm trạng thái đang bị giữ |
| Infrastructure | `VolumeDiskSpace.swift`, `SystemClock.swift`, `BundledReleaseCatalog.swift` | Hiện thực `DiskSpacePort`, `ClockPort`, `ReleaseCatalogPort`; danh mục đọc từ URL do composition root truyền vào, địa chỉ tải ghi đè từ `download-config.json` |
| Interface | `Sources/WinNestInterface/Setup/*`, `Runtime/*` | View SwiftUI và view model: dung lượng, tiến trình, đếm ngược, nút "Thử lại", cảnh báo, rollback, màn hình log. Câu chữ lấy từ `RuntimeMessages`. Không có chọn file `.exe`; `Launch/**` thuộc `wine-run-exe` |
| App | `Sources/WinNestApp/`, `Sources/WinNestApp/Resources/wine-releases.json` | Composition root, nối adapter vào port; cửa sổ chính có chỗ để feature khác gắn màn hình; khai báo resource trong `Package.swift` và `project.yml` |

Dữ liệu trên máy (Application Support/WinNest): `state.json` (runtime records, download session), `download-config.json`, `Runtimes/<version>/`, `Downloads/`, `Prefixes/default/`, `Logs/`.

## 4. REQ-to-Component Mapping

| REQ | Thành phần | Cách kiểm tra (`swift test` trừ khi ghi khác) |
| :--- | :--- | :--- |
| REQ-001 | `StartupCheckUseCase`, `RuntimeEligibility`, `SystemInfoPort` | macOS giả thấp hơn bản ghim, không có bản dùng được → chặn, nêu macOS cần có (AC-01, AC-34) |
| REQ-002 | `StartupCheckUseCase` | macOS giả không trong danh sách đã thử → cảnh báo, chờ người dùng (AC-02) |
| REQ-003 | `StartupCheckUseCase`, `RosettaPort` | Port giả: thiếu → hỏi đồng ý giấy phép → cài; lỗi/từ chối → hướng dẫn, dừng (AC-03) |
| REQ-004, REQ-005 | `DownloadRuntimeUseCase`, `DiskSpacePort` | Hiện dung lượng ghim; đĩa giả thiếu → báo số cụ thể, không tải (AC-04) |
| REQ-006 | `DownloadRuntimeUseCase`, `ReleaseCatalogPort` | Tiến trình, hủy; địa chỉ thiếu/sai → không tải, không thử lại (AC-05, AC-27, AC-17) |
| REQ-007 | `URLSessionDownloader`, `FailurePolicy` | Đồng hồ giả: 30 giây không có byte → lỗi kết nối (AC-06) |
| REQ-008, REQ-009 | `DownloadRuntimeUseCase`, `DownloadPort`, `StateStorePort` | ETag/Last-Modified khác hoặc thiếu, không hỗ trợ range → xóa, tải từ đầu; hủy/đóng → giữ phần đã tải (AC-10) |
| REQ-010, REQ-011 | `FailurePolicy` | Lịch chờ 5/10/20, tối đa 3 lần, hủy khi đếm ngược, nút "Thử lại" (AC-06, AC-07) |
| REQ-012 | `FailurePolicy` | 404, 401, 403 không có dấu hiệu giới hạn, thiếu đĩa → báo ngay (AC-08) |
| REQ-013 | `DownloadRuntimeUseCase`, `HashPort` | SHA sai → xóa, chờ, tải lại, tính vào 3 lần (AC-09) |
| REQ-014, REQ-015 | `StartupCheckUseCase` | Danh sách từ `wine-releases.json`: bắt buộc rỗng, phụ `libcups` (Q7); test với danh sách giả, hiện tên hiển thị (AC-11, AC-12) |
| REQ-016 | `LaunchUseCase`, `RuntimeHealthUseCase` | Không gọi `DownloadPort` khi đã cài (AC-13 phần offline, AC-18) |
| REQ-017 | `LaunchUseCase`, `ProcessPort`, `RuntimeMessages` | Process giả không tạo được → câu D2a, mô tả sự cố theo loại, bước tiếp theo (Q8, AC-39); AC-13, AC-14 thử tay qua `wine-run-exe` |
| REQ-018 | `LaunchUseCase`, `LogPolicy`, `LogStorePort`, `FileLogStore` | Log đủ trường (AC-15); không tạo được file hoặc không ghi được phần đầu → vẫn chạy, bỏ output, cảnh báo (AC-19); tổng `Logs/` > 50 MiB → xóa phiên cũ nhất không bị giữ (Q6, AC-15). Cảnh báo dung lượng cho phiên bắt đầu trong lần mở hiện tại: `wine-run-exe` T005 dùng `DiskSpacePort` (Q10, Q14, AC-40) |
| REQ-019 | `RollbackUseCase` | Đề nghị, không tự quay về; rollback lỗi → không chạy bản lỗi (AC-16, AC-20, AC-29) |
| REQ-020 | `RuntimeHealthUseCase`, `RuntimeMessages` | Kiểm tra nhanh (file bắt buộc + `wine --version`: lỗi khi không tạo được process, exit khác 0 hoặc > 30 giây, Q8), toàn vẹn đầy đủ, các nhánh; nhánh toàn vẹn đạt báo câu D2a (AC-21, AC-22, AC-23, AC-28) |
| REQ-021 | `FailurePolicy` | 429; 403 + `retry-after`; 403 + `x-ratelimit-remaining: 0` (W-09); ≤ 60 giây chờ, > 60 giây hoặc không rõ → không tự thử (AC-24 đến AC-26) |
| REQ-022 | `InstallRuntimeUseCase`, `FileStorePort` | Staging, đổi tên nguyên tử, ghi toàn vẹn, xóa file tải; thất bại → dọn, giữ file tải (AC-30 đến AC-32) |
| REQ-023 | `StartupCheckUseCase`, `RuntimeEligibility` | Có bản cũ dùng được → dùng nó, không tải bản mới, báo lý do (AC-33) |
| REQ-024 | `ReloadUseCase`, `RuntimeEligibility` | Chỉ phiên bản đủ điều kiện, SHA của chính nó; không có file/SHA → không cài (AC-35 đến AC-37) |
| REQ-025 | `RuntimeMessages`, `BundledReleaseCatalog`, view | `swift test`: không câu nào và không tên hiển thị nào chứa "wine" (không phân biệt hoa thường), kể cả danh mục giả có thư viện tên chứa "Wine"; view không tự đặt câu chữ (post-code review, vì không có test target giao diện); rà màn hình thật (AC-38) |

## 5. Data Flow

1. **Mở app** (REQ-001, 002, 003, 014, 015, 020, 023): View → `StartupCheckUseCase` → `SystemInfoPort` (macOS, chip) → `RuntimeEligibility` (đọc `StateStorePort`, `ReleaseCatalogPort`) → `RosettaPort` → kiểm thư viện → `RuntimeHealthUseCase` (kiểm tra nhanh qua `FileStorePort`, `ProcessPort` kiểu ngắn). Kết quả là một trạng thái màn hình duy nhất. Output của lệnh xem phiên bản giữ trong bộ nhớ, chỉ hiện ở màn hình log.
2. **Tải** (REQ-004 đến 013, 021): View xác nhận → `DownloadRuntimeUseCase` → `DiskSpacePort` → `DownloadPort` (luôn gọi địa chỉ `releases/download/...` gốc, không lưu link đích đã ký) → ghi phần tải vào `Downloads/`, phiên tải vào `state.json` → `HashPort` → `InstallRuntimeUseCase`.
3. **Cài** (REQ-022): chỉ khi file đã khớp SHA-256, `/usr/bin/tar` giải nén vào `Runtimes/.staging-<version>-<uuid>/` → kiểm file bắt buộc → tính SHA-256 từng file → ghi bản ghi mới vào `state.json` (nguyên tử) → đổi tên thành `Runtimes/<version>/` → đánh dấu sẵn sàng → xóa file tải.
4. **Chạy** (REQ-016, 017, 018): nơi gọi (`wine-run-exe`) đưa file, đối số, thư mục làm việc → `LaunchUseCase` → `LogStorePort` tạo file phiên, ghi phần đầu, giữ khóa → `ProcessPort` kiểu dài chạy `<wineRoot>/bin/wine` với `WINEPREFIX=Prefixes/default`, `WINEDLLOVERRIDES=winemenubuilder.exe=d;winedbg.exe=d`, stdout/stderr là chính file đó → app đóng handle của mình → trả phiên đang chạy. Không tạo được file hoặc phần đầu → chạy với output bỏ đi, trả cảnh báo. Không tạo được process → `UserFacingError` với câu D2a.
5. **Xoay vòng log** (REQ-018, NFR-06): khi mở app và khi một phiên kết thúc → `LogPolicy` → `LogStorePort` liệt kê → xóa phiên cũ nhất không bị giữ qua `FileStorePort` cho tới khi tổng ≤ 50 MiB hoặc chỉ còn file bị giữ.
6. **Rollback / tải lại** (REQ-019, 024): View → `RollbackUseCase` / `ReloadUseCase` → `RuntimeEligibility` → luồng 2 và 3 với giá trị ghim của phiên bản được chọn.

## 6. State-change classification

| Luồng | Category | Checkpoint |
| :--- | :--- | :--- |
| Ghi `state.json`, `download-config.json` | persistence schema/business-data mutation (cục bộ) | Schema JSON duyệt cùng TASKS; post-code review |
| Tải, giải nén, xóa runtime và file tải | external side effect (mạng, đĩa); có thể hoàn tác bằng tải lại | Post-code review; xóa không đi theo symlink có test |
| Chạy Wine và phần mềm Windows | external side effect; Wine đọc/ghi được thư mục home (Q1: rủi ro chấp nhận tạm); tiến trình còn chạy sau khi app thoát | Thử tay chỉ khi Human cho phép; quyết định lại ở CONTEXT `app-environment` và trước khi phát hành |
| `WINEDLLOVERRIDES` thêm `winedbg.exe=d` | runtime configuration của tiến trình con; mất backtrace khi sập | Human đã chấp nhận cho bản đầu (`wine-run-exe` PLAN Q5); duyệt lại cùng PLAN này |
| Cài Rosetta 2 | permission/security/runtime configuration toàn máy; chấp nhận giấy phép Apple | Người dùng đọc thông báo giấy phép và bấm đồng ý trong app (Q3); thử tay cần Human cho phép |
| Dữ liệu người dùng (prefix, cấu hình, log) | không bao giờ bị xóa bởi luồng runtime | Test khẳng định thư mục `Prefixes/` không đổi |

Shared-contract impact: **không có**. Không đổi `.sdd/shared_context.md`.

## 7. Xử lý các điểm còn mở

| Điểm | Cách xử lý đề xuất |
| :--- | :--- |
| W-09 (REQ-021) | Dấu hiệu giới hạn tần suất theo báo cáo kiểm chứng 8.3: 429; 403 + `retry-after`; 403 + `x-ratelimit-remaining: 0` (thời gian chờ = `x-ratelimit-reset` − bây giờ). Không có header thời gian → "không xác định", không tự thử. Human chốt (Q4). |
| W-13 | Tự chọn phiên bản đủ điều kiện mới nhất, hiển thị số phiên bản trước khi tải (Human chốt, Q5; REQ-025). |
| W-14 | Chỉ HTTP 404 được coi là "file không còn ở nguồn tải" (REQ-012). Lỗi mạng, 5xx, timeout đi theo REQ-010, REQ-011. |
| W-15 | Test trong `swift test` kiểm mọi mục của `wine-releases.json` có đủ SHA-256 và hai dung lượng; thiếu thì test lỗi, chặn phát hành. |
| W-16 | Khi cài thành công, sao chép giá trị ghim của phiên bản vào `WineRuntimeRecord` trong `state.json`; bản ghi giữ lại khi runtime bị hỏng hoặc xóa. |
| SPEC §9 giữ file bản cũ | Thêm bước vào quy trình phát hành (Human làm): không xóa asset của release cũ. Code không kiểm được điều này; W-15 chỉ kiểm dữ liệu ghim. |
| SPEC §9 cài dở | Mọi cài đặt dùng staging; khi mở app, xóa mọi `Runtimes/.staging-*` (không đi theo symlink) trước khi kiểm tra. |
| SPEC §9 ghi toàn vẹn thất bại | Coi như cài thất bại theo REQ-022: không đánh dấu sẵn sàng, xóa staging, giữ file tải. |
| SPEC §9 nguồn cài lại thủ công | File tải đã bị xóa sau khi cài, nên "cài lại thủ công" = tải lại theo luồng 2, cần mạng. |
| SPEC §9 log trong nhánh REQ-020 | Màn hình log hiện output của lần chạy `wine --version` vừa kiểm, kèm liên kết tới log phiên chạy gần nhất; không hiện output ở thông báo lỗi (REQ-025). |
| SPEC §9 không lưu được phần đã tải | Xóa phần dở, lần sau tải từ đầu (REQ-008). |
| SPEC §9 thứ tự kiểm tra | REQ-001/023 → REQ-002 → REQ-003 → REQ-014/015 → REQ-020. |
| SPEC §9 kiểm REQ-025 | Câu chữ ở `RuntimeMessages` (Shared), test nằm trong `WinNestUsecaseTests`; nguyên nhân lỗi đổi từ loại lỗi sang câu của WinNest, không chép câu của hệ thống hay của `tar`. `wine-run-exe` dùng lại câu D2a từ đây. |
| Giữ khóa log | Khóa trước khi tạo tiến trình; tiến trình con thừa hưởng; app đóng handle sau khi tạo. Khóa còn tới khi tiến trình cuối cùng giữ file kết thúc, gồm `wineserver` và tiến trình nền (`wine-run-exe` PLAN 6.1, thử với app thử). |
| Nhóm tiến trình | `wine-run-exe` nhận cửa sổ theo nhóm tiến trình có số bằng mã tiến trình đã tạo (PLAN của nó, mục 6.2). T013b có test adapter cho điều này; không đạt thì dừng và hỏi. |
| Resource `wine-releases.json` | SPM cần khai báo resource trong `Package.swift`, nên T015 phải được sửa file đó và `project.yml`. Cách app `.app` do XcodeGen sinh đọc resource **chưa kiểm**; xem ở T016a. |
| Thư mục home (báo cáo 9.4) | Mọi thao tác xóa dùng `LocalFileStore` không đi theo symlink, có test với symlink trỏ ra thư mục tạm. Human chọn giữ mặc định của Wine (Q1), ghi là rủi ro an toàn chấp nhận tạm. |
| Font khó đọc (báo cáo 9.6) | Chưa rõ nguyên nhân; ghi vào task thử tay AC-13/AC-14 để tìm hiểu, không thuộc REQ nào. |
| Audit A-01 | Sửa `AGENTS.md` mục 2.1 (thêm `Sources/`, `Tests/`, `Package.swift`, `project.yml`) qua `/sdd-agents-edit` (đề xuất ở `.sdd/reviews/agents-edit.md`, cần review `APPROVED` và peer review) **trước T001**; nếu không, `/add-execute` T001 sẽ `BLOCKED`. |
| Audit A-02, A-05 | T001 bỏ `src/`, `tests/` của template (cần Human xác nhận xóa) và thêm `.build/`, `*.xcodeproj` vào `.gitignore`. |
| Audit A-03, A-04, A-06 | Ngoài feature này: `CLAUDE.md` (`/sdd-claude-edit`), CI macOS, dọn câu chữ profile sau T001. |

## 8. Consistency Map

| REQ | Task dự kiến | Lệnh | Trace / test evidence | `/sdd-sync` | Post-code review |
| :--- | :--- | :--- | :--- | :--- | :--- |
| — (khung) | T001 khởi tạo (RFC-002) | 3 lệnh swift + `xcodegen generate` | Kết quả ghi vào profile mục 3.1 | Có | Có |
| Domain, mục 5 | T002 | `swift build`, `swift test` | Test Domain | Không | Có |
| REQ-001, 023, 024 | T003 port và `RuntimeEligibility` | `swift test` | `@ears` + AC-01, 33–37 | Không | Có |
| REQ-017, 020, 025 | T003b `RuntimeMessages` (mới) | `swift test` | AC-38 (phần câu chữ), AC-39 (câu) | Không | Có |
| REQ-001–003, 014, 015, 020 (thứ tự) | T004 `StartupCheckUseCase` | `swift test` | AC-02, 03, 11, 12, 22 | Không | Có |
| REQ-007, 010–012, 021 | T005 `FailurePolicy` | `swift test` | AC-06–08, 24–26 | Không | Có |
| REQ-004–006, 008, 009, 013 | T006 `DownloadRuntimeUseCase` | `swift test` | AC-04, 05, 09, 10, 17, 27 | Không | Có |
| REQ-022 | T007 `InstallRuntimeUseCase` | `swift test` | AC-30–32 | Không | Có |
| REQ-020 | T008 `RuntimeHealthUseCase` | `swift test` | AC-21, 23, 28 | Không | Có |
| REQ-016–018 | T009 `LaunchUseCase`, `LogPolicy` (tách nếu quá 4 giờ) | `swift test` | AC-15, 18, 19, 39 | Không | Có |
| REQ-019, 024 | T010 `RollbackUseCase`, `ReloadUseCase` | `swift test` | AC-16, 20, 29, 35–37 | Không | Có |
| Adapter | T011 downloader; T012 JSON store + file store; T013a hash, giải nén; T013b process hai kiểu, system info, Rosetta | `swift test` | Test adapter (symlink, ghi nguyên tử, nhóm tiến trình) | Không | Có |
| REQ-018, adapter còn thiếu | T013c `FileLogStore`; T013d `VolumeDiskSpace`, `SystemClock`, `BundledReleaseCatalog` (mới; gộp lại ước tính quá 4 giờ) | `swift test` | Khóa còn khi tiến trình con sống; AC-15, 19 phần adapter; thay đổi so với Q3 đã duyệt ở TASKS `wine-run-exe` | Không | Có |
| Giao diện | T014a thiết lập, tải; T014b runtime, màn hình log, rollback (không chọn file `.exe`) | `swift build`, `swift format lint ...` | Thử tay AC-38 | Không | Có |
| Ghép app | T015 composition root, cửa sổ chính, `Resources/wine-releases.json`, `Package.swift`, `project.yml` | 3 lệnh swift | Test W-15, tên hiển thị thư viện | Có | Có |
| Thử tay phần runtime | T016a: tải, cài, mở lại không mạng, runtime hỏng (AC-18), rà màn hình (AC-38) (Human cho phép) | Không có lệnh tự động | Báo cáo thử tay, đo lại V5 khi có release WinNest | Có | Có |
| AC-13, AC-14, AC-38 phần khởi chạy | T016b: chờ T016a và `wine-run-exe` T011 (Human cho phép) | Không có lệnh tự động | Báo cáo thử tay; exit code Notepad (Q8) | Có | Có |
| AC-40 | `wine-run-exe` T005 (`SessionMonitor`) và thử tay của feature đó | `swift test` ở `wine-run-exe` | `@ears` tới REQ-018 của SPEC này | Có | Có |

Mọi task sau T001 `blockedBy` T001 và chỉ bắt đầu sau khi Human duyệt lại profile (RFC-002). `/sdd-tasks` ước lượng lại; T006, T009 và T013 có khả năng vượt 4 giờ.

### 8.1 Điều kiện hoàn tất `embed-wine`

`embed-wine` **chưa được coi là hoàn tất** khi còn một trong các mục sau:

1. Task trong TASKS chưa xong.
2. AC-13, AC-14 chưa thử (T016b); hai AC này phải thử trước phát hành.
3. AC-40 chưa đạt: cần `wine-run-exe` T005 xong và được thử qua phần theo dõi phiên của feature đó.
4. T017, T018 chưa xong trước phát hành.
5. Mục "Giới hạn đã biết" của SPEC, gồm ba giới hạn về log, chưa được Human xem lại trước phát hành.

## 9. Dependencies

1. Trước T001: duyệt `.sdd/reviews/agents-edit.md` rồi sửa `AGENTS.md` (A-01); Human cài XcodeGen; Human duyệt lại profile có binding Q2, Q3.
2. T001 → Human duyệt lại profile → T002 → T003 → T003b, T005 (song song được) → T004, T006, T008 → T007 → T009, T010. Adapter T011, T012, T013a–T013d sau T003 (T013c sau T012). → T014 → T015 → T016a → T016b.
3. Với `wine-run-exe`: nó cần các port, adapter và `RuntimeMessages` ở trên, T014b bản không chọn file, và T015; T016b của feature này chờ `wine-run-exe` T011. Không thấy vòng phụ thuộc: `wine-run-exe` T011 chờ T015 và các task trước nó, không chờ T016a, T016b.
4. Bên ngoài: GitHub Releases của repo WinNest (chưa có release); bản Wine Gcenx 11.21 (SHA `9909b486…24fa0ce`, đã kiểm).

## 10. Risks & Mitigations

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| Xóa nhầm dữ liệu thật qua symlink của prefix (`z:` → `/`, thư mục home) | Cao | Một hàm xóa duy nhất không đi theo symlink; test với symlink trỏ ra thư mục tạm; không bao giờ xóa `Prefixes/` |
| Hành vi tải trên repo WinNest khác repo Gcenx (V5 mới đo gián tiếp) | Trung bình | Code xử lý cả khi không có range/ETag (REQ-008); không lưu link đích; đo lại V5 trong T016a |
| Hash toàn bộ 893 MiB chậm khi cài hoặc kiểm tra đầy đủ | Trung bình | Chỉ chạy lúc cài và khi kiểm tra đầy đủ; kiểm tra nhanh không hash; hiển thị tiến trình |
| App thoát giữa lúc ghi trạng thái | Trung bình | Ghi JSON nguyên tử; staging + đổi tên; dọn staging khi mở app |
| Cài Rosetta tự động cần quyền mà chưa thử được (máy đã có Rosetta) | Trung bình | Port giả trong test; chỉ chạy sau khi người dùng đồng ý giấy phép; lỗi → hướng dẫn thủ công (REQ-003) |
| Wine đọc/ghi được thư mục home và toàn bộ ổ đĩa qua `Z:` | Cao, **chấp nhận tạm** (Q1) | Không xóa theo symlink; bắt buộc quyết định lại ở CONTEXT `app-environment` và trước khi phát hành |
| `/usr/bin/tar` giải nén file độc hại có đường dẫn `../` | Thấp | Chỉ giải nén file đã khớp SHA-256 ghim; giải nén vào staging riêng |
| App đã ký Developer ID chạy binary Wine ký ad-hoc | Chưa rõ | Ngoài PLAN (ký còn `UNVERIFIED`); kiểm khi lập kế hoạch phát hành |
| Lỗi ghi log giữa chừng không do hết đĩa thì không được cảnh báo | Trung bình, **Human chấp nhận** (Q10) | Ghi ở Giới hạn đã biết; xem lại trước phát hành |
| Tổng log vượt 50 MiB vì file bị giữ; phần mềm ghi liên tục làm đầy đĩa | Trung bình, **Human chấp nhận cho bản đầu** (Q11) | Xóa ở lần xoay vòng sau khi file được nhả; cảnh báo dung lượng (NFR-08); xem lại trước phát hành |
| Phần mềm chạy từ lần mở trước không được cảnh báo dung lượng | Thấp, **Human quyết** (Q14) | Đã ghi ở Giới hạn đã biết của SPEC; xem lại trước phát hành |
| Tắt `winedbg` nên không có backtrace khi sập | Trung bình, **Human chấp nhận cho bản đầu** | Phần đầu log ghi biến môi trường; xem lại ở A7/A8 |
| Chữ "Wine" lọt ra màn hình từ view tự đặt câu hoặc câu lỗi của hệ thống | Trung bình | `RuntimeMessages`, lỗi theo loại, test câu chữ, AC-38 |
| Khóa log và nhóm tiến trình mới thử bằng app thử, chưa qua WinNest | Trung bình | Test adapter ở T013b, T013c; `wine-run-exe` thử tay |

## 11. Questions for Human reviewer

Không còn câu hỏi mở. Các quyết định và assumption ở bảng dưới.

### Đã quyết

| # | Quyết định | Nơi áp dụng |
| :--- | :--- | :--- |
| Q1 | Giữ mặc định của Wine (`Z:` → `/`, thư mục home nối vào prefix). **Rủi ro an toàn đã chấp nhận tạm cho `embed-wine`**; bắt buộc quyết định lại ở CONTEXT của `app-environment` và trước khi phát hành. | Mục 6, 7, 10 |
| Q2 | Giải nén bằng `/usr/bin/tar` qua `Process`; chỉ giải nén file đã khớp SHA-256 (REQ-013), vào thư mục staging tạm. | `ArchiveExtractor`, luồng 3; profile mục 3 |
| Q3 | Cài Rosetta bằng `/usr/sbin/softwareupdate --install-rosetta --agree-to-license` qua `Process`, **chỉ** sau khi app cho người dùng biết lệnh này chấp nhận giấy phép của Apple và người dùng bấm đồng ý. Không đồng ý = "người dùng từ chối" của REQ-003. Nhánh tự cài chỉ kiểm bằng port giả cho tới khi có máy chưa cài Rosetta. | `RosettaInstaller`, `StartupCheckUseCase`; profile mục 3 |
| Q4 | Ba dấu hiệu giới hạn tần suất ở mục 7 (W-09); đọc được `retry-after` dạng số giây và dạng ngày giờ HTTP. | `FailurePolicy` |
| Q5 | Tự chọn phiên bản đủ điều kiện mới nhất, hiển thị số phiên bản trước khi tải (W-13). | `ReloadUseCase` |
| Q6 | Giới hạn **tổng** thư mục `Logs/` là 50 MiB (giá trị tạm). Khi mở app và sau mỗi phiên kết thúc, xóa phiên log cũ nhất **không bị giữ** cho tới khi tổng ≤ 50 MiB (sửa theo NFR-06 của SPEC v1.2.1). | `LogPolicy` |
| Q7 | Thư viện bắt buộc: rỗng. Thư viện phụ: `libcups`. Không cảnh báo `libodbc`. | `wine-releases.json`, `StartupCheckUseCase` |
| Q8 | Lỗi khởi động ở REQ-020 chỉ xét ở lệnh kiểm tra phiên bản: không tạo được process, exit khác 0, hoặc quá 30 giây (NFR-07). Với REQ-017, lỗi khởi động là không tạo được process; **không** dùng exit code của phần mềm Windows. Xác nhận ở T016b. | `RuntimeHealthUseCase`, `LaunchUseCase` |
| Q9 | Ẩn tên Wine (D1a), câu thay thế "WinNest chưa khởi chạy được phần mềm Windows" (D2a); L5-01, L5-02 của lint. | `RuntimeMessages`, danh mục ghim |
| Q10 | Phương án 1C: cảnh báo log chỉ ở hai trường hợp của REQ-018; phần đang chạy làm cùng `wine-run-exe` T005; SPEC đã sửa (v1.2.1). | `LaunchUseCase`, mục 8.1 |
| Q11 | Tổng log được tạm vượt giới hạn khi file đang bị giữ; chấp nhận cho bản đầu. | `LogPolicy`, mục 10 |
| Q12 | Adapter còn thiếu giao task mới, quá 4 giờ thì tách (T013c, T013d). Thay đổi so với Q3 đã duyệt ở TASKS `wine-run-exe` ("thêm vào T009 hoặc T013b"). | Mục 3, 8 |
| Q13 | Bỏ chọn file `.exe`; tách thử tay T016a, T016b; đưa bốn chỗ mới thấy khi rà `wine-run-exe` (mã tiến trình và cách kết thúc, chạy ngắn không giới hạn thời gian, khai báo resource, `Launch/**` thuộc `wine-run-exe`). | Mục 3, 5, 7, 8 |
| Q14 | Phương án B: cảnh báo dung lượng chỉ áp cho phiên bắt đầu trong lần mở WinNest hiện tại; sửa SPEC (v1.2.2), ghi giới hạn, xem lại trước phát hành. | Mục 4, 8.1, 10 |

Assumption còn lại (Human không phản đối): tắt `winemenubuilder` khi chạy; một prefix mặc định `Prefixes/default` (quản lý bottle là deferred); đường dẫn gốc Wine trong gói ghi trong `wine-releases.json` (`Wine Devel.app/Contents/Resources/wine` cho bản 11.21).

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: theo SPEC v1.2.2 và `.sdd/reviews/embed-wine-pending-changes.md`: câu chữ tập trung, khởi chạy trả phiên đang chạy, log gắn thẳng vào file và giữ khóa, `ProcessRunner` hai kiểu, bốn adapter còn thiếu, bỏ chọn file `.exe`, chuyển chỗ danh mục ghim, tách thử tay, thêm điều kiện hoàn tất.
- Feature Lock boundary affected: no change; vẫn trong locked scope của SPEC v1.2.2.
- Material state-change classification: runtime configuration (`winedbg.exe=d`), external side effect (tiến trình con sống sau khi app thoát). Không đổi shared contract hay schema `state.json`.
- Downstream artifacts invalidated: review PLAN v1.0.0; TASKS v1.0.0 (T003, T004, T008, T009, T012–T016, T019; thêm T003b, T013c, T013d, T016a, T016b). `wine-run-exe` TASKS cần sửa điều kiện chờ (T005, T007, T012) và `@ears` cho AC-40.
- Required trace, test, and sync actions: `/sdd-sync --feature=embed-wine`; `/sdd-trace` N/A (chưa có code).
- Review follow-up: Human review SPEC v1.2.2, rồi review PLAN v1.1.0, rồi `/sdd-update --feature=embed-wine --artifact=tasks`.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/embed-wine/PLAN.md` v1.1.0 DRAFT cho SPEC v1.2.2 (25 REQ, 40 AC), depth DETAILED
- Recommendation: Duyệt SPEC v1.2.2 trước, rồi duyệt PLAN này, rồi cập nhật TASKS.
- Evidence: SPEC v1.2.2 (sửa theo Q14, phương án B); CONTEXT v0.2.0 APPROVED; `.sdd/reviews/embed-wine-pending-changes.md`; `wine-run-exe` PLAN mục 2.1, 6.1–6.3, 12 và TASKS T001–T008 (chỉ đọc); `.sdd/architecture-profile.md` APPROVED.
- Risks and assumptions: Rủi ro ở mục 10. Không thử gì trên máy trong lượt cập nhật này. Chưa kiểm: khóa log và nhóm tiến trình qua WinNest, đọc resource trong app do XcodeGen sinh, cách đưa Notepad của runtime vào giao diện `wine-run-exe` để thử AC-13, hành vi V5 trên repo WinNest, exit code Notepad, cài Rosetta thật, XcodeGen (chỉ T001).
- Alternatives considered: Cho log đi qua pipe của app (không chọn: log dừng khi app thoát); đưa kiểm đĩa khi đang chạy vào `embed-wine` (Human không chọn, 1C); thêm adapter vào T009 hoặc T013b (không chọn: T009 là Usecase, T013b đã 4 giờ).
- Required human decision: Approve hoặc REVISE PLAN v1.1.0 sau khi SPEC v1.2.2 được duyệt.

## Human Final Review

- Status: APPROVED
- Decision: Duyet PLAN embed-wine v1.1.0 theo SPEC v1.2.2; Q14 chon B; chap nhan T003b, T013c, T013d, T016a, T016b va dieu kien hoan tat muc 8.1
- Reviewer: nang
- Reviewed at: 2026-12-05T09:05:12+07:00
- Follow-up: Chay sdd-sync, roi sdd-update TASKS embed-wine

Lần duyệt trước (v1.0.0): APPROVED, nang, 2026-12-04T04:13:47+07:00, "Duyet PLAN embed-wine voi Q1 den Q8; rui ro thu muc home chap nhan tam; sua AGENTS.md phai xong truoc T001"; hết hiệu lực do cập nhật v1.1.0.
