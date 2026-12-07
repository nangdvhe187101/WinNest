# TASKS — drag-drop-import

# Version: 1.0.0
# Status: DRAFT
# Plan: `.sdd/features/drag-drop-import/PLAN.md` v1.0.0 APPROVED (`hyy04`, `2026-12-06T23:34:41+07:00`)
# Spec: `.sdd/features/drag-drop-import/SPEC.md` v1.0.0 APPROVED & LOCKED (`hyy04`, `2026-12-06T23:25:17+07:00`)
# Feature: drag-drop-import
# Owner: Người 3 (hyy04)
# Depth: DETAILED · Risk posture: elevated
# Ngày tạo: 2026-12-06

---

## 1. Quy ước chung

- **Exact approved verification commands** (`.sdd/architecture-profile.md` v2.0.0 mục 3.1, `APPROVED`): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. Gọi tắt là **"3 lệnh swift"**; chạy đủ cả 3 lệnh theo đúng thứ tự trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify). Không dùng bất kỳ lệnh `UNVERIFIED` nào (`XcodeGen`, `xcodebuild`).
- **Không dùng ngoại lệ khởi tạo `ENG-03`:** Theo `CONSTITUTION.md` v2.1.0 `ENG-03` (RFC-002), ngoại lệ khởi tạo chỉ áp dụng đúng một lần cho `embed-wine/T001`. Mọi task code của `drag-drop-import` đều `blockedBy` mốc `embed-wine/T001` hoàn tất, Human duyệt lại `.sdd/architecture-profile.md` và các thành phần dùng chung của `wapp-file-association` (C4).
- **Ownership & vận hành (`Project Ownership: team`, `Agent Execution: direct`):** Người 3 (`hyy04`) là Feature Owner chịu trách nhiệm trọn bộ `T001`–`T007`; 3 lệnh swift và kiểm thử tay thực hiện trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify).
- **Traceability (`ENG-01`) & quy ước mã chéo feature:** Mọi business method trong `WinNestUsecase` phải gắn `/// @ears .sdd/features/drag-drop-import/SPEC.md#REQ-XXX`; mọi tham chiếu chéo ghi đầy đủ `wine-run-exe#REQ-002`, `wine-run-exe#REQ-003`, `wine-run-exe#REQ-011`, `wine-run-exe#NFR-04`, `wapp-file-association#REQ-008`.
- **Ranh giới file & kích thước code (`ARCH-01`):** Toàn bộ file nguồn/test đặt dưới `DragDropImport/` và `DragDropImportAssembly.swift` (không chạm file nguồn đã khoá của `WappFileAssociation/`, `AppList/`, `RunStopApp/`, `DeleteApp/`, `embed-wine` hay `wine-run-exe`); `WinNestDomain`/`WinNestUsecase` tuyệt đối không import SwiftUI hay AppKit; mỗi source file ≤ 200 dòng, function/method ≤ 50 dòng (`.sdd/constraints/global.md` §3). Không thêm test target ngoài 3 test target trong profile mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`).
- **High-risk review route (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`):** `Human Final Review` bắt buộc qua `/sdd-review`; post-code review bắt buộc tại `.sdd/reviews/post-code-drag-drop-import-<delivery>.md` cho mọi delivery thay đổi `Sources/` hoặc `Tests/`; **kiểm thử tay `T007` chỉ dùng tệp `.wapp` và thư mục mẫu thử nghiệm an toàn (tuyệt đối không dùng dữ liệu thật hay mã thực thi) và bắt buộc có Human checkpoint trước khi chạy**.
- **Shared contract:** Không task code nào tự sửa `.sdd/shared_context.md`; `FolderPackageIntakePort` là hợp đồng mới giữa D3 và D4, sẽ do Người 3 (`hyy04`) đồng bộ qua `/sdd-sync` khi lập SDD D4 và khi Người 2 chốt SDD B/C1–C3.

---

## 2. Điều kiện tiên quyết trước khi chạy `/add-execute` (External Blockers)

1. Merge PR `chore/approve-agents-edit` để cập nhật `AGENTS.md` trên `main` từ v2.0.0 lên v2.1.0 (mở 5 path Swift theo A-01).
2. `embed-wine/T001` hoàn tất tạo `Package.swift`, 6 target SPM và 3 test target theo `.sdd/architecture-profile.md` mục 2.1, và Human đã duyệt lại `.sdd/architecture-profile.md` với evidence chạy thật trong repository (`ENG-03` RFC-002).
3. Thành phần dùng chung của `wapp-file-association` (C4) sẵn sàng: `T001` (`WappPathNormalizer`, `PackageIntakeStatus`, `PackageIntakeResult`, `SystemIntakeBlockStatus`), `T002` (`PackageIntakePort`, `SystemIntakeBlockPort`, `WappAssociationClockPort`), `T003` (`FileOpenFlowController`) và `T005` (`UnavailablePackageIntakeAdapter`, `SystemIntakeBlockAdapter`), cùng nguồn trạng thái đọc của D1 (`app-list`), D5 (`delete-app`) và `embed-wine`.
4. `.sdd/features/drag-drop-import/TASKS.md` này đạt `Human Final Review: APPROVED`.

