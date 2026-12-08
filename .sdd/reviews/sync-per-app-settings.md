# SDD Sync — per-app-settings

## SDD SYNC — lượt 1 (2026-12-08)

- Feature: per-app-settings
- Reason: Hoan tat duyet TASKS.md v1.0.0 cho per-app-settings (D6)
- Contract: N/A (registry-only; tương thích read-only với `app-list` (D1), `run-stop-app` (D2), `delete-app` (D5), `wapp-file-association` (C4) và `embed-wine` không đổi schema/source; hợp đồng mới `PerAppSettingsReadPort` (`PerAppLaunchConfiguration` kèm mảng `argv` tách sẵn) giữ `pending decision` vì `D2` đã khoá và `A5` chưa có SDD nên không sửa `.sdd/shared_context.md`)
- Producer: per-app-settings
- Owner: Người 3 (hyy04)
- Consumers: `app-list` (D1 — gắn điểm vào nút/menu ngữ cảnh "Cài đặt" và đọc trạng thái đĩa), `run-stop-app` (D2 — đọc trạng thái đang chạy gồm `StopFailed`, và consumer tương lai của `PerAppSettingsReadPort` tại `Preparing`), `delete-app` (D5 — đọc trạng thái `Deleting`/khoá nền), `embed-wine` & `wapp-file-association` (tái sử dụng read-only `ClockPort` và `maskPathForLog`), `app-environment` (A5 tương lai — áp dụng phiên bản Windows/đồ hoạ)
- Compatibility: compatible read-only với D1, D2, D5, C4 và `embed-wine`; pending decision cho `PerAppSettingsReadPort` (nối `D2`/`A5`); registry-only compatible
- Evidence: `CONTEXT.md` v0.1.0 `APPROVED` (`hyy04`, `2026-12-08T14:44:37+07:00`); `SPEC.md` v1.0.0 `APPROVED & LOCKED` (`hyy04`, `2026-12-08T14:55:38+07:00`, `Depth: DETAILED`, `Risk posture: elevated`, `REQ-001`..`REQ-022`, 4 NFR, 6 trạng thái, 19 AC); `.sdd/reviews/lint-per-app-settings.md` `PASS & APPROVED` (`hyy04`, `2026-12-08T14:54:52+07:00`); `PLAN.md` v1.0.0 `APPROVED` (`hyy04`, `2026-12-08T15:20:26+07:00`, chốt Q1–Q4); `TASKS.md` v1.0.0 `APPROVED` (`hyy04`, `2026-12-08T15:36:03+07:00`, 8 task `T001`–`T006`, 25 giờ); `.sdd/reviews/audit-per-app-settings.md` (`PASS`, `PENDING`); `.sdd/reviews/trace-per-app-settings.md` (`COVERED`, `PENDING`); `.sdd/architecture-profile.md` v2.0.0 `APPROVED` (`nang`, `2026-12-04T04:10:57+07:00`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0)
- Unresolved decision: (1) External blockers trước `/add-execute`: merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), hoàn tất `embed-wine/T001`, Human duyệt lại `.sdd/architecture-profile.md`, và các task dùng chung `embed-wine/{T003,T013d}`, `wapp-file-association/T001`, `app-list/{T008,T009}`, `delete-app/{T002,T004}`, `run-stop-app/T004`; (2) Duyệt 3 báo cáo review đang `PENDING` (`audit-per-app-settings.md`, `trace-per-app-settings.md`, `sync-per-app-settings.md`) trước `/git-validate --scope=commit --feature=per-app-settings`; (3) Đồng bộ hợp đồng `PerAppSettingsReadPort` (kèm `/sdd-update` nhẹ cho `D2` hoặc giao `A5`) khi tích hợp
- Next trace/sync step: Duyệt `.sdd/reviews/audit-per-app-settings.md`, `.sdd/reviews/trace-per-app-settings.md` và `.sdd/reviews/sync-per-app-settings.md` qua `/sdd-review`, stage 9 tệp của `per-app-settings` trên nhánh `feature/per-app-settings` rồi chạy `/git-validate --scope=commit --feature=per-app-settings` (chạy lại `/sdd-trace --feature=per-app-settings --diff` và `/sdd-sync --feature=per-app-settings` sau khi triển khai code T001–T005b hoặc khi tích hợp `D2`/`A5`)

