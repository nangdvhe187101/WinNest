# SDD Trace — wine-run-exe

- Ngày: 2026-12-05
- Lệnh: `/sdd-trace --feature=wine-run-exe --diff`, do `/git-validate` yêu cầu khi `SPEC.md` thay đổi
- Phạm vi: SPEC v0.2.1 APPROVED & LOCKED, PLAN v0.2.0 APPROVED, TASKS v1.1.1 APPROVED, nhánh `fix/wine-run-exe`
- Code và test: repository chưa có `Package.swift`, `Sources/`; thư mục test chỉ có `.gitkeep`, nên cột `@ears` và test là `N/A`, không phải `COVERED`
- Kết quả: 17/17 requirement có trong PLAN mục 4 và có task. Không thấy `STALE` hay `DRIFT`. Không đổi `.sdd/shared_context.md`. Task `embed-wine` được dẫn đều tồn tại trong TASKS v1.1.0 của feature đó.

| Requirement | Thành phần ở PLAN | Task | Code (`@ears`) | Test | Nhất quán |
| :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-001 | `RunIntakeUseCase`, `FileItemInspector`, `LaunchUseCase` | T002, T004, T006, T009, T011 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-002 | `RunIntakeUseCase` | T002, T009 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-003 | `RunIntakeUseCase`, trạng thái từ `StartupCheckUseCase` | T002, T009 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-004 | `RunSessionUseCase`, `PreferencesPort` | T004, T006, T010 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-005 | `RunSessionUseCase`, `SessionWindowPort`; môi trường mới = chưa có dấu "đã chuẩn bị" của WinNest (mục 6.3) | T001, T005, T007, T008 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-006 | `RunSessionUseCase`; mã thoát từ `Process`; bị signal → "không có mã thoát"; phiên bị bỏ output không có đường tới log | T001, T005 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-007 | `RunSessionUseCase`, `RunMessages`; mô tả sự cố theo loại và bước tiếp theo theo `embed-wine` REQ-017 | T002, T004, T008, T010 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-008 | `RunSessionUseCase` | T001, T005, T010 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-009 | `LogStorePort`, `ProcessRunner` (mục 6.1) | T005, T007, T012 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-010 | `RunSessionUseCase` (không lưu phiên) | T005, T010 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-011 | `RunMessages`, view | T002, T010 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-012 | `PrefixPreparationUseCase`, biến môi trường khi khởi chạy (mục 6.3) | T008, T012 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-013 | `FolderScanUseCase`, `FolderLister` | T001, T002, T003, T006, T009 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-014 | `ExeRanking`, `FolderScanUseCase`, view | T001, T003, T004 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-015 | `FolderScanUseCase` | T003 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-016 | `RunIntakeUseCase`, `FolderLister` | T002, T006 | N/A | N/A | Spec, Plan, Task khớp |
| REQ-017 | `RunIntakeUseCase` | T002, T009, T011 | N/A | N/A | Spec, Plan, Task khớp |

## Tác động của thay đổi SPEC (v0.2.0 → v0.2.1)

- Code, test bị ảnh hưởng: không có (chưa có code).
- Task: REQ-006, REQ-009 (T005, T010, T012); REQ-007 (T004, T010); REQ-011 chỉ nêu rõ che secret, adapter ghi log thuộc `embed-wine`.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: trace `wine-run-exe` sau đợt sửa tài liệu
- Recommendation: Chấp nhận độ phủ ở mức tài liệu. Chạy lại trace sau mỗi task code.
- Evidence: đối chiếu bằng script giữa SPEC, PLAN mục 4 và TASKS mục 3.
- Risks and assumptions: Đối chiếu theo mã REQ, không chứng minh nội dung task đủ để đạt requirement. Chưa có code.
- Alternatives considered: Ghi `MISSING TEST` cho cả 17 REQ; không chọn vì commit chỉ có tài liệu và chưa task nào chạy.
- Required human decision: Chấp nhận hoặc yêu cầu bổ sung.

## Human Final Review

- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
