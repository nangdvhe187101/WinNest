# PLAN — drag-drop-import

# Version: 1.0.0
# Status: DRAFT
# Spec: `.sdd/features/drag-drop-import/SPEC.md` v1.0.0 APPROVED & LOCKED
# Feature: drag-drop-import
# Owner: Người 3 (hyy04)
# Depth: DETAILED (kế thừa CONTEXT/SPEC) · Risk posture: elevated
# Ngày tạo: 2026-12-06

---

## 1. Architecture Profile Reference

- **Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0 mở 5 path Swift theo A-01); `.sdd/reviews/lint-drag-drop-import.md` (`PASS & APPROVED`, `hyy04`, `2026-12-06T23:23:25+07:00`).
- **Binding sử dụng:** Swift 6 (`swift-tools-version: 6.0`), SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 SPM target + đúng 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), Foundation (`URL`, `FileManager`, `NSItemProvider`), Darwin/POSIX (`lstat`, `readlink`, `realpath`, `open(O_RDONLY)`, `opendir`/`readdir`), AppKit chỉ tại tầng `WinNestInterface`/`WinNestApp` (`NSOpenPanel`), Swift Testing (`import Testing`).
- **Exact approved commands:** `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Không dùng / chưa kiểm chứng:** Không dùng HTTP server, DB, ORM, cache, message broker hay third-party package; không dùng công cụ `UNVERIFIED` (`XcodeGen`, `xcodebuild`, CI macOS, ký/notarize); không tạo test target ngoài 3 test target của profile.
- **Phụ thuộc khởi tạo & tích hợp:** Repository chưa có `Package.swift` và `Sources/WinNest*`. Triển khai code của D3 phụ thuộc: (1) merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0); (2) `embed-wine/T001` hoàn tất khung SPM và Human duyệt lại `.sdd/architecture-profile.md` (`ENG-03` RFC-002); (3) thành phần dùng chung của `wapp-file-association` (C4: `WappPathNormalizer`, `PackageIntakePort`, `SystemIntakeBlockPort`, `WappAssociationClockPort`) và nguồn trạng thái đọc của D1 (`app-list`), D5 (`delete-app`), `embed-wine`.

---

## 2. Architectural Approach

Áp dụng Clean Architecture / Hexagonal (`ARCH-01`) ở mức `DETAILED` / `elevated`: toàn bộ state machine 4 trạng thái tiếp nhận (`Idle`, `Validating`, `HandedOff` tức thời về `Idle`, `Rejected`), 3 trạng thái trực quan vùng thả (`Ready`, `Hovering`, `Locked`), thứ tự ưu tiên 6 mức (`0 mục` → `REQ-005` → `REQ-006` → `REQ-009` → `REQ-008` → `REQ-010+`), luật thư mục cấm và điều phối timeout/TOCTOU nằm trong `WinNestDomain` và `WinNestUsecase`; `WinNestInfrastructure` triển khai xác thực cục bộ và stub; `WinNestInterface` (SwiftUI) bọc mỏng và trích xuất payload kéo thả; `WinNestApp` lắp ghép chung với C4 mà không sửa file nguồn đã khoá của C4/D1/D2/D5.

- **Tách `DragDropImportFlowController` vào `WinNestUsecase`:** Quản lý cả `ImportIntakeState`, `DropZoneVisualState` và cờ `isPickerOpen` (áp dụng cho cả modal lẫn sheet không modal `REQ-004`) ngay trong `WinNestUsecase` để unit-test 100% trong `WinNestUsecaseTests` mà không cần `WinNestInterfaceTests`.
- **Đồng bộ 1 nguồn trạng thái bận `.wapp` với C4 (`C3`) & ranh giới riêng cho thư mục (`D4`) (`Q6` / Q1):** D3 chia sẻ cùng instance `PackageIntakePort` (`C3`) với `wapp-file-association` (C4) và đọc trạng thái `Validating`/`HandedOff` của C4 qua `ExternalIntakeActivityPort` (read-only), đảm bảo 1 nguồn sự thật thống nhất giữa kéo thả và nhấp đúp (cả tiền kiểm lẫn từ chối nguyên tử `.busy` chống TOCTOU tại `acceptPackage`). Nhánh thư mục định nghĩa hợp đồng mới `FolderPackageIntakePort` giữa D3 và D4 (sẽ đồng bộ khi lập SDD D4 của `hyy04` và khi Người 2 chốt B/C1–C3): stub mặc định `UnavailableFolderIntakeAdapter` ở bản dựng trung gian trả `currentStatus().isBusy = false` và `.unavailable` (báo an toàn, giữ nguyên vùng thả/nút chọn theo `Q5`), và khi D4 thật tích hợp luôn dựa vào từ chối nguyên tử `.busy` ở lời gọi `acceptFolder`.
- **Cổng chọn thuần dữ liệu `ImportPickerPort` (`beginSheetModal`) & `DropPayloadExtractor` (`Q6` / Q2, `W-02`, `W-03`):** `ImportPickerPort` trong `WinNestUsecase` chỉ trả dữ liệu thuần (`ImportPickOutcome`: `.selected([String])` | `.cancelled`, 0 AppKit/SwiftUI trong Usecase). Tầng `WinNestApp` triển khai `NSOpenPanel` dạng sheet không chặn toàn ứng dụng (`beginSheetModal` gắn cửa sổ chính, `canChooseFiles = true`, `canChooseDirectories = true`, `allowsMultipleSelection = false`, `treatsFilePackagesAsDirectories = false`) nên cờ `isPickerOpen` trong `DragDropImportFlowController` giữ vùng thả `Locked` và vô hiệu nút chọn trong suốt lúc sheet mở (`REQ-004`, `REQ-007`). Tại tầng Interface, `DropPayloadExtractor` **đếm theo số lượng `NSItemProvider` (item)** cho `REQ-005` (`W-03`), trích xuất `public.file-url` với timeout **0,5 giây/item** (chi tiết thực thi bổ sung chống treo UI, không đổi hành vi SPEC; quá 0,5 giây coi là không đọc được dữ liệu kéo thả và trả `Rejected` → `Idle`) rồi đẩy `[String]` thuần sang `DragDropImportFlowController`.
- **Kiểm tra thư mục cấm `realpath` (`W-01`), kiểm tra nông `opendir`/`readdir` short-circuit (`W-02`) & chống tích tụ thread:** `ForbiddenDirectoryPolicy` (`WinNestDomain`) khớp 100% `SPEC.md` `REQ-014` trên đường dẫn `realpath` dạng `lowercased()` (bỏ trailing slash trừ `/`): **exact-match** cho `/`, `/System`, `/Library`, `/Applications`, `/usr`, `/bin`, `/sbin`, `/etc` (`/private/etc`), `/var` (`/private/var`), `/private`, `/Users`, `/Volumes`, mọi điểm gắn ổ đĩa ngoài cấp trực tiếp `/Volumes/<TenO>`, `$HOME`, `~/Library`, `~/Desktop`, `~/Documents`, `~/Downloads`; và **containment theo ranh giới dấu `/`** cho vùng lưu trữ nội bộ WinNest (`path == root || path.hasPrefix(root + "/") || root.hasPrefix(path + "/")`) để không chặn nhầm thư mục anh em cùng tiền tố (`~/Downloads2/MyApp`) và vẫn cho phép thư mục con hợp lệ (`~/Downloads/MyApp`, `/Volumes/<TenO>/MyGame`). `LocalImportInputValidator` chạy trên hàng đợi nền tách biệt, giải ≤ 8 hop symlink/Finder Alias (`.withoutUI`, `.withoutMounting` → ổ chưa gắn báo `AC-14`, không báo nhầm `AC-10`), đọc chung `URL.resourceValues`, mở `O_RDONLY` không đụng xattr `com.apple.quarantine` (`REQ-016`), và kiểm tra thư mục rỗng bằng POSIX `opendir`/`readdir` dừng ngay ở mục đầu tiên khác `.`/`..` và không bắt đầu bằng `.` (`O(1)` bảo đảm ≤ 300 ms). `ValidateAndHandoffImportUseCase` gắn `requestID`/`generation` + timeout **3 giây** + `maxInFlightBackgroundValidations = 2` + dedup đường dẫn (nhất quán C4). Tái sử dụng trực tiếp `WappPathNormalizer` của C4 (Unicode NFC không I/O) cho `REQ-009`.

---

## 3. Components

Mọi file đặt dưới thư mục con `DragDropImport/` và `DragDropImportAssembly.swift` (không chạm file nguồn C4, D1, D2, D5, `embed-wine` hay `wine-run-exe`); mỗi file ≤ 200 dòng, method ≤ 50 dòng (`.sdd/constraints/global.md` §3); mọi business method trong `WinNestUsecase` gắn `/// @ears .sdd/features/drag-drop-import/SPEC.md#REQ-XXX` (`ENG-01`).

