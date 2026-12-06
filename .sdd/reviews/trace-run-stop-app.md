# SDD Trace — run-stop-app

- Ngày: 2026-12-06
- Phạm vi: `--feature=run-stop-app --diff` (truy vết toàn bộ `REQ-001`–`REQ-025`, `NFR-01`–`NFR-04`, `AC-01`–`AC-18` từ `SPEC.md` v1.0.0 đến `PLAN.md` v1.0.0, `TASKS.md` v1.0.0, code/test và shared contract)
- Kết quả: **PASS / COVERED (mức đặc tả & kế hoạch)** — 25/25 `REQ`, 4/4 `NFR`, 18/18 `AC` đều được truy vết đầy đủ `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code. Code & test execution là `N/A` do chưa có mã nguồn Swift (`0/10` task chạy; `Package.swift` và `Sources/` chưa khởi tạo, `src/`/`tests/` chỉ còn `.gitkeep` từ template cũ).

---

## 1. Requirement Traceability Matrix (RTM)

| Requirement ID | Spec Version | Plan Component | Task ID | Code Location (`@ears`) | Test Status | Coverage/Consistency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `REQ-001` | v1.0.0 (NEW) | `RunStopModels`, `RunStopPolicy`, `RunStopFlowController`, `AppRunControlsView` | `T001`, `T004`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-01` chờ T001/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-002` | v1.0.0 (NEW) | `RunStopPolicy`, `LaunchAppFromListUseCase`, `RunStopFlowController`, `DeleteLockSyncAdapter` | `T001`, `T003a`, `T004`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-02` chờ T001/T003a/T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-003` | v1.0.0 (NEW) | `RunStopPolicy`, `LaunchAppFromListUseCase`, `AppRunControlsView` | `T001`, `T003a`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-03` chờ T001/T007b) | COVERED (Spec→Plan→Tasks) |
| `REQ-004` | v1.0.0 (NEW) | `ResolveExecutableUseCase`, `LaunchAppFromListUseCase`, `WineRunExeLauncherAdapter` | `T002`, `T003a`, `T006`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-04` chờ T002/T003a/T006/T008) | COVERED (Spec→Plan→Tasks) |
| `REQ-005` | v1.0.0 (NEW) | `ResolveExecutableUseCase`, `RunStopFlowController`, `JSONRememberedExecutableStore` | `T002`, `T004`, `T005`, `T007a`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-05` chờ T002/T005) | COVERED (Spec→Plan→Tasks) |
| `REQ-006` | v1.0.0 (NEW) | `ResolveExecutableUseCase`, `JSONRememberedExecutableStore`, `LocalExecutableContainmentValidator` | `T002`, `T005`, `T008` | N/A (chưa triển khai) | N/A (`AC-06` chờ T002/T005) | COVERED (Spec→Plan→Tasks) |
| `REQ-007` | v1.0.0 (NEW) | `ResolveExecutableUseCase`, `JSONRememberedExecutableStore` | `T002`, `T005`, `T008` | N/A (chưa triển khai) | N/A (`AC-07` chờ T002/T005) | COVERED (Spec→Plan→Tasks) |
| `REQ-008` | v1.0.0 (NEW) | `ResolveExecutableUseCase`, `LaunchAppFromListUseCase`, `DeleteLockSyncAdapter` | `T002`, `T003a`, `T006`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-08` chờ T002/T003a) | COVERED (Spec→Plan→Tasks) |
| `REQ-009` | v1.0.0 (NEW) | `LaunchAppFromListUseCase`, `DeleteLockSyncAdapter` | `T003a`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-09` chờ T003a) | COVERED (Spec→Plan→Tasks) |
| `REQ-010` | v1.0.0 (NEW) | `LaunchAppFromListUseCase`, `RunStopFlowController`, `AppRunControlsView` | `T003a`, `T004`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-10` chờ T003a/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-011` | v1.0.0 (NEW) | `LaunchAppFromListUseCase`, `RunStopFlowController`, `WineRunExeLauncherAdapter` | `T003a`, `T004`, `T006`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-04` chờ T003a/T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-012` | v1.0.0 (NEW) | `LaunchAppFromListUseCase`, `RunStopMessages`, `AppRunControlsView` | `T001`, `T003a`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-11` chờ T001/T003a) | COVERED (Spec→Plan→Tasks) |
| `REQ-013` | v1.0.0 (NEW) | `StopAppFromListUseCase`, `RunStopFlowController`, `WineRunExeLauncherAdapter` | `T003b`, `T004`, `T006`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-12` chờ T003b/T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-014` | v1.0.0 (NEW) | `StopAppFromListUseCase`, `RunStopFlowController`, `StopConfirmationDialog` | `T003b`, `T004`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-13` chờ T003b/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-015` | v1.0.0 (NEW) | `StopAppFromListUseCase`, `RunStopFlowController`, `StopConfirmationDialog` | `T003b`, `T004`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-13`, `AC-14` chờ T003b/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-016` | v1.0.0 (NEW) | `StopAppFromListUseCase`, `StopTimeoutRunner`, `RunStopFlowController` | `T003b`, `T004`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-13` chờ T003b/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-017` | v1.0.0 (NEW) | `StopAppFromListUseCase`, `StopTimeoutRunner`, `RunStopFlowController`, `AppRunControlsView` | `T003b`, `T004`, `T006`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-13` chờ T003b/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-018` | v1.0.0 (NEW) | `StopAppFromListUseCase`, `RunStopFlowController`, `StopConfirmationDialog` | `T003b`, `T004`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-13`, `AC-14` chờ T003b/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-019` | v1.0.0 (NEW) | `StopAppFromListUseCase`, `StopTimeoutRunner` | `T003b`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-14` chờ T003b) | COVERED (Spec→Plan→Tasks) |
| `REQ-020` | v1.0.0 (NEW) | `StopAppFromListUseCase`, `UnavailableProcessStopService`, `StopConfirmationDialog` | `T003b`, `T006`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-14` chờ T003b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-021` | v1.0.0 (NEW) | `RunStopPolicy`, `StopAppFromListUseCase`, `RunStopFlowController` | `T001`, `T003b`, `T004`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-15` chờ T003b/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-022` | v1.0.0 (NEW) | `RunStopPolicy`, `StopAppFromListUseCase`, `UnavailableProcessStopService` | `T001`, `T003b`, `T004`, `T006`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-15` chờ T003b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-023` | v1.0.0 (NEW) | `RunStopPolicy`, `RunStopFlowController` | `T001`, `T004`, `T008` | N/A (chưa triển khai) | N/A (`AC-16` chờ T001/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-024` | v1.0.0 (NEW) | `RunStopMessages`, `AppRunControlsView`, `StopConfirmationDialog` | `T001`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-11`, `AC-17` chờ T001/T007b) | COVERED (Spec→Plan→Tasks) |
| `REQ-025` | v1.0.0 (NEW) | `RunStopMessages`, `AppRunControlsView`, `StopConfirmationDialog` | `T001`, `T007b`, `T008` | N/A (chưa triển khai) | N/A (`AC-17` chờ T001/T007b) | COVERED (Spec→Plan→Tasks) |

