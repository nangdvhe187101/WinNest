# PLAN — embed-wine

# Version: 1.0.0 (DRAFT)
# Status: APPROVED
# Spec: `.sdd/features/embed-wine/SPEC.md` v1.1.0 APPROVED & LOCKED
# Depth: DETAILED (kế thừa CONTEXT/SPEC) · Risk posture: elevated
# Ngày tạo: 2026-12-04

---

## 1. Architecture Profile Reference

- Profile: `.sdd/architecture-profile.md` `Status: APPROVED` (nang, 2026-12-04T04:00:30+07:00); `CONSTITUTION.md` v2.1.0.
- Dùng: Swift 6, SwiftUI, SPM 6 target (profile mục 2.1), `URLSession`, `Process`, `CryptoKit`, lưu trạng thái bằng file JSON (`Codable`) ghi nguyên tử trong Application Support, Swift Testing, deployment target macOS 26.0.
- Lệnh xác minh (APPROVED): `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- Không dùng trong PLAN này: mọi điều ghi `UNVERIFIED` (XcodeGen chỉ chạy trong T001 theo RFC-002; `xcodebuild`, CI macOS, `codesign`, `notarytool`), thời hạn link tải, hành vi V5 trên repo WinNest, exit code Notepad khi đóng bình thường.
- Không có HTTP server, database, cache, message broker. Không thêm package bên thứ ba.

## 2. Architectural Approach

Clean Architecture theo `ARCH-01`: logic quyết định (khi nào chặn, thử lại, coi runtime hỏng, phiên bản nào được dùng) nằm trong `WinNestUsecase` và chỉ nói chuyện với thế giới ngoài qua **port** (protocol Swift). `WinNestInfrastructure` hiện thực port bằng framework Apple. Nhờ vậy mọi AC, kể cả AC-01, AC-33 đến AC-37 (macOS giả), được kiểm bằng `swift test` với port giả, không cần mạng, máy macOS cũ hay Wine thật.

Nguồn giá trị ghim: file `wine-releases.json` đóng gói trong app (phiên bản, SHA-256, dung lượng tải, dung lượng giải nén, macOS tối thiểu, macOS nhóm đã thử, đường dẫn gốc Wine trong gói, danh sách file bắt buộc). Địa chỉ tải đọc từ file cấu hình trong Application Support, ghi đè được không cần build lại (NFR-05); SHA-256 vẫn lấy từ bản ghim trong app nên đổi địa chỉ không làm yếu kiểm tra toàn vẹn.

## 3. Components

Đường dẫn theo profile mục 2.1. Mỗi business method trong Usecase mang `/// @ears .sdd/features/embed-wine/SPEC.md#REQ-XXX`.

