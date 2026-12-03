## Feature
Slug (trùng tên nhánh `feature/<slug>` hoặc `fix/<slug>`):

## Người duyệt xác nhận trước khi Approve
- [ ] CONTEXT, SPEC, PLAN, TASKS do người thật duyệt, AI không tự điền Human Final Review
- [ ] Code nằm trong phạm vi TASKS và truy vết được `@ears` tới `REQ-XXX`
- [ ] Post-code review có lệnh kiểm tra đã chạy và kết quả
- [ ] Thay đổi ở `.github/`, `.githooks/`, `.claude/`, `scripts/` (nếu có) không nới lỏng quy trình
