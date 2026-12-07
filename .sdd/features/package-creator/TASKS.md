# TASKS — package-creator

# Version: 1.0.0
# Status: DRAFT
# Plan: `.sdd/features/package-creator/PLAN.md` v1.0.0 APPROVED (`hyy04`, `2026-12-07T14:43:01+07:00`)
# Spec: `.sdd/features/package-creator/SPEC.md` v1.0.0 APPROVED & LOCKED (`hyy04`, `2026-12-07T14:26:26+07:00`)
# Feature: package-creator
# Owner: Người 3 (hyy04)
# Depth: DETAILED · Risk posture: elevated
# Ngày tạo: 2026-12-07

---

## 1. Quy ước chung

- **Exact approved verification commands** (`.sdd/architecture-profile.md` v2.0.0 mục 3.1, `APPROVED`): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. Gọi tắt là **"3 lệnh swift"**; chạy đủ cả 3 lệnh theo đúng thứ tự trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify). Không dùng lệnh `UNVERIFIED` (`XcodeGen`, `xcodebuild`).
- **Không dùng ngoại lệ khởi tạo `ENG-03`:** Theo `CONSTITUTION.md` v2.1.0 `ENG-03` (RFC-002), ngoại lệ khởi tạo chỉ áp dụng đúng một lần cho `embed-wine/T001`. Mọi task code của `package-creator` đều `blockedBy` mốc `embed-wine/T001` hoàn tất, Human duyệt lại `.sdd/architecture-profile.md` và thành phần dùng chung của D3 (`drag-drop-import`) và C4 (`wapp-file-association`).
- **Ownership & vận hành (`Project Ownership: team`, `Agent Execution: direct`):** Người 3 (`hyy04`) là Feature Owner chịu trách nhiệm trọn bộ `T001`–`T007`; 3 lệnh swift và kiểm thử tay thực hiện trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify).
- **Traceability (`ENG-01`) & quy ước mã chéo feature:** Mọi business method trong `WinNestUsecase` phải gắn `/// @ears .sdd/features/package-creator/SPEC.md#REQ-XXX`; mọi tham chiếu chéo ghi đầy đủ `wine-run-exe#REQ-011`, `drag-drop-import#REQ-008`, `drag-drop-import#REQ-020`.
- **Ranh giới file & kích thước code (`ARCH-01`):** Toàn bộ file nguồn/test đặt dưới `PackageCreator/` và `PackageCreatorAssembly.swift` (không chạm file nguồn đã khoá của `DragDropImport/`, `WappFileAssociation/`, `AppList/`, `RunStopApp/`, `DeleteApp/`, `embed-wine` hay `wine-run-exe`); `WinNestDomain`/`WinNestUsecase` tuyệt đối không import SwiftUI hay AppKit; mỗi source file ≤ 200 dòng, function/method ≤ 50 dòng (`.sdd/constraints/global.md` §3). Không thêm test target ngoài 3 test target trong profile mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`).
- **High-risk review route (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`):** `Human Final Review` bắt buộc qua `/sdd-review`; post-code review bắt buộc tại `.sdd/reviews/post-code-package-creator-<delivery>.md` cho mọi delivery thay đổi `Sources/` hoặc `Tests/`; **kiểm thử tay `T007` chỉ dùng thư mục ứng dụng mẫu thử nghiệm và thư mục lưu tạm cô lập (tuyệt đối không ghi đè tệp thật của người dùng) và bắt buộc có Human checkpoint trước khi chạy**.
- **Shared contract:** Không task code nào tự sửa `.sdd/shared_context.md`; `FolderPackageIntakePort` tương thích 1-1 với D3; hợp đồng nhóm `B` (`AppFolderAnalyzerPort`, `estimatedSourceBytes` tùy chọn) và `C1`/`C2` (`WappPackageBuilderPort`, `PackageBuildCancellationToken` kiểm tra trước `rename`/replace) giữ `pending decision` để Người 3 (`hyy04`) đồng bộ qua `/sdd-sync` khi Người 2 chốt SDD.

---

## 2. Điều kiện tiên quyết trước khi chạy `/add-execute` (External Blockers)

1. Merge PR `chore/approve-agents-edit` để cập nhật `AGENTS.md` trên `main` từ v2.0.0 lên v2.1.0 (mở 5 path Swift theo A-01).
2. `embed-wine/T001` hoàn tất tạo `Package.swift`, 6 target SPM và 3 test target theo `.sdd/architecture-profile.md` mục 2.1, và Human đã duyệt lại `.sdd/architecture-profile.md` với evidence chạy thật trong repository (`ENG-03` RFC-002).
3. Thành phần dùng chung của `drag-drop-import` (D3: `T002` `FolderPackageIntakePort`) và `wapp-file-association` (C4: `T001` `PackageIntakeStatus`, `PackageIntakeResult`, `maskPathForLog`; `T002` `WappAssociationClockPort`) sẵn sàng.
4. `.sdd/features/package-creator/TASKS.md` này đạt `Human Final Review: APPROVED`.

---

## 3. Tasks