| Layer / target | File (đề xuất) | Trách nhiệm |
| :--- | :--- | :--- |
| Domain | `Sources/WinNestDomain/WineRelease.swift` | Giá trị ghim của một phiên bản (mục 2) |
| Domain | `Sources/WinNestDomain/WineRuntimeRecord.swift` | Trạng thái runtime, cờ "đã từng cài thành công", bản sao giá trị ghim (W-16) |
| Domain | `Sources/WinNestDomain/DownloadSessionRecord.swift` | Byte đã nhận, ETag/Last-Modified, số lần thử, trạng thái |
| Domain | `Sources/WinNestDomain/MacOSVersion.swift`, `LogSession.swift` | So sánh phiên bản macOS; thông tin một phiên log |
| Shared | `Sources/WinNestShared/UserFacingError.swift` | Lỗi hiển thị an toàn, không lộ đường dẫn hay stack trace (`ENG-02`, `SEC-01`) |
| Usecase | `Sources/WinNestUsecase/Ports/*.swift` | `SystemInfoPort`, `RosettaPort`, `DiskSpacePort`, `ReleaseCatalogPort`, `DownloadPort`, `FileStorePort`, `HashPort`, `ArchivePort`, `StateStorePort`, `ProcessPort`, `LogStorePort`, `ClockPort` |
| Usecase | `RuntimeEligibility.swift` | Định nghĩa "còn dùng được" và "đủ điều kiện tải lại" (SPEC mục 5) |
| Usecase | `StartupCheckUseCase.swift` | Thứ tự kiểm tra khi mở app; REQ-001/023, 002, 003, 014, 015 rồi 020 |
| Usecase | `FailurePolicy.swift` | Phân loại lỗi tải: tự hết / không tự hết / giới hạn tần suất; lịch chờ 5-10-20 giây; đếm 3 lần |
| Usecase | `DownloadRuntimeUseCase.swift` | Dung lượng, đĩa, tải, tiến trình, hủy, tiếp tục, SHA-256 |
| Usecase | `InstallRuntimeUseCase.swift` | Cài nguyên tử, ghi thông tin toàn vẹn, xử lý cài thất bại |
| Usecase | `RuntimeHealthUseCase.swift` | Kiểm tra nhanh và kiểm tra toàn vẹn đầy đủ |
| Usecase | `LaunchUseCase.swift`, `LogPolicy.swift` | Chạy phần mềm Windows, ghi log, xoay vòng log |
| Usecase | `RollbackUseCase.swift`, `ReloadUseCase.swift` | Giữ bản cũ, đề nghị quay về, tải lại theo REQ-024 |
| Infrastructure | `URLSessionDownloader.swift` | Range request, `If-Range`, đọc status và header, timeout 30 giây không nhận byte |
| Infrastructure | `JSONStateStore.swift` | Đọc/ghi JSON bằng ghi file tạm rồi thay thế nguyên tử |
| Infrastructure | `LocalFileStore.swift` | Thư mục staging, đổi tên nguyên tử, **xóa không đi theo symlink** |
| Infrastructure | `CryptoKitHasher.swift`, `ProcessRunner.swift`, `SystemInfo.swift` | Hash, chạy process có timeout, đọc macOS/chip/Rosetta |
| Infrastructure | `ArchiveExtractor.swift` | Gọi `/usr/bin/tar` giải nén file đã khớp SHA-256 vào staging (Q2) |
| Infrastructure | `RosettaInstaller.swift` | Gọi `softwareupdate --install-rosetta --agree-to-license` sau khi người dùng đồng ý giấy phép (Q3) |
| Interface | `Sources/WinNestInterface/Setup/*`, `Runtime/*`, `Launch/*` | View SwiftUI và view model: dung lượng, tiến trình, đếm ngược, nút "Thử lại", cảnh báo, rollback, xem log |
| App | `Sources/WinNestApp/`, `Resources/wine-releases.json` | Composition root, nối adapter vào port; danh mục phiên bản ghim |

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
| REQ-014, REQ-015 | `StartupCheckUseCase` | Danh sách từ `wine-releases.json`: bắt buộc rỗng, phụ `libcups` (Q7); test với danh sách giả (AC-11, AC-12) |
| REQ-016 | `LaunchUseCase`, `RuntimeHealthUseCase` | Không gọi `DownloadPort` khi đã cài (AC-13 phần offline, AC-18) |
| REQ-017 | `LaunchUseCase`, `ProcessPort` | Process giả không tạo được → thông báo, bước tiếp theo (Q8); AC-13, AC-14 thử tay |
| REQ-018 | `LaunchUseCase`, `LogPolicy`, `LogStorePort` | Log đủ trường; tổng `Logs/` > 50 MiB → xóa phiên cũ nhất đã kết thúc (Q6); ghi lỗi → vẫn chạy, cảnh báo (AC-15, AC-19) |
| REQ-019 | `RollbackUseCase` | Đề nghị, không tự quay về; rollback lỗi → không chạy bản lỗi (AC-16, AC-20, AC-29) |
| REQ-020 | `RuntimeHealthUseCase` | Kiểm tra nhanh (file bắt buộc + `wine --version`: lỗi khi không tạo được process, exit khác 0 hoặc > 30 giây, Q8), toàn vẹn đầy đủ, các nhánh (AC-21, AC-22, AC-23, AC-28) |
| REQ-021 | `FailurePolicy` | 429; 403 + `retry-after`; 403 + `x-ratelimit-remaining: 0` (W-09); ≤ 60 giây chờ, > 60 giây hoặc không rõ → không tự thử (AC-24 đến AC-26) |
| REQ-022 | `InstallRuntimeUseCase`, `FileStorePort` | Staging, đổi tên nguyên tử, ghi toàn vẹn, xóa file tải; thất bại → dọn, giữ file tải (AC-30 đến AC-32) |
| REQ-023 | `StartupCheckUseCase`, `RuntimeEligibility` | Có bản cũ dùng được → dùng nó, không tải bản mới, báo lý do (AC-33) |
| REQ-024 | `ReloadUseCase`, `RuntimeEligibility` | Chỉ phiên bản đủ điều kiện, SHA của chính nó; không có file/SHA → không cài (AC-35 đến AC-37) |

