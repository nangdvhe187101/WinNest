# TASKS — log-viewer-diagnostics

# Version: 1.0.0
# Status: DRAFT
# Plan: `.sdd/features/log-viewer-diagnostics/PLAN.md` v1.0.0 APPROVED (`hyy04`, `2026-12-07T15:51:02+07:00`)
# Spec: `.sdd/features/log-viewer-diagnostics/SPEC.md` v1.0.0 APPROVED & LOCKED (`hyy04`, `2026-12-07T15:42:02+07:00`)
# Feature: log-viewer-diagnostics
# Owner: Người 3 (hyy04)
# Depth: DETAILED · Risk posture: elevated
# Ngày tạo: 2026-12-07

---

## 1. Quy ước chung

- **Exact approved verification commands** (`.sdd/architecture-profile.md` v2.0.0 mục 3.1, `APPROVED`): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. Gọi tắt là **"3 lệnh swift"**; chạy đủ cả 3 lệnh theo đúng thứ tự trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify). Không dùng lệnh `UNVERIFIED` (`XcodeGen`, `xcodebuild`).
- **Không dùng ngoại lệ khởi tạo `ENG-03`:** Theo `CONSTITUTION.md` v2.1.0 `ENG-03` (RFC-002), ngoại lệ khởi tạo chỉ áp dụng đúng một lần cho `embed-wine/T001`. Mọi task code của `log-viewer-diagnostics` đều `blockedBy` mốc `embed-wine/T001` hoàn tất, Human duyệt lại `.sdd/architecture-profile.md` và các task dùng chung đã đối chiếu chính xác từ `embed-wine`, `wapp-file-association` và `run-stop-app`.
- **Ownership & vận hành (`Project Ownership: team`, `Agent Execution: direct`):** Người 3 (`hyy04`) là Feature Owner chịu trách nhiệm trọn bộ `T001`–`T006`; 3 lệnh swift và kiểm thử tay thực hiện trên môi trường macOS có toolchain Swift 6 (hoặc CI macOS sau khi đã verify).
- **Traceability (`ENG-01`) & quy ước mã chéo feature:** Mọi business method trong `WinNestUsecase` phải gắn `/// @ears .sdd/features/log-viewer-diagnostics/SPEC.md#REQ-XXX`; mọi tham chiếu chéo ghi đầy đủ `wine-run-exe#REQ-006`, `wine-run-exe#REQ-011`, `embed-wine#REQ-018`, `embed-wine#REQ-025`, `run-stop-app#REQ-013`.
- **Ranh giới file & kích thước code (`ARCH-01`):** Toàn bộ file nguồn/test đặt dưới `LogViewerDiagnostics/` và `LogViewerDiagnosticsAssembly.swift` (không chạm file nguồn đã khoá của `embed-wine`, `wine-run-exe`, `RunStopApp/`, `AppList/`, `DeleteApp/`, `WappFileAssociation/`, `DragDropImport/`, `PackageCreator/`); `WinNestDomain`/`WinNestUsecase` tuyệt đối không import SwiftUI hay AppKit; mỗi source file ≤ 200 dòng, function/method ≤ 50 dòng (`.sdd/constraints/global.md` §3). Không thêm test target ngoài 3 test target trong profile mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`).
- **High-risk review route (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`):** `Human Final Review` bắt buộc qua `/sdd-review`; post-code review bắt buộc tại `.sdd/reviews/post-code-log-viewer-diagnostics-<delivery>.md` theo đúng phân mức ở `PLAN.md` mục 8 (**sâu** cho `T002`, `T003b`, `T003c`, `T004`; **chuẩn** cho `T001`, `T003a`, `T005a`, `T005b`); **kiểm thử tay `T006` chỉ dùng kho log mẫu cô lập (tuyệt đối không đụng kho `Logs/` thật của người dùng) và bắt buộc có Human checkpoint trước khi chạy**.
- **Shared contract:** Không task code nào tự sửa `.sdd/shared_context.md`; tương thích read-only với `embed-wine` (`LogSession`, `LogStorePort`, `ClockPort`), C4 (`maskPathForLog`) và D2/A2 (`sessionID`); hợp đồng `LogDiagnosticsPort` (`F3` — 100% offline, tuân thủ `wine-run-exe#REQ-011`, không trích PII/stack trace thô) giữ `pending decision` để Người 3 (`hyy04`) đồng bộ qua `/sdd-sync` khi Người 1 chốt SDD nhóm `F`.

---

## 2. Điều kiện tiên quyết trước khi chạy `/add-execute` (External Blockers)

1. Merge PR `chore/approve-agents-edit` để cập nhật `AGENTS.md` trên `main` từ v2.0.0 lên v2.1.0 (mở 5 path Swift theo A-01).
2. `embed-wine/T001` hoàn tất tạo `Package.swift`, 6 target SPM và 3 test target theo `.sdd/architecture-profile.md` mục 2.1, và Human đã duyệt lại `.sdd/architecture-profile.md` với evidence chạy thật trong repository (`ENG-03` RFC-002).
3. Các task dùng chung đã đối chiếu sẵn sàng: `embed-wine/T002` (`LogSession`), `embed-wine/T003` (`LogStorePort`, `ClockPort`), `embed-wine/T013c` (`FileLogStore`), `embed-wine/T013d` (`SystemClock`), `embed-wine/T015` (cửa sổ chính), `wapp-file-association/T001` (`maskPathForLog`) và `run-stop-app/T007b` (`RunStopAssembly` điểm nối `sessionID`).
4. `.sdd/features/log-viewer-diagnostics/TASKS.md` này đạt `Human Final Review: APPROVED`.

---

## 3. Tasks

