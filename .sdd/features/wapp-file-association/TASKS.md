# TASKS — wapp-file-association

# Version: 1.0.0
# Status: DRAFT
# Plan: `.sdd/features/wapp-file-association/PLAN.md` v1.0.0 APPROVED (`hyy04`, `2026-12-06T22:36:08+07:00`)
# Spec: `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 APPROVED & LOCKED (`hyy04`, `2026-12-06T22:25:27+07:00`)
# Feature: wapp-file-association
# Owner: Người 3 (hyy04)
# Depth: DETAILED · Risk posture: elevated
# Ngày tạo: 2026-12-06

---

## 1. Quy ước chung

- **Exact approved verification commands** (`.sdd/architecture-profile.md` v2.0.0 mục 3.1, `APPROVED`): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. Gọi tắt là **"3 lệnh swift"**; chạy đủ cả 3 lệnh theo đúng thứ tự trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify).
- **Không dùng lệnh `UNVERIFIED` & không dùng ngoại lệ khởi tạo `ENG-03`:** Theo `CONSTITUTION.md` v2.1.0 `ENG-03` (RFC-002), ngoại lệ khởi tạo chỉ áp dụng đúng một lần cho `embed-wine/T001`. Mọi task code của `wapp-file-association` đều `blockedBy` mốc `embed-wine/T001` hoàn tất và Human duyệt lại `.sdd/architecture-profile.md`; riêng `T007` (`project.yml`) và `T008` (kiểm thử gói `.app`) chỉ dùng lệnh XcodeGen/build sau khi các lệnh đó được duyệt thành exact approved command trong profile mới.
- **Ownership & vận hành (`Project Ownership: team`, `Agent Execution: direct`):** Người 3 (`hyy04`) là Feature Owner chịu trách nhiệm trọn bộ `T001`–`T008`; 3 lệnh swift và kiểm thử tay thực hiện trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify).
- **Traceability (`ENG-01`) & quy ước `W-03`:** Mọi business method trong `WinNestUsecase` phải gắn `/// @ears .sdd/features/wapp-file-association/SPEC.md#REQ-XXX`; mọi tham chiếu sang `wine-run-exe` phải ghi đầy đủ `wine-run-exe#REQ-002`, `wine-run-exe#REQ-003`, `wine-run-exe#REQ-011`, `wine-run-exe#NFR-04` để không nhầm với mã nội bộ của C4.
- **Ranh giới file & kích thước code (`ARCH-01`):** Toàn bộ file nguồn/test đặt dưới `WappFileAssociation/` và `WappFileAssociationAssembly.swift` (không chạm file nguồn D1, D2, D5, `embed-wine` hay `wine-run-exe`; riêng `project.yml` chỉ sửa phần `info.properties` ở `T007`); `WinNestDomain`/`WinNestUsecase` tuyệt đối không import SwiftUI hay AppKit; mỗi source file ≤ 200 dòng, function/method ≤ 50 dòng (`.sdd/constraints/global.md` §3). Không thêm test target ngoài 3 test target trong profile mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`).
- **High-risk review route (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`):** `Human Final Review` bắt buộc qua `/sdd-review`; post-code review bắt buộc tại `.sdd/reviews/post-code-wapp-file-association-<delivery>.md` cho mọi delivery thay đổi `Sources/`, `Tests/` hoặc `project.yml`; **kiểm thử tay `T008` chỉ dùng tệp `.wapp` mẫu thử nghiệm an toàn (tuyệt đối không dùng tệp chứa mã thực thi/dữ liệu người dùng) và bắt buộc có Human checkpoint trước khi chạy**.
- **Shared contract:** Không task code nào tự sửa `.sdd/shared_context.md`; đồng bộ `Q4 APPROVED ASSUMPTION` và hợp đồng `PackageIntakePort` khi Người 2 chốt SDD C1–C3 do Người 3 (`hyy04`) thực hiện qua `/sdd-sync`.

---

## 2. Điều kiện tiên quyết trước khi chạy `/add-execute` (External Blockers)

1. Merge PR `chore/approve-agents-edit` để cập nhật `AGENTS.md` trên `main` từ v2.0.0 lên v2.1.0 (mở 5 path Swift theo A-01).
2. `embed-wine/T001` hoàn tất tạo `Package.swift`, 6 target SPM, 3 test target và `project.yml` theo `.sdd/architecture-profile.md` mục 2.1, và Human đã duyệt lại `.sdd/architecture-profile.md` với evidence chạy thật trong repository (`ENG-03` RFC-002).
3. Nguồn trạng thái đọc từ các feature phụ thuộc sẵn sàng cho `T005`/`T006`: D1 (`app-list` trạng thái `DATA-01`), D5 (`delete-app` trạng thái `Deleting`) và `embed-wine` (`StartupCheckUseCase` / `wine-run-exe#REQ-003`).
4. `.sdd/features/wapp-file-association/TASKS.md` này đạt `Human Final Review: APPROVED`.