## 5. Data Flow

1. **Mở app** (REQ-001, 002, 003, 014, 015, 020, 023): View → `StartupCheckUseCase` → `SystemInfoPort` (macOS, chip) → `RuntimeEligibility` (đọc `StateStorePort`, `ReleaseCatalogPort`) → `RosettaPort` → kiểm thư viện → `RuntimeHealthUseCase` (kiểm tra nhanh qua `FileStorePort`, `ProcessPort`). Kết quả là một trạng thái màn hình duy nhất.
2. **Tải** (REQ-004 đến 013, 021): View xác nhận → `DownloadRuntimeUseCase` → `DiskSpacePort` → `DownloadPort` (luôn gọi địa chỉ `releases/download/...` gốc, không lưu link đích đã ký) → ghi phần tải vào `Downloads/`, phiên tải vào `state.json` → `HashPort` → `InstallRuntimeUseCase`.
3. **Cài** (REQ-022): chỉ khi file đã khớp SHA-256, `/usr/bin/tar` giải nén vào `Runtimes/.staging-<version>-<uuid>/` → kiểm file bắt buộc → tính SHA-256 từng file → ghi bản ghi mới vào `state.json` (nguyên tử) → đổi tên thành `Runtimes/<version>/` → đánh dấu sẵn sàng → xóa file tải.
4. **Chạy** (REQ-016, 017, 018): View chọn file `.exe` → `LaunchUseCase` → `ProcessPort` chạy `<wineRoot>/bin/wine` với `WINEPREFIX=Prefixes/default`, `WINEDLLOVERRIDES=winemenubuilder.exe=d` → stdout/stderr vào `LogStorePort`.
5. **Rollback / tải lại** (REQ-019, 024): View → `RollbackUseCase` / `ReloadUseCase` → `RuntimeEligibility` → luồng 2 và 3 với giá trị ghim của phiên bản được chọn.

## 6. State-change classification

| Luồng | Category | Checkpoint |
| :--- | :--- | :--- |
| Ghi `state.json`, `download-config.json` | persistence schema/business-data mutation (cục bộ) | Schema JSON duyệt cùng TASKS; post-code review |
| Tải, giải nén, xóa runtime và file tải | external side effect (mạng, đĩa); có thể hoàn tác bằng tải lại | Post-code review; xóa không đi theo symlink có test |
| Chạy Wine và phần mềm Windows | external side effect; Wine đọc/ghi được thư mục home (Q1: rủi ro chấp nhận tạm) | Thử tay chỉ khi Human cho phép; quyết định lại ở CONTEXT `app-environment` và trước khi phát hành |
| Cài Rosetta 2 | permission/security/runtime configuration toàn máy; chấp nhận giấy phép Apple | Người dùng đọc thông báo giấy phép và bấm đồng ý trong app (Q3); thử tay cần Human cho phép |
| Dữ liệu người dùng (prefix, cấu hình, log) | không bao giờ bị xóa bởi luồng runtime | Test khẳng định thư mục `Prefixes/` không đổi |

Shared-contract impact: **không có**. Không đổi `.sdd/shared_context.md`.

## 7. Xử lý các điểm còn mở