---

## 3. Tasks

### T001 — Domain Models, Luật ưu tiên `DragDropImportPolicy`, `ForbiddenDirectoryPolicy` & Thông điệp an toàn `DragDropImportMessages`
- Intent reference: Intent Packet WHAT/DoD; `SPEC.md` mục 3, 5; `REQ-001`, `REQ-005`–`REQ-009`, `REQ-012`, `REQ-014`, `REQ-021`, `REQ-022`; `PLAN.md` Q3, `W-01`.
- Input and expected outcome: Khung SPM + `wapp-file-association/T001` sẵn sàng → tạo `DragDropImportModels.swift` thuần Swift 0 dependency (`ImportTriggerSource`, `DropZoneVisualState` 3 trạng thái, `ImportIntakeState` 4 trạng thái, `ImportItemKind`, `ImportRejectionReason`, `ImportPickOutcome`, `ImportValidationOutcome`), `DragDropImportPolicy.swift` (`classifyImportEvent` theo đúng 6 mức ưu tiên `0 mục` → `REQ-005` → `REQ-006` → `REQ-009` → `REQ-008` → `REQ-010+`, `computeDropZoneState` `REQ-001`/`007`), `ForbiddenDirectoryPolicy.swift` khớp 100% `SPEC.md` `REQ-014` trên đường dẫn `realpath` `lowercased()` (bỏ trailing slash trừ `/`: exact-match `/`, `/System`, `/Library`, `/Applications`, `/usr`, `/bin`, `/sbin`, `/etc`/`/private/etc`, `/var`/`/private/var`, `/private`, `/Users`, `/Volumes`, mọi gốc ổ ngoài cấp trực tiếp `/Volumes/<TenO>`, `$HOME`, `~/Library`, `~/Desktop`, `~/Documents`, `~/Downloads`; containment theo ranh giới dấu `/` cho vùng lưu trữ nội bộ WinNest theo `W-01` để không chặn nhầm thư mục anh em cùng tiền tố như `~/Downloads2/MyApp` và vẫn cho phép `~/Downloads/MyApp`, `/Volumes/<TenO>/MyGame`) và `DragDropImportMessages.swift` (câu chuẩn `"Mỗi lần chỉ nhập một tệp .wapp hoặc một thư mục ứng dụng"`, hướng dẫn sang màn hình chạy trực tiếp cho `.exe` đơn lẻ `REQ-012`, đường tới luồng runtime `REQ-007`, 0 "Wine"/logo `wine-run-exe#REQ-011`, 0 stack trace/PII `REQ-022`, dùng chung `maskPathForLog`). Unit test đạt `AC-05`, `AC-06`, `AC-11`, `AC-13`, `AC-18`.
- Layer and file boundary: `Sources/WinNestDomain/DragDropImport/DragDropImportModels.swift`, `Sources/WinNestDomain/DragDropImport/DragDropImportPolicy.swift`, `Sources/WinNestDomain/DragDropImport/ForbiddenDirectoryPolicy.swift`, `Sources/WinNestShared/DragDropImport/DragDropImportMessages.swift`, `Tests/WinNestDomainTests/DragDropImport/DragDropImportPolicyTests.swift`, `Tests/WinNestDomainTests/DragDropImport/ForbiddenDirectoryPolicyTests.swift`, `Tests/WinNestDomainTests/DragDropImport/DragDropImportMessagesTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: điều kiện mục 2 (`embed-wine/T001` + re-approval Architecture Profile + `wapp-file-association/T001`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`).
- Scope category: none (pure domain rules, forbidden-path policy & static messages).
- Human checkpoint: required; xác nhận đủ 100% danh sách thư mục cấm `REQ-014` (gồm không chặn nhầm `~/Downloads2/MyApp`), hướng dẫn `.exe` và 0 "Wine"/PII trong post-code review.
- Shared contract and sync-back: tái sử dụng `PackageIntakeStatus`/`PackageIntakeResult` của C4 (không sửa file C4); `/sdd-trace` N/A (Domain/Shared).
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required (thay đổi `Sources/`, `Tests/`).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T002 — Ports thuần dữ liệu (`ARCH-01`), Fake Ports và `ValidateAndHandoffImportUseCase`
- Intent reference: `REQ-010`–`REQ-020`, `NFR-01`, `NFR-03`; `PLAN.md` mục 2, 3, 5, Q1, `W-02`.
- Input and expected outcome: Tạo `DragDropImportPorts.swift` thuần dữ liệu (0 SwiftUI/AppKit: `ImportInputValidationPort`, hợp đồng mới `FolderPackageIntakePort` giữa D3 và D4 gồm `currentStatus()` và `acceptFolder(resolvedCanonicalPath:)` tự từ chối nguyên tử `.busy` chống TOCTOU, `ExternalIntakeActivityPort` read-only đọc `Validating`/`HandedOff` của C4, `ImportPickerPort` trả `ImportPickOutcome`; tái sử dụng `PackageIntakePort`, `SystemIntakeBlockPort`, `WappAssociationClockPort` của C4), `ValidateAndHandoffImportUseCase.swift` gắn `/// @ears` (timeout **3 giây** gắn `requestID`/`generation` huỷ kết quả về muộn không bàn giao trễ `W-02`; đặt hằng số `maxInFlightBackgroundValidations = 2` ngay trong `ValidateAndHandoffImportUseCase` với quy tắc tối đa 2 tác vụ xác thực nền đồng thời — khi đang có 2 tác vụ nền thì lượt thứ 3 bị từ chối ngay, không sinh thêm tác vụ nền — kết hợp dedup theo đường dẫn; gọi `validatePreliminary(..., maxLinkHops: 8)`, `revalidateBeforeHandoff` chống TOCTOU `REQ-017`/`018`, bàn giao `.wapp` sang `PackageIntakePort` (C3) hoặc thư mục sang `FolderPackageIntakePort` (D4), xử lý `.busy` nguyên tử từ `C3`/`D4` theo `REQ-008` — ghi chú `.busy(activeResolvedPath:)` là chi tiết thực thi bám `PLAN.md` Q1 để chống TOCTOU không đổi hành vi SPEC, `HandedOff` → `Idle` tức thời khi `.accepted` `REQ-020`, và `.unavailable`/`.declined` theo `REQ-019`), bộ port giả `DragDropImportFakes.swift` và unit test đạt `AC-09`, `AC-10`, `AC-11`, `AC-12`, `AC-13`, `AC-14` (**gồm ca lỗi ổ chưa gắn `.withoutMounting` ánh xạ `AC-14` không báo nhầm `AC-10`, ca timeout 3s huỷ bàn giao muộn và ca biên giới hạn nền: khi đang có 2 tác vụ nền thì lượt thứ 3 bị từ chối ngay, không sinh thêm tác vụ nền**), `AC-15` (phần usecase), `AC-16` (TOCTOU đĩa & `.busy` nguyên tử từ `C3`/`D4` kể cả khi `D4` tiền kiểm `isBusy = false`), `AC-17`.
- Layer and file boundary: `Sources/WinNestUsecase/DragDropImport/DragDropImportPorts.swift`, `Sources/WinNestUsecase/DragDropImport/ValidateAndHandoffImportUseCase.swift`, `Tests/WinNestUsecaseTests/DragDropImport/DragDropImportFakes.swift`, `Tests/WinNestUsecaseTests/DragDropImport/ValidateAndHandoffImportUseCaseTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T001, `wapp-file-association/T002`.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (usecase orchestration over pure ports).
- Human checkpoint: required; xác nhận hợp đồng `FolderPackageIntakePort`, chống TOCTOU nguyên tử `.busy`, `requestID` huỷ sau 3s và test biên `maxInFlightBackgroundValidations = 2` trong post-code review.
- Shared contract and sync-back: định nghĩa `FolderPackageIntakePort` (`pending decision` hợp đồng mới D3–D4, chưa mutate `.sdd/shared_context.md`); `/sdd-trace --feature=drag-drop-import --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003 — `DragDropImportFlowController` (4-State Intake, 3-State DropZone, Sheet Lock & Table-Driven 6-Level Priority)
- Intent reference: `REQ-001`–`REQ-009`, `REQ-020`, `NFR-02`, `W-01`; `PLAN.md` mục 2, 5, 8, Q2.
- Input and expected outcome: Tạo `DragDropImportFlowController.swift` gắn `/// @ears` (đặt trong `WinNestUsecase` để unit-test 100% không cần `WinNestInterfaceTests`): quản lý 4 trạng thái `ImportIntakeState` + 3 trạng thái `DropZoneVisualState` (`Ready`/`Hovering`/`Locked`) + cờ `isPickerOpen` (giữ `Locked` và vô hiệu nút chọn trong suốt lúc sheet `beginSheetModal` mở theo `REQ-004`/`007`), xử lý `onHoverChanged` / rời vùng thả / Huỷ sheet (`REQ-002`), tái sử dụng `WappPathNormalizer` (Unicode NFC không I/O của C4) thực thi đúng 6 mức ưu tiên (`0 mục` → `REQ-005` → `REQ-006` → `REQ-009` trùng mục đang xử lý ở D3/C4/C3/D4 → `REQ-008` thả khi `Locked` → `REQ-010+`), duy trì `Locked` ngay sau `HandedOff` cho tới khi `C3`/`D4` hoàn tất (`REQ-020`). Unit test đạt `AC-01`, `AC-02` (**gồm ca test mở và huỷ sheet `beginSheetModal` giữ `isPickerOpen`/`Locked` rồi khôi phục sạch về `Ready` không lỗi**), `AC-03` & `AC-04` (**chỉ đo `NFR-02` ≤ 300 ms cho phần xử lý D3 qua port giả, không tính giải nén/tạo gói bên trong `C3`/`D4`; số đo thực tế thực hiện ở T007**), `AC-05`, `AC-06`, `AC-07`, `AC-08` (chống trùng D3/C4/C3/D4; giới hạn alias khác lúc `Validating` rơi về `REQ-008`), **bắt buộc dùng test dạng bảng (`@Test(arguments:)` table-driven test — mỗi tổ hợp trạng thái & đầu vào của 6 mức ưu tiên là một dòng rõ ràng)**, và **ca test lượt thứ 2 đến lúc lượt đầu đang treo ở `Validating` bị từ chối theo `REQ-008`, không sinh thêm lời gọi validator nền (`AC-14`)**.
- Layer and file boundary: `Sources/WinNestUsecase/DragDropImport/DragDropImportFlowController.swift`, `Tests/WinNestUsecaseTests/DragDropImport/DragDropImportFlowControllerTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (in-memory state machine).
- Human checkpoint: required; xác nhận table-driven test 6 mức ưu tiên, ca test mở/huỷ sheet `isPickerOpen`, duy trì `Locked` sau `HandedOff` và không sinh thêm tác vụ nền trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=drag-drop-import --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T004 — Infrastructure `LocalImportInputValidator` (Symlink/Alias 8 hop, `opendir`/`readdir` Short-Circuit, `realpath` Forbidden & Quarantine)
- Intent reference: `REQ-010`–`REQ-016`, `NFR-01`–`NFR-04`, `W-01`, `W-02`; `PLAN.md` mục 2, 3, 4, 8, Q3.
- Input and expected outcome: Tạo `LocalImportInputValidator.swift` chạy I/O trên hàng đợi nền tách biệt: giải tối đa **8 cấp** POSIX symlink (`lstat`/`readlink`) & Finder Alias (`URL(resolvingAliasFileAt:options:[.withoutUI, .withoutMounting])` — lỗi ổ chưa gắn ánh xạ `.itemUnavailableOrPermissionDenied` `AC-14`, không báo nhầm `AC-10`), đọc chung một nguồn `URL.resourceValues(forKeys: [.isRegularFileKey, .isDirectoryKey, .isPackageKey, .fileSizeKey])`, xác thực `.wapp` (`open(O_RDONLY)` rồi đóng ngay, tuyệt đối không gọi API xoá/sửa xattr `com.apple.quarantine` theo `REQ-016`), xác thực thư mục bằng `realpath` + `ForbiddenDirectoryPolicy` (`REQ-014`) + kiểm tra nông **POSIX `opendir`/`readdir` dừng ngay khi gặp mục đầu tiên khác `.`, `..` và không bắt đầu bằng `.`** (`O(1)` short-circuit, `REQ-013`, `W-02`), và `revalidateBeforeHandoff` chống TOCTOU (`REQ-017`/`018`). Integration test trên thư mục tạm đạt `AC-03`, `AC-04`, `AC-09`, `AC-10`, `AC-11` (`.exe`, `.zip`/`.dmg`, gói `.app`, thư mục `.wapp`, `.wapp` 0 byte), `AC-12` (thư mục rỗng, chỉ chứa `.DS_Store`/`._*`, thư mục lớn short-circuit), `AC-13` (thư mục cấm `realpath` gồm `/var`↔`/private/var`, `/etc`↔`/private/etc`, `/Users`, `/Volumes/<TenO>`, WinNest, symlink trỏ vào cấm vs cho phép thư mục con), `AC-14` (`.withoutMounting` ổ chưa gắn, không tồn tại, thiếu quyền `chmod` bỏ qua hoặc giả lập khi `geteuid() == 0`), `AC-15` (**xattr giả trên đĩa chỉ chứng minh D3 không xoá hay chỉnh sửa xattr sau bàn giao/từ chối; hành vi Gatekeeper thật kiểm chứng ở T007**), `AC-16` (TOCTOU đĩa), `AC-18` (tiếng Việt NFD/NFC & khoảng trắng).
- Layer and file boundary: `Sources/WinNestInfrastructure/DragDropImport/LocalImportInputValidator.swift`, `Tests/WinNestInfrastructureTests/DragDropImport/LocalImportInputValidatorTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation (`URL`, `FileManager`), Darwin/POSIX (`lstat`, `readlink`, `realpath`, `open(O_RDONLY)`, `opendir`/`readdir`), Swift Testing; 3 lệnh swift.
- Scope category: none (read-only local validation).
- Human checkpoint: required; xác nhận integration test `opendir`/`readdir` short-circuit, `realpath` forbidden, `.withoutMounting` → `AC-14`, xattr không đổi và TOCTOU trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff (không trùng file boundary với T003, T005); direct; exclusive boundary trên.

