# SDD Trace — app-list

- Ngày: 2026-12-04
- Phạm vi: `--feature=app-list --diff` (truy vết toàn bộ `REQ-001`–`REQ-017`, `NFR-01`–`NFR-06`, `AC-01`–`AC-17` từ `SPEC.md` v1.0.0 đến `PLAN.md` v1.0.0, `TASKS.md` v1.0.0, code/test và shared contract)
- Kết quả: **PASS / COVERED (mức đặc tả & kế hoạch)** — 17/17 `REQ`, 6/6 `NFR`, 17/17 `AC` đều được truy vết đầy đủ `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code. Code & test execution là `N/A` do chưa có mã nguồn (`0/10` task chạy; đang chờ external blockers ở `TASKS.md` mục 2).

---

## 1. Requirement Traceability Matrix (RTM)

| Requirement ID | Spec Version | Plan Component | Task ID | Code Location (`@ears`) | Test Status | Coverage/Consistency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `REQ-001` | v1.0.0 (NEW) | `AppListViewModel`, `LoadAppListUseCase`, `ParallelDiskProbeRunner` | `T003`, `T005`, `T008`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-01` chờ T003/T005/T008) | COVERED (Spec→Plan→Tasks) |
| `REQ-002` | v1.0.0 (NEW) | `AppListViewModel`, `LoadAppListUseCase` | `T005`, `T008`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-01` chờ T008) | COVERED (Spec→Plan→Tasks) |
| `REQ-003` | v1.0.0 (NEW) | `LoadAppListUseCase`, `AppListView` | `T005`, `T008`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-02` chờ T005/T008) | COVERED (Spec→Plan→Tasks) |
| `REQ-004` | v1.0.0 (NEW) | `AppEntryNormalizer`, `AppListRowView` | `T001`, `T005`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-03` chờ T001/T005) | COVERED (Spec→Plan→Tasks) |
| `REQ-005` | v1.0.0 (NEW) | `LocalAppDiskProbe`, `LoadAppListUseCase` | `T003`, `T007`, `T010` | N/A (chưa triển khai) | N/A (`AC-04` chờ T003/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-006` | v1.0.0 (NEW) | `LocalAppDiskProbe`, `LoadAppListUseCase`, `AppListRowView` | `T003`, `T005`, `T007`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-05` chờ T003/T005/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-007` | v1.0.0 (NEW) | `LocalAppDiskProbe`, `ParallelDiskProbeRunner`, `AppListClockPort` | `T003`, `T005`, `T007`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-06` chờ T003/T005/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-008` | v1.0.0 (NEW) | `MacOSAppIconLoader`, `AppListViewModel`, `AppListRowView` | `T007`, `T008`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-07` chờ T007/T008) | COVERED (Spec→Plan→Tasks) |
| `REQ-009` | v1.0.0 (NEW) | `JSONAppLibraryStore`, `LoadAppListUseCase`, `AppListBlockedView` | `T005`, `T006`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-08` chờ T005/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-010` | v1.0.0 (NEW) | `AppLibraryCodec`, `LoadAppListUseCase`, `AppListBlockedView` | `T002`, `T005`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-09` chờ T002/T005) | COVERED (Spec→Plan→Tasks) |
| `REQ-011` | v1.0.0 (NEW) | `AppLibraryCodec`, `LoadAppListUseCase`, `JSONAppLibraryStore` | `T002`, `T005`, `T006`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-10` chờ T002/T005/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-012` | v1.0.0 (NEW) | `LoadAppListUseCase`, `JSONAppLibraryStore`, `AppListBlockedView` | `T005`, `T006`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-11` chờ T005/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-013` | v1.0.0 (NEW) | `JSONAppLibraryStore`, `LoadAppListUseCase`, `AppListBlockedView` | `T005`, `T006`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-12` chờ T005/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-014` | v1.0.0 (NEW) | `SaveAppEntryUseCase`, `AppEntryNormalizer`, `JSONAppLibraryStore` | `T001`, `T004`, `T006`, `T010` | N/A (chưa triển khai) | N/A (`AC-13` chờ T001/T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-015` | v1.0.0 (NEW) | `SaveAppEntryUseCase`, `AppEntryNormalizer` | `T001`, `T004` | N/A (chưa triển khai) | N/A (`AC-14` chờ T001/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-016` | v1.0.0 (NEW) | `SaveAppEntryUseCase`, `JSONAppLibraryStore` | `T004`, `T006` | N/A (chưa triển khai) | N/A (`AC-15` chờ T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-017` | v1.0.0 (NEW) | `AppListError`, `AppListBlockedView` | `T001`, `T004`, `T005`, `T009`, `T010` | N/A (chưa triển khai) | N/A (`AC-17` chờ T001/T004/T005) | COVERED (Spec→Plan→Tasks) |

*Truy vết NFR:* `NFR-01` → `T003`, `T005`, `T010` (`AC-01`, `AC-06`, `AC-16`); `NFR-02` → `T005`, `T006` (`AC-08`); `NFR-03` → `T007`, `T008` (`AC-07`); `NFR-04` → `T005`, `T006` (`AC-10`, `AC-11`); `NFR-05` → `T004`, `T006` (`AC-13`, `AC-15`); `NFR-06` → `T001`, `T005` (`AC-03`).

---

## 2. Requirement Impact Analysis (`--diff`)

- **Diff nguồn:** `.sdd/features/app-list/SPEC.md` v1.0.0 (`APPROVED & LOCKED`) là bản đặc tả khởi tạo mới của feature `app-list` (chưa có phiên bản trước đó và chưa có mã Swift trong `Sources/` hoặc `Tests/`).
- **Ảnh hưởng lên code/test hiện có:** Không có file code hoặc test nào bị hỏng liên kết (`0` broken trace, `0` `IMPL OUTDATED`).
- **Ảnh hưởng lên downstream SDD artifact:** `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) đều sinh trực tiếp từ `SPEC.md` v1.0.0 và phủ trọn bộ 17/17 `REQ`, 6/6 `NFR`, 17/17 `AC`.

---

## 3. Consistency, Gap & Orphan Detection

| Kiểm tra | Kết quả | Evidence |
| :--- | :--- | :--- |
| Plan / Tasks `STALE` | **PASS (0 STALE)** | Cả `PLAN.md` v1.0.0 và `TASKS.md` v1.0.0 tham chiếu đúng `SPEC.md` v1.0.0 (`APPROVED & LOCKED`) và khớp Feature Lock. |
| Task `[x]` thiếu Action Record / checkpoint | **PASS (0 thiếu)** | 0/10 task đã thực thi (`Current Handoff State` chưa có Execution Record). |
| Shared contract `DRIFT` | **PASS (0 DRIFT)** | `CONTEXT.md` (Q1), `SPEC.md` mục 5, `PLAN.md` mục 6, `TASKS.md` mục 1 và `.sdd/reviews/sync-app-list.md` đồng nhất ghi `AppEntry` là `Q1 APPROVED ASSUMPTION` chưa đóng băng trong `.sdd/shared_context.md` (compatibility `pending decision` cho giai đoạn tích hợp D3/D4). |
| Review evidence stale | **PASS (0 stale)** | `CONTEXT.md`, `SPEC.md`, `lint-app-list.md`, `PLAN.md`, `TASKS.md`, `audit-app-list.md` đều có `Human Final Review: APPROVED` và không đổi nội dung sau khi duyệt. |
| Untraced requirements / Orphan code | **PASS (0 gap, 0 orphan)** | 17/17 `REQ`, 6/6 `NFR`, 17/17 `AC` đã ánh xạ; chưa có mã nguồn `app-list` để phát sinh orphan code. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/trace-app-list.md` — báo cáo `/sdd-trace --feature=app-list --diff` (truy vết `REQ-001`–`REQ-017`, `NFR-01`–`NFR-06`, `AC-01`–`AC-17`)
- Recommendation: Chấp nhận báo cáo truy vết **COVERED** (mức tài liệu `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code) bằng `/sdd-review --target=.sdd/reviews/trace-app-list.md --status=APPROVED ...`; sau khi triển khai code ở `T002`–`T009`, chạy lại `/sdd-trace --feature=app-list --diff` để xác minh trực tiếp `@ears` và kết quả `swift test`.
- Evidence: Đối chiếu trực tiếp `.sdd/features/app-list/{SPEC,PLAN,TASKS}.md`, `.sdd/reviews/{lint,sync,audit}-app-list.md`, `.sdd/shared_context.md` và xác nhận chưa có thư mục `Sources/` hay `Tests/` của `app-list` trong repository.
- Risks and assumptions: Truy vết hiện tại chỉ chứng minh độ phủ `SPEC` → `PLAN` → `TASKS` (mức thiết kế/kế hoạch), không thay thế truy vết `@ears` và test tự động sau khi viết code; shared contract `AppEntry` (`Q1`) vẫn đang `pending decision` chờ đồng thuận Người 2 & Tech Lead.
- Alternatives considered: Đánh `MISSING TEST` khi chưa có code — không áp dụng vì 0/10 task đã chạy và commit hiện tại là docs-only (tài liệu SDD); sẽ đánh dấu `MISSING TEST` nếu có mã nguồn nhưng thiếu test ở giai đoạn `/add-execute`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/trace-app-list.md` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Xac nhan ket qua truy vet COVERED (17/17 REQ, 6/6 NFR, 17/17 AC, 0 STALE, 0 DRIFT) o muc Spec->Plan->Tasks cho app-list
- Reviewer: hyy04
- Reviewed at: 2026-12-04T22:50:28+07:00
- Follow-up: /sdd-review --target=.sdd/reviews/sync-app-list.md