## Action Record — sync-per-app-settings-1

- Actor: Agent (Antigravity)
- Approved scope and file boundary: Human yêu cầu `/sdd-sync --feature=per-app-settings`; chỉ cập nhật dòng `per-app-settings` trong `.sdd/README.md` và tạo `.sdd/reviews/sync-per-app-settings.md`
- Profile binding and exact commands: N/A (registry-only; không sinh code hay chạy lệnh build/test)
- State-change category: none
- Human checkpoint: `CONTEXT.md`, `SPEC.md`, `lint-per-app-settings.md`, `PLAN.md` và `TASKS.md` đều đã có `Human Final Review: APPROVED` trước action; không thực hiện shared-contract write lên `.sdd/shared_context.md`
- Task execution grant: N/A (không phải task execution)
- Host execution-claim evidence: UNVERIFIED
- Actions and result: Cập nhật cột Status của `per-app-settings` trong `.sdd/README.md` phản ánh đủ `CONTEXT`, `SPEC` (`APPROVED & LOCKED`), `PLAN`, `TASKS` đều `APPROVED` và ghi rõ trạng thái `audit`/`trace` cùng external blockers của `T001`; `.sdd/shared_context.md` giữ nguyên không đổi
- Validation route: `/git-validate --scope=commit --feature=per-app-settings` (sau khi duyệt `audit`, `trace`, `sync` rồi stage 9 tệp trên nhánh `feature/per-app-settings`)
- Post-code review: N/A (docs-only)
- Residual blocker: none cho registry; `/add-execute` vẫn bị chặn bởi merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), `embed-wine/T001`, re-approval `.sdd/architecture-profile.md` và các task dùng chung `embed-wine`/C4/D1/D2/D5
- Sync-back decision: Đã có `.sdd/reviews/trace-per-app-settings.md` (`COVERED` mức Spec→Plan→Tasks); chạy lại `/sdd-trace --feature=per-app-settings --diff` và `/sdd-sync --feature=per-app-settings` sau khi triển khai code T001–T005b hoặc khi tích hợp `D2`/`A5`

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/sync-per-app-settings.md` và dòng `per-app-settings` trong `.sdd/README.md` (registry-only sync lượt 1)
- Recommendation: Chấp nhận bản đồng bộ registry cho `per-app-settings` (CONTEXT, SPEC, PLAN, TASKS đều `APPROVED`; giữ nguyên `.sdd/shared_context.md` cho tới khi tích hợp nối `D2`/`A5`) bằng `/sdd-review --target=.sdd/reviews/sync-per-app-settings.md --status=APPROVED ...`.
- Evidence: Header và khối `Human Final Review` của `CONTEXT.md`, `SPEC.md`, `PLAN.md`, `TASKS.md` trong `.sdd/features/per-app-settings/`, `.sdd/reviews/{lint,audit,trace}-per-app-settings.md`, `.sdd/architecture-profile.md` v2.0.0 và `AGENTS.md` v2.0.0.
- Risks and assumptions: Dòng registry cần được sync lại sau khi triển khai code T001–T006 hoặc khi đóng băng hợp đồng `PerAppSettingsReadPort` vào `.sdd/shared_context.md`.
- Alternatives considered: Ghi thẳng `PerAppSettingsReadPort` vào `.sdd/shared_context.md` ngay lúc này — bị loại vì `A5` chưa có SDD và `D2` chưa tích hợp nối trực tiếp.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/sync-per-app-settings.md` (cùng với `audit-per-app-settings.md` và `trace-per-app-settings.md` đang `PENDING`) trước khi chạy `/git-validate --scope=commit --feature=per-app-settings`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan dong bo registry-only cho per-app-settings (giu nguyen shared_context.md cho den khi tich hop D2/A5)
- Reviewer: hyy04
- Reviewed at: 2026-12-08T15:39:34+07:00
- Follow-up: Stage 9 tep tren feature/per-app-settings va chay /git-validate --scope=commit --feature=per-app-settings
