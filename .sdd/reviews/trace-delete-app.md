# SDD Trace — delete-app

- Ngày: 2026-12-05
- Phạm vi: `--feature=delete-app --diff` (truy vết toàn bộ `REQ-001`–`REQ-022`, `NFR-01`–`NFR-04`, `INV-01`–`INV-07`, `AC-01`–`AC-18` từ `SPEC.md` v1.0.0 đến `PLAN.md` v1.0.0, `TASKS.md` v1.0.0, code/test và shared contract)
- Kết quả: **PASS / COVERED (mức đặc tả & kế hoạch)** — 22/22 `REQ`, 4/4 `NFR`, 7/7 `INV`, 18/18 `AC` đều được truy vết đầy đủ `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code. Code & test execution là `N/A` do chưa có mã nguồn Swift (`0/11` task chạy; `Package.swift` và `Sources/` chưa khởi tạo, `tests/` chỉ còn `.gitkeep` từ template cũ).

---

## 1. Requirement Traceability Matrix (RTM)

| Requirement ID | Spec Version | Plan Component | Task ID | Code Location (`@ears`) | Test Status | Coverage/Consistency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `REQ-001` | v1.0.0 (NEW) | `PrepareDeleteTargetUseCase`, `DeleteConfirmationView` | `T002`, `T008a`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-01`, `AC-18` chờ T002/T008b) | COVERED (Spec→Plan→Tasks) |
| `REQ-002` | v1.0.0 (NEW) | `PrepareDeleteTargetUseCase`, `SafeDisplayPathFormatter`, `DeleteConfirmationView` | `T001`, `T002`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-01` chờ T001/T002) | COVERED (Spec→Plan→Tasks) |
| `REQ-003` | v1.0.0 (NEW) | `DeleteSafetyPolicy`, `LocalPathSafetyInspector`, `PrepareDeleteTargetUseCase` | `T001`, `T002`, `T005`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-02` chờ T001/T002/T005) | COVERED (Spec→Plan→Tasks) |
| `REQ-004` | v1.0.0 (NEW) | `DeleteSafetyPolicy`, `DeletePathCollisionChecker`, `LocalPathSafetyInspector`, `PrepareDeleteTargetUseCase` | `T001`, `T002`, `T005`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-03`, `AC-08` chờ T001/T002/T005) | COVERED (Spec→Plan→Tasks) |
| `REQ-005` | v1.0.0 (NEW) | `DeleteFlowController`, `DeleteConfirmationView` | `T004`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-04` chờ T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-006` | v1.0.0 (NEW) | `DeleteFlowController`, `DeleteAppViewModel`, `DeleteConfirmationView` | `T004`, `T008a`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-05` chờ T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-007` | v1.0.0 (NEW) | `ExecuteDeleteAppUseCase`, `JSONDeleteAppLibraryAdapter` | `T003a`, `T007`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-06` chờ T003a/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-008` | v1.0.0 (NEW) | `ExecuteDeleteAppUseCase`, `LocalPathSafetyInspector`, `MacOSTrashService`, `JSONDeleteAppLibraryAdapter` | `T003b`, `T005`, `T006`, `T007`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-07`, `AC-08` chờ T003b/T005/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-009` | v1.0.0 (NEW) | `PrepareDeleteTargetUseCase`, `ExecuteDeleteAppUseCase`, `InMemoryRunningAppRegistry` | `T002`, `T003a`, `T003b`, `T007`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-09` chờ T002/T003a/T003b/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-010` | v1.0.0 (NEW) | `ExecuteDeleteAppUseCase`, `JSONDeleteAppLibraryAdapter` | `T003a`, `T003b`, `T007`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-10` chờ T003a/T003b/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-011` | v1.0.0 (NEW) | `ExecuteDeleteAppUseCase`, `LocalPathSafetyInspector` | `T003b`, `T005`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-11` chờ T003b/T005) | COVERED (Spec→Plan→Tasks) |
| `REQ-012` | v1.0.0 (NEW) | `ExecuteDeleteAppUseCase`, `MacOSTrashService` | `T003b`, `T006`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-12` chờ T003b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-013` | v1.0.0 (NEW) | `ExecuteDeleteAppUseCase`, `MacOSTrashService`, `DeleteFlowController` | `T003b`, `T004`, `T006`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-13` chờ T003b/T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-014` | v1.0.0 (NEW) | `PrepareDeleteTargetUseCase`, `DeleteFlowController`, `DeleteAppViewModel` | `T002`, `T004`, `T008a`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-13`, `AC-18` chờ T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-015` | v1.0.0 (NEW) | `MacOSTrashService`, `DeleteFlowController`, `DeleteAppViewModel` | `T004`, `T006`, `T008a`, `T009` | N/A (chưa triển khai) | N/A (`AC-13` chờ T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-016` | v1.0.0 (NEW) | `ExecuteDeleteAppUseCase`, `JSONDeleteAppLibraryAdapter`, `DeleteOutcomeAlert` | `T003b`, `T007`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-14` chờ T003b/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-017` | v1.0.0 (NEW) | `RetryRemoveFromListUseCase`, `DeleteFlowController`, `JSONDeleteAppLibraryAdapter` | `T004`, `T007`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-14` chờ T004/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-018` | v1.0.0 (NEW) | `DeleteFlowController`, `DeleteAppViewModel`, `DeleteOutcomeAlert` | `T004`, `T008a`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-14` chờ T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-019` | v1.0.0 (NEW) | `ExecuteDeleteAppUseCase`, `JSONDeleteAppLibraryAdapter`, `DeleteOutcomeAlert` | `T003a`, `T007`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-15` chờ T003a/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-020` | v1.0.0 (NEW) | `RetryRemoveFromListUseCase`, `DeleteFlowController`, `JSONDeleteAppLibraryAdapter`, `DeleteOutcomeAlert` | `T004`, `T007`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-14` chờ T004/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-021` | v1.0.0 (NEW) | `DeleteAppError`, `DeleteConfirmationView`, `DeleteOutcomeAlert` | `T001`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-16` chờ T001/T008b) | COVERED (Spec→Plan→Tasks) |
| `REQ-022` | v1.0.0 (NEW) | `DeleteAppError`, `SafeDisplayPathFormatter`, `DeleteConfirmationView`, `DeleteOutcomeAlert` | `T001`, `T008b`, `T009` | N/A (chưa triển khai) | N/A (`AC-01`, `AC-16` chờ T001/T008b) | COVERED (Spec→Plan→Tasks) |