| Layer / Target | File (đề xuất) | Trách nhiệm & giao diện chính |
| :--- | :--- | :--- |
| `WinNestDomain` | `Sources/WinNestDomain/DragDropImport/DragDropImportModels.swift` | Thuần Swift (0 dependency): `ImportTriggerSource`, `DropZoneVisualState` (3 trạng thái), `ImportIntakeState` (4 trạng thái), `ImportItemKind` (`wappPackage` \| `applicationFolder`), `ImportRejectionReason`, `ImportPickOutcome`, `ImportValidationOutcome` |
| `WinNestDomain` | `Sources/WinNestDomain/DragDropImport/DragDropImportPolicy.swift`, `ForbiddenDirectoryPolicy.swift` | `classifyImportEvent` (6 mức ưu tiên: `0 mục` → `REQ-005` → `REQ-006` → `REQ-009` → `REQ-008` → `REQ-010+`), `computeDropZoneState` (`REQ-001`, `007`); `ForbiddenDirectoryPolicy` (exact-match + containment ranh giới `/` trên `realpath` `lowercased()` cho `/`, hệ thống, `/Users`, `/Volumes/<TenO>`, `$HOME`, WinNest — `W-01`) |
| `WinNestShared` | `Sources/WinNestShared/DragDropImport/DragDropImportMessages.swift` | Thông điệp tiếng Việt tĩnh theo `ImportRejectionReason` (câu chuẩn `REQ-005`, hướng dẫn sang màn hình chạy trực tiếp cho `.exe` `REQ-012`, đường tới luồng runtime `REQ-007`, 0 "Wine"/logo `wine-run-exe#REQ-011`, 0 stack trace/PII `REQ-022`, dùng chung `maskPathForLog`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/DragDropImport/DragDropImportPorts.swift` | Protocol thuần dữ liệu (0 SwiftUI/AppKit): `ImportInputValidationPort`, `FolderPackageIntakePort` (`currentStatus()` + `acceptFolder` nguyên tử), `ExternalIntakeActivityPort` (đọc `Validating`/`HandedOff` của C4), `ImportPickerPort` (0 AppKit — `W-02`); tái sử dụng `PackageIntakePort`, `SystemIntakeBlockPort`, `WappAssociationClockPort` của C4 |
| `WinNestUsecase` | `Sources/WinNestUsecase/DragDropImport/ValidateAndHandoffImportUseCase.swift` | Điều phối `REQ-010`–`020`, `NFR-01`, `NFR-03`, `W-02`: timeout 3s gắn `requestID`/`generation`, `maxInFlightBackgroundValidations = 2` + dedup, giải liên kết 8 cấp, TOCTOU đĩa (`REQ-017`/`018`), `.busy` nguyên tử từ `C3`/`D4` ánh xạ `REQ-008`, `HandedOff` → `Idle` tức thời (`REQ-020`), stub/từ chối (`REQ-019`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/DragDropImport/DragDropImportFlowController.swift` | State machine 4 trạng thái Intake + 3 trạng thái DropZone + `isPickerOpen` (`REQ-001`–`009`, `020`): hover/leave/cancel sạch, 6 mức ưu tiên, so sánh trùng NFC không I/O dùng `WappPathNormalizer` của C4 (`W-01`), giữ `Locked` sau `HandedOff` khi `C3`/`D4` bận |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/DragDropImport/LocalImportInputValidator.swift` | Triển khai `ImportInputValidationPort` trên nền tách biệt: giải ≤ 8 hop symlink/Finder Alias (`.withoutUI`, `.withoutMounting` → ổ chưa gắn trả `AC-14`), đọc chung `resourceValues`, `.wapp` `open(O_RDONLY)` không đụng xattr `com.apple.quarantine` (`REQ-016`), thư mục dùng `realpath` + `ForbiddenDirectoryPolicy` + POSIX `opendir`/`readdir` short-circuit bỏ qua `.*` (`W-02`), `revalidateBeforeHandoff` |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/DragDropImport/UnavailableFolderIntakeAdapter.swift`, `ExternalIntakeActivityAdapter.swift` | Stub `FolderPackageIntakePort` trả `isBusy = false` & `.unavailable` (`REQ-019`, `Q5`); adapter đọc trạng thái `Validating`/`HandedOff` từ `FileOpenFlowController` (C4) không sửa mã nguồn C4 |
| `WinNestInterface` | `Sources/WinNestInterface/DragDropImport/DropPayloadExtractor.swift`, `DragDropImportViewModel.swift`, `LibraryDropZoneView.swift` | `DropPayloadExtractor` đếm `NSItemProvider` (`W-03`) trích `public.file-url` (timeout thực thi 0,5s/item, quá hạn → `Rejected`); `@MainActor` ViewModel bọc mỏng `DragDropImportFlowController`; SwiftUI overlay vùng thả (`Ready`/`Hovering`/`Locked`), nút chọn thay thế, thông báo lỗi an toàn (0 "Wine"/PII) |
| `WinNestApp` | `Sources/WinNestApp/DragDropImportAssembly.swift` | Composition root + `NSOpenPanelImportPickerAdapter` (`beginSheetModal` gắn cửa sổ chính, `treatsFilePackagesAsDirectories = false`) nối chung `PackageIntakePort` với `WappFileAssociationAssembly` (C4), `UnavailableFolderIntakeAdapter` (D4) và `SystemIntakeBlockAdapter` |

---

## 4. REQ-to-Component Mapping

| REQ / NFR | Component chính | Kiểm chứng (`swift test` trừ khi ghi khác) |
| :--- | :--- | :--- |
| REQ-001, 002, NFR-02 | `DragDropImportFlowController`, `LibraryDropZoneView` | 3 trạng thái `Ready`/`Hovering` (≤ 100 ms)/`Locked` (gồm sau `HandedOff` khi `C3`/`D4` bận); rời vùng thả/Huỷ/Esc khôi phục sạch không lỗi (`AC-01`, `AC-02`) |
| REQ-003, 004, NFR-02 | `DragDropImportFlowController`, `ImportPickerPort`, `NSOpenPanelImportPickerAdapter` | Kéo thả hoặc chọn qua nút (khoá vùng thả & nút cho cả modal lẫn sheet không modal); đo phần xử lý D3 ≤ 300 ms qua port giả ở T003 (`AC-02`, `AC-03`, `AC-04`) |
| REQ-005, W-03 | `DragDropImportPolicy`, `DragDropImportFlowController`, `DropPayloadExtractor` | Đếm theo `NSItemProvider`; ≥ 2 mục (kể cả lúc bận hoặc chứa mục đang xử lý) → ưu tiên cao nhất, báo câu chuẩn (`AC-05`) |
| REQ-006, W-03 | `WappPathNormalizer` (C4), `DragDropImportPolicy`, `DropPayloadExtractor` | `0 mục` → `no-op`; non-`file://` (`https://`, text, ảnh tạm) → `Rejected` an toàn, không truy cập mạng/đĩa (`AC-06`) |
| REQ-007, 008, 020 | `DragDropImportPolicy`, `DragDropImportFlowController`, `ExternalIntakeActivityAdapter` | `WHILE` bận/chặn (`D3`/`C4`/`C3`/`D4`, hộp thoại mở, `Deleting`, `DATA-01`, runtime) giữ `Locked` & vô hiệu nút chọn (`REQ-007`); thả mục khác khi `Locked` → `Rejected` không xếp hàng (`REQ-008`, `AC-07`) |
| REQ-009, 020, W-01 | `WappPathNormalizer` (C4), `DragDropImportPolicy`, `DragDropImportFlowController` | Trùng tệp `.wapp` ở D3/C4/`C3` hoặc thư mục ở D3/`D4` → ưu tiên trước `REQ-008`, so sánh NFC không I/O, bỏ qua im lặng; giới hạn alias khác lúc `Validating` rơi về `REQ-008` (`AC-08`) |
| REQ-010, 011, NFR-03 | `ValidateAndHandoffImportUseCase`, `LocalImportInputValidator` | Alias/symlink 1..8 hop hợp lệ → giải đúng đích (`AC-09`); hỏng/vòng lặp/> 8 hop/trỏ sai loại → `Rejected` (`AC-10`) |
| REQ-012 | `DragDropImportPolicy`, `LocalImportInputValidator`, `DragDropImportMessages` | `.exe` đơn lẻ → `Rejected` kèm hướng dẫn sang màn hình chạy trực tiếp (không tự chạy); `.zip`/`.dmg`/`.txt`, gói `.app`, thư mục `.wapp`, `.wapp` 0 byte → `Rejected` (`AC-11`) |
| REQ-013, NFR-02, W-02 | `LocalImportInputValidator` | POSIX `opendir`/`readdir` short-circuit bỏ qua `.*`: thư mục rỗng / chỉ chứa `.DS_Store`, `._*` → `Rejected`; thư mục có nhiều mục con dừng ngay ở mục hợp lệ đầu tiên (`AC-04`, `AC-12`) |
| REQ-014, W-01 | `ForbiddenDirectoryPolicy`, `LocalImportInputValidator` | `realpath` + `lowercased()`: chặn `/`, hệ thống (`/var`↔`/private/var`, `/etc`↔`/private/etc`, `/Users`), `/Volumes`, `/Volumes/<TenO>`, `$HOME`, `~/Desktop\|Downloads\|Documents\|Library`, vùng WinNest (kể cả symlink); cho phép `~/Downloads/MyApp`, `~/Downloads2/MyApp`, `/Volumes/<TenO>/MyGame` (`AC-04`, `AC-13`) |
| REQ-015, NFR-01, W-02 | `ValidateAndHandoffImportUseCase`, `LocalImportInputValidator` | Không tồn tại, thiếu quyền, Finder Alias ổ chưa gắn (`.withoutMounting` → `AC-14`, không báo nhầm `AC-10`), quá 3s (`requestID` huỷ kết quả muộn, `maxInFlightBackgroundValidations = 2`, lượt 2 lúc đang treo không sinh thêm tác vụ nền) (`AC-14`) |
| REQ-016 | `LocalImportInputValidator` | Chỉ mở `O_RDONLY`, không đụng xattr; integration test xattr giả chứng minh không xoá/sửa xattr trên đĩa (Gatekeeper thật kiểm ở T007) (`AC-15`) |
| REQ-017..020 | `ValidateAndHandoffImportUseCase`, `UnavailableFolderIntakeAdapter`, `PackageIntakePort` | TOCTOU đĩa → không gọi `C3`/`D4`; `.busy` nguyên tử từ `C3`/`D4` → xử lý theo `REQ-008` (`AC-16`); stub `.unavailable`/`.declined` → báo an toàn & giữ vùng thả/nút chọn; `.accepted` → `HandedOff` → `Idle` tức thời & giữ `Locked` (`AC-17`) |
| REQ-021, 022, NFR-04 | `DragDropImportMessages`, `LibraryDropZoneView`, `LocalImportInputValidator` | 0 "Wine"/logo, 0 stack trace/PII/đường dẫn nhạy cảm; đường dẫn tiếng Việt NFD/NFC & khoảng trắng (`AC-18`) |

---

## 5. Data Flow

1. **Tương tác vùng thả, nút chọn & 6 mức ưu tiên (`REQ-001`–`009`, `W-01`, `W-03`):**
   `LibraryDropZoneView` (kéo vào/ra `Hovering` ↔ `Ready`, thả `[NSItemProvider]` qua `DropPayloadExtractor`, hoặc bấm nút chọn → `ImportPickerPort` giữ `isPickerOpen = true` / `Locked`) → `DragDropImportViewModel` → `DragDropImportFlowController`:
   - `0 mục` → `no-op` khôi phục vùng thả.
   - `> 1 mục` (đếm theo item `NSItemProvider`) → `Rejected(.multipleItems)` (`REQ-005`, không ngắt lượt đang chạy).
   - 1 mục non-`file://` qua `WappPathNormalizer` → `Rejected(.invalidURLScheme)` (`REQ-006`).
   - Kiểm tra trùng đường dẫn NFC không I/O với mục đang xử lý ở D3, `ExternalIntakeActivityPort` (C4), `PackageIntakePort.currentStatus()` (C3) hoặc `FolderPackageIntakePort.currentStatus()` (D4) → bỏ qua im lặng (`REQ-009`, **trước** `REQ-008`).
   - Nếu đang `Locked` (`REQ-007`: D3/C4/C3/D4 bận, hộp thoại mở, D5 `Deleting`, D1 `DATA-01`, runtime chưa sẵn sàng) → `Rejected` không xếp hàng (`REQ-008`).
   - Sẵn sàng → `Locked` + `Validating(normalizedInputPath)` (`REQ-003`/`004`).
2. **Xác thực bất đồng bộ, kiểm tra nông, TOCTOU & bàn giao (`REQ-010`–`020`, `NFR-01`–`04`, `W-02`):**
   `DragDropImportFlowController` → `ValidateAndHandoffImportUseCase` (`requestID` + timeout 3s + `maxInFlightBackgroundValidations = 2` + dedup) → `LocalImportInputValidator.validatePreliminary(maxLinkHops: 8)` (nền tách biệt, giải symlink/Finder Alias `.withoutUI`/`.withoutMounting`, đọc chung `resourceValues`, phân loại `.wapp` > 0 byte `O_RDONLY` không đụng quarantine vs thư mục thường qua `realpath` + `ForbiddenDirectoryPolicy` + `opendir`/`readdir` short-circuit bỏ qua `.*`) → lỗi/quá 3s → `Rejected` → `Idle`. Đạt → `revalidateBeforeHandoff` (`REQ-017`/`018`): lỗi TOCTOU → `Rejected` → `Idle`; đạt → `HandedOff` → gọi `PackageIntakePort.acceptPackage` (`C3`) hoặc `FolderPackageIntakePort.acceptFolder` (`D4`): `.accepted` → chuyển tức thời `Idle` & giữ `Locked` theo trạng thái bận của `C3`/`D4` (`REQ-020`); `.busy` nguyên tử → xử lý theo `REQ-008`; `.unavailable`/`.declined` → `Rejected` → `Idle` kèm thông báo an toàn, giữ nguyên vùng thả/nút chọn (`REQ-019`).

---

## 6. State-change classification & Shared-contract impact

| Luồng | Category | Checkpoint yêu cầu |
| :--- | :--- | :--- |
| Trạng thái vùng thả, trích xuất payload kéo thả, hộp thoại chọn, chuẩn hoá đường dẫn, giải liên kết, kiểm tra nông `opendir`/`readdir`, kiểm tra thư mục cấm (chỉ đọc `O_RDONLY`, không đụng xattr) | `none` (read-only trên đĩa; state chỉ trong RAM) | Unit + integration test đầy đủ (`REQ-001`–`022`, `AC-01`–`18`); post-code review chuẩn |
| Kiểm thử tay kéo thả & chọn tệp/thư mục thật (kèm cờ quarantine macOS) trên cửa sổ WinNest | `external / irreversible side effect` (tương tác Finder/NSOpenPanel cục bộ) | **Bắt buộc Human checkpoint trước khi chạy; chỉ dùng tệp `.wapp` & thư mục mẫu thử nghiệm an toàn** (tuyệt đối không dùng dữ liệu thật hay mã thực thi) |

- **Shared-contract impact:**
  1. **`wapp-file-association` (C4), D1, D5, `embed-wine`:** Compatible (D3 tái sử dụng trực tiếp `WappPathNormalizer`, `PackageIntakePort`, `SystemIntakeBlockPort`, `WappAssociationClockPort` và đọc trạng thái hoạt động của C4 qua adapter mà không sửa file nguồn đã khoá của C4/D1/D5/`embed-wine`). Owner đồng bộ: **Người 3 (`hyy04`)**.
  2. **`C3` (`PackageIntakePort`) & `D4` (`FolderPackageIntakePort`):** `pending decision` — `FolderPackageIntakePort` là **hợp đồng mới giữa D3 và D4** (sẽ đồng bộ khi lập SDD `D4` của `hyy04` và khi Người 2 chốt B/C1–C3); ở bản dựng trung gian, D3 dùng chung stub `UnavailablePackageIntakeAdapter` của C4 cho `.wapp` và stub `UnavailableFolderIntakeAdapter` trả `currentStatus().isBusy = false` + `.unavailable` cho thư mục, và khi `D4` thật tích hợp luôn dựa vào từ chối nguyên tử `.busy` ở lời gọi bàn giao `acceptFolder`. Owner đồng bộ phía D3: **Người 3 (`hyy04`)** qua `/sdd-sync`.

---

## 7. Xử lý các điểm từ Context & Lint (`Q6`, `W-01`..`W-03`)

| Mã | Quyết định kỹ thuật áp dụng trong PLAN | Component |
| :--- | :--- | :--- |
| Q6 / Q1–Q4 | Dùng chung `PackageIntakePort` (C3) + `ExternalIntakeActivityPort` (C4), định nghĩa `FolderPackageIntakePort` + stub `UnavailableFolderIntakeAdapter` (D4), cổng `ImportPickerPort` (`NSOpenPanel`), `DropPayloadExtractor`, tái sử dụng `WappPathNormalizer` của C4 không sửa file C4. | `DragDropImportPorts`, `DragDropImportAssembly`, `UnavailableFolderIntakeAdapter`, `DropPayloadExtractor` |
| W-01 | Tái sử dụng `WappPathNormalizer` (Unicode NFC, bỏ trailing slash) cho `REQ-009`; `ForbiddenDirectoryPolicy` tách exact-match với containment theo ranh giới `/` trên `realpath` + `lowercased()` để không chặn nhầm thư mục anh em cùng tiền tố (`~/Downloads2/MyApp`). | `ForbiddenDirectoryPolicy`, `DragDropImportFlowController` |
| W-02 | `ImportPickerPort` thuần dữ liệu (0 AppKit trong Usecase; `NSOpenPanel` đặt `treatsFilePackagesAsDirectories = false`); kiểm tra nông dùng POSIX `opendir`/`readdir` dừng ngay ở mục không ẩn đầu tiên; áp dụng `requestID`/`generation` + `maxInFlightBackgroundValidations = 2` + dedup chống tích tụ thread. | `DragDropImportPorts`, `ValidateAndHandoffImportUseCase`, `LocalImportInputValidator`, `DragDropImportAssembly` |
| W-03 | `DropPayloadExtractor` đếm số `NSItemProvider` (item) cho `REQ-005`, trích xuất `public.file-url` với timeout thực thi **0,5 giây/item** (chi tiết bổ sung chống treo UI, không đổi hành vi SPEC; quá 0,5 giây coi là không đọc được dữ liệu kéo thả và trả `Rejected` → `Idle`) để phân biệt chính xác `REQ-005` (> 1 mục) với `REQ-006` (1 mục non-`file://`). | `DropPayloadExtractor`, `LibraryDropZoneView` |

---

## 8. Consistency Map

| REQ / NFR | Component | Task dự kiến | Exact approved command | Trace / test evidence | `/sdd-sync` | Post-code review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-001, 005..009, 012, 014, 021, 022 | `DragDropImportModels`, `DragDropImportPolicy`, `ForbiddenDirectoryPolicy`, `DragDropImportMessages` | T001 (Domain + Shared) | `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift` | `WinNestDomainTests`: 6 mức ưu tiên, `ForbiddenDirectoryPolicy` (`realpath` `lowercased()`, `/Users`, `/Volumes/<TenO>`, không chặn nhầm `~/Downloads2/MyApp`), 0 "Wine"/PII, hướng dẫn `.exe` (`AC-05`, `06`, `11`, `13`, `18`) | Không | Có |
| REQ-010..020, NFR-01, 03, W-02 | `DragDropImportPorts`, `ValidateAndHandoffImportUseCase` | T002 (Ports + Fakes + Validate/Timeout 3s/TOCTOU/Handoff) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: timeout 3s + `requestID`, `maxInFlightBackgroundValidations = 2` + ca biên lượt 3, ổ chưa gắn → `AC-14`, TOCTOU đĩa & `.busy` nguyên tử từ `C3`/`D4`, `HandedOff` → `Idle` tức thời, stub `Q5` (`AC-09`–`17`) | Không | Có |
| REQ-001..009, 020, NFR-02, W-01 | `DragDropImportFlowController` | T003 (4-State Intake + 3-State DropZone + Picker Sheet Lock + Table-Driven Priority) | 3 lệnh swift | `@ears` + `WinNestUsecaseTests`: table-driven test 6 mức ưu tiên, `Ready`/`Hovering`/`Locked` (gồm sau `HandedOff` & **ca test mở/huỷ sheet `beginSheetModal` giữ `isPickerOpen`/`Locked`**), đo `NFR-02` riêng phần D3 ≤ 300 ms, chống trùng D3/C4/C3/D4, lượt 2 khi đang treo không gọi lại validator (`AC-01`–`08`, `14`) | Không | Có |
| REQ-010..016, NFR-01..04, W-01, W-02 | `LocalImportInputValidator` | T004 (Infra Validator: Symlink/Alias 8 hop, `opendir`/`readdir` Short-Circuit, `realpath` Forbidden, Quarantine) | 3 lệnh swift | `WinNestInfrastructureTests`: symlink/alias 1..8 hop, vòng lặp, > 8 hop, `.withoutMounting` → `AC-14`, thư mục rỗng/`.DS_Store`, thư mục lớn short-circuit, thư mục cấm `realpath` (`/var`↔`/private/var`, `/Users`, `/Volumes/<TenO>`, WinNest) vs cho phép con, xattr giả không đổi (Gatekeeper thật ở T007), tiếng Việt NFD/NFC (`AC-03`, `04`, `09`–`16`, `18`) | Không | Có |
| REQ-007, 019, 020 | `UnavailableFolderIntakeAdapter`, `ExternalIntakeActivityAdapter` | T005 (Infra Stub D4 + External Activity Adapter C4) | 3 lệnh swift | `WinNestInfrastructureTests`: stub D4 `isBusy = false` + `.unavailable` giữ vùng thả/nút chọn (`AC-17`); đọc trạng thái `Validating`/`HandedOff` từ C4 không sửa file C4 (`AC-07`, `08`) | Không | Có |
| REQ-001..008, 019..022, W-02, W-03 | `DropPayloadExtractor`, `DragDropImportViewModel`, `LibraryDropZoneView`, `DragDropImportAssembly` | T006 (Interface DropZone/Picker/Extractor + App Assembly) | 3 lệnh swift | Build/lint sạch + test logic `DropPayloadExtractor` đếm `NSItemProvider`, `NSOpenPanel` `treatsFilePackagesAsDirectories = false`, nối chung `PackageIntakePort` với C4, 0 AppKit trong Usecase, 0 "Wine"/PII (`AC-01`–`07`, `17`, `18`) | Có | Có |
| REQ-001..022, NFR-01..04 | Cửa sổ thư viện WinNest (macOS) | T007 (Kiểm thử tay macOS trên tệp/thư mục mẫu sau Human checkpoint) | Checklist thử tay macOS (sau Human checkpoint) | Báo cáo kiểm thử tay kéo thả & `NSOpenPanel`, đo `Hovering` ≤ 100 ms & phần D3 ≤ 300 ms, Gatekeeper/quarantine thật, va chạm kéo thả D3 + nhấp đúp C4 (`AC-01`–`18`) | Có | N/A |

---

## 9. Dependencies & Sizing Signal

- **Phụ thuộc bên ngoài feature:** (1) Merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0); (2) `embed-wine/T001` tạo khung SPM + Human duyệt lại `.sdd/architecture-profile.md`; (3) thành phần dùng chung từ `wapp-file-association` (C4: `T001` `WappPathNormalizer`, `T002` `PackageIntakePort`/`SystemIntakeBlockPort`/`WappAssociationClockPort`, `T003` `FileOpenFlowController`) và nguồn trạng thái đọc D1/D5/`embed-wine`.
- **Thứ tự nội bộ:** `T001` → `T002` → `T003` (và `T004`, `T005` song song được sau `T002`) → `T006` → `T007` (kiểm thử tay macOS chỉ dùng tệp/thư mục mẫu sau Human checkpoint).
- **Sizing signal cho `/sdd-tasks`:** Chia thành 7 task mảnh (`T001`–`T007`), mỗi task dự kiến **2,5–3,5 giờ** (`≤ 3,5 giờ`, `sequential-handoff` cho Người 3 `hyy04`); lưu ý sẵn sàng tách `T003` thành 2 task nhỏ (`T003a`/`T003b`) khi lập `TASKS.md` nếu khối lượng state machine + table-driven test + sheet lock vượt 3,5 giờ.

