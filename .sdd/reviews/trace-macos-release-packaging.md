# SDD Trace — macos-release-packaging

- Ngày: 2026-12-08
- Lệnh: `/sdd-trace --feature=macos-release-packaging --diff`
- Phạm vi: `CONTEXT.md` v0.1.0 (`APPROVED`, `hyy04`, `2026-12-08T15:58:25+07:00`), `SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-08T16:13:06+07:00`, `Depth: DETAILED`, `Risk posture: elevated`, 240 dòng), `.sdd/reviews/lint-macos-release-packaging.md` (`PASS & APPROVED`, `hyy04`, `2026-12-08T16:13:06+07:00`), nhánh `feature/macos-release-packaging`.
- Trạng thái Pha 2–3 & mã nguồn: **Dừng có chủ đích trước `/sdd-plan` và `/sdd-tasks`** do `embed-wine/T001` chưa tạo `project.yml` và công cụ đóng gói (`xcodegen`, `xcodebuild`, `codesign`, công cụ `.dmg`, CI `macos-latest`) đang `UNVERIFIED`/chưa có binding trong `.sdd/architecture-profile.md` v2.0.0. Vì vậy cột `Plan Component`, `Task ID`, `Code (@ears)` và `Test Status` được ghi nhận trung thực là `N/A` (không báo ảo là `COVERED` cho tầng chưa tồn tại).
- Kết quả tổng hợp: **SPEC-LEVEL COVERED** (22/22 `REQ` và 4/4 `NFR` đều ánh xạ đầy đủ vào 23 `AC`: `AC-01`–`AC-12`, `AC-13a`–`AC-13f`, `AC-14`–`AC-18`; **0 `STALE`**, **0 `DRIFT`**, **0 orphan code**). Không thay đổi `.sdd/shared_context.md`.

---

## 1. Requirement Traceability Matrix (RTM — mức SPEC ↔ AC)

| Requirement ID | Spec Version | Acceptance Criteria | Plan Component | Task ID | Code (`@ears`) | Test Status | Coverage / Consistency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `REQ-001` | v1.0.0 | `AC-01` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-002` | v1.0.0 | `AC-02` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-003` | v1.0.0 | `AC-03` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-004` | v1.0.0 | `AC-04` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-005` | v1.0.0 | `AC-05`, `AC-13b` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-006` | v1.0.0 | `AC-06` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-007` | v1.0.0 | `AC-07` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-008` | v1.0.0 | `AC-08` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-009` | v1.0.0 | `AC-09` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-010` | v1.0.0 | `AC-10` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-011` | v1.0.0 | `AC-11`, `AC-13f` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-012` | v1.0.0 | `AC-12`, `AC-13c` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-013` | v1.0.0 | `AC-12` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-014` | v1.0.0 | `AC-13a`–`AC-13f` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-015` | v1.0.0 | `AC-14` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-016` | v1.0.0 | `AC-14` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-017` | v1.0.0 | `AC-15` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-018` | v1.0.0 | `AC-15` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-019` | v1.0.0 | `AC-16` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-020` | v1.0.0 | `AC-17` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-021` | v1.0.0 | `AC-18` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `REQ-022` | v1.0.0 | `AC-18` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `NFR-01` | v1.0.0 | `AC-02`, `AC-04`, `AC-08`, `AC-09` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `NFR-02` | v1.0.0 | `AC-02`, `AC-04`, `AC-08`, `AC-09`, `AC-11`, `AC-12` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `NFR-03` | v1.0.0 | `AC-03`, `AC-08`, `AC-09`, `AC-10`, `AC-16` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |
| `NFR-04` | v1.0.0 | `AC-12`, `AC-13a`–`AC-13f`, `AC-14` | N/A (dừng trước `PLAN`) | N/A (dừng trước `TASKS`) | N/A | N/A | SPEC↔AC COVERED |

---

## 2. Phân tích tác động (`--diff`) & Kiểm tra nhất quán