### T005 — Infrastructure Stub `UnavailableFolderIntakeAdapter` (D4) & `ExternalIntakeActivityAdapter` (C4)
- Intent reference: `REQ-007`, `REQ-008`, `REQ-009`, `REQ-019`, `REQ-020`; `PLAN.md` Q1, mục 3, 6, 8.
- Input and expected outcome: Tạo `UnavailableFolderIntakeAdapter.swift` (stub mặc định cho hợp đồng mới `FolderPackageIntakePort` ở bản dựng trung gian trước khi D4 triển khai: `currentStatus()` trả `isBusy = false`, `acceptFolder` trả `.unavailable` → D3 chuyển `Rejected` → `Idle` kèm thông báo an toàn và giữ nguyên vùng thả/nút chọn theo `Q5`) và `ExternalIntakeActivityAdapter.swift` (đọc trạng thái `Validating`/`HandedOff` và đường dẫn đang xử lý từ `FileOpenFlowController` của C4 mà không sửa file nguồn C4). Unit/integration test trong `WinNestInfrastructureTests` đạt `AC-07`, `AC-08` (đồng bộ trạng thái bận/trùng với C4) và `AC-17` (stub D4 `.unavailable` giữ vùng thả/nút chọn).
- Layer and file boundary: `Sources/WinNestInfrastructure/DragDropImport/UnavailableFolderIntakeAdapter.swift`, `Sources/WinNestInfrastructure/DragDropImport/ExternalIntakeActivityAdapter.swift`, `Tests/WinNestInfrastructureTests/DragDropImport/DragDropImportAdaptersTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002, `wapp-file-association/T003` (`FileOpenFlowController`).
- Estimated effort: 2,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation, Swift Testing; 3 lệnh swift.
- Scope category: none (read-only status adapter & safe stub).
- Human checkpoint: required; xác nhận không chạm file nguồn C4 và hành vi stub `.unavailable` giữ vùng thả/nút chọn trong post-code review.
- Shared contract and sync-back: `FolderPackageIntakePort` giữ `pending decision` chờ SDD D4; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff (không trùng file boundary với T003, T004); direct; exclusive boundary trên.

### T006a — Interface `DropPayloadExtractor` (`NSItemProvider` + Timeout 0,5s) & `DragDropImportViewModel`
- Intent reference: `REQ-001`–`REQ-009`, `REQ-019`–`REQ-022`, `W-03`; `PLAN.md` Q2, mục 2, 3, 7.
- Input and expected outcome: Tạo `DropPayloadExtractor.swift` (đếm theo số lượng `NSItemProvider` cho `REQ-005` `W-03` — không đếm số representation trong cùng 1 item, trích xuất `public.file-url` với timeout thực thi **0,5 giây/item** chống treo UI không đổi hành vi SPEC, quá 0,5 giây coi là không đọc được dữ liệu kéo thả và trả lỗi ánh xạ `Rejected` → `Idle`) và `DragDropImportViewModel.swift` (`@MainActor` Observable bọc mỏng `DragDropImportFlowController`, xuất `DropZoneVisualState`, cờ vô hiệu nút chọn, `ImportBannerNotice` kèm hành động tới luồng chuẩn bị runtime khi `.runtimeNotReady`, tuyệt đối không truy cập filesystem hay AppKit trực tiếp). Biên dịch và lint sạch bằng 3 lệnh swift.
- Layer and file boundary: `Sources/WinNestInterface/DragDropImport/DropPayloadExtractor.swift`, `Sources/WinNestInterface/DragDropImport/DragDropImportViewModel.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T003.
- Estimated effort: 2,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI/Observation, Foundation (`NSItemProvider`); 3 lệnh swift.
- Scope category: none (UI payload extraction & thin view model).
- Human checkpoint: required; xác nhận đếm theo `NSItemProvider`, timeout 0,5s/item và 0 AppKit trong Usecase ở post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=drag-drop-import --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T006b — SwiftUI `LibraryDropZoneView` & `DragDropImportAssembly` (`NSOpenPanel` `beginSheetModal`)
- Intent reference: `REQ-001`–`REQ-008`, `REQ-019`–`REQ-022`, `W-02`; `PLAN.md` Q1, Q2, Q4, mục 3.
- Input and expected outcome: Tạo `LibraryDropZoneView.swift` (SwiftUI vùng kéo thả `.onDrop` gắn `DropPayloadExtractor`, hiển thị 3 trạng thái trực quan `Ready`/`Hovering`/`Locked` kèm lý do khoá & đường dẫn tới luồng chuẩn bị runtime, **vùng thả và nút chọn tệp/thư mục thay thế được khoá chủ động bằng trạng thái `Locked` / cờ `isPickerOpen` từ `DragDropImportFlowController` mà không dựa vào tính chất modal của `beginSheetModal`**, thông báo lỗi/hướng dẫn `.exe` an toàn từ `DragDropImportMessages`, tuyệt đối 0 chữ "Wine"/logo và 0 stack trace/PII theo `REQ-021`/`022`) và `DragDropImportAssembly.swift` (composition root trong `WinNestApp` triển khai `NSOpenPanelImportPickerAdapter` dùng `beginSheetModal` gắn cửa sổ chính với `canChooseFiles = true`, `canChooseDirectories = true`, `allowsMultipleSelection = false`, `treatsFilePackagesAsDirectories = false`; nối chung **cùng instance `PackageIntakePort`** với `WappFileAssociationAssembly` (C4), nối `ExternalIntakeActivityAdapter`, `UnavailableFolderIntakeAdapter` và `SystemIntakeBlockAdapter` mà không sửa file nguồn C4/D1/D5). Biên dịch và lint sạch bằng 3 lệnh swift.
- Layer and file boundary: `Sources/WinNestInterface/DragDropImport/LibraryDropZoneView.swift`, `Sources/WinNestApp/DragDropImportAssembly.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T004, T005, T006a, `wapp-file-association/T005` (`UnavailablePackageIntakeAdapter`, `SystemIntakeBlockAdapter`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI, AppKit (chỉ trong `WinNestApp` cho `NSOpenPanel`); 3 lệnh swift.
- Scope category: none (UI presentation & composition root wiring).
- Human checkpoint: required; xác nhận `NSOpenPanel` `beginSheetModal` + `treatsFilePackagesAsDirectories = false`, nối chung `PackageIntakePort` với C4 và 0 "Wine"/PII trong post-code review.
- Shared contract and sync-back: chạy `/sdd-trace --feature=drag-drop-import` và `/sdd-sync --feature=drag-drop-import` sau T006b.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T007 — Kiểm thử tay trên macOS (Chỉ tệp/thư mục mẫu thử nghiệm, Human Checkpoint bắt buộc)
- Intent reference: `AC-01`–`AC-18`, `NFR-01` (timeout 3s thực tế), `NFR-02` (đo thực tế `Hovering` ≤ 100 ms & phần xử lý D3 ≤ 300 ms), `NFR-04` (đường dẫn tiếng Việt/khoảng trắng), `REQ-016` (hành vi Gatekeeper thật & `com.apple.quarantine` trên đĩa giữ nguyên vẹn), `REQ-021`, `REQ-022`.
- Input and expected outcome: **Chỉ dùng tệp `.wapp` mẫu và thư mục ứng dụng mẫu thử nghiệm an toàn (tệp ZIP mẫu đặt đuôi `.wapp`/`.Wapp`/`.WAPP`, thư mục mẫu không rỗng, thư mục rỗng chỉ chứa `.DS_Store`, symlink/Finder Alias thử nghiệm, tệp `.exe` rỗng mẫu, tệp `.wapp` mẫu gắn `com.apple.quarantine`) — tuyệt đối không dùng dữ liệu thật của người dùng hay mã thực thi thật.** Sau khi nhận Human checkpoint cho phép rõ ràng, chạy checklist trực quan trên macOS kiểm chứng toàn bộ `AC-01`–`AC-18`: kéo vào/ra `Ready`↔`Hovering` (≤ 100 ms), `NSOpenPanel` `beginSheetModal` (mở khoá vùng thả/nút chọn, Huỷ/Esc khôi phục sạch), thả ≥ 2 mục & link web từ trình duyệt, thả `.exe` đơn lẻ thấy hướng dẫn sang màn hình chạy trực tiếp, thả thư mục rỗng/cấm (`$HOME`, `~/Downloads`, `/Volumes/<TenO>`), đo `NFR-02` phần xử lý D3 ≤ 300 ms, kiểm `xattr -l` xác nhận `com.apple.quarantine` giữ nguyên vẹn và hành vi Gatekeeper thật, kiểm va chạm đồng thời kéo thả D3 + nhấp đúp C4, đường dẫn tiếng Việt/khoảng trắng, 0 "Wine"/logo/PII. Ghi kết quả và số đo vào `.sdd/reviews/manual-test-drag-drop-import-<ngày>.md` để Human duyệt.
- Layer and file boundary: `.sdd/reviews/manual-test-drag-drop-import-<ngày>.md` (không sửa source code).
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T006b.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: N/A (kiểm thử tay trên tệp/thư mục mẫu với Human checkpoint bắt buộc; automated tests đã chạy đủ ở T001–T006b bằng 3 lệnh swift).
- Scope category: external / irreversible side effect (tương tác Finder / `NSOpenPanel` cục bộ).
- Human checkpoint: required; **bắt buộc Human cho phép rõ ràng trước khi bắt đầu T007** và duyệt báo cáo sau khi chạy.
- Shared contract and sync-back: `/sdd-sync --feature=drag-drop-import` sau T007; đồng bộ `FolderPackageIntakePort` khi lập SDD D4 và đồng bộ `PackageIntakePort` khi Người 2 chốt B/C1–C3.
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`).
- Post-code review: N/A (không đổi source code; post-code review của T001–T006b lập riêng tại `.sdd/reviews/post-code-drag-drop-import-<delivery>.md`).
- Execution readiness: single-owned; Human.

