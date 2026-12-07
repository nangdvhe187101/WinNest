# SDD Trace — drag-drop-import

- Ngày: 2026-12-06
- Phạm vi: `--feature=drag-drop-import --diff` (truy vết toàn bộ `REQ-001`–`REQ-022`, `NFR-01`–`NFR-04`, `AC-01`–`AC-18` từ `SPEC.md` v1.0.0 đến `PLAN.md` v1.0.0, `TASKS.md` v1.0.0, code/test và shared contract)
- Kết quả: **PASS / COVERED (mức đặc tả & kế hoạch)** — 22/22 `REQ`, 4/4 `NFR`, 18/18 `AC` đều được truy vết đầy đủ `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code. Code & test execution là `N/A` do chưa có mã nguồn Swift (`0/8` task chạy; `Package.swift` và `Sources/` chưa khởi tạo, `src/`/`tests/` chỉ còn `.gitkeep` từ template cũ).

---

## 1. Requirement Traceability Matrix (RTM)

| Requirement ID | Spec Version | Plan Component | Task ID | Code Location (`@ears`) | Test Status | Coverage/Consistency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `REQ-001` | v1.0.0 (NEW) | `DragDropImportPolicy`, `DragDropImportFlowController`, `LibraryDropZoneView` | `T001`, `T003`, `T006b`, `T007` | N/A (chưa triển khai) | N/A (`AC-01` chờ T003/T006b/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-002` | v1.0.0 (NEW) | `DragDropImportFlowController`, `LibraryDropZoneView` | `T003`, `T006b`, `T007` | N/A (chưa triển khai) | N/A (`AC-01`, `AC-02` chờ T003/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-003` | v1.0.0 (NEW) | `DragDropImportFlowController`, `DropPayloadExtractor`, `LibraryDropZoneView` | `T003`, `T006a`, `T006b`, `T007` | N/A (chưa triển khai) | N/A (`AC-03`, `AC-04` chờ T003/T004/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-004` | v1.0.0 (NEW) | `ImportPickerPort`, `DragDropImportFlowController`, `DragDropImportAssembly` (`NSOpenPanel` `beginSheetModal`) | `T002`, `T003`, `T006b`, `T007` | N/A (chưa triển khai) | N/A (`AC-02`, `AC-03`, `AC-04` chờ T003/T006b/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-005` | v1.0.0 (NEW) | `DragDropImportPolicy`, `DragDropImportFlowController`, `DropPayloadExtractor` (`NSItemProvider`) | `T001`, `T003`, `T006a`, `T007` | N/A (chưa triển khai) | N/A (`AC-05` chờ T001/T003/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-006` | v1.0.0 (NEW) | `WappPathNormalizer` (C4), `DragDropImportPolicy`, `DragDropImportFlowController`, `DropPayloadExtractor` | `T001`, `T003`, `T006a`, `T007` | N/A (chưa triển khai) | N/A (`AC-06` chờ T001/T003/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-007` | v1.0.0 (NEW) | `DragDropImportPolicy`, `DragDropImportFlowController`, `ExternalIntakeActivityAdapter`, `LibraryDropZoneView` | `T001`, `T003`, `T005`, `T006b`, `T007` | N/A (chưa triển khai) | N/A (`AC-01`, `AC-02`, `AC-07` chờ T003/T005/T006b) | COVERED (Spec→Plan→Tasks) |
| `REQ-008` | v1.0.0 (NEW) | `DragDropImportPolicy`, `DragDropImportFlowController`, `ValidateAndHandoffImportUseCase` (`.busy`) | `T001`, `T002`, `T003`, `T005`, `T007` | N/A (chưa triển khai) | N/A (`AC-07`, `AC-16` chờ T002/T003/T005) | COVERED (Spec→Plan→Tasks) |
| `REQ-009` | v1.0.0 (NEW) | `WappPathNormalizer` (C4), `DragDropImportPolicy`, `DragDropImportFlowController`, `ExternalIntakeActivityAdapter` | `T001`, `T003`, `T005`, `T007` | N/A (chưa triển khai) | N/A (`AC-08` chờ T003/T005/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-010` | v1.0.0 (NEW) | `ValidateAndHandoffImportUseCase`, `LocalImportInputValidator` | `T002`, `T004`, `T007` | N/A (chưa triển khai) | N/A (`AC-03`, `AC-04`, `AC-09`–`14` chờ T002/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-011` | v1.0.0 (NEW) | `ValidateAndHandoffImportUseCase`, `LocalImportInputValidator` | `T002`, `T004`, `T007` | N/A (chưa triển khai) | N/A (`AC-10` chờ T002/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-012` | v1.0.0 (NEW) | `DragDropImportPolicy`, `LocalImportInputValidator`, `DragDropImportMessages` | `T001`, `T002`, `T004`, `T007` | N/A (chưa triển khai) | N/A (`AC-11` chờ T001/T002/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-013` | v1.0.0 (NEW) | `ValidateAndHandoffImportUseCase`, `LocalImportInputValidator` (`opendir`/`readdir` short-circuit) | `T002`, `T004`, `T007` | N/A (chưa triển khai) | N/A (`AC-04`, `AC-12` chờ T002/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-014` | v1.0.0 (NEW) | `ForbiddenDirectoryPolicy`, `LocalImportInputValidator` (`realpath` `lowercased()`) | `T001`, `T002`, `T004`, `T007` | N/A (chưa triển khai) | N/A (`AC-04`, `AC-13` chờ T001/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-015` | v1.0.0 (NEW) | `ValidateAndHandoffImportUseCase`, `LocalImportInputValidator`, `WappAssociationClockPort` (C4) | `T002`, `T003`, `T004`, `T007` | N/A (chưa triển khai) | N/A (`AC-14`, `AC-15` chờ T002/T003/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-016` | v1.0.0 (NEW) | `ValidateAndHandoffImportUseCase`, `LocalImportInputValidator` (`O_RDONLY`) | `T002`, `T004`, `T007` | N/A (chưa triển khai) | N/A (`AC-15` chờ T004 xattr giả + T007 Gatekeeper thật) | COVERED (Spec→Plan→Tasks) |
| `REQ-017` | v1.0.0 (NEW) | `ValidateAndHandoffImportUseCase`, `LocalImportInputValidator`, `PackageIntakePort` (C4), `FolderPackageIntakePort` | `T002`, `T004`, `T007` | N/A (chưa triển khai) | N/A (`AC-03`, `AC-04`, `AC-09`, `AC-16` chờ T002/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-018` | v1.0.0 (NEW) | `ValidateAndHandoffImportUseCase`, `LocalImportInputValidator` | `T002`, `T004`, `T007` | N/A (chưa triển khai) | N/A (`AC-16` chờ T002/T004) | COVERED (Spec→Plan→Tasks) |
| `REQ-019` | v1.0.0 (NEW) | `ValidateAndHandoffImportUseCase`, `UnavailableFolderIntakeAdapter`, `LibraryDropZoneView` | `T002`, `T005`, `T006b`, `T007` | N/A (chưa triển khai) | N/A (`AC-17` chờ T002/T005/T006b) | COVERED (Spec→Plan→Tasks) |
| `REQ-020` | v1.0.0 (NEW) | `ValidateAndHandoffImportUseCase`, `DragDropImportFlowController`, `PackageIntakePort`, `FolderPackageIntakePort` | `T002`, `T003`, `T005`, `T007` | N/A (chưa triển khai) | N/A (`AC-01`, `AC-07`, `AC-08`, `AC-17` chờ T002/T003) | COVERED (Spec→Plan→Tasks) |
| `REQ-021` | v1.0.0 (NEW) | `DragDropImportMessages`, `LibraryDropZoneView` | `T001`, `T006b`, `T007` | N/A (chưa triển khai) | N/A (`AC-18` chờ T001/T006b/T007) | COVERED (Spec→Plan→Tasks) |
| `REQ-022` | v1.0.0 (NEW) | `DragDropImportMessages`, `LibraryDropZoneView` | `T001`, `T006b`, `T007` | N/A (chưa triển khai) | N/A (`AC-18` chờ T001/T006b/T007) | COVERED (Spec→Plan→Tasks) |

*Truy vết NFR:* `NFR-01` → `T002`, `T003`, `T004`, `T007` (`AC-14`); `NFR-02` → `T003` *(phần xử lý D3 qua port giả)*, `T004` *(short-circuit)*, `T007` *(thực tế macOS)* (`AC-01`, `AC-03`, `AC-04`); `NFR-03` → `T002`, `T004`, `T007` (`AC-09`, `AC-10`); `NFR-04` → `T001`, `T004`, `T007` (`AC-18`).

---

## 2. Requirement Impact Analysis (`--diff`)

- **Diff nguồn:** `.sdd/features/drag-drop-import/SPEC.md` v1.0.0 (`APPROVED & LOCKED`) là bản đặc tả khởi tạo mới của feature `drag-drop-import` (chưa có phiên bản trước đó và chưa có mã Swift trong `Sources/` hoặc `Tests/`).
- **Ảnh hưởng lên code/test hiện có:** Không có file code hoặc test nào bị hỏng liên kết (`0` broken trace, `0` `IMPL OUTDATED`).
- **Ảnh hưởng lên downstream SDD artifact:** `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) đều sinh trực tiếp từ `SPEC.md` v1.0.0 và phủ trọn bộ 22/22 `REQ`, 4/4 `NFR`, 18/18 `AC`.

---

## 3. Consistency, Gap & Orphan Detection

| Kiểm tra | Kết quả | Evidence |
| :--- | :--- | :--- |
| Plan / Tasks `STALE` | **PASS (0 STALE)** | Cả `PLAN.md` v1.0.0 (`APPROVED`) và `TASKS.md` v1.0.0 (`APPROVED`) tham chiếu đúng `SPEC.md` v1.0.0 (`APPROVED & LOCKED`) và khớp `Feature Lock`. |
| Task `[x]` thiếu Action Record / checkpoint | **PASS (0 thiếu)** | 0/8 task đã thực thi (`Current Handoff State` chưa có Execution Record). |
| Shared contract `DRIFT` | **PASS (0 DRIFT)** | `CONTEXT.md`, `SPEC.md`, `PLAN.md` (mục 6, Q1–Q4) và `TASKS.md` (mục 1) đồng nhất ghi tái sử dụng read-only/compatible các thành phần của C4/D1/D5/`embed-wine`, và `PackageIntakePort` (C3) cùng hợp đồng mới `FolderPackageIntakePort` (D3–D4) giữ `pending decision` (owner: Người 3 `hyy04`) chưa đóng băng trong `.sdd/shared_context.md`. *(Lưu ý: `.sdd/README.md` dòng 25 cần chạy `/sdd-sync --feature=drag-drop-import` để gỡ W-01 của `audit-drag-drop-import.md`.)* |
| Review evidence stale | **PASS (0 stale)** | `CONTEXT.md`, `SPEC.md` (`APPROVED & LOCKED`), `lint-drag-drop-import.md`, `PLAN.md`, `TASKS.md` đều có `Human Final Review: APPROVED` và không đổi nội dung sau khi duyệt; `.sdd/reviews/audit-drag-drop-import.md` hiện ở trạng thái `PENDING` (cần duyệt qua `/sdd-review` trước khi commit/PR). |
| Untraced requirements / Orphan code | **PASS (0 gap, 0 orphan)** | 22/22 `REQ`, 4/4 `NFR`, 18/18 `AC` đã ánh xạ đầy đủ; 0 file `.swift` hiện hữu (`Package.swift` và `Sources/` chưa tồn tại, `src/`/`tests/` chỉ còn `.gitkeep`). |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/trace-drag-drop-import.md` — báo cáo `/sdd-trace --feature=drag-drop-import --diff` (truy vết `REQ-001`–`REQ-022`, `NFR-01`–`NFR-04`, `AC-01`–`AC-18`)
- Recommendation: Chấp nhận báo cáo truy vết **COVERED** (mức tài liệu `SPEC` → `PLAN` → `TASKS`; 0 `STALE`, 0 `DRIFT`, 0 untraced requirement, 0 orphan code) bằng `/sdd-review --target=.sdd/reviews/trace-drag-drop-import.md --status=APPROVED ...`; tiếp theo chạy `/sdd-sync --feature=drag-drop-import` để đồng bộ `.sdd/README.md` (gỡ W-01 của `audit-drag-drop-import.md`) và duyệt đầy đủ 3 báo cáo (`audit`, `trace`, `sync`) trước `/git-validate --scope=commit --feature=drag-drop-import`. Sau khi triển khai code ở `T001`–`T006b`, chạy lại `/sdd-trace --feature=drag-drop-import --diff` để xác minh trực tiếp `@ears` và kết quả `swift test`.
- Evidence: Đối chiếu trực tiếp `.sdd/features/drag-drop-import/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/{lint,audit}-drag-drop-import.md`, `.sdd/shared_context.md`, `.sdd/README.md` và xác nhận `Package.swift` = vắng, `Sources/` = vắng, `src/`/`tests/` chỉ chứa `.gitkeep`.
- Risks and assumptions: Truy vết hiện tại chỉ chứng minh độ phủ `SPEC` → `PLAN` → `TASKS` (mức đặc tả/kế hoạch), không thay thế truy vết `@ears` và kết quả `swift test` sau khi viết code; hợp đồng `PackageIntakePort` (C3) và `FolderPackageIntakePort` (D3–D4) vẫn đang `pending decision` chờ SDD D4 và B/C1–C3.
- Alternatives considered: Đánh dấu `MISSING TEST` khi chưa có code — không áp dụng vì 0/8 task đã thực thi và bộ thay đổi hiện tại là tài liệu SDD (docs-only); sẽ đánh `MISSING TEST` nếu có mã nguồn nhưng thiếu test ở giai đoạn `/add-execute`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/trace-drag-drop-import.md` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Xac nhan ket qua truy vet COVERED (22/22 REQ, 4/4 NFR, 18/18 AC, 0 STALE, 0 DRIFT) cho drag-drop-import
- Reviewer: hyy04
- Reviewed at: 2026-12-06T23:47:47+07:00
- Follow-up: /sdd-review --target=.sdd/reviews/sync-drag-drop-import.md