- **Tác động lên code / test:** Không có (`0` file mã nguồn hoặc test tồn tại cho feature; `0` orphan code).
- **Tác động lên `PLAN.md` / `TASKS.md`:** Chưa có `PLAN.md`/`TASKS.md` (dừng có chủ đích sau Pha 1 chờ `embed-wine/T001` và xác minh/duyệt lại công cụ đóng gói trong `.sdd/architecture-profile.md`) → `0 STALE`.
- **Tác động chéo feature đã khoá (chỉ đọc, không sửa artifact đã khoá):**
  - `embed-wine` (`SPEC.md` v1.2.2 `REQ-019`/`024`/`025`, `PLAN.md` v1.1.0 mục 8.1, `TASKS.md` v1.1.0 `W-15`/`T017`/`T018`): khớp hoàn toàn (chặn thiếu/sai SHA-256 & dung lượng W-15 ở `REQ-003`, allow-list nội bộ `Resources/wine-releases.json`/`download-config.json` ở `REQ-012`, bảo toàn bản cũ `T018` ở `REQ-019`, cổng phân phối rộng `T017`/mục 8.1 ở `REQ-020`).
  - `wine-run-exe` (`SPEC.md` v0.2.1 `REQ-011` và giới hạn thử tay): khớp hoàn toàn (`REQ-012`, `REQ-020`).
  - `wapp-file-association` (`SPEC.md` v1.0.0 `REQ-001`): khớp hoàn toàn (`REQ-002`, `REQ-003`, `REQ-014` kịch bản 4).
- **Shared contract drift (`.sdd/shared_context.md`):** `0 DRIFT` (không có shared contract write; giữ nguyên `.sdd/shared_context.md` v2.0.0).
- **Review evidence freshness:** `CONTEXT.md` v0.1.0 (`APPROVED`), `SPEC.md` v1.0.0 (`APPROVED & LOCKED`), `lint-macos-release-packaging.md` (`APPROVED`) đều khớp phiên bản mới nhất, không bị stale.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/trace-macos-release-packaging.md` — kết quả `/sdd-trace --feature=macos-release-packaging --diff` ở mức Pha 0–1 (trước `PLAN`/`TASKS`)
- Recommendation: Chấp nhận kết quả truy vết mức SPEC↔AC (**SPEC-LEVEL COVERED**: 22/22 `REQ`, 4/4 `NFR` ↔ 23 `AC`, `0 STALE`, `0 DRIFT`, `PLAN`/`TASKS`/code ghi `N/A` theo quyết định dừng sau Pha 1) qua `/sdd-review --target=.sdd/reviews/trace-macos-release-packaging.md --status=APPROVED ...`; sẽ chạy lại `/sdd-trace --feature=macos-release-packaging --diff` sau khi mở `PLAN.md`/`TASKS.md` và khi triển khai thực tế.
- Evidence: Đối chiếu toàn văn `.sdd/features/macos-release-packaging/SPEC.md` v1.0.0 (`APPROVED & LOCKED`), `CONTEXT.md` v0.1.0 (`APPROVED`), `.sdd/reviews/lint-macos-release-packaging.md` (`APPROVED`), `.sdd/shared_context.md` v2.0.0, `.sdd/architecture-profile.md` v2.0.0, `embed-wine`, `wine-run-exe` và `wapp-file-association`.
- Risks and assumptions: Do dừng trước `PLAN`/`TASKS` nên chưa kiểm được truy vết xuống component/task/`@ears`/test thực thi; báo cáo đã ghi rõ `N/A` thay vì báo ảo `COVERED`.
- Alternatives considered: Báo `UNTRACED`/`MISSING TEST` và chặn commit tài liệu Pha 0–1 — không chọn vì quyết định `Q5` đã khoá rõ dừng sau Pha 1 và phù hợp tiền lệ tài liệu của `embed-wine`.
- Required human decision: Người 3 (`hyy04`) ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/trace-macos-release-packaging.md` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua sdd-trace muc SPEC <-> AC (22/22 REQ, 4/4 NFR, 23/23 AC; PLAN/TASKS/code la N/A do tam dung hop le truoc Pha 2-3)
- Reviewer: hyy04
- Reviewed at: 2026-12-08T16:21:01+07:00
- Follow-up: Duyet sync-macos-release-packaging.md