### T001 — Domain Models, Luật biểu mẫu `PackageFormPolicy` & Thông điệp an toàn `PackageCreatorMessages`
- Intent reference: `SPEC.md` mục 3, 5, 6; `REQ-009`, `REQ-010`, `REQ-012`, `REQ-014`, `REQ-024`, `REQ-025`, `NFR-02`, `NFR-03`; `PLAN.md` Q2, Q3, `W-01`.
- Input and expected outcome: Khung SPM + `wapp-file-association/T001` sẵn sàng → tạo `PackageCreatorModels.swift` thuần Swift 0 dependency (`AppCategory` cố định 5 giá trị `Unity`/`.NET`/`Electron`/`Win32`/`Khác`, `AppArchitecture` `x86`/`x64`, `InstallerDetectionLevel` `none`/`suspected`/`confirmed`, `RecommendedLibraryItem` chỉ bật/tắt gợi ý chuẩn hoá, `AppAnalysisDraft` gồm `estimatedSourceBytes: UInt64?` tùy chọn do nhóm `B` trả về, `PackageFormDraft`, `PackageBuildProgress`, `PackageCreatorState` đủ 7 trạng thái `Idle`/`Analyzing`/`Editing`/`Packaging`/`Completed`/`Failed`/`Unavailable`, `PackageCreatorFailureReason`), `PackageFormPolicy.swift` thuần RAM 0 I/O ≤ 100 ms (chuẩn hoá NFC + cắt khoảng trắng đầu/cuối rồi đếm bằng `String.count` — Unicode grapheme clusters: tên ứng dụng 1..120, phiên bản ≤ 64, nhà phát triển ≤ 120, chặn ký tự điều khiển `\0`/xuống dòng, `.exe` chính thuộc danh sách ứng viên hợp lệ; tạo tên tệp `.wapp` gợi ý sạch thay `/`, `:`, `\0` bằng `_`, fallback `"WinNestApp.wapp"`; kiểm kích thước ảnh biểu tượng ≤ 5 MiB cho `NFR-03`; so sánh đường dẫn lưu đích cấm theo ranh giới dấu `/` trên `lowercased()` cho `REQ-014` để không chặn nhầm thư mục anh em cùng tiền tố) và `PackageCreatorMessages.swift` (thông điệp tiếng Việt tĩnh cho mọi lỗi/trạng thái: installer chắc chắn nêu luồng `C5`, cảnh báo installer nghi ngờ, `Unavailable`, đích cấm, thiếu dung lượng, thông báo trung thực khi `C2` vừa kịp thay thế đích trước lúc huỷ, 0 "Wine"/logo `wine-run-exe#REQ-011`, 0 stack trace/PII `REQ-025`, dùng chung `maskPathForLog`). Unit test đạt `AC-07` (phần model/policy), `AC-08` (kiểm kích thước ≤ 5 MiB), `AC-09`, `AC-11` (tên `.wapp` sạch), `AC-12` (ranh giới `/` đích cấm), `AC-19` (thông điệp).
- Layer and file boundary: `Sources/WinNestDomain/PackageCreator/PackageCreatorModels.swift`, `Sources/WinNestDomain/PackageCreator/PackageFormPolicy.swift`, `Sources/WinNestShared/PackageCreator/PackageCreatorMessages.swift`, `Tests/WinNestDomainTests/PackageCreator/PackageFormPolicyTests.swift`, `Tests/WinNestDomainTests/PackageCreator/PackageCreatorMessagesTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: điều kiện mục 2 (`embed-wine/T001` + re-approval Architecture Profile + `wapp-file-association/T001`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`).
- Scope category: none (pure domain models, 0-I/O form policy & static messages).
- Human checkpoint: required; xác nhận đếm grapheme clusters sau NFC+trim, ranh giới `/` không chặn nhầm thư mục anh em và 0 "Wine"/PII trong post-code review.
- Shared contract and sync-back: tái sử dụng `maskPathForLog` của C4 (không sửa file C4); `/sdd-trace` N/A (Domain/Shared).
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required (thay đổi `Sources/`, `Tests/`).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T002a — Ports thuần dữ liệu (`ARCH-01`), Fake Ports & `AnalyzeAppFolderUseCase` (Hạn 30s, Containment `.exe`, Installer)
- Intent reference: `REQ-004`–`REQ-008`, `NFR-01`; `PLAN.md` mục 2, 3, 5, Q1, Q3, Q4.
- Input and expected outcome: Tạo `PackageCreatorPorts.swift` thuần dữ liệu (0 SwiftUI/AppKit: `AppFolderAnalyzerPort`, `WappPackageBuilderPort`, `PackageBuildCancellationToken` kiểm tra nguyên tử cho yêu cầu hợp đồng Người 2 `pending decision`, `PackageSaveDestinationPort`, `PackagePathValidationPort`; tái sử dụng `FolderPackageIntakePort` của D3 và `WappAssociationClockPort` của C4), `AnalyzeAppFolderUseCase.swift` gắn `/// @ears` (kiểm `AppFolderAnalyzerPort.isAvailable == false` → `Unavailable` `REQ-004`; chạy phân tích hạn **30 giây** gắn `sessionID`, quá hạn/lỗi → gửi `cancelAnalysis(sessionID:)`, bỏ kết quả muộn, trả `Failed(canRetry=true)` `REQ-008`; lọc ứng viên `.exe` qua `PackagePathValidationPort.filterContainedExecutables` — D4 **không tự quét sâu/đọc PE** `REQ-006`; giữ nguyên `estimatedSourceBytes: UInt64?` do nhóm `B` trả về — D4 **không tự duyệt đệ quy nguồn**; hết `.exe` hợp lệ hoặc `installerLevel == .confirmed` → `Failed(canRetry=false)` nêu luồng `C5` `REQ-007`; `suspected` → vào `Editing` kèm cảnh báo rõ `REQ-005`; **không tự giữ hạn mức tác vụ nền riêng mà chia sẻ chung bộ theo dõi tác vụ nền do `PackageCreatorFlowController` (T003) quản lý** để bảo đảm `maxInFlightBackgroundTasks = 2` là hạn mức chung), bộ port giả `PackageCreatorFakes.swift` và unit test đạt `AC-02`, `AC-03`, `AC-04`, `AC-05`, `AC-06`.
- Layer and file boundary: `Sources/WinNestUsecase/PackageCreator/PackageCreatorPorts.swift`, `Sources/WinNestUsecase/PackageCreator/AnalyzeAppFolderUseCase.swift`, `Tests/WinNestUsecaseTests/PackageCreator/PackageCreatorFakes.swift`, `Tests/WinNestUsecaseTests/PackageCreator/AnalyzeAppFolderUseCaseTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T001, `drag-drop-import/T002` (`FolderPackageIntakePort`), `wapp-file-association/T002` (`WappAssociationClockPort`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (usecase orchestration over pure ports).
- Human checkpoint: required; xác nhận chữ ký ports 0 AppKit, hạn 30s bỏ kết quả muộn, không tự quét sâu/duyệt đệ quy và phân nhánh installer chắc chắn vs nghi ngờ trong post-code review.
- Shared contract and sync-back: định nghĩa port nhóm `B`/`C2` (`pending decision`, chưa mutate `.sdd/shared_context.md`); `/sdd-trace --feature=package-creator --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T002b — `BuildWappPackageUseCase` (Kiểm `C2`, Đích cấm/Dung lượng/TOCTOU & Ghi tạm/Thay thế nguyên tử)
- Intent reference: `REQ-011`–`REQ-019`, `NFR-01`, `W-01`, `W-02`, `W-03`; `PLAN.md` mục 2, 5, 7, Q1–Q4.
- Input and expected outcome: Tạo `BuildWappPackageUseCase.swift` gắn `/// @ears`: kiểm `WappPackageBuilderPort.isAvailable` **trước** khi mở hộp thoại lưu (`false` → `Unavailable(canBackToEdit=true)` `REQ-011`); gọi `PackageSaveDestinationPort.chooseSaveDestination` với tên `.wapp` sạch từ `PackageFormPolicy` (`REQ-012`; Huỷ/Esc → giữ nguyên `Editing` & dữ liệu `REQ-013`); chạy `PackagePathValidationPort` tách rõ 3 lỗi trước khi nén: (a) đích cấm trong nguồn/vùng WinNest → giữ `Editing` (`REQ-014`), (b) kiểm dung lượng trống ổ đích so với `estimatedSourceBytes` do nhóm `B` trả về — **chỉ chặn sớm giữ `Editing` khi cả hai giá trị đều khác `nil`, khi nhóm `B` trả `nil` hoặc ổ đích trả `nil` thì bỏ qua `REQ-015` và dựa vào `REQ-019`** (`W-01`), (c) TOCTOU nguồn mất → `Failed`, chỉ `.exe` mất còn ứng viên hợp lệ → `Editing` chọn lại (hết ứng viên → `Failed`) (`REQ-016`); đóng gói qua `WappPackageBuilderPort.buildPackage` với tệp tạm cùng thư mục/volume (`.<name>.wapp.tmp-<sessionID>`, `W-03`), `PackageBuildCancellationToken` và callback tiến trình bất đồng bộ (`REQ-017`–`019`, lỗi ghi → dọn tạm, giữ tệp đích cũ, `Failed(canBackToEdit=true)`); **không tự giữ hạn mức tác vụ nền riêng mà chia sẻ chung bộ theo dõi tác vụ nền do `PackageCreatorFlowController` (T003) quản lý** để bảo đảm `maxInFlightBackgroundTasks = 2` là hạn mức chung. Unit test đạt `AC-10`, `AC-11`, `AC-12` (**gồm cả ca `estimatedSourceBytes == nil` bỏ qua chặn sớm**), `AC-13`, `AC-14`, `AC-15`.
- Layer and file boundary: `Sources/WinNestUsecase/PackageCreator/BuildWappPackageUseCase.swift`, `Tests/WinNestUsecaseTests/PackageCreator/BuildWappPackageUseCaseTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002a.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (usecase orchestration over fake builder/validator ports).
- Human checkpoint: required; xác nhận kiểm `C2` trước hộp thoại lưu, tách 3 nhánh `REQ-014`/`015`/`016`, bỏ qua `REQ-015` khi `estimatedSourceBytes == nil` và tệp tạm cùng volume trong post-code review.
- Shared contract and sync-back: giữ `PackageBuildRequest` trung lập schema (`pending decision` chờ SDD `C1`); `/sdd-trace --feature=package-creator --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `DATA-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003 — `PackageCreatorFlowController` (7-State Machine, `activeSessionID`, Race Huỷ-Vừa-Hoàn-Tất & Hạn mức chung `maxInFlightBackgroundTasks = 2`)
- Intent reference: `REQ-001`–`REQ-003`, `REQ-018`–`REQ-023`, `NFR-01`, `NFR-02`, `W-02`; `PLAN.md` mục 2, 5, 7, 10, Q1–Q3.
- Input and expected outcome: Tạo `PackageCreatorFlowController.swift` gắn `/// @ears` (đặt trong `WinNestUsecase` để unit-test 100% trong `WinNestUsecaseTests` mà không cần `WinNestInterfaceTests`): quản lý đủ 7 trạng thái (`Idle`, `Analyzing`, `Editing`, `Packaging`, `Completed`, `Failed`, `Unavailable`), `activeSessionID`, `isSavePanelOpen`, `isCancelling`; xuất `isBusy` (`state != .idle`) & `activeResolvedPath` khớp `FolderPackageIntakePort.currentStatus()` của D3 và từ chối nguyên tử `.busy` ở cả 6 trạng thái khác `Idle` (`REQ-001`–`003`, `022`); khoá chủ động chống bấm trùng trên mọi nút & trong lúc `isSavePanelOpen`/`isCancelling` (`REQ-023`); điều phối huỷ/đóng/thoát phản hồi ≤ 200 ms & chờ dọn tối đa 5s (`REQ-020`/`021`): (a) nếu `C2` trả `.completed` vì đã kịp thay thế đích trước khi token huỷ có hiệu lực → chuyển `Completed` và thông báo trung thực; (b) quá 5s giải phóng về `Idle` và **phòng vệ hai lớp rõ ranh giới**: đối chiếu `sessionID == activeSessionID` phía D4 chặn tuyệt đối kết quả muộn ghi đè state UI phiên D4 mới, **còn việc ngăn `C2` thay thế tệp đích muộn trên đĩa phụ thuộc vào việc `C2` tôn trọng `PackageBuildCancellationToken` (yêu cầu hợp đồng cần Người 2 đồng thuận trước khi tích hợp `C2` thật)**; (c) quản lý bộ theo dõi tác vụ nền dùng chung cho cả `AnalyzeAppFolderUseCase` (T002a) và `BuildWappPackageUseCase` (T002b) với hạn mức **dùng chung** `maxInFlightBackgroundTasks = 2` (gồm cả `Analyzing` quá hạn và `Packaging` quá 5s chờ huỷ) — khi đang có 2 tác vụ nền đồng thời, lượt thứ 3 bị từ chối ngay không sinh thêm tác vụ nền. Unit test đạt `AC-01`, `AC-10` (quay lại `Editing` giữ dữ liệu), `AC-14`, `AC-16` (huỷ ≤ 5s & race `C2` vừa kịp thay thế → `Completed` trung thực), `AC-17` (quá 5s mở phiên mới, `sessionID` chặn ghi đè state UI + fake `C2` tôn trọng `PackageBuildCancellationToken` không thay thế đích muộn), `AC-18` (bấm trùng & `isSavePanelOpen`), **bắt buộc dùng `@Test(arguments:)` table-driven test cho bảng chuyển 7 trạng thái và test biên hạn mức dùng chung `maxInFlightBackgroundTasks = 2` (2 tác vụ nền đang treo gồm cả tổ hợp `Analyzing` + `Packaging` → lượt 3 bị từ chối ngay, không sinh thêm tác vụ nền)**; lưu ý mốc **`NFR-02 ≤ 200 ms` qua port giả tại T003 chỉ kiểm phần logic, số đo UI thật thực hiện ở T007**.
- Layer and file boundary: `Sources/WinNestUsecase/PackageCreator/PackageCreatorFlowController.swift`, `Tests/WinNestUsecaseTests/PackageCreator/PackageCreatorFlowControllerTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002b.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (in-memory state machine & concurrency coordination).
- Human checkpoint: required; xác nhận table-driven test 7 trạng thái, race `AC-16`, đối chiếu `sessionID == activeSessionID` (`AC-17`) và test biên hạn mức dùng chung `maxInFlightBackgroundTasks = 2` trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=package-creator --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `DATA-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T004 — Infrastructure `LocalPackagePathValidator` (Containment `.exe`, Parent `realpath`, Dung lượng đĩa & TOCTOU)
- Intent reference: `REQ-006`, `REQ-014`–`REQ-016`, `NFR-04`, `W-01`; `PLAN.md` mục 2, 3, 7, Q3.
- Input and expected outcome: Tạo `LocalPackagePathValidator.swift` chạy I/O đọc cục bộ: (1) lọc containment ứng viên `.exe` từ nhóm `B` bằng `realpath` + walk `lstat` từng thành phần từ `sourcePath` để loại bỏ đường dẫn tuyệt đối, `..` và symlink thoát nguồn (tuyệt đối không tự quét sâu thư mục hay đọc PE — `REQ-006`); (2) kiểm vị trí lưu cấm (`REQ-014`, `W-01`): resolve `realpath` trên **thư mục cha tồn tại gần nhất** của tệp `.wapp` đích chưa tồn tại rồi ghép lại tên tệp và gọi `PackageFormPolicy` so sánh `lowercased()` theo ranh giới `/`; (3) đọc dung lượng trống ổ đích qua `volumeAvailableCapacityForImportantUsage` (fallback `volumeAvailableCapacity`, trả `nil` an toàn nếu ổ không hỗ trợ — tuyệt đối không tự duyệt đệ quy nguồn `REQ-015`, `W-01`); (4) kiểm TOCTOU sự tồn tại & khả năng đọc của thư mục nguồn và tệp `.exe` chính ngay trước lúc nén (`REQ-016`). Integration test trên thư mục tạm đạt `AC-04` (symlink/`..`/đường dẫn tuyệt đối thoát nguồn), `AC-12` (thư mục cha gần nhất cho tệp `.wapp` mới trong nguồn / vùng WinNest / thư mục anh em hợp lệ, dung lượng xác định vs `nil`), `AC-13` (TOCTOU nguồn mất vs chỉ `.exe` mất), `AC-19` (đường dẫn tiếng Việt NFD/NFC & khoảng trắng).
- Layer and file boundary: `Sources/WinNestInfrastructure/PackageCreator/LocalPackagePathValidator.swift`, `Tests/WinNestInfrastructureTests/PackageCreator/LocalPackagePathValidatorTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002a.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation (`URL`, `FileManager`), Darwin/POSIX (`lstat`, `realpath`), Swift Testing; 3 lệnh swift.
- Scope category: none (read-only local path/capacity/TOCTOU validation).
- Human checkpoint: required; xác nhận containment `lstat`+`realpath`, resolve thư mục cha gần nhất cho tệp `.wapp` chưa tồn tại và không duyệt đệ quy nguồn trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`).
- Post-code review: required.
- Execution readiness: sequential-handoff (không trùng file boundary với T002b, T003, T005); direct; exclusive boundary trên.