### T001 — Domain Models, `LogTextPolicy` (UTF-8/Bidi/Chunking) & Thông điệp an toàn `LogViewerMessages`
- Intent reference: `SPEC.md` mục 3, 5, 6; `REQ-006`, `REQ-007`, `REQ-011`, `REQ-020`, `REQ-021`, `NFR-03`; `PLAN.md` Q2, `W-02`.
- Input and expected outcome: Khung SPM + `wapp-file-association/T001` sẵn sàng → tạo `LogViewerModels.swift` thuần Swift 0 dependency (`LogSessionItem`, `LogDocumentSnapshot`, `LogReadState` 5 trạng thái, `LogReadFailureReason` + `canRetryRead` tách bạch `REQ-003`/`004` vs `REQ-008`, `DiagnosticSeverity`, `DiagnosticFinding`, `DiagnosticSummary`, `DiagnosticsState` 6 trạng thái, `LogSearchResult`, `LogViewerState`), `LogTextPolicy.swift` thuần RAM 0 I/O (cắt đuôi ≤ 512 KiB dịch tiến tới đầu ký tự UTF-8 hợp lệ rồi ưu tiên `\n` gần nhất trong tối đa `4 KiB`; giải mã thay byte UTF-8 hỏng bằng `U+FFFD` và đếm số byte thay thế; vô hiệu hoá ký tự điều khiển không in được trừ `\t`, `\n`, `\r`, gồm cả `\0` và ký tự điều hướng bidi `U+202A`–`U+202E`, `U+2066`–`U+2069`, `U+200E`, `U+200F`, tạo `verbatimText` thống nhất; chia đoạn hiển thị mềm tối đa `4.096` ký tự/đoạn để chịu dòng đơn dài 512 KiB không có `\n`) và `LogViewerMessages.swift` (thông điệp, tooltip và nhãn trợ năng tiếng Việt cho kho rỗng vs 0 byte, lỗi an toàn `REQ-003`/`004`/`008`, câu chờ giải phóng slot I/O `"Đang chờ lượt đọc trước giải phóng, vui lòng thử lại sau"`, xác nhận sao chép nhắc best-effort & `Truncated`, `DiagnosisUnavailable`/`DiagnosisFailed`, ghi chú `Truncated`, 0 "Wine"/logo `REQ-020`, 0 stack trace/PII `REQ-021`, dùng `maskPathForLog`). Unit test đạt `AC-06` (**trong `LogTextPolicyTests`, dùng dữ liệu `Data` tổng hợp > 512 KiB / đúng biên cắt 512 KiB có ký tự UTF-8 nhiều byte ngay vị trí biên cắt và dòng đơn 512 KiB không `\n` vì `LogTextPolicy` thuần RAM không đọc tệp**), `AC-07` (`U+FFFD`, `\0`, bidi `U+202E`), `AC-11` (0 "Wine"/logo ở nhãn/tooltip/accessibility) và `AC-18` (0 stack trace/PII).
- Layer and file boundary: `Sources/WinNestDomain/LogViewerDiagnostics/LogViewerModels.swift`, `Sources/WinNestDomain/LogViewerDiagnostics/LogTextPolicy.swift`, `Sources/WinNestShared/LogViewerDiagnostics/LogViewerMessages.swift`, `Tests/WinNestDomainTests/LogViewerDiagnostics/LogTextPolicyTests.swift`, `Tests/WinNestDomainTests/LogViewerDiagnostics/LogViewerMessagesTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: điều kiện mục 2 (`embed-wine/T001` + re-approval Architecture Profile + `wapp-file-association/T001`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`).
- Scope category: none (pure domain models, text decoding/chunking & static messages).
- Human checkpoint: required; xác nhận cắt đuôi UTF-8/`\n`, vô hiệu bidi `U+202E`, chia đoạn ≤ 4.096 ký tự và 0 "Wine"/logo ở nhãn/tooltip/accessibility trong post-code review.
- Shared contract and sync-back: tái sử dụng `maskPathForLog` của C4 (không sửa file C4); `/sdd-trace` N/A (Domain/Shared).
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required (chuẩn — thay đổi `Sources/`, `Tests/`).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T002 — Domain `LogSearchEngine` (NFC/NFD đúng `Range`) & `LogCopyRedactor` (Scanner PII tuyến tính `O(n)`)
- Intent reference: `REQ-012`, `REQ-013`, `NFR-02`, `NFR-04`, `W-02`; `PLAN.md` mục 2, 3, Q2.
- Input and expected outcome: Tạo `LogSearchAndRedactionPolicy.swift` (0 dependency, thuần RAM): (1) `LogSearchEngine` dùng **`String.range(of:options: [.caseInsensitive])`** (không `.literal`, không `.diacriticInsensitive`) trực tiếp trên `verbatimText` để so khớp tương đương Unicode NFC/NFD, phân biệt dấu tiếng Việt và trả `Range<String.Index>` trực tiếp trên `verbatimText` gốc (không lệch vị trí đánh dấu khi tệp chứa NFD), từ khoá rỗng/khoảng trắng trả rỗng, kiểm `Task.isCancelled` định kỳ mỗi **64 kết quả khớp** hoặc mỗi **8 KiB**, giới hạn 1.000 kết quả đầu và đánh dấu `isCappedAt1000` (`"1.000+"`), đạt ≤ 150 ms trên 512 KiB; (2) `LogCopyRedactor` dùng scanner tuyến tính `O(n)` (không regex lồng quantifier / không catastrophic backtracking, ≤ 200 ms trên 512 KiB) che đủ mẫu `.sdd/constraints/business.md` §2 chỉ trên bản sao clipboard: `/Users/<tên>/` → `/Users/<user>/`, `C:\Users\<tên>\` & `C:/Users/<tên>/` → `C:\Users\<user>\` (hỗ trợ khoảng trắng/Unicode), email → `usr_***@domain.com`, Bearer/JWT → `[TOKEN]`, API key `sk-...` → `sk-***...{last4}`, khoá bí mật khác → `[REDACTED_KEY]`, `password=`/`token=`/`secret=`/`api_key=` → `[REDACTED]`, đồng thời giữ nguyên tên thành phần kỹ thuật trong log. Unit test đạt `AC-12` (**gồm ca văn bản NFD + từ khoá NFC kiểm đúng `Range<String.Index>` trên chuỗi gốc, ca phân biệt dấu tiếng Việt, ca vượt 1.000 trả `"1.000+"` và ca huỷ giữa chừng**), `AC-13` (**bắt buộc bảng test dữ liệu vào/ra gồm `C:\Users\Nguyễn Văn A\`, `/Users/Nguyen Van A/`, `sk-...` → `sk-***...{last4}`, `[REDACTED_KEY]`, email, JWT, `password=`/`token=`/`secret=`/`api_key=`, giữ nguyên tên thành phần kỹ thuật và ca đối kháng chuỗi lặp dài với ngưỡng đạt/trượt `<= 200 ms` trên `512 KiB` chuỗi lặp khớp `NFR-02`**) và `AC-18`.
- Layer and file boundary: `Sources/WinNestDomain/LogViewerDiagnostics/LogSearchAndRedactionPolicy.swift`, `Tests/WinNestDomainTests/LogViewerDiagnostics/LogSearchEngineTests.swift`, `Tests/WinNestDomainTests/LogViewerDiagnostics/LogCopyRedactorTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T001.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (pure in-memory search & linear-time copy redaction).
- Human checkpoint: required; rà soát sâu kiểm chứng NFD/NFC `Range<String.Index>`, bộ lọc PII tuyến tính và bảng test đầu vào/đầu ra trong post-code review.
- Shared contract and sync-back: bám `.sdd/constraints/business.md` §2; `/sdd-trace` N/A (Domain).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`).
- Post-code review: required (**sâu** — thuật toán bảo mật PII & tìm kiếm Unicode).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003a — Ports thuần dữ liệu (`ARCH-01`), Fakes, `LoadLogSessionUseCase` (5s) & `RunLogDiagnosticsUseCase` (10s)
- Intent reference: `REQ-001`–`REQ-008`, `REQ-015`–`REQ-018`, `NFR-01`, `W-03`; `PLAN.md` mục 2, 3, Q3.
- Input and expected outcome: Tạo `LogViewerPorts.swift` thuần dữ liệu (0 AppKit/SwiftUI: `LogSessionReaderPort` chỉ nhận `sessionID`, `LogDiagnosticsPort` cho `F3` 100% cục bộ offline, `ClipboardCopyPort`; tái sử dụng `ClockPort` của `embed-wine/T003`), `LoadLogSessionUseCase.swift` gắn `/// @ears` (tổng thời hạn **5 giây** cho cả liệt kê tối đa 50 phiên mới nhất + giữ mục tạm nếu `sessionID` chỉ định ngoài top 50 + đọc nguyên tử, phân biệt kho rỗng/0 byte `Empty`, tách bạch `canRetryRead = false` cho `REQ-003`/`004` vs `canRetryRead = true` cho `REQ-008`), `RunLogDiagnosticsUseCase.swift` gắn `/// @ears` (kiểm `LogDiagnosticsPort.isAvailable == false` → `DiagnosisUnavailable` không có "Thử lại" `REQ-016`, gọi offline trên `snapshot.verbatimText` + `isTruncated` với hạn **10 giây** `REQ-015`/`017`/`018`), bộ port giả `LogViewerFakes.swift` và unit test trong `LogViewerUseCasesTests.swift` đạt `AC-01`, `AC-02`, `AC-03`, `AC-04`, `AC-05`, `AC-08`, `AC-15`, `AC-16`, `AC-17` (**nêu tường minh 2 ca test riêng: `REQ-003` phiên bị bỏ output theo `wine-run-exe#REQ-006` trả `ReadFailed(canRetryRead = false)` không hiện "Thử tải lại", và `REQ-001` `sessionID` hợp lệ nằm ngoài top 50 vẫn mở và hiển thị như mục đang chọn tạm thời trong danh sách**).
- Layer and file boundary: `Sources/WinNestUsecase/LogViewerDiagnostics/LogViewerPorts.swift`, `Sources/WinNestUsecase/LogViewerDiagnostics/LoadLogSessionUseCase.swift`, `Sources/WinNestUsecase/LogViewerDiagnostics/RunLogDiagnosticsUseCase.swift`, `Tests/WinNestUsecaseTests/LogViewerDiagnostics/LogViewerFakes.swift`, `Tests/WinNestUsecaseTests/LogViewerDiagnostics/LogViewerUseCasesTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T001, `embed-wine/T002` (`LogSession`), `embed-wine/T003` (`ClockPort`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (usecase orchestration over pure ports).
- Human checkpoint: required; xác nhận chỉ nhận `sessionID`, tách `canRetryRead`, timeout 5s/10s và truyền `snapshot.verbatimText` sang `F3` offline trong post-code review.
- Shared contract and sync-back: định nghĩa `LogDiagnosticsPort` (`pending decision` chờ SDD nhóm `F`, chưa mutate `.sdd/shared_context.md`); `/sdd-trace --feature=log-viewer-diagnostics --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`).
- Post-code review: required (chuẩn).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003b — `LogViewerReadCoordinator` (Trục 1 Read/Refresh/Switch + `maxInFlightBackgroundReadTasks = 2` + Search)
- Intent reference: `REQ-001`–`REQ-012`, `NFR-01`, `NFR-02`, `W-01`; `PLAN.md` mục 2, 3, Q1, Q4.
- Input and expected outcome: Tạo `LogViewerReadCoordinator.swift` (≤ 200 dòng, gắn `/// @ears` trong `WinNestUsecase`): quản lý đủ 5 trạng thái Trục 1 (`Empty`, `Loading`, `Loaded`, `Truncated`, `ReadFailed`), `readRequestID`, quy tắc thống nhất `REQ-009`/`010` (**đổi phiên khi đang `Loading` huỷ lượt cũ & tăng `readRequestID`; bấm "Làm mới" lúc `Loading` bị bỏ qua**; khi làm mới xong ở `Loaded`/`Truncated` giữ `searchQuery` tìm lại qua `LogSearchEngine`, reset `activeMatchIndex` và phát tín hiệu cuộn cuối nhật ký), và hạn mức **`maxInFlightBackgroundReadTasks = 2`** (tối đa 1 lượt đọc hiện hành + tối đa 1 lượt nền cũ đang chờ thoát sau timeout 5s; **khi cả 2 slot đọc nền đều bận, chuyển `ReadFailed(canRetryRead = true)` kèm thông báo an toàn từ `LogViewerMessages` ("Đang chờ lượt đọc trước giải phóng, vui lòng thử lại sau") và nút "Thử tải lại" hoạt động lại ngay khi slot trống**). *(Điều kiện tách dự phòng: nếu trong `/add-execute` khối lượng vượt 3,5 giờ hoặc `LogViewerReadCoordinator.swift` sát 200 dòng thì tách riêng phần điều phối tìm kiếm `searchQuery` giữ & chạy lại sau làm mới sang file/task con riêng.)* Unit test đạt `AC-01`–`AC-10`, `AC-12` (**bắt buộc dùng `@Test(arguments:)` table-driven test cho bảng chuyển 5 trạng thái Trục 1, và ca test biên lượt A treo quá 5s → đổi sang phiên B thành công → quay lại A gặp đầy 2 slot nhận `ReadFailed(canRetryRead = true)` rồi "Thử tải lại" thành công ngay khi slot trống**); lưu ý mốc `NFR-02 ≤ 200 ms` qua port giả chỉ kiểm phần logic, số đo UI thật thực hiện ở T006.
- Layer and file boundary: `Sources/WinNestUsecase/LogViewerDiagnostics/LogViewerReadCoordinator.swift`, `Tests/WinNestUsecaseTests/LogViewerDiagnostics/LogViewerReadCoordinatorTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002, T003a.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (in-memory Axis-1 state machine & search coordination).
- Human checkpoint: required; rà soát sâu table-driven test 5 trạng thái, quy tắc "Làm mới" lúc `Loading` vs đổi phiên, và test biên `A treo > 5s → B → A` (`maxInFlightBackgroundReadTasks = 2`) trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=log-viewer-diagnostics --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required (**sâu** — đồng thời & chống race Trục 1).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T003c — `LogViewerFlowController` (Trục 2 `F3` Diagnostics + Copy PII/Clipboard + Close Screen Cleanup)
- Intent reference: `REQ-010`, `REQ-013`–`REQ-022`, `NFR-01`, `NFR-02`, `W-01`, `W-03`; `PLAN.md` mục 2, 3, Q3, Q4.
- Input and expected outcome: Tạo `LogViewerFlowController.swift` (≤ 200 dòng, gắn `/// @ears` trong `WinNestUsecase`): kết hợp `LogViewerReadCoordinator` với Trục 2 đủ 6 trạng thái (`Idle`, `Diagnosing`, `Diagnosed`, `NoIssueDetected`, `DiagnosisUnavailable`, `DiagnosisFailed`), `diagnosisRequestID` và bộ đếm độc lập **`maxInFlightDiagnosisTasks = 1`** (lượt `F3` treo quá 10s không chặn Trục 1 đọc/đổi phiên); tự kích hoạt `F3` offline khi Trục 1 vào `Loaded`/`Truncated`, **huỷ lượt `F3` cũ và chuyển về `Idle` khi đổi phiên, bấm "Làm mới", hoặc Trục 1 sang `Empty`/`ReadFailed`** (`REQ-019`); luồng bấm **"Sao chép"** chống bấm trùng (`isCopying`), gọi `LogCopyRedactor` + `ClipboardCopyPort`, phát phản hồi nhắc best-effort & nhắc thêm khi `Truncated`, xử lý lỗi clipboard giữ nguyên log (`REQ-013`/`014`); và luồng đóng màn hình D7 huỷ sạch mọi tác vụ đọc & chẩn đoán nền (`REQ-022`). Unit test đạt `AC-10` (huỷ `F3` khi đổi phiên/Làm mới/`Empty`/`ReadFailed`), `AC-13`, `AC-14`, `AC-15`, `AC-16`, `AC-17`, `AC-18` (**bắt buộc dùng `@Test(arguments:)` table-driven test cho 6 trạng thái Trục 2 và test biên `maxInFlightDiagnosisTasks = 1` độc lập với Trục 1**).
- Layer and file boundary: `Sources/WinNestUsecase/LogViewerDiagnostics/LogViewerFlowController.swift`, `Tests/WinNestUsecaseTests/LogViewerDiagnostics/LogViewerFlowControllerTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T002, T003b.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (in-memory Axis-2 diagnostics, copy & lifecycle coordination).
- Human checkpoint: required; rà soát sâu table-driven test 6 trạng thái Trục 2, huỷ `F3` trên đủ nhánh Làm mới/`Empty`/`ReadFailed`, độc lập `maxInFlightDiagnosisTasks = 1` và huỷ sạch khi đóng màn hình trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=log-viewer-diagnostics --diff`.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`).
- Post-code review: required (**sâu** — đồng bộ 2 trục, chống race `F3` & sao chép PII).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T004 — Infrastructure `LocalLogSessionReader` (`O_NOFOLLOW | O_NONBLOCK` + `fstat` + `F_GETPATH` + `pread`) & Stub `UnavailableLogDiagnosticsAdapter`
- Intent reference: `REQ-001`–`REQ-006`, `REQ-008`, `REQ-016`, `NFR-04`, `W-01`, `W-03`; `PLAN.md` mục 2, 3, Q1, Q3.
- Input and expected outcome: Tạo `LocalLogSessionReader.swift` (tương thích `LogStorePort`/`LogSession` của `embed-wine` không sửa file `embed-wine`): chỉ nhận `sessionID` (từ chối `/`, `\`, `..`, `\0`), phân giải tệp trong `realpath(logsRoot)` nhất quán `embed-wine`, mở bằng **`open(path, O_RDONLY | O_NOFOLLOW | O_NONBLOCK)`** → kiểm **`fstat(fd)`** (`S_ISREG` trước để loại ngay FIFO/device mà không treo syscall, lấy `st_size`) → kiểm **`fcntl(fd, F_GETPATH)`** nằm trong `realpath(logsRoot)` theo ranh giới `/` → đọc bằng **`pread`** trên cùng `fd` (`0 B` / `≤ 512 KiB` / `> 512 KiB` đuôi 512 KiB; 0 ghi/xoá, không tranh chấp `flock`) và `UnavailableLogDiagnosticsAdapter.swift` (`isAvailable = false` → trả `.unavailable` cho `DiagnosisUnavailable`, không có nhánh nào giả báo `NoIssueDetected`). Integration test trong `WinNestInfrastructureTests` đạt `AC-01`–`AC-06`, `AC-15`, `AC-18` (**bắt buộc có ca test chính tệp log là symlink, ca test symlink ở thư mục trung gian, ca test FIFO tạo bằng `mkfifo` trong thư mục tạm cô lập kiểm không bị treo `open()` — skip có điều kiện nếu môi trường không cho tạo FIFO, ca test từ chối thiếu quyền `chmod 000` bỏ qua khi `geteuid() == 0`, tệp không phải tệp thường, tệp `0 B`/`≤ 512 KiB`/`> 512 KiB` đọc trên cùng `fd`, tệp biến mất giữa chừng, tiếng Việt NFD/NFC, xác nhận không sửa tệp gốc, và test `UnavailableLogDiagnosticsAdapter` không giả báo `NoIssueDetected`**).
- Layer and file boundary: `Sources/WinNestInfrastructure/LogViewerDiagnostics/LocalLogSessionReader.swift`, `Sources/WinNestInfrastructure/LogViewerDiagnostics/UnavailableLogDiagnosticsAdapter.swift`, `Tests/WinNestInfrastructureTests/LogViewerDiagnostics/LocalLogSessionReaderTests.swift`, `Tests/WinNestInfrastructureTests/LogViewerDiagnostics/UnavailableLogDiagnosticsAdapterTests.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T003a, `embed-wine/T003` (`LogStorePort`), `embed-wine/T013c` (`FileLogStore`).
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, Foundation (`URL`, `FileManager`), Darwin/POSIX (`open`, `O_RDONLY`, `O_NOFOLLOW`, `O_NONBLOCK`, `fstat`, `fcntl(F_GETPATH)`, `realpath`, `pread`), Swift Testing; 3 lệnh swift.
- Scope category: none (100% read-only POSIX log reader & safe `F3` stub).
- Human checkpoint: required; rà soát sâu integration test `O_NOFOLLOW | O_NONBLOCK` (symlink file, symlink thư mục trung gian, FIFO không treo), `F_GETPATH` + `pread` trên cùng `fd` và stub `F3` trong post-code review.
- Shared contract and sync-back: tương thích read-only `embed-wine/LogStorePort`; stub `F3` giữ `pending decision` chờ SDD nhóm `F`; `/sdd-trace` N/A (Infra adapter).
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`).
- Post-code review: required (**sâu** — bảo mật POSIX `fd`/symlink/FIFO).
- Execution readiness: sequential-handoff (không trùng file boundary với T003b, T003c); direct; exclusive boundary trên.

### T005a — Interface `LogViewerViewModel` & `LogContentPaneView` (Chia đoạn mềm, Tìm kiếm `"1.000+"` & Sao chép)
- Intent reference: `REQ-005`–`REQ-014`, `REQ-020`–`REQ-022`, `NFR-02`, `NFR-03`, `W-02`; `PLAN.md` mục 2, 3, Q2.
- Input and expected outcome: Tạo `LogViewerViewModel.swift` (`@MainActor` Observable bọc mỏng `LogViewerFlowController`, 0 truy cập filesystem/AppKit trực tiếp) và `LogContentPaneView.swift` (hiển thị nguyên văn `verbatimText` chia đoạn mềm ≤ 4.096 ký tự/đoạn trong `LazyVStack` để không treo layout với dòng đơn dài 512 KiB không `\n`; thanh tìm kiếm hiển thị bộ đếm / `"1.000+"`, Trước/Sau, ghi chú phạm vi khi `Truncated`; nút **"Sao chép"** vô hiệu ở `Empty`/`Loading`/`ReadFailed`, phản hồi xác nhận nhắc best-effort & nhắc thêm khi `Truncated` — **ghi rõ giới hạn đã biết thao tác người dùng tự bôi đen bấm `Cmd+C` lấy nguyên văn bỏ qua lớp che của nút này**; cuộn cuối mặc định sau làm mới; 0 "Wine"/logo ở tiêu đề, nút, nhãn, tooltip, menu và accessibility label). Biên dịch và lint sạch bằng 3 lệnh swift.
- Layer and file boundary: `Sources/WinNestInterface/LogViewerDiagnostics/LogViewerViewModel.swift`, `Sources/WinNestInterface/LogViewerDiagnostics/LogContentPaneView.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T003c.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI/Observation; 3 lệnh swift.
- Scope category: none (thin view model & read-only log content UI).
- Human checkpoint: required; xác nhận `LazyVStack` chia đoạn mềm, thanh tìm kiếm `"1.000+"`, ghi chú `Cmd+C` nguyên văn và 0 "Wine"/logo ở tooltip/menu/accessibility trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace --feature=log-viewer-diagnostics --diff`.
- High-risk review route: N/A.
- Post-code review: required (chuẩn).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T005b — Interface `LogDiagnosticsSidebarView`, `LogViewerView` & `LogViewerDiagnosticsAssembly` (`NSPasteboard`)
- Intent reference: `REQ-001`–`REQ-022`, `W-03`; `PLAN.md` mục 2, 3, Q3, Q4.
- Input and expected outcome: Tạo `LogDiagnosticsSidebarView.swift` (bảng chẩn đoán 6 trạng thái độc lập Trục 1: `DiagnosisUnavailable` không có "Thử lại", `DiagnosisFailed` có "Thử lại", `Diagnosed` chỉ hiển thị mức độ/nguyên nhân/gợi ý thủ công và **không có nút sao chép riêng**, ghi chú rõ khi dựa trên phần đuôi `Truncated`), `LogViewerView.swift` (danh sách ≤ 50 phiên gần nhất + mục chọn tạm thời ngoài top 50 giữ nguyên tên app/`.exe` do người dùng đặt, nút "Làm mới" vô hiệu khi `Loading`, "Thử tải lại" chỉ hiện khi `canRetryRead = true`, gọi `onDisappear` huỷ sạch tác vụ nền, 0 "Wine"/logo ở toàn bộ UI/tooltip/menu/accessibility) và `LogViewerDiagnosticsAssembly.swift` (composition root tại `WinNestApp`: triển khai `NSPasteboardClipboardAdapter` — AppKit cô lập duy nhất ở `WinNestApp`, nối điểm mở `sessionID` từ `run-stop-app`/`wine-run-exe` và `Logs/` của `embed-wine` mà không sửa file nguồn đã khoá). **Kiểm biên dịch và lint sạch bằng 3 lệnh swift; hành vi tương tác UI thật cho `AC-09`/`AC-10` kiểm trực quan tại `T006` (logic cốt lõi đã unit-test ở `T003b`/`T003c`).**
- Layer and file boundary: `Sources/WinNestInterface/LogViewerDiagnostics/LogDiagnosticsSidebarView.swift`, `Sources/WinNestInterface/LogViewerDiagnostics/LogViewerView.swift`, `Sources/WinNestApp/LogViewerDiagnosticsAssembly.swift`.
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T004, T005a, `embed-wine/T013d` (`SystemClock`), `embed-wine/T015` (cửa sổ chính), `run-stop-app/T007b` (`RunStopAssembly`).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI, AppKit (chỉ trong `WinNestApp` cho `NSPasteboard`); 3 lệnh swift.
- Scope category: external side effect (chỉ ghi `NSPasteboard` khi người dùng bấm "Sao chép"; 0 thay đổi tệp log gốc).
- Human checkpoint: required; xác nhận cô lập `NSPasteboard` ở `WinNestApp`, bảng chẩn đoán không có nút sao chép riêng, nối `sessionID` không sửa file D2/`embed-wine` và 0 "Wine"/logo trong post-code review.
- Shared contract and sync-back: chạy `/sdd-trace --feature=log-viewer-diagnostics` và `/sdd-sync --feature=log-viewer-diagnostics` sau T005b.
- High-risk review route: Human Final Review (`Depth: DETAILED`, `Risk posture: elevated`).
- Post-code review: required (chuẩn).
- Execution readiness: sequential-handoff; direct; exclusive boundary trên.

### T006 — Kiểm thử tay trên macOS (Kho log mẫu cô lập, ghi nhận macOS & APFS, Human Checkpoint bắt buộc)
- Intent reference: `AC-01`–`AC-18`, `NFR-01` (tổng đọc 5s, `F3` 10s), `NFR-02` (đo thực tế ≤ 200 ms & tìm kiếm ≤ 150 ms), `NFR-03` (tệp > 512 KiB, dòng đơn dài 512 KiB không `\n`, byte UTF-8 hỏng, `\0`, bidi `U+202E`), `NFR-04` (tiếng Việt NFC/NFD & khoảng trắng), `REQ-020`, `REQ-021`.
- Input and expected outcome: **Chỉ dùng kho log mẫu cô lập (tệp 0 byte, tệp nhỏ có chữ "Wine", tệp > 512 KiB có UTF-8 ở biên cắt, tệp dòng đơn 512 KiB không `\n`, tệp chứa byte lỗi UTF-8/`\0`/bidi `U+202E`, symlink tệp/thư mục trung gian, FIFO thử nghiệm, tệp chứa mẫu PII đường dẫn/email/JWT/`sk-...`) — tuyệt đối không đụng kho `Logs/` thật của người dùng.** Sau khi nhận Human checkpoint cho phép rõ ràng, chạy checklist trực quan trên macOS kiểm chứng toàn bộ `AC-01`–`AC-18`, **ghi nhận đầy đủ môi trường kiểm thử (phiên bản macOS, định dạng ổ đĩa APFS case-sensitive hay case-insensitive)**, đo thực tế `NFR-01`/`NFR-02`, kiểm clipboard dán ra sau bấm "Sao chép" (đã che PII + nhắc best-effort/`Truncated`), kiểm VoiceOver/tooltip/menu xác nhận 0 "Wine"/logo. Ghi báo cáo vào `.sdd/reviews/manual-test-log-viewer-diagnostics-<ngày>.md` để Human duyệt.
- Layer and file boundary: `.sdd/reviews/manual-test-log-viewer-diagnostics-<ngày>.md` (không sửa source code).
- Owner and dependencies: Người 3 (`hyy04`); blockedBy: T005b.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: N/A (kiểm thử tay trên kho log mẫu cô lập với Human checkpoint bắt buộc; automated tests đã chạy đủ ở T001–T005b bằng 3 lệnh swift).
- Scope category: external side effect (ghi clipboard hệ thống trên dữ liệu mẫu; 0 thay đổi tệp log gốc).
- Human checkpoint: required; **bắt buộc Human cho phép rõ ràng trước khi bắt đầu T006** và duyệt báo cáo sau khi chạy.
- Shared contract and sync-back: `/sdd-sync --feature=log-viewer-diagnostics` sau T006; đồng bộ hợp đồng `LogDiagnosticsPort` (`F3`) khi Người 1 chốt SDD nhóm `F`.
- High-risk review route: Human Final Review theo `CONTEXT.md` (`Depth: DETAILED`, `Risk posture: elevated`, `SEC-01`, `DATA-01`).
- Post-code review: N/A (không đổi source code; post-code review của T001–T005b lập riêng tại `.sdd/reviews/post-code-log-viewer-diagnostics-<delivery>.md`).
- Execution readiness: single-owned; Human.

---

## 4. Thứ tự phụ thuộc và ước lượng

```text
[External: Merge PR chore/approve-agents-edit (AGENTS.md v2.1.0) + embed-wine/T001 + Re-approve Architecture Profile + embed-wine/T002,T003,T013c,T013d,T015 + wapp-file-association/T001 + run-stop-app/T007b]
  └→ T001 (Domain Models, LogTextPolicy UTF-8/Bidi/Chunking & Messages)
       ├─→ T002 (LogSearchEngine NFC/NFD & LogCopyRedactor O(n)) ─────────────────────────────────────────┐
       └─→ T003a (Ports + Fakes + Load 5s & Diagnostics 10s UseCases)                                     │
            ├─→ T004 (LocalLogSessionReader O_NOFOLLOW|O_NONBLOCK/fstat/F_GETPATH/pread & Stub F3) ───────┼─────────────┐
            └─→ T003b (LogViewerReadCoordinator: Trục 1 + Cap=2 + Search; cần cả T002 & T003a) ←──────────┤             │
                 └─→ T003c (LogViewerFlowController: Trục 2 F3 + Copy + Close; cần cả T002 & T003b) ←─────┘             │
                      └─→ T005a (ViewModel + Soft-Chunked LogContentPaneView) ──────────────────────────────────────────┼→ T005b (Sidebar/View + NSPasteboard Assembly) → T006 (Manual macOS Test)
  (T004 có file boundary độc lập với T003b/T003c nhưng ở chế độ direct sequential-handoff cho 1 người hyy04 vẫn thực thi tuần tự sau T003a; T005b phụ thuộc đồng thời T004 + T005a + embed-wine/T013d,T015 + run-stop-app/T007b)