---

## 3. Tasks

### T001 — Domain Models, Luật ưu tiên `WappFileAssociationPolicy`, Thông điệp an toàn & `WappPathNormalizer`
- Intent reference: Intent Packet WHAT/DoD; `SPEC.md` mục 3, 5; `REQ-001`, `REQ-004`, `REQ-005`, `REQ-006`, `REQ-007`, `REQ-008`, `REQ-011`, `REQ-018`, `REQ-019`, `NFR-04`; `PLAN.md` Q1, `W-01`, `W-03`.
- Input and expected outcome: Khung SPM sẵn sàng → tạo `WappFileAssociationModels.swift` thuần Swift 0 dependency (`FileOpenLaunchMode`, `FileOpenIntakeState` 4 trạng thái, `WappRejectionReason`, `PackageIntakeStatus`, `SystemIntakeBlockStatus`, `FileValidationOutcome`, `PackageIntakeResult` gồm `.accepted`/`.busy(activeResolvedPath:)`/`.unavailable`/`.declined` — trong đó `.busy(activeResolvedPath:)` là chi tiết thực thi bám theo `PLAN.md` v1.0.0 mục 2, 3, 5, Q3 để chống TOCTOU, không thay đổi hành vi đã khoá của `SPEC.md`, `WappDocumentTypeSpec`), `WappFileAssociationPolicy.swift` (`isSupportedExtension` cho `.wapp`/`.Wapp`/`.WAPP`, `classifyIncomingEvent` theo đúng thứ tự ưu tiên `0 URL no-op` → `REQ-004` → `REQ-005` → `REQ-003`/`006` → `REQ-008` → `REQ-007` → `REQ-002`, `validateDocumentRegistrationSpec` kiểm `!isPackageBundle`, kế thừa `public.zip-archive`, 0 "Wine"), `WappFileAssociationMessages.swift` (thông điệp tiếng Việt tĩnh theo `WappRejectionReason`, câu chuẩn `"Mỗi lần chỉ mở một tệp .wapp"`, gợi ý tới luồng runtime khi `.runtimeNotReady`, 0 "Wine"/logo `wine-run-exe#REQ-011`, 0 stack trace/PII, `maskPathForLog`) và `WappPathNormalizer.swift` (parse `file://` không I/O, từ chối non-`file://`, giải mã UTF-8/khoảng trắng và chuẩn hoá đường dẫn + Unicode NFC `precomposedStringWithCanonicalMapping` theo `W-01`). Unit test đạt `AC-01` (phần spec domain), `AC-02` (3 biến thể đuôi), `AC-04`, `AC-05`, `AC-15`, `AC-16` (phần chuẩn hoá NFD/NFC).
- Layer and file boundary: `Sources/WinNestDomain/WappFileAssociation/WappFileAssociationModels.swift`, `Sources/WinNestDomain/WappFileAssociation/WappFileAssociationPolicy.swift`, `Sources/WinNestShared/WappFileAssociation/WappFileAssociationMessages.swift`, `Sources/WinNestShared/WappFileAssociation/WappPathNormalizer.swift`, `Tests/WinNestDomainTests/WappFileAssociation/WappFileAssociationPolicyTests.swift`, `Tests/WinNestDomainTests/WappFileAssociation/WappFileAssociationMessagesTests.swift`, `Tests/WinNestDomainTests/WappFileAssociation/WappPathNormalizerTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: điều kiện mục 2 (merge PR `chore/approve-agents-edit`, `embed-wine/T001` + re-approval Architecture Profile).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Foundation (chỉ trong `WinNestShared`), Swift Testing; 3 lệnh swift (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`).
- Scope category: none (pure domain rules, normalizer & static messages).
- Human checkpoint: required; xác nhận thứ tự ưu tiên `REQ-004` → `REQ-008` → `REQ-007`, chuẩn hoá Unicode NFC không I/O và 0 "Wine"/PII trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A (Domain/Shared).
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required (thay đổi `Sources/`, `Tests/`).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T002 — Ports thuần dữ liệu (`ARCH-01`), Fake Ports và `ValidateAndHandoffWappUseCase`
- Intent reference: `REQ-009`–`REQ-017`, `NFR-01`, `NFR-03`; `PLAN.md` mục 2, 3, 5, Q3, `W-02`.
- Input and expected outcome: Tạo `WappFileAssociationPorts.swift` thuần dữ liệu (0 SwiftUI/AppKit: `WappFileValidationPort`, `PackageIntakePort` gồm `currentStatus()` và `acceptPackage(resolvedCanonicalPath:)` tự kiểm tra nguyên tử trả `.busy`/`.declined` khi C3/D3 vừa bận, `SystemIntakeBlockPort`, `WindowActivationPort`, `WappAssociationClockPort`), `ValidateAndHandoffWappUseCase.swift` gắn `/// @ears` (timeout **3 giây** gắn `requestID`/`generation` huỷ sạch kết quả về muộn không bàn giao trễ `W-02`; đặt hằng số `maxInFlightBackgroundValidations = 2` ngay trong `ValidateAndHandoffWappUseCase` với cơ sở = 1 tác vụ nền cũ đang treo chưa thoát khỏi kernel + tối đa 1 lượt thử mới sau khi timeout 3s đã đưa trạng thái về `Idle`, kết hợp dedup theo đường dẫn để chống tích tụ thread nền; gọi `validatePreliminary(..., maxLinkHops: 8)`, gọi `revalidateBeforeHandoff` chống TOCTOU, chuyển khoảnh khắc `HandedOff` → `Idle` tức thời khi `.accepted`, ánh xạ `.busy` nguyên tử từ `acceptPackage` sang `REQ-007`, và `.unavailable`/`.declined` sang `REQ-016`), bộ port giả `WappFileAssociationFakes.swift` và unit test đạt `AC-06` (phần `.busy` nguyên tử chống TOCTOU giữa `currentStatus()` và `acceptPackage`), `AC-08`, `AC-09`, `AC-10`, `AC-11` (**gồm ca test riêng cho lỗi ổ đĩa chưa gắn `.withoutMounting` ánh xạ `AC-11` không báo nhầm `AC-09`, ca timeout 3s huỷ kết quả muộn và ca test biên giới hạn nền: khi đã có 2 tác vụ nền đang treo thì lượt thứ 3 bị từ chối ngay, không sinh thêm tác vụ nền**), `AC-12` (phần usecase), `AC-13`, `AC-14`.
- Layer and file boundary: `Sources/WinNestUsecase/WappFileAssociation/WappFileAssociationPorts.swift`, `Sources/WinNestUsecase/WappFileAssociation/ValidateAndHandoffWappUseCase.swift`, `Tests/WinNestUsecaseTests/WappFileAssociation/WappFileAssociationFakes.swift`, `Tests/WinNestUsecaseTests/WappFileAssociation/ValidateAndHandoffWappUseCaseTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T001.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (usecase orchestration over pure ports).
- Human checkpoint: required; xác nhận chống TOCTOU tại `acceptPackage`, `requestID` huỷ bàn giao muộn sau 3s và giới hạn tác vụ nền ≤ 2 trong post-code review.
- Shared contract and sync-back: định nghĩa `PackageIntakePort` (`pending decision` với C3/D3, chưa mutate `.sdd/shared_context.md`); `/sdd-trace --feature=wapp-file-association --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003 — `FileOpenFlowController` (4-State Machine, `ColdLaunchBuffer` & Ưu tiên/Chống trùng)
- Intent reference: `REQ-002`–`REQ-008`, `REQ-017`, `NFR-02`, `W-01`; `PLAN.md` mục 2, 5, 8.
- Input and expected outcome: Tạo `FileOpenFlowController.swift` gắn `/// @ears` (đặt trong `WinNestUsecase` để unit-test 100% không cần `WinNestInterfaceTests`): quản lý 4 trạng thái (`Idle`, `Validating`, `HandedOff` chuyển tức thời về `Idle`, `Rejected`) + `ColdLaunchBuffer` giữ tối đa 1 sự kiện đơn `file://` tới khi `markStartupCompleted()`, thực thi chính xác thứ tự 7 mức ưu tiên `0 URL no-op` → `REQ-004` (> 1 URL trong 1 sự kiện kể cả cold launch hoặc đang xử lý tệp trùng) → `REQ-005` (non-`file://`) → `REQ-003`/`REQ-006` (cold launch: 2 sự kiện riêng rẽ giữ sự kiện 1, từ chối sự kiện 2) → `REQ-008` (trùng đúng 1 tệp đang xử lý ở `Validating`, khoảnh khắc `HandedOff`, hoặc `C3`/`D3` báo bận qua `currentStatus()` sau khi `HandedOff` đã về `Idle`, so sánh NFC không phát sinh I/O chặn; ghi nhận giới hạn alias khác khi `Validating` rơi an toàn về `REQ-007`) → `REQ-007` (bận/chặn `Deleting`/`DATA-01`/runtime/C3 bận tệp khác) → `REQ-002` (warm launch). Unit test đạt `AC-02` (**chỉ đo `NFR-02` ≤ 300 ms cho phần xử lý của C4 qua port giả, không tính giải nén/UI của `C3`/`D3`; số đo thực tế gói `.app` thực hiện ở T008**), `AC-03` (phần C4 ≤ 500 ms sau khởi tạo + `REQ-006`), `AC-04`, `AC-05`, `AC-06`, `AC-07`, **bắt buộc dùng test dạng bảng (table-driven / Swift Testing `@Test(arguments:)` parameterized test — mỗi tổ hợp trạng thái & đầu vào của 7 mức ưu tiên `0 URL` → `REQ-004` → `REQ-005` → `cold launch` → `REQ-008` → `REQ-007` → `REQ-002` là một dòng rõ ràng để reviewer kiểm chứng trọn vẹn thứ tự)**, và **ca test riêng: lượt thứ hai đến trong khi lượt đầu đang treo ở `Validating` bị từ chối theo `REQ-007` và không sinh thêm lời gọi validator nền (`AC-11`)**.
- Layer and file boundary: `Sources/WinNestUsecase/WappFileAssociation/FileOpenFlowController.swift`, `Tests/WinNestUsecaseTests/WappFileAssociation/FileOpenFlowControllerTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (in-memory state machine).
- Human checkpoint: required; xác nhận phân biệt `REQ-004` vs `REQ-006`, ưu tiên `REQ-008` trước `REQ-007` và ca test không sinh thêm tác vụ nền trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=wapp-file-association --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T004 — Infrastructure `LocalWappFileValidator` (Symlink/Finder Alias 8 hop, Shared `resourceValues`, Quarantine & TOCTOU)
- Intent reference: `REQ-009`–`REQ-015`, `NFR-01`, `NFR-03`, `NFR-04`, `W-02`; `PLAN.md` mục 2, 3, 4, 8, 10.
- Input and expected outcome: Tạo `LocalWappFileValidator.swift` chạy I/O trên hàng đợi nền tách biệt: giải từng hop tối đa **8 cấp** kèm `Set<String>` phát hiện vòng lặp cho cả POSIX symlink (`lstat`/`readlink`) và macOS Finder Alias (`URL(resolvingAliasFileAt:options:[.withoutUI, .withoutMounting])` — khi `.withoutMounting` lỗi do ổ đĩa chưa gắn thì trả `.fileUnavailableOrPermissionDenied` `AC-11`, không báo nhầm liên kết hỏng `AC-09`), đọc **chung một nguồn** `URL.resourceValues(forKeys: [.isRegularFileKey, .isDirectoryKey, .isPackageKey, .fileSizeKey])` kiểm regular file / `!isDirectory` / `!isPackage` / `> 0 byte`, kiểm đọc bằng `open(O_RDONLY)` rồi đóng ngay (tuyệt đối không gọi API xoá/sửa xattr theo `REQ-013`), kiểm đuôi `.wapp` không phân biệt hoa/thường và `revalidateBeforeHandoff` chống TOCTOU (`REQ-014`/`015`). Integration test trên thư mục tạm đạt `AC-08` (1..8 hop), `AC-09` (hỏng/vòng lặp/> 8 hop/trỏ thư mục hoặc sai đuôi), `AC-10` (sai đuôi `.exe`/`.zip`/`.txt`, thư mục/gói giả danh `.wapp`, 0 byte), `AC-11` (**gồm ca test riêng cho Finder Alias ổ chưa gắn `.withoutMounting`**, không tồn tại, thiếu quyền `chmod` bỏ qua hoặc giả lập khi `geteuid() == 0`), `AC-12` (**integration test gắn xattr giả chỉ chứng minh C4 không xoá hay chỉnh sửa xattr trên đĩa sau bàn giao/từ chối; hành vi Gatekeeper thật của macOS kiểm chứng ở T008**), `AC-13` (TOCTOU xoá/tráo thành thư mục), `AC-16` (đường dẫn tiếng Việt NFD/NFC & khoảng trắng).
- Layer and file boundary: `Sources/WinNestInfrastructure/WappFileAssociation/LocalWappFileValidator.swift`, `Tests/WinNestInfrastructureTests/WappFileAssociation/LocalWappFileValidatorTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation (`URL`, `FileManager`), Darwin/POSIX (`lstat`, `readlink`, `open(O_RDONLY)`), Swift Testing; 3 lệnh swift.
- Scope category: none (read-only local file validation).
- Human checkpoint: required; xác nhận integration test vòng lặp 8 hop, `.withoutMounting` → `AC-11`, shared `resourceValues`, xattr không đổi và TOCTOU trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff (không trùng file boundary với T003, T005); direct; exclusive boundary trên.