---

## 4. Thứ tự phụ thuộc và ước lượng

```text
[External: Merge PR chore/approve-agents-edit (AGENTS.md v2.1.0) + embed-wine/T001 + Re-approve Architecture Profile + core C4 & trạng thái đọc D1/D5/embed-wine]
  └→ T001 (Domain + Shared: Models, Policy, ForbiddenDirectoryPolicy, Messages)
       └→ T002 (Ports thuần dữ liệu + Fakes + ValidateAndHandoffImportUseCase)
            ├─→ T003 (DragDropImportFlowController: Intake + DropZone + Sheet Lock) → T006a (DropPayloadExtractor + ViewModel) ──┐
            ├─→ T004 (LocalImportInputValidator: 8-hop, opendir/readdir, realpath, xattr) ────────────────────────────────────────┼→ T006b (LibraryDropZoneView + Assembly) → T007 (Manual macOS Test)
            └─→ T005 (Stub D4 UnavailableFolderIntakeAdapter + ExternalIntakeActivityAdapter C4) ────────────────────────────────┘
```

| Nhóm | Task | Ước lượng |
| :--- | :--- | :--- |
| Domain & Shared | T001 (3) | 3 giờ |
| Usecase (Ports, Validate/TOCTOU/Timeout, FlowController) | T002 (3,5), T003 (3,5) | 7 giờ |
| Infrastructure (Validator, Stub D4 & Activity Adapter C4) | T004 (3,5), T005 (2,5) | 6 giờ |
| Interface & App Assembly (đã tách `T006a`/`T006b`) | T006a (2,5), T006b (3) | 5,5 giờ |
| Manual macOS test (chỉ tệp/thư mục mẫu thử nghiệm) | T007 (3) | 3 giờ |
| **Tổng 8 task** | **Tất cả ≤ 3,5 giờ (`within-guideline`)** | **24,5 giờ** |

