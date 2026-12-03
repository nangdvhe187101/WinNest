# Quy trình bắt buộc của nhóm

## Thành viên mới (một lần)
1. Cài Git và Python 3.
2. `git clone <repo>` rồi `sh scripts/setup-team.sh` (Windows: chạy trong Git Bash).

## Thứ tự cho mỗi feature
Tạo nhánh `feature/<slug>` (sửa lỗi: `fix/<slug>`), rồi làm lần lượt. Sau mỗi bước, **một người** đọc và duyệt bằng `/sdd-review`.

| Bước | Lệnh | Được đi tiếp khi |
|---|---|---|
| 0 (một lần cho dự án) | chọn công nghệ trong `.sdd/architecture-profile.md` | Profile `APPROVED` |
| 1 | `/sdd-context --feature=<slug>` | CONTEXT `APPROVED` |
| 2 | `/sdd-spec`, `/sdd-lint` | SPEC `APPROVED & LOCKED` |
| 3 | `/sdd-plan` | PLAN `APPROVED` |
| 4 | `/sdd-tasks` | TASKS `APPROVED` |
| 5 | `/add-execute` | code và test xong |
| 6 | post-code review tại `.sdd/reviews/post-code-<slug>-<ngày>.md` | report `APPROVED`, cập nhật sau lần sửa code cuối |
| 7 | `/git-validate`, người push, mở Pull Request | CI xanh và code owner Approve |

Không dùng Claude Code (Codex, Gemini...): yêu cầu AI đọc `.claude/skills/<tên-lệnh>/SKILL.md` và làm đúng theo đó.

## Các lớp ép buộc

| Lớp | Chặn gì | Giới hạn |
|---|---|---|
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` | nhắc AI | AI có thể bỏ qua |
| Hook Claude Code (`.claude/settings.json`) | sửa SPEC/PLAN/TASKS/code khi bước trước chưa duyệt | chỉ Claude Code; không bắt được file ghi bằng lệnh shell |
| Git hooks (`.githooks/`) | commit sai thứ tự, commit vào main, commit file bí mật | bỏ qua được bằng `--no-verify` hoặc không chạy setup |
| GitHub Actions `sdd-gate` | Pull Request sai quy trình | chỉ chặn merge khi đã bật ruleset |
| Ruleset + CODEOWNERS | merge khi thiếu người duyệt | admin vẫn sửa được ruleset |

Cổng chỉ đọc chữ trong khối review, không biết ai đã gõ. Bằng chứng người thật duyệt là lượt Approve trên GitHub.

## Cài đặt trên GitHub (chủ repo, một lần)
1. Sửa `.github/CODEOWNERS`.
2. Push lần đầu lên `main`.
3. Settings → Rules → Rulesets → New branch ruleset, áp dụng cho default branch, Enforcement `Active`, để trống bypass list:
   - Require a pull request before merging: 1 approval; Require review from Code Owners; Dismiss stale approvals; Require approval of the most recent push.
   - Require status checks to pass: `sdd-gate` (hiện trong danh sách sau khi workflow chạy ở PR đầu tiên).
   - Block force pushes; Restrict deletions.

Ruleset dùng được với repo public trên GitHub Free; repo private cần GitHub Pro, Team hoặc Enterprise.

## Khi bắt đầu có code
Tạo `scripts/ci-verify.sh` chứa đúng các lệnh test/lint/build đã duyệt trong Architecture Profile. Thiếu file này thì PR có code bị chặn. File cấu hình ở thư mục gốc (`package.json`...) cũng tính là code, nên khởi tạo chúng trong một feature, ví dụ `feature/bootstrap-toolchain`.