| Điểm | Cách xử lý đề xuất |
| :--- | :--- |
| W-09 (REQ-021) | Dấu hiệu giới hạn tần suất theo báo cáo kiểm chứng 8.3: 429; 403 + `retry-after`; 403 + `x-ratelimit-remaining: 0` (thời gian chờ = `x-ratelimit-reset` − bây giờ). Không có header thời gian → "không xác định", không tự thử. Human chốt (Q4). |
| W-13 | Tự chọn phiên bản đủ điều kiện mới nhất, hiển thị tên phiên bản trước khi tải (Human chốt, Q5). |
| W-14 | Chỉ HTTP 404 được coi là "file không còn ở nguồn tải" (REQ-012). Lỗi mạng, 5xx, timeout đi theo REQ-010, REQ-011. |
| W-15 | Test trong `swift test` kiểm mọi mục của `wine-releases.json` có đủ SHA-256 và hai dung lượng; thiếu thì test lỗi, chặn phát hành. |
| W-16 | Khi cài thành công, sao chép giá trị ghim của phiên bản vào `WineRuntimeRecord` trong `state.json`; bản ghi giữ lại khi runtime bị hỏng hoặc xóa. |
| SPEC §9 giữ file bản cũ | Thêm bước vào quy trình phát hành (Human làm): không xóa asset của release cũ. Code không kiểm được điều này; W-15 chỉ kiểm dữ liệu ghim. |
| SPEC §9 cài dở | Mọi cài đặt dùng staging; khi mở app, xóa mọi `Runtimes/.staging-*` (không đi theo symlink) trước khi kiểm tra. |
| SPEC §9 ghi toàn vẹn thất bại | Coi như cài thất bại theo REQ-022: không đánh dấu sẵn sàng, xóa staging, giữ file tải. |
| SPEC §9 nguồn cài lại thủ công | File tải đã bị xóa sau khi cài, nên "cài lại thủ công" = tải lại theo luồng 2, cần mạng. |
| SPEC §9 log trong nhánh REQ-020 | Hiện output của lần chạy `wine --version` vừa kiểm, kèm liên kết tới log phiên chạy gần nhất. |
| SPEC §9 không lưu được phần đã tải | Xóa phần dở, lần sau tải từ đầu (REQ-008). |
| SPEC §9 thứ tự kiểm tra | REQ-001/023 → REQ-002 → REQ-003 → REQ-014/015 → REQ-020. |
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
| REQ-001, 023, 024 | T003 `RuntimeEligibility` | `swift test` | `@ears` + AC-01, 33–37 | Không | Có |
| REQ-001–003, 014, 015, 020 (thứ tự) | T004 `StartupCheckUseCase` | `swift test` | AC-02, 03, 11, 12, 22 | Không | Có |
| REQ-007, 010–012, 021 | T005 `FailurePolicy` | `swift test` | AC-06–08, 24–26 | Không | Có |
| REQ-004–006, 008, 009, 013 | T006 `DownloadRuntimeUseCase` | `swift test` | AC-04, 05, 09, 10, 17, 27 | Không | Có |
| REQ-022 | T007 `InstallRuntimeUseCase` | `swift test` | AC-30–32 | Không | Có |
| REQ-020 | T008 `RuntimeHealthUseCase` | `swift test` | AC-21, 23, 28 | Không | Có |
| REQ-016–018 | T009 `LaunchUseCase`, `LogPolicy` | `swift test` | AC-15, 18, 19 | Không | Có |
| REQ-019, 024 | T010 `RollbackUseCase`, `ReloadUseCase` | `swift test` | AC-16, 20, 29, 35–37 | Không | Có |
| Adapter | T011 downloader; T012 JSON store + file store; T013 process, hash, system info, giải nén, Rosetta | `swift test` | Test adapter (symlink, ghi nguyên tử, W-15) | Không | Có |
| Giao diện | T014 view/view model | `swift build`, `swift format lint ...` | Thử tay | Không | Có |
| Ghép app | T015 composition root, `wine-releases.json` | 3 lệnh swift | Test W-15 | Có | Có |
| AC-13, AC-14, tải thật | T016 thử tay (Human cho phép) | Không có lệnh tự động | Báo cáo thử tay, đo lại V5 khi có release WinNest | Có | Có |

