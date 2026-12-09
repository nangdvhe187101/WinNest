# SDD Trace — embed-wine

- Ngày: 2026-12-05
- Lệnh: `/sdd-trace --feature=embed-wine --diff`, do `/git-validate` yêu cầu khi `SPEC.md` thay đổi
- Phạm vi: SPEC v1.2.2 APPROVED & LOCKED, PLAN v1.1.0 APPROVED, TASKS v1.1.0 APPROVED, nhánh `fix/embed-wine`
- Code và test: repository chưa có `Package.swift`, `Sources/`, `Tests/` của feature, nên cột `@ears` và test là `N/A`, không phải `COVERED`
- Kết quả: 25/25 requirement có trong PLAN mục 4 và có task. Trong `embed-wine` không thấy `STALE` hay `DRIFT`. Không đổi `.sdd/shared_context.md`.

| Requirement | Thành phần ở PLAN | Task | Code (`@ears`) | Test | Nhất quán |
| :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-001 | `StartupCheckUseCase`, `RuntimeEligibility`, `SystemInfoPort` | T003, T004, T013e, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-002 | `StartupCheckUseCase` | T004, T013e, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-003 | `StartupCheckUseCase`, `RosettaPort` | T004, T013e, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-004 | `DownloadRuntimeUseCase`, `DiskSpacePort` | T002, T006a, T013d, T014a, T016a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-005 | `DownloadRuntimeUseCase`, `DiskSpacePort` | T002, T006a, T013d, T014a, T016a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-006 | `DownloadRuntimeUseCase`, `ReleaseCatalogPort` | T006a, T011, T013d, T014a, T016a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-007 | `URLSessionDownloader`, `FailurePolicy` | T005, T011, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-008 | `DownloadRuntimeUseCase`, `DownloadPort`, `StateStorePort` | T002, T006b, T011, T014a, T017 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-009 | `DownloadRuntimeUseCase`, `DownloadPort`, `StateStorePort` | T006a, T012, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-010 | `FailurePolicy` | T005, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-011 | `FailurePolicy` | T005, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-012 | `FailurePolicy` | T005, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-013 | `DownloadRuntimeUseCase`, `HashPort` | T006b, T013a, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-014 | `StartupCheckUseCase` | T004, T013e, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-015 | `StartupCheckUseCase` | T004, T009a, T013e, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-016 | `LaunchUseCase`, `RuntimeHealthUseCase` | T009a, T014b, T016a, T016b | N/A | N/A | Spec, Plan, Task khớp |
| REQ-017 | `LaunchUseCase`, `ProcessPort`, `RuntimeMessages` | T003b, T009a, T013b, T016b | N/A | N/A | Spec, Plan, Task khớp |
| REQ-018 | `LaunchUseCase`, `LogPolicy`, `LogStorePort`, `FileLogStore` | T009a, T009b, T013b, T013c, T013d, T014b | N/A | N/A | Spec, Plan, Task khớp |
| REQ-019 | `RollbackUseCase` | T010, T014b | N/A | N/A | Spec, Plan, Task khớp |
| REQ-020 | `RuntimeHealthUseCase`, `RuntimeMessages` | T002, T003b, T008, T013a, T013b, T014b, T016a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-021 | `FailurePolicy` | T005, T011, T014a, T017 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-022 | `InstallRuntimeUseCase`, `FileStorePort` | T002, T007, T012, T013a, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-023 | `StartupCheckUseCase`, `RuntimeEligibility` | T003, T004, T014a | N/A | N/A | Spec, Plan, Task khớp |
| REQ-024 | `ReloadUseCase`, `RuntimeEligibility` | T002, T003, T010, T014b | N/A | N/A | Spec, Plan, Task khớp |
| REQ-025 | `RuntimeMessages`, `BundledReleaseCatalog`, view | T002, T003b, T008, T013d, T014a, T014b, T015, T016a | N/A | N/A | Spec, Plan, Task khớp |

## Tác động của thay đổi SPEC (v1.1.0 → v1.2.2)

- Code, test bị ảnh hưởng: không có (chưa có code).
- Task: TASKS v1.1.0 đã viết lại theo SPEC mới. AC-01 đến AC-39 có trong task; AC-40 do `wine-run-exe` T005 kiểm và nằm trong điều kiện hoàn tất (TASKS mục 5).
- Feature khác: `wine-run-exe` SPEC v0.2.0 và PLAN v0.1.0 còn dẫn bản `embed-wine` cũ; xem `audit-sdd-fix-embed-wine.md` W-01 đến W-03.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: trace `embed-wine` sau đợt sửa tài liệu
- Recommendation: Chấp nhận độ phủ ở mức tài liệu. Chạy lại trace sau mỗi task code.
- Evidence: đối chiếu bằng script giữa SPEC, PLAN mục 4 và TASKS mục 3.
- Risks and assumptions: Đối chiếu theo mã REQ, không chứng minh nội dung task đủ để đạt requirement. Chưa có code nên chưa kiểm `@ears` và test.
- Alternatives considered: Ghi `MISSING TEST` cho cả 25 REQ; không chọn vì commit này chỉ có tài liệu và chưa task nào chạy.
- Required human decision: Chấp nhận hoặc yêu cầu bổ sung.

## Human Final Review

- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
