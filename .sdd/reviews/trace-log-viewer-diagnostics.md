# SDD Trace — log-viewer-diagnostics

- Ngày: 2026-12-07
- Phạm vi: `--feature=log-viewer-diagnostics --diff` (truy vết toàn bộ `REQ-001`–`REQ-022`, `NFR-01`–`NFR-04`, `AC-01`–`AC-18` từ `SPEC.md` v1.0.0 đến `PLAN.md` v1.0.0, `TASKS.md` v1.0.0, code/test và shared contract)
- Kết quả: **PASS / COVERED (mức đặc tả & kế hoạch)** — 22/22 `REQ`, 4/4 `NFR`, 18/18 `AC` đều được truy vết đầy đủ `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code. Code & test execution là `N/A` do chưa có mã nguồn Swift (`0/9` task chạy; `Package.swift` và `Sources/` chưa khởi tạo, `src/`/`tests/` chỉ còn `.gitkeep` từ template cũ).

---

## 1. Requirement Traceability Matrix (RTM)

| Requirement ID | Spec Version | Plan Component | Task ID | Code Location (`@ears`) | Test Status | Coverage/Consistency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `REQ-001` | v1.0.0 (NEW) | `LoadLogSessionUseCase`, `LocalLogSessionReader`, `LogViewerReadCoordinator`, `LogViewerView` | `T003a`, `T003b`, `T004`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-01` chờ T003a/T003b/T004/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-002` | v1.0.0 (NEW) | `LoadLogSessionUseCase`, `LocalLogSessionReader`, `LogViewerReadCoordinator` | `T003a`, `T003b`, `T004`, `T006` | N/A (chưa triển khai) | N/A (`AC-02` chờ T003a/T003b/T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-003` | v1.0.0 (NEW) | `LoadLogSessionUseCase`, `LocalLogSessionReader`, `LogViewerReadCoordinator` | `T003a`, `T003b`, `T004`, `T006` | N/A (chưa triển khai) | N/A (`AC-03` chờ T003a/T003b/T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-004` | v1.0.0 (NEW) | `LocalLogSessionReader` (`O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK`/`fstat`/`F_GETPATH`/`pread`), `LoadLogSessionUseCase` | `T003a`, `T003b`, `T004`, `T006` | N/A (chưa triển khai) | N/A (`AC-04` chờ T003a/T003b/T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-005` | v1.0.0 (NEW) | `LocalLogSessionReader`, `LoadLogSessionUseCase`, `LogViewerReadCoordinator`, `LogContentPaneView` | `T003a`, `T003b`, `T004`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-05` chờ T003a/T003b/T004/T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-006` | v1.0.0 (NEW) | `LocalLogSessionReader`, `LogTextPolicy`, `LogViewerReadCoordinator` | `T001`, `T003b`, `T004`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-06` chờ T001/T003b/T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-007` | v1.0.0 (NEW) | `LogTextPolicy` (`U+FFFD`, `\0`, bidi `U+202E`), `LogViewerReadCoordinator` | `T001`, `T003b`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-07` chờ T001/T003b/T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-008` | v1.0.0 (NEW) | `LoadLogSessionUseCase` (5s), `LogViewerReadCoordinator` (`maxInFlightBackgroundReadTasks = 2`) | `T003a`, `T003b`, `T006` | N/A (chưa triển khai) | N/A (`AC-08` chờ T003a/T003b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-009` | v1.0.0 (NEW) | `LogViewerReadCoordinator`, `LogContentPaneView`, `LogViewerView` | `T003b`, `T005a`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-09` chờ T003b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-010` | v1.0.0 (NEW) | `LogViewerReadCoordinator` (`readRequestID`), `LogViewerFlowController` (`diagnosisRequestID`, `isCopying`) | `T003b`, `T003c`, `T006` | N/A (chưa triển khai) | N/A (`AC-09`, `AC-10`, `AC-17` chờ T003b/T003c/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-011` | v1.0.0 (NEW) | `LogTextPolicy`, `LogContentPaneView` | `T001`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-05`, `AC-11` chờ T001/T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-012` | v1.0.0 (NEW) | `LogSearchEngine` (`String.range(of:options:[.caseInsensitive])`), `LogViewerReadCoordinator`, `LogContentPaneView` | `T002`, `T003b`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-12` chờ T002/T003b/T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-013` | v1.0.0 (NEW) | `LogCopyRedactor` (tuyến tính `O(n)`), `LogViewerFlowController`, `LogContentPaneView`, `NSPasteboardClipboardAdapter` | `T002`, `T003c`, `T005a`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-13` chờ T002/T003c/T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-014` | v1.0.0 (NEW) | `LogViewerFlowController`, `LogViewerMessages`, `LogContentPaneView`, `NSPasteboardClipboardAdapter` | `T001`, `T003c`, `T005a`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-14` chờ T003c/T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-015` | v1.0.0 (NEW) | `RunLogDiagnosticsUseCase`, `LogViewerFlowController` | `T003a`, `T003c`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-15`, `AC-16` chờ T003a/T003c/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-016` | v1.0.0 (NEW) | `RunLogDiagnosticsUseCase`, `UnavailableLogDiagnosticsAdapter`, `LogDiagnosticsSidebarView` | `T003a`, `T003c`, `T004`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-15` chờ T003a/T003c/T004/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-017` | v1.0.0 (NEW) | `RunLogDiagnosticsUseCase`, `LogViewerFlowController`, `LogDiagnosticsSidebarView` | `T003a`, `T003c`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-16` chờ T003a/T003c/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-018` | v1.0.0 (NEW) | `RunLogDiagnosticsUseCase` (10s), `LogViewerFlowController` (`maxInFlightDiagnosisTasks = 1`) | `T003a`, `T003c`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-17` chờ T003a/T003c/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-019` | v1.0.0 (NEW) | `LogViewerFlowController` (huỷ `F3` khi đổi phiên/Làm mới/`Empty`/`ReadFailed`) | `T003c`, `T006` | N/A (chưa triển khai) | N/A (`AC-10` chờ T003c/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-020` | v1.0.0 (NEW) | `LogViewerMessages`, `LogContentPaneView`, `LogDiagnosticsSidebarView`, `LogViewerView` | `T001`, `T005a`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-11` chờ T001/T005a/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-021` | v1.0.0 (NEW) | `LogViewerMessages`, `LogViewerFlowController`, `LogViewerView` | `T001`, `T003c`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-18` chờ T001/T003c/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-022` | v1.0.0 (NEW) | `LogViewerFlowController`, `LocalLogSessionReader`, `LogSearchEngine`, `LogViewerView` | `T002`, `T003c`, `T004`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-18` chờ T002/T003c/T004/T005b/T006) | COVERED (Spec→Plan→Tasks) |

*Truy vết NFR:* `NFR-01` → `T003a`, `T003b`, `T003c`, `T006` (`AC-08`, `AC-17`); `NFR-02` → `T002` *(≤ 150 ms / ≤ 200 ms trên 512 KiB)*, `T003b`/`T003c` *(logic ≤ 200 ms qua port giả)*, `T006` *(đo UI thật macOS)* (`AC-05`, `AC-09`, `AC-12`, `AC-13`, `AC-14`); `NFR-03` → `T001`, `T004`, `T005a`, `T006` (`AC-06`, `AC-07`); `NFR-04` → `T002`, `T004`, `T006` (`AC-18`).

---

## 2. Requirement Impact Analysis (`--diff`)

- **Diff nguồn:** `.sdd/features/log-viewer-diagnostics/SPEC.md` v1.0.0 (`APPROVED & LOCKED`) là bản đặc tả khởi tạo mới của feature `log-viewer-diagnostics` (chưa có phiên bản trước đó và chưa có mã Swift trong `Sources/` hoặc `Tests/`).
- **Ảnh hưởng lên code/test hiện có:** Không có file code hoặc test nào bị hỏng liên kết (`0` broken trace, `0` `IMPL OUTDATED`).
- **Ảnh hưởng lên downstream SDD artifact:** `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) đều sinh trực tiếp từ `SPEC.md` v1.0.0 và phủ trọn bộ 22/22 `REQ`, 4/4 `NFR`, 18/18 `AC` trên 9 task atomic (`T001`–`T006`).

---

## 3. Consistency, Gap & Orphan Detection

| Kiểm tra | Kết quả | Evidence |
| :--- | :--- | :--- |
| Plan / Tasks `STALE` | **PASS (0 STALE)** | Cả `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) tham chiếu đúng `SPEC.md` v1.0.0 (`APPROVED & LOCKED`) và khớp `Feature Lock`. |
| Task `[x]` thiếu Action Record / checkpoint | **PASS (0 thiếu)** | 0/9 task đã thực thi (`Current Handoff State` chưa có Execution Record). |
| Shared contract `DRIFT` | **PASS (0 DRIFT)** | `CONTEXT.md`, `SPEC.md`, `PLAN.md` (mục 6, 11) và `TASKS.md` (mục 1, 2, 3) đồng nhất: tương thích read-only với `embed-wine` (`LogSession`, `LogStorePort`, `ClockPort`, `Logs/`), tái sử dụng `maskPathForLog` của C4, tiếp nhận `sessionID` từ D2/A2 (không sửa file nguồn các feature khác); hợp đồng `LogDiagnosticsPort` (`F3` 100% offline, tuân thủ `wine-run-exe#REQ-011`, không trích PII/stack trace thô) giữ `pending decision` (owner phía D7: Người 3 `hyy04`) chưa đóng băng trong `.sdd/shared_context.md`. |
| Review evidence stale | **PASS (0 stale)** | `CONTEXT.md`, `SPEC.md` (`APPROVED & LOCKED`), `lint-log-viewer-diagnostics.md`, `PLAN.md`, `TASKS.md` đều có `Human Final Review: APPROVED` và không đổi nội dung sau khi duyệt; `.sdd/reviews/audit-log-viewer-diagnostics.md` hiện ở trạng thái `PENDING` (cần duyệt qua `/sdd-review` trước commit/PR). |
| Untraced requirements / Orphan code | **PASS (0 gap, 0 orphan)** | 22/22 `REQ`, 4/4 `NFR`, 18/18 `AC` đã ánh xạ đầy đủ; 0 file `.swift` hiện hữu (`Package.swift` và `Sources/` chưa tồn tại, `src/`/`tests/` chỉ còn `.gitkeep`). |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/trace-log-viewer-diagnostics.md` — báo cáo `/sdd-trace --feature=log-viewer-diagnostics --diff` (truy vết `REQ-001`–`REQ-022`, `NFR-01`–`NFR-04`, `AC-01`–`AC-18`)
- Recommendation: Chấp nhận báo cáo truy vết **COVERED** (mức tài liệu `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code) bằng `/sdd-review --target=.sdd/reviews/trace-log-viewer-diagnostics.md --status=APPROVED ...`; duyệt đủ cả 3 báo cáo (`audit`, `trace`, `sync`) trước `/git-validate --scope=commit --feature=log-viewer-diagnostics`. Sau khi triển khai code ở `T001`–`T005b`, chạy lại `/sdd-trace --feature=log-viewer-diagnostics --diff` để xác minh trực tiếp `@ears` và kết quả `swift test` trên macOS.
- Evidence: Đối chiếu trực tiếp `.sdd/features/log-viewer-diagnostics/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/{lint,audit}-log-viewer-diagnostics.md`, `.sdd/shared_context.md`, `.sdd/README.md` và xác nhận `Package.swift` = vắng, `Sources/` = vắng, `src/`/`tests/` chỉ chứa `.gitkeep`.
- Risks and assumptions: Truy vết hiện tại chỉ chứng minh độ phủ `SPEC` → `PLAN` → `TASKS` (mức đặc tả/kế hoạch), không thay thế truy vết `@ears` và kết quả `swift test` trên macOS sau khi viết code; hợp đồng `LogDiagnosticsPort` (`F3`) vẫn đang `pending decision` chờ Người 1 chốt SDD nhóm `F`.
- Alternatives considered: Đánh dấu `MISSING TEST` khi chưa có code — không áp dụng vì 0/9 task đã thực thi và bộ thay đổi hiện tại là tài liệu SDD (docs-only); sẽ đánh `MISSING TEST` nếu có mã nguồn nhưng thiếu test ở giai đoạn `/add-execute`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/trace-log-viewer-diagnostics.md` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua sdd-trace COVERED (22/22 REQ, 4/4 NFR, 18/18 AC, 0 STALE, 0 DRIFT)
- Reviewer: hyy04
- Reviewed at: 2026-12-07T16:03:57+07:00
- Follow-up: Duyet sync-log-viewer-diagnostics.md