### T005 — Infrastructure Stub `UnavailablePackageIntakeAdapter`, `SystemIntakeBlockAdapter` & `WappInfoPlistDeclaration`
- Intent reference: `REQ-001`, `REQ-007`, `REQ-016`, `REQ-018`; `PLAN.md` Q1, Q3, mục 3, 8.
- Input and expected outcome: Tạo `UnavailablePackageIntakeAdapter.swift` (stub mặc định cho `PackageIntakePort` khi C3/D3 chưa có SDD: `currentStatus()` trả `isBusy = false`, `acceptPackage` trả `.unavailable` → C4 chuyển `Rejected` → `Idle` kèm thông báo an toàn theo `REQ-016`), `SystemIntakeBlockAdapter.swift` (nối đọc trạng thái `DATA-01` từ D1, `Deleting` từ D5 và sẵn sàng runtime từ `embed-wine` / `wine-run-exe#REQ-003` qua closure/protocol đọc mà không sửa file nguồn D1/D5/`embed-wine`) và `WappInfoPlistDeclaration.swift` (xuất cấu trúc `UTExportedTypeDeclarations` + `CFBundleDocumentTypes` từ `WappDocumentTypeSpec`: `com.winnest.wapp`, `UTTypeConformsTo: ["public.zip-archive", "public.data"]`, không có `com.apple.package`, không có icon riêng, `CFBundleTypeRole: "Viewer"`, `LSHandlerRank: "Owner"`, 0 "Wine"). Unit/integration test trong `WinNestInfrastructureTests` đạt `AC-01` (cấu trúc plist), `AC-06` (đọc trạng thái bận/chặn D1/D5/runtime), `AC-14` (stub `.unavailable`), `AC-15` (0 "Wine" trong nhãn tài liệu).
- Layer and file boundary: `Sources/WinNestInfrastructure/WappFileAssociation/UnavailablePackageIntakeAdapter.swift`, `Sources/WinNestInfrastructure/WappFileAssociation/SystemIntakeBlockAdapter.swift`, `Sources/WinNestInfrastructure/WappFileAssociation/WappInfoPlistDeclaration.swift`, `Tests/WinNestInfrastructureTests/WappFileAssociation/WappAssociationAdaptersTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002, nguồn trạng thái đọc của D1 (`app-list`), D5 (`delete-app`) và `embed-wine` (`StartupCheckUseCase`).
- Estimated effort: 2,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation, Swift Testing; 3 lệnh swift.
- Scope category: none (read-only status adapter, safe stub & plist schema builder).
- Human checkpoint: required; xác nhận cấu trúc `WappInfoPlistDeclaration`, stub `.unavailable` và không chạm file nguồn D1/D5/`embed-wine` trong post-code review.
- Shared contract and sync-back: tương thích read-only D1/D5/`embed-wine`; `PackageIntakePort` giữ `pending decision` tới khi Người 2 chốt C3/D3; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff (không trùng file boundary với T003, T004); direct; exclusive boundary trên.

### T006 — Interface (`FileOpenIntakeViewModel`, `FileOpenNoticeView`) & `WappFileAssociationAssembly` (`NSApplicationDelegateAdaptor`)
- Intent reference: `REQ-002`–`REQ-008`, `REQ-016`, `REQ-018`, `REQ-019`; `PLAN.md` Q2, mục 2, 3, 5.
- Input and expected outcome: Tạo `FileOpenIntakeViewModel.swift` (`@MainActor` Observable bọc mỏng `FileOpenFlowController`, xuất `WappBannerNotice` gồm tiêu đề/nội dung an toàn và hành động tới luồng chuẩn bị runtime khi `.runtimeNotReady`, tuyệt đối không truy cập filesystem hay AppKit trực tiếp), `FileOpenNoticeView.swift` (SwiftUI banner/alert hiển thị thông báo từ chối an toàn từ `WappFileAssociationMessages`, nút đóng và nút đi tới màn hình chuẩn bị môi trường chạy, 0 "Wine"/logo/stack trace/PII), và `WappFileAssociationAssembly.swift` (composition root trong `WinNestApp` nối `FileOpenFlowController`, `LocalWappFileValidator`, `SystemIntakeBlockAdapter`, `UnavailablePackageIntakeAdapter`, `NSApplication.shared.activate` cho `WindowActivationPort`, và `@NSApplicationDelegateAdaptor` triển khai `application(_:open urls: [URL])` nhận nguyên batch `[URL]` từ LaunchServices cho cả cold/warm launch theo Q2; 0 AppKit trong Domain/Usecase). Biên dịch và lint sạch bằng 3 lệnh swift.
- Layer and file boundary: `Sources/WinNestInterface/WappFileAssociation/FileOpenIntakeViewModel.swift`, `Sources/WinNestInterface/WappFileAssociation/FileOpenNoticeView.swift`, `Sources/WinNestApp/WappFileAssociationAssembly.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T003, T004, T005.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI, AppKit (chỉ trong `WinNestApp`); 3 lệnh swift.
- Scope category: none (UI presentation & composition root event wiring).
- Human checkpoint: required; xác nhận `application(_:open:)` nhận nguyên batch `[URL]`, không rò AppKit sang Usecase và 0 "Wine"/PII trong post-code review.
- Shared contract and sync-back: chạy `/sdd-trace --feature=wapp-file-association --diff` sau T006.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T007 — Cập nhật khai báo `.wapp` trong `project.yml` (sau `embed-wine/T001` & re-approval Architecture Profile)
- Intent reference: `REQ-001`, `REQ-018`; `PLAN.md` Q1, Q4, mục 6, 8.
- Input and expected outcome: Sau khi `embed-wine/T001` tạo `project.yml` và Human đã duyệt lại `.sdd/architecture-profile.md` (mở khoá exact command cho XcodeGen/build), cập nhật phần `info.properties` của target `WinNest` trong `project.yml` khớp 1-1 với `WappInfoPlistDeclaration`: `UTExportedTypeDeclarations` (`UTTypeIdentifier` đối chiếu khớp Bundle ID thực tế của `project.yml` — mặc định `com.winnest.wapp`, `UTTypeDescription: WinNest Application Package`, `UTTypeConformsTo: [public.zip-archive, public.data]`, `UTTypeTagSpecification: { public.filename-extension: [wapp] }`, không có `com.apple.package`, không khai báo icon riêng) và `CFBundleDocumentTypes` (`CFBundleTypeName: WinNest Application Package`, `CFBundleTypeRole: Viewer`, `LSHandlerRank: Owner`, `LSItemContentTypes: [<UTTypeIdentifier>]`), đảm bảo 0 "Wine". **Nếu Bundle ID thực tế trong `project.yml` (sau `embed-wine/T001`) không bắt đầu bằng `com.winnest`, cập nhật đồng bộ cả `WappDocumentTypeSpec` (T001) và unit test tương ứng ở T001/T005 rồi chạy lại đủ 3 lệnh swift.** Sinh và kiểm tra `Info.plist` trong gói `.app` bằng exact command đã được duyệt lại trong Architecture Profile mới.
- Layer and file boundary: `project.yml` (chỉ khóa `info.properties` của target `WinNest`; không sửa target/dependency khác; chỉ mở rộng sang `Sources/WinNestDomain/WappFileAssociation/WappFileAssociationModels.swift` và test tương ứng ở T001/T005 nếu cần đồng bộ prefix `UTTypeIdentifier` khi Bundle ID thực tế không bắt đầu bằng `com.winnest`).
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T005, T006, `embed-wine/T001` tạo `project.yml` + Human duyệt lại `.sdd/architecture-profile.md` với exact command XcodeGen/build.
- Estimated effort: 2 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift + exact approved command cho XcodeGen/build từ `.sdd/architecture-profile.md` phiên bản sau khi Human duyệt lại (tuyệt đối không chạy lệnh `UNVERIFIED` trước khi profile được duyệt lại).
- Scope category: permission / security / runtime configuration (đăng ký định dạng `.wapp` với macOS LaunchServices).
- Human checkpoint: required; xác nhận khớp Bundle ID, đánh đổi `LSHandlerRank: Owner` (Q1), không có `com.apple.package` và 0 "Wine" trong post-code review.
- Shared contract and sync-back: chạy `/sdd-trace --feature=wapp-file-association` và `/sdd-sync --feature=wapp-file-association` sau T007.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`).
- Post-code review: required (thay đổi `project.yml` cấu hình runtime/bundle).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T008 — Kiểm thử tay trên gói `.app` macOS (Chỉ tệp `.wapp` mẫu thử nghiệm, Human Checkpoint bắt buộc)
- Intent reference: `AC-01`–`AC-16`, `NFR-01` (timeout 3s thực tế), `NFR-02` (đo thực tế phần xử lý C4 ≤ 300 ms warm / ≤ 500 ms cold), `NFR-04` (đường dẫn tiếng Việt/khoảng trắng), `REQ-013` (hành vi Gatekeeper thật & giữ nguyên cờ `com.apple.quarantine` trên đĩa), `REQ-018`, `REQ-019`.
- Input and expected outcome: **Chỉ dùng tệp `.wapp` mẫu thử nghiệm an toàn (tệp ZIP mẫu rỗng/văn bản đặt đuôi `.wapp`, `.Wapp`, `.WAPP`, symlink/Finder Alias thử nghiệm, thư mục giả danh `.wapp`, tệp 0 byte và tệp `.wapp` mẫu gắn cờ `com.apple.quarantine`) — tuyệt đối không dùng tệp chứa mã thực thi hay dữ liệu thật của người dùng.** Sau khi nhận Human checkpoint cho phép rõ ràng, chạy checklist trực quan trên gói `.app` macOS: Finder nhận diện loại tài liệu/biểu tượng mặc định WinNest và xuất hiện "Open With WinNest" (`AC-01`), warm launch & cold launch (đo `NFR-02` riêng phần xử lý C4, `AC-02`/`03`), chọn ≥ 2 tệp trong Finder mở cùng lúc (`AC-04`), nhấp đúp trùng (`AC-07`), alias/symlink & ổ chưa gắn (`AC-08`/`09`/`11`), hành vi Gatekeeper thật & kiểm tra `xattr -l` xác nhận cờ `com.apple.quarantine` trên đĩa giữ nguyên vẹn (`AC-12`), thông báo stub an toàn không "Wine"/PII (`AC-14`/`15`), đường dẫn tiếng Việt có dấu (`AC-16`). Ghi kết quả và số đo vào `.sdd/reviews/manual-test-wapp-file-association-<ngày>.md` để Human duyệt.
- Layer and file boundary: `.sdd/reviews/manual-test-wapp-file-association-<ngày>.md` (không sửa source code).
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T007.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: N/A (kiểm thử tay trên gói `.app` với tệp `.wapp` mẫu và Human checkpoint bắt buộc; automated tests đã chạy đủ ở T001–T006 bằng 3 lệnh swift).
- Scope category: external / irreversible side effect (đăng ký & tương tác macOS LaunchServices cục bộ).
- Human checkpoint: required; **bắt buộc Human cho phép rõ ràng trước khi bắt đầu T008** và duyệt báo cáo sau khi chạy.
- Shared contract and sync-back: `/sdd-sync --feature=wapp-file-association` sau T008; đồng bộ lại `Q4` và `PackageIntakePort` khi Người 2 chốt C1–C3.
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`).
- Post-code review: N/A (không đổi source code; post-code review của T001–T007 lập riêng tại `.sdd/reviews/post-code-wapp-file-association-<delivery>.md`).
- Execution readiness: single-owned; Human.