### T005 — Infrastructure `PackageCreatorFolderIntakeAdapter` (Nối D3) & Stubs `UnavailablePackageCreatorAdapters` (`B`/`C2`)
- Intent reference: `REQ-001`–`REQ-004`, `REQ-011`, `REQ-022`; `PLAN.md` mục 2, 3, 6, Q1.
- Input and expected outcome: Tạo `PackageCreatorFolderIntakeAdapter.swift` (hiện thực `FolderPackageIntakePort` đã khoá của D3 nối thẳng `PackageCreatorFlowController` mà không sửa file nguồn D3: `currentStatus()` trả `PackageIntakeStatus(isBusy: state != .idle, activeResolvedPath: currentSourcePath)` cho cả 6 trạng thái bận; `acceptFolder(resolvedCanonicalPath:)` chuyển tiếp nguyên tử trả `.accepted` hoặc `.busy(activeResolvedPath:)`) và `UnavailablePackageCreatorAdapters.swift` (2 stub an toàn cho bản dựng trung gian: `UnavailableAppFolderAnalyzerAdapter` có `isAvailable = false` → `Unavailable` ở `REQ-004`; `UnavailableWappPackageBuilderAdapter` có `isAvailable = false` → vẫn vào `Editing` khi có nhóm `B`, bấm "Tạo gói" chuyển `Unavailable` trước hộp thoại lưu ở `REQ-011`). Unit/integration test trong `WinNestInfrastructureTests` đạt `AC-01` (nối D3 `currentStatus()` & `.busy` nguyên tử qua cả 6 trạng thái bận và mở khoá khi `Idle`), `AC-02` và `AC-10`.
- Layer and file boundary: `Sources/WinNestInfrastructure/PackageCreator/PackageCreatorFolderIntakeAdapter.swift`, `Sources/WinNestInfrastructure/PackageCreator/UnavailablePackageCreatorAdapters.swift`, `Tests/WinNestInfrastructureTests/PackageCreator/PackageCreatorAdaptersTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T003, `drag-drop-import/T002` (`FolderPackageIntakePort`).
- Estimated effort: 2 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation, Swift Testing; 3 lệnh swift.
- Scope category: none (port adapter & safe stubs).
- Human checkpoint: required; xác nhận không chạm file nguồn D3 và khớp 100% `FolderPackageIntakePort` + 2 stub an toàn trong post-code review.
- Shared contract and sync-back: khớp 1-1 `FolderPackageIntakePort` (D3); stub `B`/`C2` giữ `pending decision` chờ Người 2 chốt SDD; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff (không trùng file boundary với T004); direct; exclusive boundary trên.

### T006a — Interface `PackageCreatorViewModel` & Biểu mẫu `PackageMetadataFormView`
- Intent reference: `REQ-009`, `REQ-010`, `REQ-023`–`REQ-025`, `NFR-02`, `NFR-03`; `PLAN.md` mục 2, 3, Q2.
- Input and expected outcome: Tạo `PackageCreatorViewModel.swift` (`@MainActor` Observable bọc mỏng `PackageCreatorFlowController`, xuất trạng thái 7-state, cờ vô hiệu nút theo `isSavePanelOpen`/`isCancelling`, lỗi kiểm tra biểu mẫu trực tiếp từ `PackageFormPolicy`, tuyệt đối không truy cập filesystem hay AppKit trực tiếp) và `PackageMetadataFormView.swift` (biểu mẫu `Editing` đúng phân loại quyền trường `REQ-009`: Tên ứng dụng & chọn `.exe` chính từ danh sách ứng viên nhóm `B` là bắt buộc/cho sửa; Phiên bản, Nhà phát triển, Loại ứng dụng chọn trong tập cố định `Unity`/`.NET`/`Electron`/`Win32`/`Khác`, Thư viện đề xuất chỉ bật/tắt trong gợi ý chuẩn hoá là tuỳ chọn/cho sửa; Kiến trúc `x86`/`x64`, cảnh báo phân tích — gồm cảnh báo installer nghi ngờ — và biểu tượng là chỉ đọc; biểu tượng thiếu/hỏng/> 5 MiB tự rơi an toàn về ảnh mặc định WinNest `AC-08`; nút "Tạo gói" chỉ bật khi `PackageFormPolicy.validate` hợp lệ `AC-09`; 0 "Wine"/logo/PII `AC-19`). Biên dịch và lint sạch bằng 3 lệnh swift.
- Layer and file boundary: `Sources/WinNestInterface/PackageCreator/PackageCreatorViewModel.swift`, `Sources/WinNestInterface/PackageCreator/PackageMetadataFormView.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T003.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI/Observation; 3 lệnh swift.
- Scope category: none (thin view model & metadata form UI).
- Human checkpoint: required; xác nhận đúng quyền trường `REQ-009`, biểu tượng rơi mặc định ≤ 5 MiB và 0 AppKit/filesystem trong Interface ở post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=package-creator --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T006b — SwiftUI `PackageCreatorView` (7 Trạng thái) & `PackageCreatorAssembly` (`NSSavePanel` `beginSheetModal`)
- Intent reference: `REQ-001`–`REQ-025`, `W-03`; `PLAN.md` mục 2, 3, 5, Q1, Q2, Q4.
- Input and expected outcome: Tạo `PackageCreatorView.swift` (màn hình SwiftUI hiển thị đủ 7 trạng thái: `Analyzing` + nút "Huỷ", `Editing` nhúng `PackageMetadataFormView` + "Tạo gói"/"Huỷ", `Packaging` thanh tiến trình bất đồng bộ + nút "Huỷ", `Completed` thông báo trung thực không thêm vào thư viện + "Xong"/"Đóng", `Failed` với nút "Thử lại"/"Quay lại chỉnh sửa"/"Đóng" đúng theo `canRetry`/`canBackToEdit`, `Unavailable` với "Quay lại biểu mẫu"/"Đóng"; mọi nút bấm đều khoá chủ động theo cờ `isSavePanelOpen`/`isCancelling` từ `PackageCreatorFlowController` — không dựa vào modal của `NSSavePanel` — chống bấm trùng `REQ-023`; 0 "Wine"/logo và 0 stack trace/PII `REQ-024`/`025`) và `PackageCreatorAssembly.swift` (composition root tại `WinNestApp`: triển khai `NSSavePanelDestinationAdapter` dùng `beginSheetModal` gắn cửa sổ chính, gợi ý tên `.wapp` sạch, tự gắn đuôi `.wapp` nếu thiếu và để macOS hiển thị xác nhận ghi đè chuẩn `W-03`; lắp `PackageCreatorFolderIntakeAdapter` thay thế stub D4 cho `DragDropImportAssembly` mà không sửa file nguồn đã khoá của D3/C4/D1/D2/D5; nối 2 stub an toàn `B`/`C2` ở bản dựng trung gian). Biên dịch và lint sạch bằng 3 lệnh swift.
- Layer and file boundary: `Sources/WinNestInterface/PackageCreator/PackageCreatorView.swift`, `Sources/WinNestApp/PackageCreatorAssembly.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T004, T005, T006a, `drag-drop-import/T006b` (`DragDropImportAssembly`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI, AppKit (chỉ trong `WinNestApp` cho `NSSavePanel`); 3 lệnh swift.
- Scope category: none (UI presentation & composition root wiring).
- Human checkpoint: required; xác nhận `NSSavePanel` `beginSheetModal`, khoá chủ động `isSavePanelOpen`, nối thay stub D4 cho D3 không sửa file D3 và 0 "Wine"/PII trong post-code review.
- Shared contract and sync-back: chạy `/sdd-trace --feature=package-creator` và `/sdd-sync --feature=package-creator` sau T006b.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T007 — Kiểm thử tay trên macOS (Chỉ thư mục mẫu & vị trí lưu tạm cô lập, Human Checkpoint bắt buộc)
- Intent reference: `AC-01`–`AC-19`, `NFR-01` (hạn 30s, huỷ ≤ 200 ms / dọn ≤ 5s thực tế), `NFR-02` (mở `Analyzing` ≤ 200 ms, kiểm biểu mẫu ≤ 100 ms), `NFR-03` (biểu tượng ≤ 5 MiB rơi mặc định), `NFR-04` (đường dẫn tiếng Việt/khoảng trắng), `REQ-024`, `REQ-025`.
- Input and expected outcome: **Chỉ dùng thư mục ứng dụng mẫu thử nghiệm và thư mục lưu tạm cô lập (tuyệt đối không ghi đè tệp thật của người dùng hay dùng mã thực thi thật).** Sau khi nhận Human checkpoint cho phép rõ ràng, chạy checklist trực quan trên macOS kiểm chứng toàn bộ `AC-01`–`AC-19`: nhận thư mục từ D3 giữ vùng thả D3 ở `Locked` suốt lúc D4 mở và mở khoá sạch khi bấm "Xong"/"Đóng"/Huỷ; thử stub `B`/`C2` (`Unavailable`, quay lại `Editing` giữ dữ liệu); thử biểu mẫu đủ quyền trường, đếm grapheme clusters tiếng Việt NFC+trim, biểu tượng rơi mặc định; thử `NSSavePanel` `beginSheetModal` (gợi ý tên `.wapp` sạch, xác nhận ghi đè chuẩn, Huỷ/Esc giữ nguyên `Editing`), chọn lưu vào bên trong thư mục nguồn hoặc vùng WinNest bị từ chối giữ `Editing`; thử huỷ lúc `Analyzing`/`Packaging` kiểm tra tệp tạm sạch & tệp đích cũ nguyên vẹn; đo thực tế `NFR-01`/`NFR-02`; đường dẫn tiếng Việt có dấu & khoảng trắng; kiểm 0 "Wine"/logo/stack trace/PII. Ghi kết quả vào `.sdd/reviews/manual-test-package-creator-<ngày>.md` để Human duyệt.
- Layer and file boundary: `.sdd/reviews/manual-test-package-creator-<ngày>.md` (không sửa source code).
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T006b.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: N/A (kiểm thử tay trên thư mục mẫu với Human checkpoint bắt buộc; automated tests đã chạy đủ ở T001–T006b bằng 3 lệnh swift).
- Scope category: external / irreversible side effect (ghi tệp `.wapp` cục bộ qua `NSSavePanel`, chỉ trên thư mục lưu tạm cô lập).
- Human checkpoint: required; **bắt buộc Human cho phép rõ ràng trước khi bắt đầu T007** và duyệt báo cáo sau khi chạy.
- Shared contract and sync-back: `/sdd-sync --feature=package-creator` sau T007; đồng bộ hợp đồng nhóm `B` (`estimatedSourceBytes`) và `C1`/`C2` (`PackageBuildCancellationToken`, schema `manifest.json`) khi Người 2 chốt SDD.
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`).
- Post-code review: N/A (không đổi source code; post-code review của T001–T006b lập riêng tại `.sdd/reviews/post-code-package-creator-<delivery>.md`).
- Execution readiness: single-owned; Human.