*(Ước lượng là sizing signal chưa tính thời gian review; không có task nào vượt 3,5 giờ và không cần sizing exception. Toàn bộ task code `T001`–`T006b` dùng `sequential-handoff` nhất quán với D5/D2/C4 cho 1 người phụ trách `hyy04` ở chế độ `direct`, riêng các nhánh `T003`/`T004`/`T005` vẫn giữ ranh giới file hoàn toàn không trùng nhau.)*

### Bảng ánh xạ `AC-01`–`AC-18` → Task (18/18 AC)

| AC | Task kiểm chứng | AC | Task kiểm chứng | AC | Task kiểm chứng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AC-01 | T003, T006b, T007 | AC-07 | T003, T005, T006b, T007 | AC-13 | T001, T002, T004, T007 |
| AC-02 | T003 *(sheet lock)*, T006b, T007 | AC-08 | T003, T005, T007 | AC-14 | T002, T003, T004, T007 |
| AC-03 | T003 *(phần D3)*, T004, T007 | AC-09 | T002, T004, T007 | AC-15 | T002, T004 *(xattr giả)*, T007 *(Gatekeeper thật)* |
| AC-04 | T003 *(phần D3)*, T004, T007 | AC-10 | T002, T004, T007 | AC-16 | T002, T004, T007 |
| AC-05 | T001, T003, T006a, T007 | AC-11 | T001, T002, T004, T007 | AC-17 | T002, T005, T006b, T007 |
| AC-06 | T001, T003, T006a, T007 | AC-12 | T002, T004, T007 | AC-18 | T001, T004, T006b, T007 |

