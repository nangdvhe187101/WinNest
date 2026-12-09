# SDD Trace — wapp-file-association

- Ngày: 2026-12-06
- Phạm vi: `--feature=wapp-file-association --diff` (truy vết toàn bộ `REQ-001`–`REQ-019`, `NFR-01`–`NFR-04`, `AC-01`–`AC-16` từ `SPEC.md` v1.0.0 đến `PLAN.md` v1.0.0, `TASKS.md` v1.0.0, code/test và shared contract)
- Kết quả: **PASS / COVERED (mức đặc tả & kế hoạch)** — 19/19 `REQ`, 4/4 `NFR`, 16/16 `AC` đều được truy vết đầy đủ `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code. Code & test execution là `N/A` do chưa có mã nguồn Swift (`0/8` task chạy; `Package.swift` và `Sources/` chưa khởi tạo, `src/`/`tests/` chỉ còn `.gitkeep` từ template cũ).

---

## 1. Requirement Traceability Matrix (RTM)

| Requirement ID | Spec Version | Plan Component | Task ID | Code Location (`@ears`) | Test Status | Coverage/Consistency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `REQ-001` | v1.0.0 (NEW) | `WappDocumentTypeSpec`, `WappFileAssociationPolicy`, `WappInfoPlistDeclaration`, `project.yml` | `T001`, `T005`, `T007`, `T008` | N/A (chưa triển khai) | N/A (`AC-01` chờ T001/T005/T007/T008) | COVERED (Spec→Plan→Tasks) |
| `REQ-002` | v1.0.0 (NEW) | `WappFileAssociationPolicy`, `FileOpenFlowController`, `WindowActivationPort`, `WappFileAssociationAssembly` | `T001`, `T003`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-02` chờ T001/T003/T008) | COVERED (Spec→Plan→Tasks) |
| `REQ-003` | v1.0.0 (NEW) | `FileOpenFlowController` (`ColdLaunchBuffer`), `WappFileAssociationAssembly` | `T003`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-03` chờ T003/T008) | COVERED (Spec→Plan→Tasks) |
| `REQ-004` | v1.0.0 (NEW) | `WappFileAssociationPolicy`, `FileOpenFlowController`, `WappFileAssociationAssembly` (`application(_:open:)`) | `T001`, `T003`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-04` chờ T001/T003/T008) | COVERED (Spec→Plan→Tasks) |
| `REQ-005` | v1.0.0 (NEW) | `WappPathNormalizer`, `WappFileAssociationPolicy`, `FileOpenFlowController` | `T001`, `T003`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-05` chờ T001/T003) | COVERED (Spec→Plan→Tasks) |
| `REQ-006` | v1.0.0 (NEW) | `WappFileAssociationPolicy`, `FileOpenFlowController` (`ColdLaunchBuffer`) | `T001`, `T003`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-03` chờ T003) | COVERED (Spec→Plan→Tasks) |
| `REQ-007` | v1.0.0 (NEW) | `WappFileAssociationPolicy`, `FileOpenFlowController`, `ValidateAndHandoffWappUseCase` (`.busy`), `SystemIntakeBlockAdapter`, `FileOpenNoticeView` | `T001`, `T002`, `T003`, `T005`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-06` chờ T002/T003/T005) | COVERED (Spec→Plan→Tasks) |
| `REQ-008` | v1.0.0 (NEW) | `WappPathNormalizer`, `WappFileAssociationPolicy`, `FileOpenFlowController` | `T001`, `T003`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-07` chờ T003/T008) | COVERED (Spec→Plan→Tasks) |
| `REQ-009` | v1.0.0 (NEW) | `ValidateAndHandoffWappUseCase`, `LocalWappFileValidator` | `T002`, `T004`, `T008` | N/A (chưa triển khai) | N/A (`AC-02`, `AC-08`–`11`, `AC-16` chờ T002/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-010` | v1.0.0 (NEW) | `ValidateAndHandoffWappUseCase`, `LocalWappFileValidator` | `T002`, `T004`, `T008` | N/A (chưa triển khai) | N/A (`AC-09` chờ T002/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-011` | v1.0.0 (NEW) | `WappFileAssociationPolicy`, `ValidateAndHandoffWappUseCase`, `LocalWappFileValidator` | `T001`, `T002`, `T004`, `T008` | N/A (chưa triển khai) | N/A (`AC-10` chờ T001/T002/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-012` | v1.0.0 (NEW) | `ValidateAndHandoffWappUseCase`, `LocalWappFileValidator`, `WappAssociationClockPort` | `T002`, `T003`, `T004`, `T008` | N/A (chưa triển khai) | N/A (`AC-11`, `AC-12` chờ T002/T003/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-013` | v1.0.0 (NEW) | `ValidateAndHandoffWappUseCase`, `LocalWappFileValidator` | `T002`, `T004`, `T008` | N/A (chưa triển khai) | N/A (`AC-12` chờ T004 xattr giả + T008 Gatekeeper thật) | COVERED (Spec→Plan→Tasks) |
| `REQ-014` | v1.0.0 (NEW) | `ValidateAndHandoffWappUseCase`, `LocalWappFileValidator`, `PackageIntakePort` | `T002`, `T004`, `T008` | N/A (chưa triển khai) | N/A (`AC-02`, `AC-08`, `AC-13` chờ T002/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-015` | v1.0.0 (NEW) | `ValidateAndHandoffWappUseCase`, `LocalWappFileValidator` | `T002`, `T004`, `T008` | N/A (chưa triển khai) | N/A (`AC-13` chờ T002/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-016` | v1.0.0 (NEW) | `ValidateAndHandoffWappUseCase`, `UnavailablePackageIntakeAdapter`, `FileOpenNoticeView` | `T002`, `T005`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-14` chờ T002/T005) | COVERED (Spec→Plan→Tasks) |
| `REQ-017` | v1.0.0 (NEW) | `ValidateAndHandoffWappUseCase`, `FileOpenFlowController`, `PackageIntakePort` | `T002`, `T003`, `T008` | N/A (chưa triển khai) | N/A (`AC-06`, `AC-07`, `AC-14` chờ T002/T003) | COVERED (Spec→Plan→Tasks) |
| `REQ-018` | v1.0.0 (NEW) | `WappFileAssociationPolicy`, `WappFileAssociationMessages`, `WappInfoPlistDeclaration`, `FileOpenNoticeView`, `project.yml` | `T001`, `T005`, `T006`, `T007`, `T008` | N/A (chưa triển khai) | N/A (`AC-15` chờ T001/T005/T007/T008) | COVERED (Spec→Plan→Tasks) |
| `REQ-019` | v1.0.0 (NEW) | `WappFileAssociationMessages`, `FileOpenNoticeView` | `T001`, `T006`, `T008` | N/A (chưa triển khai) | N/A (`AC-15` chờ T001/T006/T008) | COVERED (Spec→Plan→Tasks) |

*Truy vết NFR:* `NFR-01` → `T002`, `T003`, `T004`, `T008` (`AC-11`); `NFR-02` → `T003` *(phần xử lý C4 qua port giả)*, `T008` *(gói `.app` thật)* (`AC-02`, `AC-03`); `NFR-03` → `T002`, `T004`, `T008` (`AC-08`, `AC-09`); `NFR-04` → `T001`, `T004`, `T008` (`AC-16`).

---

## 2. Requirement Impact Analysis (`--diff`)

- **Diff nguồn:** `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 (`APPROVED & LOCKED`) là bản đặc tả khởi tạo mới của feature `wapp-file-association` (chưa có phiên bản trước đó và chưa có mã Swift trong `Sources/` hoặc `Tests/`).
- **Ảnh hưởng lên code/test hiện có:** Không có file code hoặc test nào bị hỏng liên kết (`0` broken trace, `0` `IMPL OUTDATED`).
- **Ảnh hưởng lên downstream SDD artifact:** `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) đều sinh trực tiếp từ `SPEC.md` v1.0.0 và phủ trọn bộ 19/19 `REQ`, 4/4 `NFR`, 16/16 `AC`.

---

## 3. Consistency, Gap & Orphan Detection

| Kiểm tra | Kết quả | Evidence |
| :--- | :--- | :--- |
| Plan / Tasks `STALE` | **PASS (0 STALE)** | Cả `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) tham chiếu đúng `SPEC.md` v1.0.0 (`APPROVED & LOCKED`) và khớp `Feature Lock`. |
| Task `[x]` thiếu Action Record / checkpoint | **PASS (0 thiếu)** | 0/8 task đã thực thi (`Current Handoff State` chưa có Execution Record). |
| Shared contract `DRIFT` | **PASS (0 DRIFT)** | `CONTEXT.md`, `SPEC.md`, `PLAN.md` (mục 6, Q1–Q4) và `TASKS.md` (mục 1) đồng nhất ghi D1/D5/`embed-wine` read-only compatible, và `Q4 APPROVED ASSUMPTION` cùng `PackageIntakePort` (C1–C3/D3) giữ `pending decision` (owner: Người 3 `hyy04`) chưa đóng băng trong `.sdd/shared_context.md`. *(Lưu ý: `.sdd/README.md` dòng 24 cần chạy `/sdd-sync --feature=wapp-file-association` để gỡ W-01 của `audit-wapp-file-association.md`.)* |
| Review evidence stale | **PASS (0 stale)** | `CONTEXT.md`, `SPEC.md` (`APPROVED & LOCKED`), `lint-wapp-file-association.md`, `PLAN.md`, `TASKS.md` đều có `Human Final Review: APPROVED` và không đổi nội dung sau khi duyệt; `.sdd/reviews/audit-wapp-file-association.md` hiện ở trạng thái `PENDING` (cần duyệt qua `/sdd-review` trước khi commit/PR). |
| Untraced requirements / Orphan code | **PASS (0 gap, 0 orphan)** | 19/19 `REQ`, 4/4 `NFR`, 16/16 `AC` đã ánh xạ đầy đủ; 0 file `.swift` hiện hữu (`Package.swift` và `Sources/` chưa tồn tại, `src/`/`tests/` chỉ còn `.gitkeep`). |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/trace-wapp-file-association.md` — báo cáo `/sdd-trace --feature=wapp-file-association --diff` (truy vết `REQ-001`–`REQ-019`, `NFR-01`–`NFR-04`, `AC-01`–`AC-16`)
- Recommendation: Chấp nhận báo cáo truy vết **COVERED** (mức tài liệu `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code) bằng `/sdd-review --target=.sdd/reviews/trace-wapp-file-association.md --status=APPROVED ...`; tiếp theo chạy `/sdd-sync --feature=wapp-file-association` để đồng bộ `.sdd/README.md` (gỡ W-01 của `audit-wapp-file-association.md`) và duyệt đầy đủ các báo cáo review (`audit`, `trace`, `sync`) trước `/git-validate --scope=commit --feature=wapp-file-association`. Sau khi triển khai code ở `T001`–`T007`, chạy lại `/sdd-trace --feature=wapp-file-association --diff` để xác minh trực tiếp `@ears` và kết quả `swift test`.
- Evidence: Đối chiếu trực tiếp `.sdd/features/wapp-file-association/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/{lint,audit}-wapp-file-association.md`, `.sdd/shared_context.md`, `.sdd/README.md` và xác nhận `Package.swift` = vắng, `Sources/` = vắng, `src/`/`tests/` chỉ chứa `.gitkeep`.
- Risks and assumptions: Truy vết hiện tại chỉ chứng minh độ phủ `SPEC` → `PLAN` → `TASKS` (mức đặc tả/kế hoạch), không thay thế truy vết `@ears` và kết quả `swift test` sau khi viết code; `Q4 APPROVED ASSUMPTION` và `PackageIntakePort` vẫn đang `pending decision` chờ Người 2 chốt SDD C1–C3.
- Alternatives considered: Đánh dấu `MISSING TEST` khi chưa có code — không áp dụng vì 0/8 task đã thực thi và bộ thay đổi hiện tại là tài liệu SDD (docs-only); sẽ đánh `MISSING TEST` nếu có mã nguồn nhưng thiếu test ở giai đoạn `/add-execute`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/trace-wapp-file-association.md` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Xac nhan ket qua truy vet COVERED (19/19 REQ, 4/4 NFR, 16/16 AC, 0 STALE, 0 DRIFT) cho wapp-file-association
- Reviewer: hyy04
- Reviewed at: 2026-12-06T22:54:42+07:00
- Follow-up: /sdd-review --target=.sdd/reviews/sync-wapp-file-association.md