---

## 4. Thứ tự phụ thuộc và ước lượng

```text
[External: Merge PR chore/approve-agents-edit (AGENTS.md v2.1.0) + embed-wine/T001 + Re-approve Architecture Profile + shared contracts D3/C4]
  └→ T001 (Domain + Shared: Models, PackageFormPolicy, Messages)
       └→ T002a (Ports + Fakes + AnalyzeAppFolderUseCase 30s)
            ├─→ T004 (LocalPackagePathValidator: Containment/Parent realpath/Disk/TOCTOU) ─────────────────────────┐
            └─→ T002b (BuildWappPackageUseCase: C2/Quota/TOCTOU/Temp)                                              │
                 └→ T003 (FlowController: 7-State, activeSessionID, Race, Shared Cap=2)                            │
                      ├─→ T005 (FolderIntakeAdapter nối D3 + Stubs B/C2) ──────────────────────────────────────────┼→ T006b (7-State View + NSSavePanel Assembly) → T007 (Manual macOS Test)
                      └─→ T006a (ViewModel + PackageMetadataFormView) ─────────────────────────────────────────────┘
  (T006b phụ thuộc đồng thời T004 + T005 + T006a + drag-drop-import/T006b)
```

| Nhóm | Task | Ước lượng |
| :--- | :--- | :--- |
| Domain & Shared | T001 (3) | 3 giờ |
| Usecase (Ports, Analyze 30s, Build/TOCTOU/Quota, 7-State FlowController) | T002a (3), T002b (3), T003 (3,5) | 9,5 giờ |
| Infrastructure (Path Validator, Adapter nối D3 & Stubs B/C2) | T004 (3), T005 (2) | 5 giờ |
| Interface & App Assembly (đã tách `T006a`/`T006b`) | T006a (3), T006b (3) | 6 giờ |
| Manual macOS test (chỉ thư mục mẫu & lưu tạm cô lập) | T007 (3) | 3 giờ |
| **Tổng 9 task** | **Tất cả ≤ 3,5 giờ (`within-guideline`)** | **26,5 giờ** |