---

## 10. Risks & Mitigations

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| **Va chạm đồng thời giữa kéo thả (D3) và nhấp đúp `.wapp` từ Finder (C4) gây 2 phiên cài đặt chồng chéo (`DATA-01`):** | Cao | Dùng chung 1 instance `PackageIntakePort` (`C3`) giữa `WappFileAssociationAssembly` và `DragDropImportAssembly`, cộng thêm `ExternalIntakeActivityPort` đọc `Validating`/`HandedOff` của C4 và từ chối nguyên tử `.busy` tại `acceptPackage`/`acceptFolder` (có test ở T002/T003/T005). |
| **Lệch danh sách thư mục cấm (symlink `/var` → `/private/var`, phân biệt hoa/thường, hoặc chặn nhầm thư mục anh em cùng tiền tố):** | Cao | Luôn kiểm tra trên `realpath` dạng `lowercased()` sau giải liên kết; tách rõ exact-match với containment theo ranh giới dấu `/` (`W-01`), có bộ test dày cho cả ca cấm lẫn ca cho phép (`~/Downloads/MyApp`, `~/Downloads2/MyApp`, `/Volumes/USB/MyGame`) ở T001/T004. |
| **Thư mục có hàng chục nghìn tệp con hoặc ổ mạng treo làm vượt 300 ms / treo cooperative pool / tích tụ thread (`NFR-01`, `NFR-02`, `W-02`):** | Cao | Kiểm tra nông bằng POSIX `opendir`/`readdir` short-circuit (dừng ngay ở mục không ẩn đầu tiên, O(1)); chạy I/O trên nền tách biệt dùng `.withoutUI`/`.withoutMounting` (ổ chưa gắn → `AC-14`); gắn `requestID`/`generation` huỷ sau 3s + `maxInFlightBackgroundValidations = 2` + dedup + test lượt 2 lúc đang treo không sinh thêm tác vụ nền. |
| **Payload kéo thả từ trình duyệt có nhiều representation hoặc mở 2 `NSOpenPanel` chồng nhau (`W-02`, `W-03`):** | Trung bình | `DropPayloadExtractor` đếm theo số `NSItemProvider` (item) tách biệt `REQ-005` với `REQ-006`; `DragDropImportFlowController` giữ cờ `isPickerOpen` (`Locked`) cho cả modal lẫn sheet không modal tới khi hộp thoại đóng. |
| **`C3` và `D4` chưa có SDD/triển khai thật tại thời điểm kiểm chứng D3:** | Trung bình | Giữ `UnavailablePackageIntakeAdapter` (từ C4) và `UnavailableFolderIntakeAdapter` (T005) trả `.unavailable` hiển thị thông báo an toàn và giữ nguyên vùng thả/nút chọn (`Q5`); kiểm chứng toàn bộ nhánh bận/tiếp nhận thật qua port giả ở T002/T003. |

