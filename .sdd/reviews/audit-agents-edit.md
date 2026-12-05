# SDD Audit — AGENTS.md v2.1.0 (audit A-01)

- Ngày: 2026-12-05
- Phạm vi: Kiểm định repository / governance cho nhánh `chore/approve-agents-edit`, gồm 2 tệp đã stage: `AGENTS.md` (v2.0.0 → v2.1.0) và `.sdd/reviews/agents-edit.md` (`APPROVED`), đối chiếu `CONSTITUTION.md` v2.1.0, `.gitignore`, `.sdd/architecture-profile.md` v2.0.0 và `.sdd/shared_context.md`
- Lý do: `/git-validate --scope=commit` mục 3 yêu cầu `/sdd-audit` khi `AGENTS.md` thay đổi
- Profile: `.sdd/architecture-profile.md` v2.0.0 `Status: APPROVED` (`nang`, `2026-12-04T04:10:57+07:00`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`)
- Kết quả: **PASS (0 `FAIL`, 0 `CONFIGURATION GAP`, 2 `WARNING` — không có lỗi Layer 1 chặn commit governance)**. Các check trên source code thực thi là `N/A` vì chưa có mã nguồn (`src/` và `tests/` chỉ chứa `.gitkeep`).

---

## 1. Kết quả theo 3 tầng Constitution & Governance

| Rule / Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret & PII | **PASS** | Quét `git diff --cached` theo các mẫu API key, token, private key (`SEC-01`, `.sdd/constraints/safety.md` §3): `DIFF_SECRET_HITS = 0`, `DIFF_EMAIL_HITS = 0`. `.gitignore` giữ nguyên đầy đủ các dòng chặn secret (`.env`, `.env.*`, `*.pem`, `*.key`, `secrets/`). `AGENTS.md` mục 2.1 bổ sung điều kiện `.gitignore` chỉ được thêm dòng và cấm xóa/sửa/vô hiệu (kể cả bằng `!`) các dòng chặn secret; mục 2.2 path bị cấm không đổi. |
| `SEC-02` access control | **N/A** | Thay đổi governance-only; không có tính năng xác thực/phân quyền ứng dụng. |
| `DATA-01` dữ liệu cốt lõi | **N/A** | Thay đổi governance-only; không thay đổi dữ liệu nghiệp vụ hay persistence. |
| `ARCH-01` Clean Architecture & scope | **PASS (mức governance)** | 5 path được mở (`Sources/`, `Tests/`, `Package.swift`, `project.yml`, `.gitignore`) khớp chính xác layout Swift của `.sdd/architecture-profile.md` v2.0.0 mục 2.1 (`APPROVED`, RFC-001) và đóng phát hiện A-01 của `.sdd/reviews/audit-repository.md`; không mở rộng sang `*.xcodeproj`, `.build/` hay `.github/`. Chưa có mã nguồn (`src/` và `tests/` chỉ có `.gitkeep`). |
| `ARCH-02` async & reliability | **N/A** | Chưa có source code thực thi. |
| `ENG-01` `@ears` trace | **N/A** | Chưa có business method trong source code. |
| `ENG-02` safe error contract | **N/A** | Chưa có source code thực thi. |
| `ENG-03` lệnh xác minh & quyền công cụ | **PASS (mức governance)** | `AGENTS.md` mục 3 Tool Permissions giữ nguyên hoàn toàn: shell test/lint/build chỉ chạy exact approved command, `git commit` Restricted, `git push` Forbidden, cài third-party package Restricted. Không có nới quyền nào ngoài 5 path đã duyệt. |
| Quy trình `/sdd-agents-edit` & peer review | **PASS** | `.sdd/reviews/agents-edit.md` có lịch sử `REVISE` của `nang` (`2026-12-04T23:12:33+07:00`), đã cập nhật diff/changelog/recommendation và được peer review `APPROVED` bởi `hyy04` (`2026-12-05T11:00:07+07:00`) theo yêu cầu `AGENTS.md` mục 8. `git diff --cached AGENTS.md` (`+7/-2` dòng) khớp nguyên văn 100% với diff đã `APPROVED` (Version `2.0.0` → `2.1.0`, mục 2.1 và Changelog `v2.1.0`); `CONSTITUTION.md` không đổi. |

---

## 2. Phát hiện (`WARNING` — không chặn commit governance)

| ID | Vị trí | Phát hiện | Ảnh hưởng | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | `AGENTS.md` dòng 39 | Điều kiện `.gitignore` (*chỉ được thêm dòng; không xóa, sửa hay vô hiệu kể cả bằng `!` các dòng chặn secret*) là quy tắc vận hành cho Agent, chưa có hook/script tự động kiểm nội dung `.gitignore`. | Rủi ro trung bình nếu Agent vi phạm quy tắc khi sửa `.gitignore` ở task sau. | Giảm thiểu bằng post-code review bắt buộc kiểm diff `.gitignore` cho mọi task chạm tệp này (đặc biệt `embed-wine/T001` theo A-05), đúng như đã ghi nhận trong `.sdd/reviews/agents-edit.md`. |
| W-02 | Repository-wide (`.sdd/reviews/audit-repository.md` A-02..A-06) | Bản cập nhật `AGENTS.md` v2.1.0 đóng hoàn toàn A-01; các mục A-02 (`src/`/`tests/` template), A-03 (`CLAUDE.md`), A-04 (CI macOS), A-05 (thêm `.build/` và `*.xcodeproj` vào `.gitignore` ở T001) và A-06 (dọn câu chữ profile) vẫn còn mở ngoài phạm vi commit này. | Không chặn commit governance `AGENTS.md` v2.1.0; A-02 và A-05 cần xử lý trong `embed-wine/T001`. | Xử lý theo đúng phạm vi đã phân công ở `embed-wine/PLAN.md` và `/sdd-claude-edit`. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/audit-agents-edit.md` — kiểm định read-only thay đổi governance `AGENTS.md` v2.1.0 và `.sdd/reviews/agents-edit.md` trên nhánh `chore/approve-agents-edit`
- Recommendation: Chấp nhận kết quả audit **PASS** (0 `FAIL`, 0 `CONFIGURATION GAP`, 2 `WARNING`) bằng `/sdd-review --target=.sdd/reviews/audit-agents-edit.md --status=APPROVED ...`, sau đó stage `.sdd/reviews/audit-agents-edit.md` và chạy lại `/git-validate --scope=commit` để hoàn tất điều kiện commit.
- Evidence: `git diff --cached AGENTS.md` (`+7/-2` dòng khớp nguyên văn `.sdd/reviews/agents-edit.md`); `DIFF_SECRET_HITS = 0`, `DIFF_EMAIL_HITS = 0`; `.gitignore` còn nguyên các dòng chặn secret; `.sdd/reviews/agents-edit.md` `APPROVED` (`hyy04`, `2026-12-05T11:00:07+07:00`) sau `REVISE` của `nang`; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0 không đổi.
- Risks and assumptions: Điều kiện bảo vệ `.gitignore` chưa có cổng tự động kiểm nội dung (W-01), dựa vào post-code review khi thực thi task chạm `.gitignore`. Audit thực hiện read-only trên tài liệu governance (chưa có mã Swift để chạy build/test).
- Alternatives considered: Ghi đè trực tiếp `.sdd/reviews/audit-repository.md` (báo cáo cũ ngày 2026-12-04 của đợt `CONSTITUTION.md` v2.1.0) — bị loại để giữ nguyên lịch sử audit cũ và tách bạch phạm vi commit governance `AGENTS.md` v2.1.0.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/audit-agents-edit.md` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua audit PASS (0 FAIL, 0 CONFIGURATION GAP, 2 WARNING) cho AGENTS.md v2.1.0; ghi nhan W-01 kiem soat qua post-code review
- Reviewer: hyy04
- Reviewed at: 2026-12-05T11:05:36+07:00
- Follow-up: Stage .sdd/reviews/audit-agents-edit.md va chay lai /git-validate --scope=commit