*(Ước lượng là sizing signal chưa tính thời gian review; không có task nào vượt 3,5 giờ và không cần sizing exception. Toàn bộ task code `T001`–`T006b` dùng `sequential-handoff` nhất quán với D5/D2/C4/D3 cho 1 người phụ trách `hyy04` ở chế độ `direct`, riêng `T004` và `T005`/`T006a` vẫn giữ ranh giới file hoàn toàn không trùng nhau.)*

### Bảng ánh xạ `AC-01`–`AC-19` → Task (19/19 AC)

| AC | Task kiểm chứng | AC | Task kiểm chứng | AC | Task kiểm chứng | AC | Task kiểm chứng |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| AC-01 | T003, T005, T006b, T007 | AC-06 | T002a, T003, T007 | AC-11 | T001, T002b, T006b, T007 | AC-16 | T003, T006b, T007 |
| AC-02 | T002a, T005, T006b, T007 | AC-07 | T001, T006a, T007 | AC-12 | T001, T002b, T004, T007 | AC-17 | T003, T007 |
| AC-03 | T002a, T006a, T007 | AC-08 | T001, T006a, T007 | AC-13 | T002b, T004, T007 | AC-18 | T003, T006b, T007 |
| AC-04 | T002a, T004, T007 | AC-09 | T001, T003, T006a, T007 | AC-14 | T002b, T003, T006b, T007 | AC-19 | T001, T004, T006a, T006b, T007 |
| AC-05 | T002a, T006b, T007 | AC-10 | T002b, T003, T005, T006b, T007 | AC-15 | T002b, T003, T006b, T007 | | |

