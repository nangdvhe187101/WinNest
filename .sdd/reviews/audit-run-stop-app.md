# SDD Audit — run-stop-app

- Ngày: 2026-12-06
- Phạm vi: feature `run-stop-app` (D2 — Nút chạy, dừng app và hiển thị trạng thái đang chạy), nhánh `feature/run-stop-app`, gồm 6 tệp tài liệu SDD hiện có trong worktree: `.sdd/features/run-stop-app/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/lint-run-stop-app.md`, `.sdd/README.md`
- Lý do: Kiểm định read-only tuân thủ `CONSTITUTION.md` v2.1.0, Clean Architecture, EARS trace và `.sdd/architecture-profile.md` v2.0.0 cho bộ artifact `DETAILED` / `elevated` của `run-stop-app` trước `/sdd-trace`, `/sdd-sync` và commit tài liệu
- Profile: `.sdd/architecture-profile.md` v2.0.0 `Status: APPROVED` (`nang`, `2026-12-04T04:10:57+07:00`); 3 lệnh swift `APPROVED`; `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`)
- Kết quả: **PASS (0 `FAIL`, 0 `CONFIGURATION GAP`, 4 `WARNING` — không có lỗi Layer 1 chặn duyệt audit; cần xử lý W-01 qua `/sdd-sync` trước khi commit)**. Các check trên source code thực thi là `N/A` vì chưa có mã Swift (`Package.swift` chưa khởi tạo từ `embed-wine/T001`).

---

## 1. Kết quả theo 3 tầng Constitution & Governance