---

## 5. Rủi ro giao hàng

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| `embed-wine/T001`, merge PR `chore/approve-agents-edit` hoặc lõi `wapp-file-association` (C4) chậm hoàn tất | Cao | Đóng băng sẵn trọn bộ `CONTEXT`, `SPEC`, `PLAN`, `TASKS` của D3; chuẩn bị trước bộ tệp `.wapp` và thư mục mẫu cho T007 trong lúc chờ. |
| `C3` và `D4` chưa có SDD/triển khai thật tại thời điểm D3 chạy thử | Cao | Dùng chung `UnavailablePackageIntakeAdapter` (C4) và ship `UnavailableFolderIntakeAdapter` (T005) có test `AC-17` giữ nguyên vùng thả/nút chọn; toàn bộ nhánh bận/TOCTOU `.busy`/tiếp nhận thật kiểm chứng 100% qua port giả ở T002/T003; đồng bộ qua `/sdd-sync` khi lập SDD D4 và khi Người 2 chốt B/C1–C3. |
| Rủi ro va chạm giao diện kéo thả thực tế (`NSItemProvider`, `NSOpenPanel` `beginSheetModal`, Gatekeeper) trên macOS | Trung bình | T006a tách gọn `DropPayloadExtractor` (đếm `NSItemProvider`, timeout 0,5s/item); T003 kiểm chặt `isPickerOpen` khi mở/huỷ sheet; T007 kiểm chứng toàn bộ tương tác thật trên macOS bằng tệp/thư mục mẫu sau Human checkpoint. |
| Phụ thuộc máy macOS có Swift 6 để chạy 3 lệnh swift và test POSIX `opendir`/`readdir`/`realpath` (`ENG-03`) | Cao | Chỉ đánh dấu hoàn tất task khi có kết quả chạy thật 3 lệnh swift trên macOS (hoặc CI macOS đã verify). |