*Truy vết NFR:* `NFR-01` → `T003b`, `T008` (`AC-13`, `AC-14`); `NFR-02` → `T003a`, `T004` *(logic điều phối)*, `T008` *(UI thật)* (`AC-04`, `AC-13`); `NFR-03` → `T002`, `T005` (`AC-06`, `AC-07`); `NFR-04` → `T005`, `T006`, `T008` (`AC-18`).

---

## 2. Requirement Impact Analysis (`--diff`)

- **Diff nguồn:** `.sdd/features/run-stop-app/SPEC.md` v1.0.0 (`APPROVED & LOCKED`) là bản đặc tả khởi tạo mới của feature `run-stop-app` (chưa có phiên bản trước đó và chưa có mã Swift trong `Sources/` hoặc `Tests/`).
- **Ảnh hưởng lên code/test hiện có:** Không có file code hoặc test nào bị hỏng liên kết (`0` broken trace, `0` `IMPL OUTDATED`).
- **Ảnh hưởng lên downstream SDD artifact:** `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) đều sinh trực tiếp từ `SPEC.md` v1.0.0 và phủ trọn bộ 25/25 `REQ`, 4/4 `NFR`, 18/18 `AC`.

---

## 3. Consistency, Gap & Orphan Detection

| Kiểm tra | Kết quả | Evidence |
| :--- | :--- | :--- |
| Plan / Tasks `STALE` | **PASS (0 STALE)** | Cả `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) tham chiếu đúng `SPEC.md` v1.0.0 (`APPROVED & LOCKED`) và khớp `Feature Lock`. |
| Task `[x]` thiếu Action Record / checkpoint | **PASS (0 thiếu)** | 0/10 task đã thực thi (`Current Handoff State` chưa có Execution Record). |
| Shared contract `DRIFT` | **PASS (0 DRIFT)** | `CONTEXT.md`, `SPEC.md`, `PLAN.md` (mục 6, Q1–Q4) và `TASKS.md` (mục 1) đồng nhất ghi D1 `library.json` read-only compatible, D5 `RunningAppStatusPort`/`InMemoryRunningAppRegistry` compatible 1-1, và A7 `ProcessStopServicePort` giữ `pending decision` (owner: Người 3 `hyy04`) chưa đóng băng trong `.sdd/shared_context.md`. *(Lưu ý: `.sdd/README.md` dòng 23 cần chạy `/sdd-sync --feature=run-stop-app` để gỡ W-01 của `audit-run-stop-app.md`.)* |
| Review evidence stale | **PASS (0 stale)** | `CONTEXT.md`, `SPEC.md` (`APPROVED & LOCKED`), `lint-run-stop-app.md`, `PLAN.md`, `TASKS.md`, `audit-run-stop-app.md` đều có `Human Final Review: APPROVED` và không đổi nội dung sau khi duyệt. |
| Untraced requirements / Orphan code | **PASS (0 gap, 0 orphan)** | 25/25 `REQ`, 4/4 `NFR`, 18/18 `AC` đã ánh xạ đầy đủ; 0 file `.swift` hiện hữu (`Package.swift` và `Sources/` chưa tồn tại, `src/`/`tests/` chỉ còn `.gitkeep`). |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/trace-run-stop-app.md` — báo cáo `/sdd-trace --feature=run-stop-app --diff` (truy vết `REQ-001`–`REQ-025`, `NFR-01`–`NFR-04`, `AC-01`–`AC-18`)
- Recommendation: Chấp nhận báo cáo truy vết **COVERED** (mức tài liệu `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code) bằng `/sdd-review --target=.sdd/reviews/trace-run-stop-app.md --status=APPROVED ...`; tiếp theo chạy `/sdd-sync --feature=run-stop-app` để đồng bộ `.sdd/README.md` (gỡ W-01 của `audit-run-stop-app.md`). Sau khi triển khai code ở `T001`–`T007b`, chạy lại `/sdd-trace --feature=run-stop-app --diff` để xác minh trực tiếp `@ears` và kết quả `swift test`.
- Evidence: Đối chiếu trực tiếp `.sdd/features/run-stop-app/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/{lint,audit}-run-stop-app.md`, `.sdd/shared_context.md`, `.sdd/README.md` và xác nhận `Package.swift` = vắng, `Sources/` = vắng, `src/`/`tests/` chỉ chứa `.gitkeep`.
- Risks and assumptions: Truy vết hiện tại chỉ chứng minh độ phủ `SPEC` → `PLAN` → `TASKS` (mức đặc tả/kế hoạch), không thay thế truy vết `@ears` và kết quả `swift test` sau khi viết code; hợp đồng A7 `ProcessStopServicePort` vẫn đang `pending decision` chờ A7 có SDD.
- Alternatives considered: Đánh dấu `MISSING TEST` khi chưa có code — không áp dụng vì 0/10 task đã thực thi và bộ thay đổi hiện tại là tài liệu SDD (docs-only); sẽ đánh `MISSING TEST` nếu có mã nguồn nhưng thiếu test ở giai đoạn `/add-execute`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/trace-run-stop-app.md` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Xac nhan ket qua truy vet COVERED (25/25 REQ, 4/4 NFR, 18/18 AC, 0 STALE, 0 DRIFT) o muc Spec->Plan->Tasks cho run-stop-app
- Reviewer: hyy04
- Reviewed at: 2026-12-06T21:42:19+07:00
- Follow-up: /sdd-review --target=.sdd/reviews/sync-run-stop-app.md
