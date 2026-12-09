# SDD Audit — log-viewer-diagnostics

- Ngày: 2026-12-07
- Phạm vi: feature `log-viewer-diagnostics` (D7 — Xem log phiên chạy và hiển thị kết quả chẩn đoán lỗi), nhánh `feature/log-viewer-diagnostics`, gồm 6 tệp tài liệu SDD hiện có trong worktree: `.sdd/features/log-viewer-diagnostics/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/lint-log-viewer-diagnostics.md`, `.sdd/README.md`
- Lý do: Kiểm định read-only tuân thủ `CONSTITUTION.md` v2.1.0, Clean Architecture, EARS trace và `.sdd/architecture-profile.md` v2.0.0 cho bộ artifact `DETAILED` / `elevated` của `log-viewer-diagnostics` trước `/sdd-trace`, `/sdd-sync` và commit tài liệu
- Profile: `.sdd/architecture-profile.md` v2.0.0 `Status: APPROVED` (`nang`, `2026-12-04T04:10:57+07:00`); 3 lệnh swift `APPROVED`; không sử dụng lệnh `UNVERIFIED` (`XcodeGen`, `xcodebuild`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`)
- Kết quả: **PASS (0 `FAIL`, 0 `CONFIGURATION GAP`, 2 `WARNING` — không có lỗi Layer 1 chặn duyệt audit)**. Các check trên source code thực thi là `N/A` vì chưa có mã Swift (`Package.swift` và `Sources/` chưa khởi tạo từ `embed-wine/T001`).

---

## 1. Kết quả theo 3 tầng Constitution & Governance

| Rule / Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret & PII | **PASS** | Quét 6 tệp theo các mẫu bí mật, token và private key (`SEC-01`, `.sdd/constraints/safety.md` §3): `SECRET_HITS = 0`; quét email thật: `EMAIL_HITS = 0`. `SPEC.md` (`REQ-001`, `004`, `007`, `011`, `013`, `014`, `020`, `021`), `PLAN.md` (`LocalLogSessionReader`, `LogCopyRedactor`, `LogViewerMessages`) và `TASKS.md` (`T001`, `T002`, `T004`, `T005a`, `T006`) chỉ nhận `sessionID` (không path thô), mở chỉ đọc nguyên tử `open(O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK)` + `fstat` (`S_ISREG` chống FIFO) + `fcntl(F_GETPATH)` chặn cả symlink tệp & symlink thư mục trung gian, vô hiệu `\0`/bidi `U+202E`, che PII tuyến tính best-effort theo `.sdd/constraints/business.md` §2 chỉ cho bản sao clipboard (kèm nhắc best-effort & ghi rõ giới hạn `Cmd+C`), giữ 0 "Wine"/logo trên toàn bộ UI/tooltip/menu/accessibility (trừ ngoại lệ log nguyên văn `wine-run-exe#REQ-011` và tên app người dùng đặt), 0 stack trace/PII trong thông báo lỗi cố định. |
| `SEC-02` access control | **N/A** | Ứng dụng desktop cục bộ một người dùng, không có xác thực/phân quyền (`SPEC.md` mục 2). |
| `DATA-01` dữ liệu cốt lõi | **PASS (mức đặc tả/kế hoạch)** | D7 là chức năng **100% chỉ đọc** đối với kho nhật ký (`open(O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK)` + `pread`, tuyệt đối không sửa/cắt/đổi tên/xoá tệp gốc hay can thiệp `flock`/xoay vòng 50 MiB của `embed-wine`, không chạm file nguồn đã khoá của `embed-wine`/D1–D5/C4); `T006` kiểm thử tay ràng buộc chỉ dùng kho log mẫu cô lập sau Human checkpoint bắt buộc. Phải audit lại khi có code. |
| `ARCH-01` Clean Architecture | **PASS (mức kế hoạch)** | `PLAN.md` mục 2–3 và `TASKS.md` `T001`–`T005b` giữ đúng 6 target SPM và đúng 3 test target trong `.sdd/architecture-profile.md` mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`): `WinNestDomain` 0 dependency (`LogViewerModels`, `LogTextPolicy`, `LogSearchAndRedactionPolicy`); `WinNestUsecase` chứa 3 port thuần dữ liệu (0 SwiftUI/AppKit), `LoadLogSessionUseCase`, `RunLogDiagnosticsUseCase`, `LogViewerReadCoordinator` (Trục 1) và `LogViewerFlowController` (Trục 2, mỗi file ≤ 200 dòng); `WinNestInfrastructure` chứa `LocalLogSessionReader` và `UnavailableLogDiagnosticsAdapter`; `WinNestInterface` bọc mỏng `@MainActor`; `WinNestApp` cô lập `NSPasteboard` trong `LogViewerDiagnosticsAssembly.swift`. Phải audit lại khi có code. |
| `ARCH-02` async & reliability | **PASS (mức kế hoạch)** | `SPEC.md` (`NFR-01`–`04`, `REQ-005`–`019`), `PLAN.md` (mục 2, 5, 7, 10) và `TASKS.md` (`T001`, `T002`, `T003a`–`T004`, `T005a`): giới hạn bộ nhớ 512 KiB/phiên, chia đoạn mềm ≤ 4.096 ký tự cho dòng đơn dài 512 KiB không `\n`, bộ lọc PII tuyến tính `O(n)` ≤ 200 ms, tìm kiếm NFC/NFD ≤ 150 ms có `Task.isCancelled` mỗi 64 khớp/8 KiB; timeout tổng đọc **5 giây** & chẩn đoán `F3` **10 giây**; bộ đếm độc lập `maxInFlightBackgroundReadTasks = 2` và `maxInFlightDiagnosisTasks = 1` kèm `readRequestID`/`diagnosisRequestID` chống race và chống tích tụ thread. Không dùng broker/queue ngoài profile. |
| `ENG-01` `@ears` trace | **PASS (mức kế hoạch; code N/A)** | `TASKS.md` mục 1 và `T003a`/`T003b`/`T003c` yêu cầu gắn `/// @ears .sdd/features/log-viewer-diagnostics/SPEC.md#REQ-XXX`, ghi đầy đủ mã chéo feature (`wine-run-exe#REQ-006`/`011`, `embed-wine#REQ-018`/`025`, `run-stop-app#REQ-013`) và chạy `/sdd-trace --feature=log-viewer-diagnostics --diff`. Chưa có tệp `.swift` để kiểm chứng trực tiếp. |
| `ENG-02` safe error contract | **PASS (mức kế hoạch)** | `SPEC.md` mục 6 & `REQ-021`, `PLAN.md` (`LogViewerMessages`), `TASKS.md` (`T001`, `T005b`, `T006`): không có transport HTTP; mọi `LogReadFailureReason` và trạng thái chẩn đoán ánh xạ sang thông điệp tiếng Việt tĩnh an toàn, tách rõ `canRetryRead`, không lộ stack trace hay PII, dùng chung `maskPathForLog`. |
| `ENG-03` lệnh xác minh | **PASS (mức governance)** | `TASKS.md` `T001`–`T005b` chỉ dùng 3 exact approved commands (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`); không mở rộng ngoại lệ khởi tạo `ENG-03` và không dùng lệnh `UNVERIFIED`; `T006` là kiểm thử tay ghi `N/A` có lý do hợp lệ + Human checkpoint bắt buộc; lưu ý rõ kết quả `swift test` kiểm `F_GETPATH`/`O_NOFOLLOW` chỉ có giá trị trên macOS. |
| Độ phủ & cấu trúc artifact | **PASS** | Nhánh `feature/log-viewer-diagnostics` sạch đúng quy ước `AGENTS.md` mục 0; `SPEC.md` = 244 dòng (≤ 300), `PLAN.md` = 175 dòng (≤ 300) theo `.sdd/constraints/global.md` §3; 22/22 REQ, 4/4 NFR, 2 trục trạng thái (5+6), 18/18 AC phủ đầy đủ giữa `SPEC`, `PLAN`, `TASKS`; 9/9 task đủ 13 mục bắt buộc, đều ≤ 3,5 giờ (`within-guideline`, tổng 28 giờ), đã đối chiếu chính xác 8 mã task `blockedBy` chéo feature (`embed-wine`, `wapp-file-association`, `run-stop-app`); `CONTEXT`, `SPEC` (`APPROVED & LOCKED`), `lint`, `PLAN`, `TASKS` đều `APPROVED`; `AGENTS.md` ghi chính xác là v2.0.0 chờ merge PR `chore/approve-agents-edit`. |

---

## 2. Phát hiện (`WARNING` — không có lỗi Layer 1)

| ID | Vị trí | Phát hiện | Ảnh hưởng | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | `TASKS.md` mục 2, 5; `PLAN.md` mục 1, 6, 10 | (a) External blockers còn mở trước `/add-execute`: merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.0.0 → v2.1.0), `embed-wine/T001` + Human re-approval `.sdd/architecture-profile.md`, và các task dùng chung `embed-wine/{T002,T003,T013c,T013d,T015}`, `wapp-file-association/T001`, `run-stop-app/T007b`; (b) Nhóm `F` (`F3`) chưa có SDD trong repo nên `LogDiagnosticsPort` (100% offline, tuân thủ `wine-run-exe#REQ-011`, không trích PII/stack trace thô) giữ `pending decision` với stub `UnavailableLogDiagnosticsAdapter`. | Không chặn commit tài liệu SDD; chặn `/add-execute` và yêu cầu đồng bộ hợp đồng với Người 1 trước khi nối `F3` thật. | Giữ nguyên external blockers ở `TASKS.md` mục 2; đồng bộ sổ đăng ký qua `/sdd-sync --feature=log-viewer-diagnostics` và đồng bộ `.sdd/shared_context.md` khi Người 1 chốt SDD nhóm `F`. |
| W-02 | `CONTEXT.md` dòng 4, `PLAN.md` dòng 4, `TASKS.md` dòng 4 | Header đầu tệp còn ghi `PENDING HUMAN REVIEW` / `DRAFT` dù `Human Final Review` đã `APPROVED` (đúng hành vi chuẩn của `/sdd-review` — chỉ đổi header thành `APPROVED & LOCKED` riêng cho `SPEC.md`, không lỗi `sdd-gate.py`). | Không vi phạm `CONSTITUTION.md` hay `sdd-gate.py`. | Giữ nguyên header để không làm mất hiệu lực review đã duyệt. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/audit-log-viewer-diagnostics.md` — kiểm định read-only Constitution, Clean Architecture, EARS trace và Architecture Profile cho feature `log-viewer-diagnostics` (6 tệp SDD trên nhánh `feature/log-viewer-diagnostics`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả audit **PASS** (0 `FAIL`, 0 `CONFIGURATION GAP`, 2 `WARNING`) bằng `/sdd-review --target=.sdd/reviews/audit-log-viewer-diagnostics.md --status=APPROVED ...`; duyệt tiếp `trace-log-viewer-diagnostics.md` và `sync-log-viewer-diagnostics.md` trước `/git-validate --scope=commit --feature=log-viewer-diagnostics`. Giữ W-01 theo blocker ở `TASKS.md` mục 2 và audit lại khi có source code.
- Evidence: Quét secret/email trên 6 tệp (`SECRET_HITS=0`, `EMAIL_HITS=0`); kiểm tra độ dài `SPEC.md` (244 dòng ≤ 300) và `PLAN.md` (175 dòng ≤ 300); kiểm tra `Package.swift` / `Sources/` chưa tồn tại (`False`); kiểm tra `AGENTS.md` trên nhánh hiện tại (`# Version: 2.0.0`); kiểm tra nhánh `feature/log-viewer-diagnostics` sạch; đối chiếu 22 REQ, 4 NFR, 2 trục trạng thái (5+6), 18 AC và 9 task với `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`) và `.sdd/shared_context.md`.
- Risks and assumptions: Audit chỉ thực hiện read-only trên tài liệu SDD (chưa có `Package.swift` hay mã Swift để chạy build/test hoặc kiểm `@ears` trong code); mọi kết quả `PASS` ở mức đặc tả/kế hoạch cho `DATA-01`, `ARCH-01`, `ARCH-02`, `ENG-01`, `ENG-02` phải được audit lại sau khi triển khai code ở `T001`–`T005b` (trong đó `T002`/`T003b`/`T003c`/`T004` bắt buộc post-code review mức sâu).
- Alternatives considered: Không áp ngoại lệ `ENG-03` và không dùng kết quả Linux cho `F_GETPATH`/`O_NOFOLLOW` để bảo toàn tính trung thực kiểm định.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/audit-log-viewer-diagnostics.md` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua sdd-audit PASS (0 FAIL, 0 CONFIGURATION GAP, giu W-01 theo external blockers muc 2 va audit lai khi co code)
- Reviewer: hyy04
- Reviewed at: 2026-12-07T16:03:57+07:00
- Follow-up: Duyet trace-log-viewer-diagnostics.md
