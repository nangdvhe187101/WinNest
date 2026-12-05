# SDD Audit — delete-app

- Ngày: 2026-12-05
- Phạm vi: feature `delete-app` (D5 — Xoá app, hỏi trước khi xoá dữ liệu), gồm 6 tệp tài liệu SDD hiện có trong worktree: `.sdd/features/delete-app/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/lint-delete-app.md`, `.sdd/README.md`
- Lý do: Kiểm định read-only tuân thủ `CONSTITUTION.md` v2.1.0, Clean Architecture, EARS trace và `.sdd/architecture-profile.md` v2.0.0 cho bộ artifact `FORMAL` / `high` của `delete-app` trước `/sdd-trace`, `/sdd-sync` và commit tài liệu
- Profile: `.sdd/architecture-profile.md` v2.0.0 `Status: APPROVED` (`nang`, `2026-12-04T04:10:57+07:00`); 3 lệnh swift `APPROVED`; `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.1.0; `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`)
- Kết quả: **PASS (0 `FAIL`, 0 `CONFIGURATION GAP`, 4 `WARNING` — không có lỗi Layer 1 chặn duyệt audit; cần xử lý W-01 và W-02 trước khi commit/mở PR)**. Các check trên source code thực thi là `N/A` vì chưa có mã Swift (`Package.swift` chưa khởi tạo từ `embed-wine/T001`).

---

## 1. Kết quả theo 3 tầng Constitution & Governance

| Rule / Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret & PII | **PASS** | Quét 6 tệp theo các mẫu API key, token, private key (`SEC-01`, `.sdd/constraints/safety.md` §3): `SECRET_HITS = 0`; quét email: `EMAIL_HITS = 0`. `SPEC.md` (`REQ-002`, `REQ-021`, `REQ-022`, `AC-16`), `PLAN.md` (`DeleteAppError`, `SafeDisplayPathFormatter`, `DeleteConfirmationView`) và `TASKS.md` (`T001`, `T002`, `T008b`, `T009`) cấm lộ stack trace, username/PII, đường dẫn tuyệt đối nhạy cảm và chữ/logo "Wine" trên giao diện WinNest. |
| `SEC-02` access control | **N/A** | Ứng dụng desktop cục bộ một người dùng, không có xác thực/phân quyền (`SPEC.md` mục 2). |
| `DATA-01` dữ liệu cốt lõi | **PASS (mức đặc tả/kế hoạch)** | `SPEC.md` (`Depth: FORMAL`, `INV-01`–`INV-07`, `REQ-001`–`REQ-020`), `PLAN.md` (mục 2, 5, 6, 10, Q1–Q4) và `TASKS.md` (`T001`–`T009`): hộp thoại xác nhận bắt buộc mặc định `removeFromListOnly`; thứ tự đĩa-trước-danh-sách + Thùng rác không xoá vĩnh viễn tự động + xác minh kép `W-01` (`resultingItemURL != nil` + `lstat ENOENT`); loại trừ cứng vùng dùng chung `INV-03` và gốc `Apps/`; chống symlink + `(st_dev, st_ino)`/`realpath` + fallback bảo thủ Q3; integration test `T007` đối chiếu rào `DATA-01` đồng nhất `JSONAppLibraryStore` (D1) (`> 5 MiB`, `schemaVersion > 1`, `O_NOFOLLOW`, tệp hỏng, ghi nguyên tử cùng volume); `T009` chỉ chạy trên thư mục tạm/dữ liệu giả sau Human checkpoint. Phải audit lại khi có code. |
| `ARCH-01` Clean Architecture | **PASS (mức kế hoạch)** | `PLAN.md` mục 2–3 và `TASKS.md` `T001`–`T008b` giữ đúng 6 target SPM và đúng 3 test target trong `.sdd/architecture-profile.md` mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`): `WinNestDomain` độc lập; `WinNestUsecase` chứa Usecases + `DeleteFlowController` (`T004`) và port; `WinNestInfrastructure` hiện thực port trong `DeleteApp/`; `WinNestInterface` bọc mỏng `@MainActor` (`T008a`/`T008b`) không chạm trực tiếp filesystem/`library.json`; `WinNestApp` là composition root riêng (`DeleteAppAssembly.swift`). Phải audit lại khi có code. |
| `ARCH-02` async & reliability | **PASS (mức kế hoạch)** | `SPEC.md` (`NFR-01`–`NFR-04`, `REQ-006`, `REQ-013`–`REQ-015`, `REQ-017`, `REQ-020`), `PLAN.md` (mục 2, 10) và `TASKS.md` (`T003a`, `T003b`, `T004`, `T006`): chuyển Thùng rác bất đồng bộ trên utility queue với timeout 30 giây qua single guarded `withCheckedContinuation` + `DeleteClockPort`; tách `pendingTimedOutTrashIds` theo `appId` khỏi `DeleteFlowState` (`W-02`, `AC-18`); hoàn tất muộn gỡ khoá và làm mới đĩa mà không tự gỡ bản ghi; chấp nhận giữ khoá đến hết phiên nếu OS treo vĩnh viễn; read-modify-write từ đĩa và idempotent retry (`W-03`). Không dùng broker/queue ngoài profile. |
| `ENG-01` `@ears` trace | **PASS (mức kế hoạch; code N/A)** | `TASKS.md` mục 1 và toàn bộ task Usecase (`T002`, `T003a`, `T003b`, `T004`) yêu cầu gắn `/// @ears .sdd/features/delete-app/SPEC.md#REQ-XXX` và chạy `/sdd-trace --feature=delete-app --diff`. Chưa có tệp `.swift` để kiểm chứng trực tiếp. |
| `ENG-02` safe error contract | **PASS (mức kế hoạch)** | `SPEC.md` mục 6 & `REQ-022`, `PLAN.md` (`DeleteAppError`, `SafeDisplayPathFormatter`), `TASKS.md` (`T001`, `T008b`, `T009`): không có transport HTTP; mọi lỗi ánh xạ sang thông điệp tiếng Việt tĩnh an toàn, không rò rỉ stack trace hay PII. |
| `ENG-03` lệnh xác minh | **PASS (mức governance)** | `TASKS.md` `T001`–`T008b` chỉ dùng 3 exact approved commands (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`); không mở rộng ngoại lệ khởi tạo `ENG-03` sang `delete-app` (mọi task code `blockedBy` `embed-wine/T001` + re-approval Architecture Profile + lõi D1); `T009` là kiểm thử tay trên thư mục tạm/dữ liệu giả ghi `N/A` có lý do hợp lệ. Chưa chạy lệnh build/test trong audit này vì chưa có `Package.swift`. |
| Độ phủ & cấu trúc artifact | **PASS** | `SPEC.md` = 249 dòng (≤ 300), `PLAN.md` = 195 dòng (≤ 300) theo `.sdd/constraints/global.md` §3; 22/22 REQ, 4/4 NFR, 7/7 INV, 18/18 AC phủ đầy đủ giữa `SPEC`, `PLAN`, `TASKS`; 11/11 task đủ 13 mục bắt buộc và ≤ 3,5 giờ (`within-guideline`); `CONTEXT`, `SPEC` (`APPROVED & LOCKED`), `lint`, `PLAN`, `TASKS` đều `APPROVED`; governance `team` + `direct` khớp `.sdd/shared_context.md`. |

---

## 2. Phát hiện (`WARNING` — không có lỗi Layer 1)

| ID | Vị trí | Phát hiện | Ảnh hưởng | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | `.sdd/README.md` dòng 22 | Sổ đăng ký feature cho `delete-app` vẫn ghi trạng thái cũ `SPEC v1.0.0 DRAFT PENDING HUMAN REVIEW (chờ /sdd-lint và /sdd-review)`, chưa phản ánh `SPEC` (`APPROVED & LOCKED`), `lint` (`APPROVED`), `PLAN` (`APPROVED`), `TASKS` (`APPROVED`). | Lệch trạng thái tổng quan trong sổ đăng ký nếu commit ngay. | Chạy `/sdd-sync --feature=delete-app` (và duyệt `sync-delete-app.md`) trước khi commit/mở PR. |
| W-02 | Trạng thái Git worktree (`main...origin/main [behind 3]`) | Worktree hiện đang ở nhánh `main` và chứa lẫn cả bộ tài liệu `delete-app` lẫn thay đổi governance `AGENTS.md` v2.1.0 + `.sdd/reviews/agents-edit.md`. | Vi phạm `AGENTS.md` mục 0 và `GIT-S-04` (`Project Ownership: team` cấm commit trực tiếp lên `main`) nếu commit tại chỗ; nguy cơ trộn phạm vi PR. | Trước khi commit, Human đồng bộ `origin/main`, tách nhánh `feature/delete-app` riêng cho D5 (và tách nhánh/PR riêng cho cập nhật `AGENTS.md` v2.1.0 nếu nhóm yêu cầu), rồi chạy `/git-validate`. |
| W-03 | `TASKS.md` mục 2; `PLAN.md` mục 6, Q1, Q2, Q4 | (a) External blockers (`embed-wine/T001`, re-approval `.sdd/architecture-profile.md`, lõi D1 `app-list` T001/T002/T006/T007/T008) còn mở; (b) Hai điểm liên feature (`Apps/` với D3/D4, `RunningAppStatusPort` với D2) đang `pending decision` (chưa đóng băng `.sdd/shared_context.md`) và nợ kỹ thuật tách adapter Q2 chờ gộp khi mở `/sdd-update` D1. | Không chặn commit tài liệu SDD; chặn `/add-execute` cho tới khi các điều kiện mục 2 hoàn tất. | Giữ nguyên external blockers ở `TASKS.md` mục 2; Người 3 (`hyy04`) đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` khi D2/D3/D4 chốt thiết kế. |
| W-04 | `CONTEXT.md` dòng 4, `PLAN.md` dòng 4, `TASKS.md` dòng 4 & `TASKS.md` `T003b`/`T008a`/`T008b` | (a) Header đầu tệp còn ghi `PENDING HUMAN REVIEW` / `DRAFT` dù `Human Final Review` đã `APPROVED` (đúng quy tắc `/sdd-review`, không lỗi `sdd-gate.py`); (b) `TASKS.md` tách thêm file `ExecuteDeleteAppUseCase+DeleteData.swift` (`T003b`) và tách `T008a`/`T008b` so với bảng component gọn của `PLAN.md` mục 3. | Không vi phạm `ARCH-01` hay `SPEC.md` (cùng ranh giới `WinNestUsecase/DeleteApp/` và `WinNestInterface/DeleteApp/`). | Chấp nhận cho commit tài liệu (`TASKS.md` làm chuẩn file boundary khi `/add-execute`); giữ nguyên header để không làm mất hiệu lực review đã duyệt. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/audit-delete-app.md` — kiểm định read-only Constitution, Clean Architecture, EARS trace và Architecture Profile cho feature `delete-app` (6 tệp SDD, `Depth: FORMAL`, `Risk posture: high`)
- Recommendation: Chấp nhận kết quả audit **PASS** (0 `FAIL`, 0 `CONFIGURATION GAP`, 4 `WARNING`) bằng `/sdd-review --target=.sdd/reviews/audit-delete-app.md --status=APPROVED ...`; tiếp theo chạy `/sdd-trace --feature=delete-app --diff` và `/sdd-sync --feature=delete-app` để xử lý W-01, đồng thời xử lý W-02 (tách nhánh `feature/delete-app` khỏi `main`) trước `/git-validate`. Giữ W-03 là blocker trước `/add-execute` và audit lại khi có source code.
- Evidence: Quét secret/email trên 6 tệp (`SECRET_HITS=0`, `EMAIL_HITS=0`); kiểm tra độ dài `SPEC.md` (249 dòng ≤ 300) và `PLAN.md` (195 dòng ≤ 300); đối chiếu 22 REQ, 4 NFR, 7 Safety Invariants, 18 AC giữa `CONTEXT.md`, `SPEC.md`, `PLAN.md`, `TASKS.md` và `lint-delete-app.md`; đối chiếu 11 task với `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`), `AGENTS.md` v2.1.0 và `.sdd/shared_context.md`; kiểm tra `git status --short -b` phát hiện W-01 và W-02.
- Risks and assumptions: Audit chỉ thực hiện read-only trên tài liệu SDD (chưa có `Package.swift` hay mã Swift để chạy build/test hoặc kiểm `@ears` trong code); mọi kết quả `PASS` ở mức đặc tả/kế hoạch cho `DATA-01`, `ARCH-01`, `ARCH-02`, `ENG-01`, `ENG-02` phải được audit lại sau khi triển khai code ở `T001`–`T008b`.
- Alternatives considered: Đánh dấu `FAIL` vì W-01 (`.sdd/README.md` chưa sync) hoặc W-02 (đang ở nhánh `main`) — bị loại vì không có vi phạm Layer 1 trên nội dung feature `delete-app`, cả hai là hành động workflow rõ ràng phải hoàn tất trước commit/PR (W-01 qua `/sdd-sync`, W-02 qua tách nhánh trước `/git-validate`).
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/audit-delete-app.md` qua `/sdd-review` và xác nhận lộ trình xử lý W-01, W-02 trước commit.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua audit cho delete-app (0 FAIL)
- Reviewer: hyy04
- Reviewed at: 2026-12-05T10:40:01+07:00
- Follow-up: /sdd-review --target=.sdd/reviews/trace-delete-app.md