---

## Current Handoff State

Chưa có Execution Record hoặc Action Record. `/add-execute` ghi tại đây sau khi `TASKS.md` được `APPROVED` và các điều kiện mục 2 hoàn tất.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/drag-drop-import/TASKS.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`) — 8 task atomic (`T001`, `T002`, `T003`, `T004`, `T005`, `T006a`, `T006b`, `T007`), tổng ước lượng 24,5 giờ, mọi task đều ≤ 3,5 giờ (`within-guideline`), phủ đủ 18/18 AC
- Recommendation: Người 3 (`hyy04`) xem xét và duyệt `.sdd/features/drag-drop-import/TASKS.md` v1.0.0 bằng `/sdd-review --feature=drag-drop-import --artifact=tasks --status=APPROVED ...`; sau đó hoàn tất chuỗi kiểm định `/sdd-audit --feature=drag-drop-import`, `/sdd-trace --feature=drag-drop-import --diff`, `/sdd-sync --feature=drag-drop-import` và `/git-validate --scope=commit --feature=drag-drop-import`. Chỉ chạy `/add-execute --feature=drag-drop-import --task=T001` sau khi `TASKS.md` đạt `APPROVED` **và** các điều kiện mục 2 hoàn tất.
- Evidence: `.sdd/features/drag-drop-import/PLAN.md` v1.0.0 (`APPROVED`, `hyy04`, `2026-12-06T23:34:41+07:00`); `.sdd/features/drag-drop-import/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-06T23:25:17+07:00`); `.sdd/features/drag-drop-import/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-drag-drop-import.md` (`PASS & APPROVED`, `W-01`–`W-03`); `.sdd/features/wapp-file-association/{PLAN,TASKS}.md` v1.0.0 (`APPROVED`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`, `nang`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`).
- Risks and assumptions: Toàn bộ task code `T001`–`T006b` đang bị chặn bởi merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), `embed-wine/T001`, re-approval Architecture Profile và thành phần dùng chung C4/D1/D5/`embed-wine` (không áp ngoại lệ `ENG-03` và không dùng lệnh `UNVERIFIED`); đã tách `T006a`/`T006b` để mọi task ≤ 3,5 giờ; T002 đặt hằng số `maxInFlightBackgroundValidations = 2` trong `ValidateAndHandoffImportUseCase` + test biên lượt 3; T003 dùng table-driven test 6 mức ưu tiên + ca mở/huỷ sheet `beginSheetModal` + đo `NFR-02` riêng phần D3; T004 kiểm `opendir`/`readdir` short-circuit, `realpath` forbidden khớp 100% `REQ-014` và xattr giả (Gatekeeper thật ở T007); T007 chỉ dùng tệp/thư mục mẫu sau Human checkpoint; chưa mutate `.sdd/shared_context.md`.
- Alternatives considered: (1) Gộp `T006a`+`T006b` — bị loại vì gộp `DropPayloadExtractor` + ViewModel + View + `NSOpenPanel` Assembly vượt ngưỡng 3,5–4 giờ; (2) Tạo `WinNestInterfaceTests` — bị loại vì ngoài 3 test target trong Architecture Profile mục 2.1, thay bằng đặt `DragDropImportFlowController` trong `WinNestUsecase` (T003); (3) Sửa trực tiếp file nguồn C4/D1/D5 — bị loại để bảo toàn artifact đã khoá.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/drag-drop-import/TASKS.md` v1.0.0 qua `/sdd-review` (lưu ý: phê duyệt `TASKS.md` chưa cấp execution grant; `/add-execute` chỉ chạy sau khi các điều kiện mục 2 hoàn tất).

## Human Final Review

- Status: APPROVED
- Decision: Duyet TASKS.md v1.0.0 cho drag-drop-import (D3): 8 task atomic T001-T007 (moi task <= 3,5 gio within-guideline, sequential-handoff), phu du 18/18 AC; da dong bo dien dat maxInFlightBackgroundValidations=2 o T002, khoa chu dong bang isPickerOpen o T006b va giu dung rang buoc thu tay T007 chi dung tep/thu muc mau sau Human checkpoint
- Reviewer: hyy04
- Reviewed at: 2026-12-06T23:41:27+07:00
- Follow-up: /sdd-audit --feature=drag-drop-import