*Truy vết NFR & Safety Invariants:* `NFR-01` → `T002`, `T003a`, `T009` (`AC-01`, `AC-06`); `NFR-02` → `T003b`, `T006`, `T009` (`AC-13`); `NFR-03` → `T003a`, `T003b`, `T004`, `T007` (`AC-06`, `AC-07`, `AC-14`); `NFR-04` → `T007`, `T009` (`AC-17`). `INV-01` → `T001`, `T003a`, `T003b`, `T004` (`AC-04`, `09`–`12`); `INV-02`/`03` → `T001`, `T003b`, `T005`, `T006` (`AC-02`, `03`, `07`, `08`); `INV-04` → `T001`, `T003b`, `T005` (`AC-03`, `11`); `INV-05` → `T005`, `T006`, `T009` (`AC-08`); `INV-06` → `T003b`, `T006`, `T009` (`AC-07`, `12`); `INV-07` → `T003a`, `T003b`, `T004`, `T007` (`AC-10`, `14`).

---

## 2. Requirement Impact Analysis (`--diff`)

- **Diff nguồn:** `.sdd/features/delete-app/SPEC.md` v1.0.0 (`APPROVED & LOCKED`) là bản đặc tả khởi tạo mới của feature `delete-app` (chưa có phiên bản trước đó và chưa có mã Swift trong `Sources/` hoặc `Tests/`).
- **Ảnh hưởng lên code/test hiện có:** Không có file code hoặc test nào bị hỏng liên kết (`0` broken trace, `0` `IMPL OUTDATED`).
- **Ảnh hưởng lên downstream SDD artifact:** `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) đều sinh trực tiếp từ `SPEC.md` v1.0.0 và phủ trọn bộ 22/22 `REQ`, 4/4 `NFR`, 7/7 `INV`, 18/18 `AC`.

---

## 3. Consistency, Gap & Orphan Detection

| Kiểm tra | Kết quả | Evidence |
| :--- | :--- | :--- |
| Plan / Tasks `STALE` | **PASS (0 STALE)** | Cả `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) tham chiếu đúng `SPEC.md` v1.0.0 (`APPROVED & LOCKED`) và khớp `Feature Lock`. |
| Task `[x]` thiếu Action Record / checkpoint | **PASS (0 thiếu)** | 0/11 task đã thực thi (`Current Handoff State` chưa có Execution Record). |
| Shared contract `DRIFT` | **PASS (0 DRIFT)** | `CONTEXT.md`, `SPEC.md`, `PLAN.md` (mục 6, Q1–Q4) và `TASKS.md` (mục 1) đồng nhất ghi `library.json`/`AppEntry` tương thích D1 v1, còn `Apps/` (Q1) và `RunningAppStatusPort` (Q4) là `pending decision` (owner: Người 3 `hyy04`) chưa đóng băng trong `.sdd/shared_context.md`. *(Lưu ý: `.sdd/README.md` dòng 22 cần chạy `/sdd-sync --feature=delete-app` để đồng bộ trạng thái — đã ghi nhận ở `audit-delete-app.md` W-01.)* |
| Review evidence stale | **PASS (0 stale)** | `CONTEXT.md`, `SPEC.md` (`APPROVED & LOCKED`), `lint-delete-app.md`, `PLAN.md`, `TASKS.md` đều có `Human Final Review: APPROVED` và không sửa đổi sau khi duyệt (`audit-delete-app.md` đang `PENDING` chờ `/sdd-review`). |
| Untraced requirements / Orphan code | **PASS (0 gap, 0 orphan)** | 22/22 `REQ`, 4/4 `NFR`, 7/7 `INV`, 18/18 `AC` đã ánh xạ đầy đủ; 0 file `.swift` hiện hữu (`Package.swift` và `Sources/` chưa tồn tại, `tests/` chỉ còn `.gitkeep`). |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/trace-delete-app.md` — báo cáo `/sdd-trace --feature=delete-app --diff` (truy vết `REQ-001`–`REQ-022`, `NFR-01`–`NFR-04`, `INV-01`–`INV-07`, `AC-01`–`AC-18`)
- Recommendation: Chấp nhận báo cáo truy vết **COVERED** (mức tài liệu `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code) bằng `/sdd-review --target=.sdd/reviews/trace-delete-app.md --status=APPROVED ...`; tiếp theo chạy `/sdd-sync --feature=delete-app` để đồng bộ `.sdd/README.md` (gỡ W-01 của `audit-delete-app.md`). Sau khi triển khai code ở `T001`–`T008b`, chạy lại `/sdd-trace --feature=delete-app --diff` để xác minh trực tiếp `@ears` và kết quả `swift test`.
- Evidence: Đối chiếu trực tiếp `.sdd/features/delete-app/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/{lint,audit}-delete-app.md`, `.sdd/shared_context.md`, `.sdd/README.md` và xác nhận `Package.swift` = vắng, `Sources/` = vắng, `tests/` chỉ chứa `.gitkeep`.
- Risks and assumptions: Truy vết hiện tại chỉ chứng minh độ phủ `SPEC` → `PLAN` → `TASKS` (mức đặc tả/kế hoạch), không thay thế truy vết `@ears` và kết quả `swift test` sau khi viết code; hai hợp đồng liên feature `Apps/` (Q1) và `RunningAppStatusPort` (Q4) vẫn đang `pending decision` chờ đồng bộ khi D2/D3/D4 chốt thiết kế.
- Alternatives considered: Đánh dấu `MISSING TEST` khi chưa có code — không áp dụng vì 0/11 task đã thực thi và bộ thay đổi hiện tại là tài liệu SDD (docs-only); sẽ đánh `MISSING TEST` nếu có mã nguồn nhưng thiếu test ở giai đoạn `/add-execute`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/trace-delete-app.md` qua `/sdd-review` (cùng với `.sdd/reviews/audit-delete-app.md` đang `PENDING`).

## Human Final Review

- Status: APPROVED
- Decision: Xac nhan ket qua trace COVERED cho delete-app
- Reviewer: hyy04
- Reviewed at: 2026-12-05T10:41:01+07:00
- Follow-up: /sdd-review --target=.sdd/reviews/sync-delete-app.md