---

## 4. Thứ tự phụ thuộc và ước lượng

```text
[External: Merge PR chore/approve-agents-edit (AGENTS.md v2.1.0) + embed-wine/T001 + Re-approve Architecture Profile + trạng thái đọc D1/D5/embed-wine]
  └→ T001 (Domain + Shared: Models, Policy, Messages, PathNormalizer)
       └→ T002 (Ports thuần dữ liệu + Fakes + ValidateAndHandoffWappUseCase)
            ├─→ T003 (FileOpenFlowController: 4-State Machine + ColdLaunchBuffer) ───────┐
            ├─→ T004 (LocalWappFileValidator: Symlink/Alias 8 hop, xattr, TOCTOU) ───────┼→ T006 (ViewModel/View + Assembly NSApplicationDelegateAdaptor)
            └─→ T005 (Stub C3/D3 + SystemIntakeBlockAdapter + WappInfoPlistDeclaration) ─┘        │
                                                                                                  ▼
                                                                             T007 (project.yml UTI/DocumentTypes sau embed-wine/T001)
                                                                                                  │
                                                                                                  ▼
                                                                             T008 (Manual macOS Test trên tệp .wapp mẫu)
```

| Nhóm | Task | Ước lượng |
| :--- | :--- | :--- |
| Domain & Shared | T001 (3) | 3 giờ |
| Usecase (Ports, Validate/TOCTOU/Timeout, 4-State Controller) | T002 (3,5), T003 (3,5) | 7 giờ |
| Infrastructure (Validator, Stub/Block Adapter & Info.plist Spec) | T004 (3,5), T005 (2,5) | 6 giờ |
| Interface & App Assembly (`NSApplicationDelegateAdaptor`) | T006 (3) | 3 giờ |
| Bundle Config (`project.yml`) & Manual macOS Test | T007 (2), T008 (3) | 5 giờ |
| **Tổng 8 task** | **Tất cả ≤ 3,5 giờ (`within-guideline`)** | **24 giờ** |