Mọi task sau T001 `blockedBy` T001 và chỉ bắt đầu sau khi Human duyệt lại profile (RFC-002). Ước lượng kích thước để `/sdd-tasks` tách; T006 và T013 có khả năng vượt 4 giờ.

## 9. Dependencies

1. Trước T001: duyệt `.sdd/reviews/agents-edit.md` rồi sửa `AGENTS.md` (A-01); Human cài XcodeGen; Human duyệt lại profile có binding Q2, Q3.
2. T001 → Human duyệt lại profile → T002 → T003, T005 (song song được) → T004, T006, T008 → T007 → T009, T010 → T011–T013 → T014 → T015 → T016.
3. Bên ngoài: GitHub Releases của repo WinNest (chưa có release); bản Wine Gcenx 11.21 (SHA `9909b486…24fa0ce`, đã kiểm).

## 10. Risks & Mitigations

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| Xóa nhầm dữ liệu thật qua symlink của prefix (`z:` → `/`, thư mục home) | Cao | Một hàm xóa duy nhất không đi theo symlink; test với symlink trỏ ra thư mục tạm; không bao giờ xóa `Prefixes/` |
| Hành vi tải trên repo WinNest khác repo Gcenx (V5 mới đo gián tiếp) | Trung bình | Code xử lý cả khi không có range/ETag (REQ-008); không lưu link đích; đo lại V5 trong T016 |
| Hash toàn bộ 893 MiB chậm khi cài hoặc kiểm tra đầy đủ | Trung bình | Chỉ chạy lúc cài và khi kiểm tra đầy đủ; kiểm tra nhanh không hash; hiển thị tiến trình |
| App thoát giữa lúc ghi trạng thái | Trung bình | Ghi JSON nguyên tử; staging + đổi tên; dọn staging khi mở app |
| Cài Rosetta tự động cần quyền mà chưa thử được (máy đã có Rosetta) | Trung bình | Port giả trong test; chỉ chạy sau khi người dùng đồng ý giấy phép; lỗi → hướng dẫn thủ công (REQ-003) |
| Wine đọc/ghi được thư mục home và toàn bộ ổ đĩa qua `Z:` | Cao, **chấp nhận tạm** (Q1) | Không xóa theo symlink; bắt buộc quyết định lại ở CONTEXT `app-environment` và trước khi phát hành |
| `/usr/bin/tar` giải nén file độc hại có đường dẫn `../` | Thấp | Chỉ giải nén file đã khớp SHA-256 ghim; giải nén vào staging riêng |
| App đã ký Developer ID chạy binary Wine ký ad-hoc | Chưa rõ | Ngoài PLAN (ký còn `UNVERIFIED`); kiểm khi lập kế hoạch phát hành |

## 11. Questions for Human reviewer

Human đã trả lời Q1–Q8 ngày 2026-12-04. Không còn câu hỏi mở. Các quyết định:

| # | Quyết định | Nơi áp dụng |
| :--- | :--- | :--- |
| Q1 | Giữ mặc định của Wine (`Z:` → `/`, thư mục home nối vào prefix). **Rủi ro an toàn đã chấp nhận tạm cho `embed-wine`**; bắt buộc quyết định lại ở CONTEXT của `app-environment` và trước khi phát hành. | Mục 6, 7, 10 |
| Q2 | Giải nén bằng `/usr/bin/tar` qua `Process`; chỉ giải nén file đã khớp SHA-256 (REQ-013), vào thư mục staging tạm. | `ArchiveExtractor`, luồng 3; profile mục 3 |
| Q3 | Cài Rosetta bằng `/usr/sbin/softwareupdate --install-rosetta --agree-to-license` qua `Process`, **chỉ** sau khi app cho người dùng biết lệnh này chấp nhận giấy phép của Apple và người dùng bấm đồng ý. Không đồng ý = "người dùng từ chối" của REQ-003, nên không cần đổi SPEC. Nhánh tự cài chỉ kiểm bằng port giả cho tới khi có máy chưa cài Rosetta. | `RosettaInstaller`, `StartupCheckUseCase`; profile mục 3 |
| Q4 | Ba dấu hiệu giới hạn tần suất ở mục 7 (W-09); đọc được `retry-after` dạng số giây và dạng ngày giờ HTTP. | `FailurePolicy` |
| Q5 | Tự chọn phiên bản đủ điều kiện mới nhất, hiển thị tên phiên bản trước khi tải (W-13). | `ReloadUseCase` |
| Q6 | Giới hạn **tổng** dung lượng thư mục `Logs/` là 50 MiB (giá trị tạm, chỉnh sau khi đo qua `/sdd-update`). Khi mở app và sau mỗi phiên chạy kết thúc, xóa phiên log cũ nhất đã kết thúc cho tới khi tổng ≤ 50 MiB; không xóa log của phiên đang chạy. | `LogPolicy` |
| Q7 | Thư viện bắt buộc: rỗng. Thư viện phụ: `libcups`. Không cảnh báo `libodbc`. | `wine-releases.json`, `StartupCheckUseCase` |
| Q8 | "Wine không khởi động được" chỉ xét ở lệnh kiểm tra phiên bản (REQ-020): không tạo được process, exit code khác 0, hoặc quá 30 giây (NFR-07). Với REQ-017, lỗi khởi động là không tạo được process `wine`; **không** dùng exit code của phần mềm Windows. Xác nhận ở T016. | `RuntimeHealthUseCase`, `LaunchUseCase` |

Assumption còn lại (Human không phản đối): tắt `winemenubuilder` khi chạy; một prefix mặc định `Prefixes/default` (quản lý bottle là deferred); đường dẫn gốc Wine trong gói ghi trong `wine-releases.json` (`Wine Devel.app/Contents/Resources/wine` cho bản 11.21).

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/embed-wine/PLAN.md` v1.0.0 DRAFT cho SPEC v1.1.0 (24 REQ, 37 AC), locked scope, depth DETAILED
- Recommendation: Duyệt lại Architecture Profile (binding Q2, Q3), duyệt `.sdd/reviews/agents-edit.md` rồi sửa `AGENTS.md` (A-01), sau đó duyệt PLAN và chạy `/sdd-tasks --feature=embed-wine`.
- Evidence: SPEC v1.1.0 APPROVED & LOCKED (gồm mục 9); `.sdd/architecture-profile.md` APPROVED; `.sdd/reviews/verify-embed-wine-2026-12-04.md` APPROVED (mục 4, 6, 7.3, 8, 9.3–9.6); `.sdd/reviews/audit-repository.md` (A-01 đến A-06); `CONSTITUTION.md` v2.1.0 (`ARCH-01`, `ENG-01`–`ENG-03`, RFC-002).
- Risks and assumptions: Rủi ro ở mục 10; rủi ro thư mục home chấp nhận tạm (Q1). Quyết định Human Q1–Q8 ở mục 11. Không dựa vào điều chưa kiểm chứng: hành vi tải trên repo WinNest, thời hạn link, exit code Notepad, cài Rosetta thật, XcodeGen (chỉ T001).
- Alternatives considered: Lưu link tải đích để tải tiếp (bỏ vì link hết hạn); dùng database (profile chọn JSON); kiểm tra nhanh bằng hash toàn bộ (bỏ vì chậm, SPEC chỉ yêu cầu file có mặt và `wine --version`).
- Required human decision: Duyệt hoặc REVISE PLAN; PLAN chỉ dùng được khi profile được duyệt lại với binding Q2, Q3.

## Human Final Review

- Status: APPROVED
- Decision: Duyet PLAN embed-wine voi Q1 den Q8; rui ro thu muc home chap nhan tam; sua AGENTS.md phai xong truoc T001
- Reviewer: nang
- Reviewed at: 2026-12-04T04:13:47+07:00
- Follow-up: /sdd-tasks --feature=embed-wine