---

## 5. Rủi ro giao hàng

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| `embed-wine/T001`, merge PR `chore/approve-agents-edit` hoặc lõi D3/C4 chậm hoàn tất | Cao | Đóng băng sẵn trọn bộ `CONTEXT`, `SPEC`, `PLAN`, `TASKS` của D4; chuẩn bị trước bộ thư mục mẫu an toàn cho T007 trong lúc chờ. |
| Nhóm `B` (`B1`–`B8`) và `C1`/`C2` chưa có SDD/triển khai thật tại thời điểm D4 chạy thử | Cao | Ship 2 stub an toàn ở T005 (`AC-02`, `AC-10`); toàn bộ luồng phân tích 30s, installer chắc chắn/nghi ngờ, tiến trình, race huỷ `AC-16`/`AC-17` kiểm chứng 100% qua port giả ở T002a/T002b/T003; giữ hợp đồng `estimatedSourceBytes` và `PackageBuildCancellationToken` ở trạng thái `pending decision` để đồng bộ qua `/sdd-sync` khi Người 2 chốt SDD. |
| Race khi huỷ `Packaging` lúc `C2` vừa kịp thay thế đích hoặc treo > 5s (`DATA-01`) | Cao | T003 kiểm chặt ranh giới phòng vệ hai lớp và test biên hạn mức dùng chung `maxInFlightBackgroundTasks = 2`: đối chiếu `sessionID == activeSessionID` phía D4 chặn tuyệt đối ghi đè state UI phiên mới, còn việc ngăn `C2` thay thế tệp đích muộn trên đĩa phụ thuộc vào việc `C2` tôn trọng `PackageBuildCancellationToken` (bắt buộc Người 2 đồng thuận trước khi tích hợp `C2` thật). |
| Phụ thuộc máy macOS có Swift 6 để chạy 3 lệnh swift, `NSSavePanel` và test POSIX `lstat`/`realpath` (`ENG-03`) | Cao | Chỉ đánh dấu hoàn tất task khi có kết quả chạy thật 3 lệnh swift trên macOS (hoặc CI macOS đã verify); T007 kiểm chứng trực quan `NSSavePanel` chỉ trên thư mục mẫu sau Human checkpoint. |