*(Ước lượng là sizing signal chưa tính thời gian review; không có task nào vượt 3,5 giờ và không cần sizing exception. Toàn bộ task code `T001`–`T007` dùng `sequential-handoff` nhất quán với D5/D2 cho 1 người phụ trách `hyy04` ở chế độ `direct`, riêng các nhánh `T003`/`T004`/`T005` vẫn giữ ranh giới file hoàn toàn không trùng nhau.)*

### Bảng ánh xạ `AC-01`–`AC-16` → Task (16/16 AC)

| AC | Task kiểm chứng | AC | Task kiểm chứng | AC | Task kiểm chứng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AC-01 | T001, T005, T007, T008 | AC-07 | T003, T006, T008 | AC-13 | T002, T004, T008 |
| AC-02 | T001, T003 *(đo phần C4)*, T006, T008 *(đo gói `.app`)* | AC-08 | T002, T004, T008 | AC-14 | T002, T005, T006, T008 |
| AC-03 | T003, T006, T008 | AC-09 | T002, T004, T008 | AC-15 | T001, T005, T006, T007, T008 |
| AC-04 | T001, T003, T006, T008 | AC-10 | T002, T004, T008 | AC-16 | T001, T004, T008 |
| AC-05 | T001, T003, T006, T008 | AC-11 | T002, T003, T004, T008 | | |
| AC-06 | T002 *(TOCTOU `.busy`)*, T003, T005, T006, T008 | AC-12 | T002, T004 *(xattr giả)*, T008 *(Gatekeeper thật)* | | |