| Rule / Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret & PII | **PASS** | Quét 6 tệp theo các mẫu API key, token, private key (`SEC-01`, `.sdd/constraints/safety.md` §3): `SECRET_HITS = 0`; quét email: `EMAIL_HITS = 0`. `SPEC.md` (`REQ-024`, `REQ-025`, `AC-17`), `PLAN.md` (`RunStopMessages`, `AppRunControlsView`, `StopConfirmationDialog`) và `TASKS.md` (`T001`, `T007b`, `T008`) cấm lộ chữ/logo "Wine", stack trace, username/PII và đường dẫn nhạy cảm (chỉ cho phép đường dẫn log phiên kết thúc theo `wine-run-exe` `NFR-03`). |
| `SEC-02` access control | **N/A** | Ứng dụng desktop cục bộ một người dùng, không có xác thực/phân quyền (`SPEC.md` mục 2). |
| `DATA-01` dữ liệu cốt lõi | **PASS (mức đặc tả/kế hoạch)** | `SPEC.md` (`REQ-002`–`009`, `REQ-013`–`022`, `NFR-03`), `PLAN.md` (mục 2, 5, 6, 10, Q1–Q4) và `TASKS.md` (`T001`–`T008`): không sửa schema `library.json` đã khoá của D1/D5; tệp ghi nhớ riêng `app-executables.json` giới hạn ≤ 1 MiB, đọc/ghi `O_NOFOLLOW` + `fstat`, ghi nguyên tử cùng volume, kiểm tra containment `realpath`/`lstat` (`W-02`) và từ chối đường dẫn tuyệt đối/thoát `bundlePath` (`T002`/`T003a`); xác nhận 2 lớp bảo vệ dữ liệu chưa lưu khi dừng êm/dừng cưỡng bức; `StopFailed` (gồm cả stub A7 `.unknown` ở `T006`) luôn báo `isAppRunning = true` sang D5 tới khi có bằng chứng tiến trình kết thúc; `T008` chỉ dùng ứng dụng mẫu thử nghiệm sau Human checkpoint. Phải audit lại khi có code. |
| `ARCH-01` Clean Architecture | **PASS (mức kế hoạch)** | `PLAN.md` mục 2–3 và `TASKS.md` `T001`–`T007b` giữ đúng 6 target SPM và đúng 3 test target trong `.sdd/architecture-profile.md` mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`): `WinNestDomain` độc lập; `WinNestUsecase` chứa Usecases + `RunStopFlowController` (`T004`) và port thuần dữ liệu (0 SwiftUI/AppKit cho `AppLauncherPort`/`scanAndPickExecutable`); `WinNestInfrastructure` hiện thực port trong `RunStopApp/`; `WinNestInterface` bọc mỏng `@MainActor` (`T007a`/`T007b`) và cung cấp trình chọn UI; `WinNestApp` là composition root riêng (`RunStopAssembly.swift`). Phải audit lại khi có code. |
| `ARCH-02` async & reliability | **PASS (mức kế hoạch)** | `SPEC.md` (`NFR-01`–`04`, `REQ-013`–`023`), `PLAN.md` (mục 2, 7, 10) và `TASKS.md` (`T003b`, `T004`, `T006`): `StopTimeoutRunner` guarded continuation cho 3 ngưỡng bất đồng bộ (10s dừng êm, 5s dừng cưỡng bức, 3s truy vấn `checkProcessAlive` theo `W-03` kèm test dọn sạch tác vụ sau nhiều lượt liên tiếp); sự kiện kết thúc chủ động từ A2 cắt ngang `isRevalidatingStatus` → `Exited`; chống bấm trùng theo từng `appId` (`REQ-023`). Không dùng broker/queue ngoài profile. |
| `ENG-01` `@ears` trace | **PASS (mức kế hoạch; code N/A)** | `TASKS.md` mục 1 và toàn bộ task Usecase (`T002`, `T003a`, `T003b`, `T004`) yêu cầu gắn `/// @ears .sdd/features/run-stop-app/SPEC.md#REQ-XXX`, ghi tường minh `wine-run-exe#REQ-004` (`W-01`) và chạy `/sdd-trace --feature=run-stop-app --diff`. Chưa có tệp `.swift` để kiểm chứng trực tiếp. |
| `ENG-02` safe error contract | **PASS (mức kế hoạch)** | `SPEC.md` mục 6 & `REQ-025`, `PLAN.md` (`RunStopMessages`), `TASKS.md` (`T001`, `T007b`, `T008`): không có transport HTTP; mọi lỗi ánh xạ sang thông điệp tiếng Việt tĩnh an toàn, không rò rỉ stack trace hay PII. |
| `ENG-03` lệnh xác minh | **PASS (mức governance)** | `TASKS.md` `T001`–`T007b` chỉ dùng 3 exact approved commands (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`); không mở rộng ngoại lệ khởi tạo `ENG-03` sang `run-stop-app`; `T008` là kiểm thử tay trên ứng dụng mẫu thử nghiệm ghi `N/A` có lý do hợp lệ. Chưa chạy lệnh build/test trong audit này vì chưa có `Package.swift`. |
| Độ phủ & cấu trúc artifact | **PASS** | Nhánh `feature/run-stop-app` sạch đúng quy ước `AGENTS.md` mục 0; `SPEC.md` = 247 dòng (≤ 300), `PLAN.md` = 184 dòng (≤ 300) theo `.sdd/constraints/global.md` §3; 25/25 REQ, 4/4 NFR, 18/18 AC phủ đầy đủ giữa `SPEC`, `PLAN`, `TASKS`; 10/10 task đủ 13 mục bắt buộc, đều ≤ 3,5 giờ (`within-guideline`) và thống nhất `sequential-handoff`; `CONTEXT`, `SPEC` (`APPROVED & LOCKED`), `lint`, `PLAN`, `TASKS` đều `APPROVED`. |

---

## 2. Phát hiện (`WARNING` — không có lỗi Layer 1)

| ID | Vị trí | Phát hiện | Ảnh hưởng | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | `.sdd/README.md` dòng 23 | Sổ đăng ký feature cho `run-stop-app` vẫn ghi `SPEC v1.0.0 DRAFT PENDING HUMAN REVIEW (chờ /sdd-lint và /sdd-review)`, chưa phản ánh `SPEC` (`APPROVED & LOCKED`), `lint` (`APPROVED`), `PLAN` (`APPROVED`), `TASKS` (`APPROVED`). | Lệch trạng thái tổng quan trong sổ đăng ký nếu commit ngay. | Chạy `/sdd-sync --feature=run-stop-app` (và duyệt `sync-run-stop-app.md`) trước khi commit/mở PR. |
| W-02 | `CONTEXT.md` dòng 45; `PLAN.md` dòng 15, 142, 174 vs `AGENTS.md` trên nhánh hiện tại (`# Version: 2.0.0`) | `CONTEXT.md` và `PLAN.md` có ghi ngắn `AGENTS.md v2.1.0`, trong khi trên `main`/`feature/run-stop-app` hiện tại `AGENTS.md` vẫn là `v2.0.0` (chờ merge PR `chore/approve-agents-edit`). `TASKS.md` mục 2, mục 4 và Recommendation đã sửa chính xác thành `AGENTS.md` v2.0.0 chờ merge PR lên v2.1.0. | Không chặn commit tài liệu SDD và không làm lọt `/add-execute` vì `TASKS.md` mục 2 đã ghi rõ điều kiện chặn merge PR `chore/approve-agents-edit`. | Ghi nhận; giữ nguyên để không làm mất hiệu lực review đã duyệt của `CONTEXT`/`PLAN`, lấy `TASKS.md` mục 2 làm chuẩn blocker trước `/add-execute`. |
| W-03 | `TASKS.md` mục 2; `PLAN.md` mục 6, Q2 | (a) External blockers (merge `AGENTS.md` v2.1.0, `embed-wine/T001`, re-approval `.sdd/architecture-profile.md`, lõi D1/D5/A2) còn mở; (b) A7 chưa có artifact SDD trong repo nên D2 dùng `ProcessStopServicePort` + stub mặc định `UnavailableProcessStopService` (`pending decision`). | Không chặn commit tài liệu SDD; chặn `/add-execute` và yêu cầu nối adapter A7 thật khi A7 chốt thiết kế. | Giữ nguyên external blockers ở `TASKS.md` mục 2; Người 3 (`hyy04`) đồng bộ qua `/sdd-sync` khi A7 có SDD. |
| W-04 | `CONTEXT.md` dòng 4, `PLAN.md` dòng 4, `TASKS.md` dòng 4 & `TASKS.md` `T003b` | (a) Header đầu tệp còn ghi `PENDING HUMAN REVIEW` / `DRAFT` dù `Human Final Review` đã `APPROVED` (đúng hành vi `/sdd-review`, không lỗi `sdd-gate.py`); (b) `TASKS.md` `T003b` tách thêm `StopTimeoutRunner.swift` so với bảng component gọn ở `PLAN.md` mục 3 (cùng ranh giới `WinNestUsecase/RunStopApp/`). | Không vi phạm `ARCH-01` hay `SPEC.md`. | Chấp nhận cho commit tài liệu (`TASKS.md` làm chuẩn file boundary khi `/add-execute`); giữ nguyên header để không làm mất hiệu lực review đã duyệt. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/audit-run-stop-app.md` — kiểm định read-only Constitution, Clean Architecture, EARS trace và Architecture Profile cho feature `run-stop-app` (6 tệp SDD trên nhánh `feature/run-stop-app`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả audit **PASS** (0 `FAIL`, 0 `CONFIGURATION GAP`, 4 `WARNING`) bằng `/sdd-review --target=.sdd/reviews/audit-run-stop-app.md --status=APPROVED ...`; tiếp theo chạy `/sdd-trace --feature=run-stop-app --diff` và `/sdd-sync --feature=run-stop-app` (để xử lý W-01) trước `/git-validate --scope=commit --feature=run-stop-app`. Giữ W-02/W-03 theo blocker ở `TASKS.md` mục 2 và audit lại khi có source code.
- Evidence: Quét secret/email trên 6 tệp (`SECRET_HITS=0`, `EMAIL_HITS=0`); kiểm tra độ dài `SPEC.md` (247 dòng ≤ 300) và `PLAN.md` (184 dòng ≤ 300); kiểm tra `AGENTS.md` trên nhánh hiện tại (`# Version: 2.0.0`); kiểm tra `git status --short -b` xác nhận nhánh `feature/run-stop-app` sạch; đối chiếu 25 REQ, 4 NFR, 18 AC và 10 task với `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`) và `.sdd/shared_context.md`.
- Risks and assumptions: Audit chỉ thực hiện read-only trên tài liệu SDD (chưa có `Package.swift` hay mã Swift để chạy build/test hoặc kiểm `@ears` trong code); mọi kết quả `PASS` ở mức đặc tả/kế hoạch cho `DATA-01`, `ARCH-01`, `ARCH-02`, `ENG-01`, `ENG-02` phải được audit lại sau khi triển khai code ở `T001`–`T007b`.
- Alternatives considered: Yêu cầu `/sdd-update` cho `CONTEXT.md`/`PLAN.md` để sửa câu chữ `AGENTS.md v2.1.0` (W-02) — không bắt buộc vì `TASKS.md` đã ghi chính xác điều kiện chờ merge PR `chore/approve-agents-edit`, không làm suy yếu bất kỳ cổng thực thi nào.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/audit-run-stop-app.md` qua `/sdd-review` và xác nhận lộ trình xử lý W-01 qua `/sdd-sync`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua audit PASS (0 FAIL, 0 CONFIGURATION GAP, 4 WARNING) cho run-stop-app; xu ly W-01 qua /sdd-sync, ghi nhan W-02/W-03 theo blocker muc 2 cua TASKS.md
- Reviewer: hyy04
- Reviewed at: 2026-12-06T21:33:03+07:00
- Follow-up: /sdd-trace --feature=run-stop-app --diff