---

## Current Handoff State

Chưa có Execution Record hoặc Action Record. `/add-execute` ghi tại đây sau khi `TASKS.md` được `APPROVED` và các điều kiện mục 2 hoàn tất.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/package-creator/TASKS.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`) — 9 task atomic (`T001`, `T002a`, `T002b`, `T003`, `T004`, `T005`, `T006a`, `T006b`, `T007`), tổng ước lượng 26,5 giờ, mọi task đều ≤ 3,5 giờ (`within-guideline`), phủ đủ 19/19 AC
- Recommendation: Người 3 (`hyy04`) xem xét và duyệt `.sdd/features/package-creator/TASKS.md` v1.0.0 bằng `/sdd-review --feature=package-creator --artifact=tasks --status=APPROVED ...`; sau đó hoàn tất chuỗi kiểm định `/sdd-audit --feature=package-creator`, `/sdd-trace --feature=package-creator --diff`, `/sdd-sync --feature=package-creator` và `/git-validate --scope=commit --feature=package-creator`. Chỉ chạy `/add-execute --feature=package-creator --task=T001` sau khi `TASKS.md` đạt `APPROVED` **và** các điều kiện mục 2 hoàn tất.
- Evidence: `.sdd/features/package-creator/PLAN.md` v1.0.0 (`APPROVED`, `hyy04`, `2026-12-07T14:43:01+07:00`); `.sdd/features/package-creator/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-07T14:26:26+07:00`); `.sdd/features/package-creator/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-package-creator.md` (`PASS & APPROVED`, `W-01`–`W-03`); `.sdd/features/drag-drop-import/{PLAN,TASKS}.md` v1.0.0 (`APPROVED`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`, `nang`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`).
- Risks and assumptions: Toàn bộ task code `T001`–`T006b` đang bị chặn bởi merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), `embed-wine/T001`, re-approval Architecture Profile và thành phần dùng chung D3/C4 (không áp ngoại lệ `ENG-03` và không dùng lệnh `UNVERIFIED`); đã tách `T002a`/`T002b` và `T006a`/`T006b` theo Q4 để mọi task ≤ 3,5 giờ; T002a/T002b/T004 bảo đảm D4 không tự quét sâu hay duyệt đệ quy nguồn (`estimatedSourceBytes` do nhóm `B` cung cấp, bỏ qua `REQ-015` khi `nil`); T003 có `@Test(arguments:)` table-driven 7 trạng thái, phòng vệ hai lớp `sessionID == activeSessionID` và test biên hạn mức dùng chung `maxInFlightBackgroundTasks = 2`; T007 chỉ dùng thư mục mẫu & lưu tạm cô lập sau Human checkpoint; chưa mutate `.sdd/shared_context.md`.
- Alternatives considered: (1) Gộp `T002a`+`T002b` hoặc `T006a`+`T006b` — bị loại theo Q4 để mọi task ≤ 3,5 giờ (`within-guideline`); (2) Tạo `WinNestInterfaceTests` — bị loại vì ngoài 3 test target trong Architecture Profile mục 2.1, thay bằng đặt `PackageCreatorFlowController` trong `WinNestUsecase` (T003); (3) Sửa trực tiếp file nguồn D3/C4 — bị loại để bảo toàn artifact đã khoá.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/package-creator/TASKS.md` v1.0.0 qua `/sdd-review` (lưu ý: phê duyệt `TASKS.md` chưa cấp execution grant; `/add-execute` chỉ chạy sau khi các điều kiện mục 2 hoàn tất).

## Human Final Review

- Status: APPROVED
- Decision: Duyet TASKS.md v1.0.0 cho package-creator (D4): 9 task atomic T001-T007 (moi task <= 3,5 gio within-guideline, sequential-handoff), phu du 19/19 AC; da lam ro bo dem chung maxInFlightBackgroundTasks=2 giua T002a/T002b/T003, ghi ro gioi han hop dong cancellation token voi C2, dong bo so do T006b va rang buoc thu tay T007 chi dung thu muc mau sau Human checkpoint
- Reviewer: hyy04
- Reviewed at: 2026-12-07T14:49:39+07:00
- Follow-up: /sdd-audit --feature=package-creator
