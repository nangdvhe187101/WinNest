# AGENTS.md edit — mở path cho layout Swift

- Ngày: 2026-12-04
- Skill: `/sdd-agents-edit --section=scope --reason="Cho phep Sources/, Tests/, Package.swift, project.yml, .gitignore theo layout Swift da duyet (audit A-01)"`
- Trạng thái: đề xuất, **chưa sửa `AGENTS.md`**. Skill yêu cầu review `APPROVED` trước khi sửa.

## Thay đổi đề xuất

Chỉ sửa `AGENTS.md` mục 2.1 (Scope & Boundaries), dòng "Đọc và ghi":

```diff
-- Đọc và ghi: `src/`, `tests/`, `.sdd/`, `.claude/skills/`, `docs/`, `scripts/`.
+- Đọc và ghi: `src/`, `tests/`, `Sources/`, `Tests/`, `Package.swift`, `project.yml`, `.gitignore`, `.sdd/`, `.claude/skills/`, `docs/`, `scripts/`.
```

Changelog (mục 8), thêm trên `v2.0.0`:

```markdown
### v2.1.0 (2026-12-04)

- Scope: thêm `Sources/`, `Tests/`, `Package.swift`, `project.yml`, `.gitignore` vào path đọc và ghi, theo layout Swift của Architecture Profile (RFC-001) và audit A-01, A-05. Không đổi quyền nào khác.
```

Version header: `2.0.0` → `2.1.0` (minor: thêm path được phép, theo quy ước "thêm rule/section → minor" của mục 8).

## Không đổi

- Mục "Chỉ đọc" (`package.json`, `tsconfig.json`, `CONSTITUTION.md`, `CLAUDE.md`), mục 2.2 path bị cấm, mục 3 Tool Permissions (commit Restricted, push Forbidden, cài package Restricted), các mục 4–7.
- `src/`, `tests/` của template vẫn trong danh sách. Bỏ chúng là việc của T001 (audit A-02), cần Human xác nhận xóa.
- Không thêm `*.xcodeproj`, `.build/`, `.github/` hay thư mục nào khác.
- `scripts/ci-verify.sh` không cần thêm: `scripts/` đã nằm trong danh sách đọc và ghi hiện tại.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `AGENTS.md` mục 2.1 (một dòng, thêm 5 path) và mục 8 (changelog); version `2.0.0` → `2.1.0`
- Recommendation: Duyệt thay đổi trên, rồi để Agent áp dụng đúng diff này. Cần thêm ít nhất 1 peer review theo `AGENTS.md` mục 8.
- Evidence: `.sdd/reviews/audit-repository.md` A-01; `.sdd/architecture-profile.md` mục 2.1 (layout `Package.swift`, `project.yml`, `Sources/`, `Tests/`); `AGENTS.md` mục 2.1 hiện chỉ cho ghi `src/`, `tests/`; audit A-05 (`.gitignore` thiếu `.build/`, `*.xcodeproj`); yêu cầu của Human ngày 2026-12-04 ("không nới thêm quyền khác"; thêm `.gitignore` theo TASKS mục 6, chọn (b)).
- Risks and assumptions: Quyền ghi mới chỉ dùng qua task đã duyệt (`/add-execute`); không đổi gate nào. `project.yml` cho phép Agent sửa cấu hình build của app, nhưng sinh project (`xcodegen generate`) vẫn theo profile và RFC-002. Permission impact: thêm 5 path ghi. Security risk: thấp với 4 path code; `.gitignore` là trung bình vì Agent có thể vô tình bỏ các dòng chặn `.env`, `*.pem`, `*.key`, `secrets/`. Giảm thiểu: chỉ được thêm dòng, không xóa dòng chặn secret; post-code review kiểm diff `.gitignore`. Path cấm ở mục 2.2 giữ nguyên. Skill bị ảnh hưởng: `/add-execute`, `/sdd-layer-edit` (đọc path từ AGENTS.md). Execution/ownership: không đổi (`team`, `direct`).
- Alternatives considered: Thay hẳn `src/`, `tests/` bằng `Sources/`, `Tests/` (gọn hơn, nhưng là bỏ quyền và đụng A-02; để T001 xử lý); cho ghi cả thư mục gốc (quá rộng, không chọn).
- Required human decision: Duyệt hoặc REVISE thay đổi path; ghi tên người peer review.

## Human Final Review

- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