```

| Nhóm | Task | Ước lượng | Post-code review |
| :--- | :--- | :--- | :--- |
| Domain & Shared (Models, UTF-8/Bidi/Chunking, Messages) | T001 (3) | 3 giờ | Có (chuẩn) |
| Domain Search NFC/NFD & Linear-Time PII Redactor | T002 (3) | 3 giờ | Có (sâu) |
| Usecase (Ports/UseCases, Trục 1 Coordinator, Trục 2 FlowController) | T003a (3), T003b (3,5), T003c (3) | 9,5 giờ | T003a: chuẩn; T003b/T003c: sâu |
| Infrastructure (POSIX Atomic Reader & Stub `F3`) | T004 (3,5) | 3,5 giờ | Có (sâu) |
| Interface & App Assembly (`T005a`/`T005b`) | T005a (3), T005b (3) | 6 giờ | Có (chuẩn) |
| Manual macOS test (kho log mẫu cô lập, ghi macOS/APFS) | T006 (3) | 3 giờ | N/A |
| **Tổng 9 task** | **Tất cả ≤ 3,5 giờ (`within-guideline`)** | **28 giờ** | **4 sâu / 4 chuẩn / 1 N/A** |

*(Ước lượng là sizing signal chưa tính thời gian review; không có task nào vượt 3,5 giờ và không cần sizing exception. Toàn bộ task code `T001`–`T005b` dùng `sequential-handoff` nhất quán cho 1 người phụ trách `hyy04` ở chế độ `direct`, riêng `T004` vẫn giữ ranh giới file hoàn toàn không trùng với `T003b`/`T003c`.)*

### Bảng ánh xạ `AC-01`–`AC-18` → Task (18/18 AC)

| AC | Task kiểm chứng | AC | Task kiểm chứng | AC | Task kiểm chứng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AC-01 | T003a, T003b, T004, T005b, T006 | AC-07 | T001, T003b, T005a, T006 | AC-13 | T002, T003c, T005a, T006 |
| AC-02 | T003a, T003b, T004, T006 | AC-08 | T003a, T003b, T006 | AC-14 | T003c, T005a, T006 |
| AC-03 | T003a, T003b, T004, T006 | AC-09 | T003b, T005a, T005b, T006 | AC-15 | T003a, T003c, T004, T005b, T006 |
| AC-04 | T003a, T003b, T004, T006 | AC-10 | T003b, T003c, T006 | AC-16 | T003a, T003c, T005b, T006 |
| AC-05 | T003a, T003b, T004, T005a, T006 | AC-11 | T001, T005a, T005b, T006 | AC-17 | T003a, T003c, T005b, T006 |
| AC-06 | T001, T003b, T004, T005a, T006 | AC-12 | T002, T003b, T005a, T006 | AC-18 | T001, T002, T003c, T004, T005b, T006 |

---

## 5. Rủi ro giao hàng

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| `embed-wine/T001`, merge PR `chore/approve-agents-edit` hoặc các task dùng chung (`embed-wine/T002`, `T003`, `T013c`, `T013d`, `T015`, `wapp-file-association/T001`, `run-stop-app/T007b`) chậm hoàn tất | Cao | Đóng băng sẵn trọn bộ `CONTEXT`, `SPEC`, `PLAN`, `TASKS` của D7; chuẩn bị trước kho log mẫu cô lập cho T006 trong lúc chờ. |
| Nhóm `F` (`F3`) chưa có SDD/triển khai thật tại thời điểm D7 chạy thử | Cao | Ship `UnavailableLogDiagnosticsAdapter` ở T004 (`AC-15`, test không giả báo `NoIssueDetected`); toàn bộ nhánh `Diagnosed`/`NoIssueDetected`/`DiagnosisFailed` + ghi chú `Truncated` kiểm 100% qua port giả ở T003a/T003c; đồng bộ hợp đồng qua `/sdd-sync` khi Người 1 chốt SDD nhóm `F`. |
| Lỗi bảo mật POSIX (`O_NOFOLLOW | O_NONBLOCK`, symlink thư mục trung gian, FIFO), ReDoS bộ lọc PII hoặc lệch chỉ số NFD | Cao | Bắt buộc post-code review mức **sâu** cho `T002`, `T003b`, `T003c`, `T004` với bảng test PII, test NFD/NFC đúng `Range`, test `A treo > 5s → B → A` và integration test symlink/FIFO trên macOS. |
| Phụ thuộc máy macOS có Swift 6 để chạy 3 lệnh swift, `NSPasteboard` và test POSIX `F_GETPATH`/`O_NOFOLLOW` (`ENG-03`) | Cao | **Kết quả `swift test` kiểm `F_GETPATH`/`O_NOFOLLOW` chỉ có giá trị trên macOS (tuyệt đối không dùng kết quả chạy thử từ Linux để đánh dấu đạt)**; chỉ đánh dấu hoàn tất task khi có kết quả chạy thật 3 lệnh swift trên macOS (hoặc CI macOS đã verify); **chủ động lên lịch mượn/chạy máy Mac sớm cho `T006` vì chỉ 1/4 thành viên có máy Mac**; T006 ghi rõ phiên bản macOS + APFS case-sensitive/insensitive trên kho log mẫu cô lập sau Human checkpoint. |

---

## Current Handoff State

Chưa có Execution Record hoặc Action Record. `/add-execute` ghi tại đây sau khi `TASKS.md` được `APPROVED` và các điều kiện mục 2 hoàn tất.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/log-viewer-diagnostics/TASKS.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`) — 9 task atomic (`T001`, `T002`, `T003a`, `T003b`, `T003c`, `T004`, `T005a`, `T005b`, `T006`), tổng ước lượng 28 giờ, mọi task ≤ 3,5 giờ (`within-guideline`), phủ đủ 18/18 AC
- Recommendation: Người 3 (`hyy04`) xem xét và duyệt `.sdd/features/log-viewer-diagnostics/TASKS.md` v1.0.0 bằng `/sdd-review --feature=log-viewer-diagnostics --artifact=tasks --status=APPROVED ...`; sau đó hoàn tất chuỗi kiểm định `/sdd-audit --feature=log-viewer-diagnostics`, `/sdd-trace --feature=log-viewer-diagnostics --diff`, `/sdd-sync --feature=log-viewer-diagnostics` và `/git-validate --scope=commit --feature=log-viewer-diagnostics`. Chỉ chạy `/add-execute --feature=log-viewer-diagnostics --task=T001` sau khi `TASKS.md` đạt `APPROVED` **và** các điều kiện mục 2 hoàn tất.
- Evidence: `.sdd/features/log-viewer-diagnostics/PLAN.md` v1.0.0 (`APPROVED`, `hyy04`, `2026-12-07T15:51:02+07:00`); `.sdd/features/log-viewer-diagnostics/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-07T15:42:02+07:00`); `.sdd/features/log-viewer-diagnostics/CONTEXT.md` v0.1.0 (`APPROVED`); `.sdd/reviews/lint-log-viewer-diagnostics.md` (`PASS & APPROVED`, `W-01`–`W-03`); đối chiếu trực tiếp mã task `blockedBy` từ `.sdd/features/embed-wine/TASKS.md` (`T001`, `T002`, `T003`, `T013c`, `T013d`, `T015`), `.sdd/features/wapp-file-association/TASKS.md` (`T001`) và `.sdd/features/run-stop-app/TASKS.md` (`T007b`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0).
- Risks and assumptions: Toàn bộ task code `T001`–`T005b` đang bị chặn bởi mục 2 (không áp ngoại lệ `ENG-03` và không dùng lệnh `UNVERIFIED`); đã tách `T003b`/`T003c` và `T005a`/`T005b` để mọi task ≤ 3,5 giờ và mỗi file ≤ 200 dòng; áp dụng post-code review mức **sâu** cho `T002`/`T003b`/`T003c`/`T004`; `T006` chỉ dùng kho log mẫu cô lập sau Human checkpoint và ghi nhận phiên bản macOS + APFS; chưa mutate `.sdd/shared_context.md`.
- Alternatives considered: (1) Gộp Trục 1 và Trục 2 trong một task `T003b` — bị loại theo Q4 để giữ mọi task ≤ 3,5 giờ và file ≤ 200 dòng; (2) Tạo `WinNestInterfaceTests` — bị loại vì ngoài 3 test target trong profile mục 2.1; (3) Sửa trực tiếp file nguồn `embed-wine`/D2/C4 — bị loại để bảo toàn artifact đã khoá.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/log-viewer-diagnostics/TASKS.md` v1.0.0 qua `/sdd-review` (lưu ý: phê duyệt `TASKS.md` chưa cấp execution grant; `/add-execute` chỉ chạy sau khi các điều kiện mục 2 hoàn tất).

## Human Final Review

- Status: APPROVED
- Decision: Duyet TASKS.md v1.0.0 (9 task <= 3.5h, 18/18 AC, da doi chieu du 8 ma blockedBy cheo feature va bo sung day du tieu chi test)
- Reviewer: hyy04
- Reviewed at: 2026-12-07T15:59:23+07:00
- Follow-up: Chay /sdd-audit, /sdd-trace --diff va /sdd-sync cho log-viewer-diagnostics