---

## 5. Rủi ro giao hàng

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| `embed-wine/T001` (SPM + `project.yml` + re-approval Architecture Profile) hoặc merge PR `chore/approve-agents-edit` chậm hoàn tất | Cao | Đóng băng sẵn trọn bộ `CONTEXT`, `SPEC`, `PLAN`, `TASKS` của C4; chuẩn bị sẵn kịch bản & bộ tệp `.wapp` mẫu cho T008 trong lúc chờ. |
| `C3`/`D3` chưa có SDD hoặc Người 2 đổi định dạng C1/C2 sang bundle sau này | Cao | T005 ship `UnavailablePackageIntakeAdapter` an toàn kèm test `AC-14`; mọi nhánh bận/TOCTOU/tiếp nhận thật kiểm chứng 100% qua port giả ở T002/T003; đồng bộ qua `/sdd-sync` (và `/sdd-update` nếu đổi `Q4`). |
| Sai lệch hành vi Gatekeeper thật / Finder Alias ổ chưa gắn giữa unit test và máy Mac thật | Trung bình | T004 kiểm chặt `.withoutMounting` → `AC-11`, shared `resourceValues`, xattr không đổi; T008 kiểm chứng trực tiếp gói `.app`, LaunchServices, Gatekeeper và đo lại `NFR-02` trên máy Mac thật sau Human checkpoint. |
| Phụ thuộc máy macOS có Swift 6 & XcodeGen để chạy 3 lệnh swift và sinh gói `.app` (`ENG-03`) | Cao | Chỉ đánh dấu hoàn tất task khi có kết quả chạy thật 3 lệnh swift trên macOS (hoặc CI macOS đã verify) và chỉ chạy T007 sau khi lệnh XcodeGen/build được duyệt lại trong Architecture Profile. |