---

## 11. Questions for Human reviewer

Human (`hyy04`) đã chốt Q1–Q4 ngày 2026-12-06. Không còn câu hỏi mở chặn `PLAN.md`:

| # | Quyết định đã chốt | Đánh đổi / Ghi chú thực thi / Nơi áp dụng |
| :--- | :--- | :--- |
| Q1 | Chốt kiến trúc 2 cổng (`PackageIntakePort` dùng chung với C4/C3 + `FolderPackageIntakePort` riêng cho D4) và `ExternalIntakeActivityPort` read-only đọc `Validating`/`HandedOff` của C4. | `FolderPackageIntakePort` là **hợp đồng mới giữa D3 và D4** (đồng bộ khi lập SDD `D4` của `hyy04` và khi Người 2 chốt B/C1–C3); stub mặc định ở bản dựng trung gian trả `currentStatus().isBusy = false` + `.unavailable`, còn khi D4 thật tích hợp luôn dựa vào từ chối nguyên tử `.busy` ở `acceptFolder`. |
| Q2 | Chốt `ImportPickerPort` thuần dữ liệu (triển khai `NSOpenPanel` dạng `beginSheetModal` gắn cửa sổ chính, `treatsFilePackagesAsDirectories = false`) và `DropPayloadExtractor` đếm theo `NSItemProvider` (`W-02`, `W-03`). | Dùng sheet không chặn toàn ứng dụng nên cờ `isPickerOpen` trong `DragDropImportFlowController` giữ vùng thả `Locked` và vô hiệu nút chọn trong suốt lúc sheet mở (có ca test mở/huỷ sheet ở T003). Timeout trích xuất **0,5 giây/item** trong `DropPayloadExtractor` là chi tiết thực thi bổ sung chống treo UI (không đổi hành vi SPEC; quá 0,5s → `Rejected` → `Idle`). |
| Q3 | Chốt `ForbiddenDirectoryPolicy` khớp 100% `SPEC.md` `REQ-014` (exact-match vs containment dấu `/` trên `realpath` `lowercased()`, gồm `/`, `/Users`, `/Volumes`, `/Applications`, `/System`, `/Library`, `/usr`, `/bin`, `/sbin`, `/etc`, `/var`, `/private`, `$HOME`, `~/Library`, `~/Desktop`, `~/Documents`, `~/Downloads`, `/Volumes/<TenO>`, vùng WinNest) và kiểm tra nông POSIX `opendir`/`readdir` short-circuit. | Không chặn nhầm thư mục anh em (`~/Downloads2/MyApp`) và vẫn cho phép thư mục ứng dụng con (`~/Downloads/MyApp`, `/Volumes/<TenO>/MyGame`); `opendir`/`readdir` dừng ngay ở mục không ẩn đầu tiên (O(1) bảo đảm ≤ 300 ms) cùng `maxInFlightBackgroundValidations = 2`. |
| Q4 | Chốt tái sử dụng trực tiếp component dùng chung của C4 (`WappPathNormalizer`, `PackageIntakePort`, `SystemIntakeBlockPort`, `WappAssociationClockPort`) không sửa file C4, và khung 7 task `T001`–`T007` (sẵn sàng tách `T003` nếu vượt 3,5 giờ). | Giữ mọi task ≤ 3,5 giờ (`within-guideline`); `T007` là kiểm thử tay macOS chỉ dùng tệp `.wapp`/thư mục mẫu sau Human checkpoint. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/drag-drop-import/PLAN.md` v1.0.0 (`DRAFT`, đã ghi nhận chốt Q1–Q4 và 4 điểm chỉnh sửa kỹ thuật) cho `SPEC.md` v1.0.0 (`APPROVED & LOCKED`, 22 REQ, 4 NFR, 18 AC), `Depth: DETAILED`, `Risk posture: elevated`
- Recommendation: Người 3 (`hyy04`) phê duyệt `.sdd/features/drag-drop-import/PLAN.md` v1.0.0 bằng `/sdd-review --feature=drag-drop-import --artifact=plan --status=APPROVED ...` để mở khoá chuyển sang `/sdd-tasks --feature=drag-drop-import`.
- Evidence: `.sdd/features/drag-drop-import/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-06T23:25:17+07:00`); `.sdd/features/drag-drop-import/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-drag-drop-import.md` (`PASS & APPROVED`, `W-01`–`W-03`); chỉ đạo chốt Q1–Q4 và 4 điểm chỉnh sửa ngày 2026-12-06; `.sdd/features/wapp-file-association/PLAN.md` v1.0.0 (`APPROVED`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0 (chờ merge PR `chore/approve-agents-edit` lên v2.1.0).
- Risks and assumptions: 5 rủi ro kỹ thuật và biện pháp giảm thiểu ở mục 10 (gồm `FolderPackageIntakePort` là hợp đồng mới giữa D3 và D4 dựa vào `.busy` nguyên tử khi tích hợp thật, `NSOpenPanel` `beginSheetModal` được khoá bởi `isPickerOpen`, timeout 0,5s/item của `DropPayloadExtractor` là chi tiết thực thi chống treo UI, `ForbiddenDirectoryPolicy` khớp 100% `REQ-014`, và lưu ý tách `T003` nếu vượt 3,5 giờ); thực thi code phụ thuộc merge PR `chore/approve-agents-edit`, `embed-wine/T001` + re-approval Architecture Profile, thành phần dùng chung từ C4 và nguồn trạng thái D1/D5/`embed-wine`.
- Alternatives considered: (1) Dùng `FileManager.contentsOfDirectory` thay cho `opendir`/`readdir` — bị loại vì phải nạp toàn bộ mảng tên tệp trên thư mục lớn gây rủi ro vượt `NFR-02` ≤ 300 ms; (2) Nhân bản `PackageIntakePort` riêng cho D3 thay vì dùng chung với C4 — bị loại vì phá vỡ nguyên tắc 1 nguồn sự thật trạng thái bận giữa D3 và C4; (3) Dùng modal app-wide `runModal()` thay vì `beginSheetModal` — bị loại vì khoá toàn ứng dụng không thân thiện macOS (thay bằng `beginSheetModal` + `isPickerOpen`).
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` của `.sdd/features/drag-drop-import/PLAN.md` v1.0.0 qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet PLAN.md v1.0.0 cho drag-drop-import (D3): dong y Q1 (dung chung PackageIntakePort voi C4 + FolderPackageIntakePort cho D4 + .busy nguyen tu), Q2 (NSOpenPanel beginSheetModal + DropPayloadExtractor 0.5s chi tiet thuc thi), Q3 (tai su dung validator C4 + opendir/readdir short-circuit + ForbiddenDirectoryPolicy khop REQ-014), Q4 (tach task <=3,5 gio o TASKS)
- Reviewer: hyy04
- Reviewed at: 2026-12-06T23:34:41+07:00
- Follow-up: /sdd-tasks --feature=drag-drop-import
