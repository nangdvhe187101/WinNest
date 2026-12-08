# SDD Trace — per-app-settings

- Ngày: 2026-12-08
- Phạm vi: `--feature=per-app-settings --diff` (truy vết toàn bộ `REQ-001`–`REQ-022`, `NFR-01`–`NFR-04`, `AC-01`–`AC-19` từ `SPEC.md` v1.0.0 đến `PLAN.md` v1.0.0, `TASKS.md` v1.0.0, code/test và shared contract)
- Kết quả: **PASS / COVERED (mức đặc tả & kế hoạch)** — 22/22 `REQ`, 4/4 `NFR`, 19/19 `AC` đều được truy vết đầy đủ `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code. Code & test execution là `N/A` do chưa có mã nguồn Swift (`0/8` task chạy; `Package.swift` và `Sources/` chưa khởi tạo, `src/`/`tests/` chỉ còn `.gitkeep` từ template cũ).

---

## 1. Requirement Traceability Matrix (RTM)

| Requirement ID | Spec Version | Plan Component | Task ID | Code Location (`@ears`) | Test Status | Coverage/Consistency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `REQ-001` | v1.0.0 (NEW) | `PerAppSettingsFlowController`, `PerAppSettingsView`, `PerAppSettingsAssembly` | `T003b`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-01` chờ T003b/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-002` | v1.0.0 (NEW) | `LoadPerAppSettingsUseCase`, `PerAppSettingsFlowController` (`loadRequestID`) | `T003a`, `T003b`, `T006` | N/A (chưa triển khai) | N/A (`AC-02` chờ T003a/T003b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-003` | v1.0.0 (NEW) | `PerAppSettingsModels`, `PerAppSettingsPolicy`, `JSONPerAppSettingsStore`, `PerAppSettingsFormView` | `T001`, `T004`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-03` chờ T001/T004/T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-004` | v1.0.0 (NEW) | `LaunchArgumentsPolicy` *(trần phòng vệ `utf8.count <= 4_096` là chi tiết thực thi không đổi SPEC)*, `PerAppSettingsFormView` | `T002`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-04` chờ T002/T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-005` | v1.0.0 (NEW) | `PerAppSettingsPolicy`, `PerAppSettingsFlowController`, `PerAppSettingsFormView` | `T001`, `T003b`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-05` chờ T001/T003b/T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-006` | v1.0.0 (NEW) | `PerAppSettingsFlowController`, `AppStatusQueryAdapter` (`RunningAppStatusPort` gồm `StopFailed`), `PerAppSettingsFormView` | `T003b`, `T004`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-06` chờ T003b/T004/T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-007` | v1.0.0 (NEW) | `PerAppSettingsPolicy`, `PerAppSettingsFlowController`, `AppStatusQueryAdapter`, `PerAppSettingsFormView` | `T001`, `T003b`, `T004`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-07` chờ T003b/T004/T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-008` | v1.0.0 (NEW) | `LoadPerAppSettingsUseCase`, `PerAppSettingsFlowController`, `AppStatusQueryAdapter`, `PerAppSettingsView` | `T003a`, `T003b`, `T004`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-08` chờ T003a/T003b/T004/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-009` | v1.0.0 (NEW) | `PerAppSettingsFlowController`, `PerAppSettingsView` | `T003b`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-09` chờ T003b/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-010` | v1.0.0 (NEW) | `PerAppSettingsPolicy`, `SavePerAppSettingsUseCase`, `PerAppSettingsFlowController`, `PerAppSettingsView` | `T001`, `T003a`, `T003b`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-10` chờ T003a/T003b/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-011` | v1.0.0 (NEW) | `SavePerAppSettingsUseCase`, `JSONPerAppSettingsStore` (`actor`, `fsync` + `rename`) | `T003a`, `T004`, `T006` | N/A (chưa triển khai) | N/A (`AC-11` chờ T003a/T004/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-012` | v1.0.0 (NEW) | `SavePerAppSettingsUseCase`, `PerAppSettingsFlowController` | `T003a`, `T003b`, `T006` | N/A (chưa triển khai) | N/A (`AC-12` chờ T003a/T003b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-013` | v1.0.0 (NEW) | `JSONPerAppSettingsStore` (`O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK`, 2 MiB, `schemaVersion > 1`), `LoadPerAppSettingsUseCase`, `PerAppSettingsView` | `T003a`, `T004`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-13` chờ T003a/T004/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-014` | v1.0.0 (NEW) | `JSONPerAppSettingsStore` (`per-app-settings.corrupt.<yyyyMMddTHHmmssZ>(-<n>)?.json` `< 2` bản), `LoadPerAppSettingsUseCase` | `T003a`, `T004`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-14` chờ T003a/T004/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-015` | v1.0.0 (NEW) | `JSONPerAppSettingsStore` (trần 2 bản / lỗi sao lưu-tạo tệp), `PerAppSettingsMessages`, `LoadPerAppSettingsUseCase` | `T001`, `T003a`, `T004`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-15` chờ T003a/T004/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-016` | v1.0.0 (NEW) | `SavePerAppSettingsUseCase`, `PerAppSettingsFlowController`, `JSONPerAppSettingsStore`, `PerAppSettingsView` | `T003a`, `T003b`, `T004`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-16` chờ T003a/T003b/T004/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-017` | v1.0.0 (NEW) | `ReadPerAppLaunchConfigUseCase` (`PerAppSettingsReadPort`, fallback khi JSON lỗi/sửa tay sai `launchArgumentsRaw`), `JSONPerAppSettingsStore`, `PerAppSettingsAssembly` | `T003a`, `T004`, `T005b`, `T006` *(E2E truyền `argv` qua D2 sau `/sdd-sync`)* | N/A (chưa triển khai) | N/A (`AC-17` chờ T003a/T004/T005b) | COVERED (Spec→Plan→Tasks) |
| `REQ-018` | v1.0.0 (NEW) | `PerAppSettingsMessages`, `PerAppSettingsFormView` | `T001`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-17` chờ T005a/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-019` | v1.0.0 (NEW) | `PerAppSettingsFlowController`, `JSONPerAppSettingsStore` (`actor`), `PerAppSettingsView` | `T003b`, `T004`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-18` chờ T003b/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-020` | v1.0.0 (NEW) | `PerAppSettingsModels`, `PerAppSettingsMessages`, `JSONPerAppSettingsStore`, `PerAppSettingsFormView`, `PerAppSettingsView` | `T001`, `T004`, `T005a`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-03`, `AC-19` chờ T001/T004/T005a/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-021` | v1.0.0 (NEW) | `PerAppSettingsMessages`, `PerAppSettingsView` | `T001`, `T005b`, `T006` | N/A (chưa triển khai) | N/A (`AC-19` chờ T001/T005b/T006) | COVERED (Spec→Plan→Tasks) |
| `REQ-022` | v1.0.0 (NEW) | `LaunchArgumentsPolicy`, `JSONPerAppSettingsStore`, `PerAppSettingsFormView` | `T002`, `T004`, `T005a`, `T006` | N/A (chưa triển khai) | N/A (`AC-19` chờ T002/T004/T005a/T006) | COVERED (Spec→Plan→Tasks) |

*Truy vết NFR:* `NFR-01` → `T003a`, `T004`, `T006` (`AC-02`, `AC-13`, `AC-16`); `NFR-02` → `T001`/`T002` *(≤ 100 ms)*, `T003b` *(logic ≤ 200 ms qua port giả)*, `T006` *(đo UI thật macOS)* (`AC-02`, `AC-04`, `AC-05`); `NFR-03` → `T002`, `T004`, `T006` (`AC-04`, `AC-11`, `AC-14`, `AC-15`); `NFR-04` → `T002`, `T004`, `T006` (`AC-19`).

---

## 2. Requirement Impact Analysis (`--diff`)

- **Diff nguồn:** `.sdd/features/per-app-settings/SPEC.md` v1.0.0 (`APPROVED & LOCKED`) là bản đặc tả khởi tạo mới của feature `per-app-settings` (chưa có phiên bản trước đó và chưa có mã Swift trong `Sources/` hoặc `Tests/`).
- **Ảnh hưởng lên code/test hiện có:** Không có file code hoặc test nào bị hỏng liên kết (`0` broken trace, `0` `IMPL OUTDATED`).
- **Ảnh hưởng lên downstream SDD artifact:** `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) đều sinh trực tiếp từ `SPEC.md` v1.0.0 và phủ trọn bộ 22/22 `REQ`, 4/4 `NFR`, 19/19 `AC` trên 8 task atomic (`T001`–`T006`).

---

## 3. Consistency, Gap & Orphan Detection

| Kiểm tra | Kết quả | Evidence |
| :--- | :--- | :--- |
| Plan / Tasks `STALE` | **PASS (0 STALE)** | Cả `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) tham chiếu đúng `SPEC.md` v1.0.0 (`APPROVED & LOCKED`) và khớp `Feature Lock`; trần phòng vệ `utf8.count <= 4_096` byte ở `T002` được ghi rõ là chi tiết thực thi không thay đổi hành vi `REQ-004`. |
| Task `[x]` thiếu Action Record / checkpoint | **PASS (0 thiếu)** | 0/8 task đã thực thi (`Current Handoff State` chưa có Execution Record). |
| Shared contract `DRIFT` | **PASS (0 DRIFT)** | `CONTEXT.md`, `SPEC.md`, `PLAN.md` (mục 6, 11) và `TASKS.md` (mục 1, 2, 3, 5) đồng nhất: không sửa file nguồn D1/D2/D5/C4/`embed-wine`; đọc read-only trạng thái `D1`, `RunningAppStatusPort` (`delete-app/T002` + `run-stop-app/T004` gồm `StopFailed`), và `DeleteFlowController` (`delete-app/T004`); hợp đồng mới `PerAppSettingsReadPort` (`PerAppLaunchConfiguration`) giữ `pending decision` (owner: Người 3 `hyy04`) chưa đóng băng trong `.sdd/shared_context.md`. |
| Review evidence stale | **PASS (0 stale)** | `CONTEXT.md`, `SPEC.md` (`APPROVED & LOCKED`), `lint-per-app-settings.md`, `PLAN.md`, `TASKS.md` đều có `Human Final Review: APPROVED` và không đổi nội dung sau khi duyệt; `.sdd/reviews/audit-per-app-settings.md` hiện ở trạng thái `PENDING` (cần duyệt qua `/sdd-review` trước commit/PR). |
| Untraced requirements / Orphan code | **PASS (0 gap, 0 orphan)** | 22/22 `REQ`, 4/4 `NFR`, 19/19 `AC` đã ánh xạ đầy đủ; 0 file `.swift` hiện hữu (`Package.swift` và `Sources/` chưa tồn tại, `src/`/`tests/` chỉ còn `.gitkeep`). |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/trace-per-app-settings.md` — báo cáo `/sdd-trace --feature=per-app-settings --diff` (truy vết `REQ-001`–`REQ-022`, `NFR-01`–`NFR-04`, `AC-01`–`AC-19`)
- Recommendation: Chấp nhận báo cáo truy vết **COVERED** (mức tài liệu `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code) bằng `/sdd-review --target=.sdd/reviews/trace-per-app-settings.md --status=APPROVED ...`; duyệt đủ cả 3 báo cáo (`audit`, `trace`, `sync`) trước `/git-validate --scope=commit --feature=per-app-settings`. Sau khi triển khai code ở `T001`–`T005b`, chạy lại `/sdd-trace --feature=per-app-settings --diff` để xác minh trực tiếp `@ears` và kết quả `swift test` trên macOS.
- Evidence: Đối chiếu trực tiếp `.sdd/features/per-app-settings/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/{lint,audit}-per-app-settings.md`, `.sdd/shared_context.md`, `.sdd/README.md` và xác nhận `Package.swift` = vắng, `Sources/` = vắng, `src/`/`tests/` chỉ chứa `.gitkeep`.
- Risks and assumptions: Truy vết hiện tại chỉ chứng minh độ phủ `SPEC` → `PLAN` → `TASKS` (mức đặc tả/kế hoạch), không thay thế truy vết `@ears` và kết quả `swift test` trên macOS sau khi viết code; hợp đồng `PerAppSettingsReadPort` vẫn đang `pending decision` chờ đồng bộ nối `D2`/`A5`.
- Alternatives considered: Đánh dấu `MISSING TEST` khi chưa có code — không áp dụng vì 0/8 task đã thực thi và bộ thay đổi hiện tại là tài liệu SDD (docs-only); sẽ đánh `MISSING TEST` nếu có mã nguồn nhưng thiếu test ở giai đoạn `/add-execute`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/trace-per-app-settings.md` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua sdd-trace COVERED (22/22 REQ, 4/4 NFR, 19/19 AC, 0 STALE, 0 DRIFT)
- Reviewer: hyy04
- Reviewed at: 2026-12-08T15:39:34+07:00
- Follow-up: Duyet sync-per-app-settings.md