---

## Current Handoff State

Chưa có Execution Record hoặc Action Record. `/add-execute` ghi tại đây sau khi `TASKS.md` được `APPROVED` và các điều kiện mục 2 hoàn tất.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/wapp-file-association/TASKS.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`) — 8 task atomic (`T001`–`T008`), tổng ước lượng 24 giờ, mọi task đều ≤ 3,5 giờ (`within-guideline`), phủ đủ 16/16 AC
- Recommendation: Người 3 (`hyy04`) xem xét và duyệt `.sdd/features/wapp-file-association/TASKS.md` v1.0.0 bằng `/sdd-review --feature=wapp-file-association --artifact=tasks --status=APPROVED ...`; sau đó hoàn tất chuỗi kiểm định `/sdd-audit --feature=wapp-file-association`, `/sdd-trace --feature=wapp-file-association --diff`, `/sdd-sync --feature=wapp-file-association` và `/git-validate --scope=commit --feature=wapp-file-association`. Chỉ chạy `/add-execute --feature=wapp-file-association --task=T001` sau khi `TASKS.md` đạt `APPROVED` **và** các điều kiện mục 2 hoàn tất.
- Evidence: `.sdd/features/wapp-file-association/PLAN.md` v1.0.0 (`APPROVED`, `hyy04`, `2026-12-06T22:36:08+07:00`); `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-06T22:25:27+07:00`); `.sdd/features/wapp-file-association/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-wapp-file-association.md` (`PASS & APPROVED`, `W-01`–`W-03`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`, `nang`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`).
- Risks and assumptions: Toàn bộ task code `T001`–`T007` đang bị chặn bởi merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), `embed-wine/T001`, re-approval Architecture Profile và nguồn trạng thái đọc từ D1/D5/`embed-wine` (không áp ngoại lệ `ENG-03` và không dùng lệnh `UNVERIFIED` cho C4); T002/T003 kiểm chặt chống TOCTOU `.busy` tại `acceptPackage`, không sinh thêm tác vụ nền khi đang `Validating` và giới hạn nền ≤ 2; T004 kiểm `.withoutMounting` → `AC-11`, shared `resourceValues` và xattr giả (Gatekeeper thật ở T008); T003 đo `NFR-02` riêng phần xử lý C4; T008 chỉ dùng tệp `.wapp` mẫu sau Human checkpoint; chưa mutate `.sdd/shared_context.md`.
- Alternatives considered: (1) Gộp `T002`+`T003` hoặc `T004`+`T005` — bị loại vì vượt ngưỡng 3,5–4 giờ và gộp quá nhiều ranh giới; (2) Đưa `xcodegen generate` làm exact approved command ngay ở T007 — bị loại vì hiện `UNVERIFIED` trong Architecture Profile v2.0.0 (`ENG-03`); (3) Tạo `WinNestInterfaceTests` — bị loại vì ngoài 3 test target trong profile mục 2.1.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/wapp-file-association/TASKS.md` v1.0.0 qua `/sdd-review` (lưu ý: phê duyệt `TASKS.md` chưa cấp execution grant; `/add-execute` chỉ chạy sau khi các điều kiện mục 2 hoàn tất).

## Human Final Review

- Status: APPROVED
- Decision: Duyet TASKS.md v1.0.0 cho wapp-file-association (C4): 8 task atomic T001-T008 (moi task <= 3,5 gio within-guideline, sequential-handoff), phu du 16/16 AC; da bo sung ghi chu .busy, hang so MAX_INFLIGHT_BACKGROUND_VALIDATIONS=2 + test bien, table-driven test 7 muc uu tien o T003, dong bo Bundle ID o T007 va rang buoc Human checkpoint + tep mau o T008
- Reviewer: hyy04
- Reviewed at: 2026-12-06T22:47:45+07:00
- Follow-up: /sdd-audit --feature=wapp-file-association
