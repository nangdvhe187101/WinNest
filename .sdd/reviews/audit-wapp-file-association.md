# SDD Audit — wapp-file-association

- Ngày: 2026-12-06
- Phạm vi: feature `wapp-file-association` (C4 — Đăng ký đuôi `.wapp` với macOS và nhận tệp mở từ hệ điều hành), nhánh `feature/wapp-file-association`, gồm 6 tệp tài liệu SDD hiện có trong worktree: `.sdd/features/wapp-file-association/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/lint-wapp-file-association.md`, `.sdd/README.md`
- Lý do: Kiểm định read-only tuân thủ `CONSTITUTION.md` v2.1.0, Clean Architecture, EARS trace và `.sdd/architecture-profile.md` v2.0.0 cho bộ artifact `DETAILED` / `elevated` của `wapp-file-association` trước `/sdd-trace`, `/sdd-sync` và commit tài liệu
- Profile: `.sdd/architecture-profile.md` v2.0.0 `Status: APPROVED` (`nang`, `2026-12-04T04:10:57+07:00`); 3 lệnh swift `APPROVED`; `XcodeGen`/`xcodebuild` hiện `UNVERIFIED` (chưa dùng làm exact approved command); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`)
- Kết quả: **PASS (0 `FAIL`, 0 `CONFIGURATION GAP`, 3 `WARNING` — không có lỗi Layer 1 chặn duyệt audit; cần xử lý W-01 qua `/sdd-sync` trước khi commit)**. Các check trên source code thực thi là `N/A` vì chưa có mã Swift (`Package.swift` và `Sources/` chưa khởi tạo từ `embed-wine/T001`).

---

## 1. Kết quả theo 3 tầng Constitution & Governance

| Rule / Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret & PII | **PASS** | Quét 6 tệp theo các mẫu bí mật, token, private key (`SEC-01`, `.sdd/constraints/safety.md` §3): `SECRET_HITS = 0`; quét email: `EMAIL_HITS = 0`. `SPEC.md` (`REQ-005`, `REQ-009`–`015`, `REQ-018`, `REQ-019`, `AC-05`, `AC-09`–`15`), `PLAN.md` (`WappFileAssociationMessages`, `LocalWappFileValidator`, `WappInfoPlistDeclaration`) và `TASKS.md` (`T001`, `T004`–`T008`) chặn URL non-`file://`, giải liên kết tối đa 8 cấp chống vòng lặp, không gỡ cờ quarantine, cấm lộ chữ/logo "Wine", stack trace, username/PII và đường dẫn nhạy cảm, đồng thời tuyệt đối không tự chạy mã thực thi hay chuyển `.exe` sang `wine-run-exe`. |
| `SEC-02` access control | **N/A** | Ứng dụng desktop cục bộ một người dùng, không có xác thực/phân quyền (`SPEC.md` mục 2). |
| `DATA-01` dữ liệu cốt lõi | **PASS (mức đặc tả/kế hoạch)** | C4 chỉ thao tác đọc (`open(O_RDONLY)`, không chạm xattr `com.apple.quarantine` trên đĩa theo `REQ-013`, không sửa `library.json` hay `Apps/`), chặn tiếp nhận khi D5 đang `Deleting` hoặc D1 đang bị chặn bảo vệ `DATA-01` (`REQ-007`), kiểm tra chống TOCTOU cả trên đĩa (`REQ-014`/`015`) lẫn nguyên tử tại `PackageIntakePort.acceptPackage` (`.busy` chống race với D3 kéo thả đồng thời), và ràng buộc `T008` chỉ dùng tệp `.wapp` mẫu thử nghiệm an toàn sau Human checkpoint. Phải audit lại khi có code. |
| `ARCH-01` Clean Architecture | **PASS (mức kế hoạch)** | `PLAN.md` mục 2–3 và `TASKS.md` `T001`–`T006` giữ đúng 6 target SPM và đúng 3 test target trong `.sdd/architecture-profile.md` mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`): `WinNestDomain` 0 dependency; `WinNestUsecase` chứa port thuần dữ liệu, `ValidateAndHandoffWappUseCase` và `FileOpenFlowController` (tuyệt đối 0 SwiftUI/AppKit); `WinNestInfrastructure` chứa `LocalWappFileValidator`, stub `UnavailablePackageIntakeAdapter`, `SystemIntakeBlockAdapter`, `WappInfoPlistDeclaration`; `WinNestInterface` bọc mỏng `@MainActor`; `WinNestApp` cách ly `@NSApplicationDelegateAdaptor` (`application(_:open:)`) và `NSApplication.shared.activate` trong `WappFileAssociationAssembly.swift`. Phải audit lại khi có code. |
| `ARCH-02` async & reliability | **PASS (mức kế hoạch)** | `SPEC.md` (`NFR-01`–`04`, `REQ-002`–`017`), `PLAN.md` (mục 2, 5, 7, 10) và `TASKS.md` (`T002`–`T004`): I/O xác thực tệp/alias chạy trên hàng đợi nền tách biệt dùng `.withoutUI`/`.withoutMounting` (lỗi ổ chưa gắn → `AC-11`, không báo nhầm `AC-09`); timeout **3 giây** gắn `requestID`/`generation` chống bàn giao muộn (`W-02`); `REQ-007` + hằng số `maxInFlightBackgroundValidations = 2` trong `ValidateAndHandoffWappUseCase` + dedup chống tích tụ thread (có test biên lượt thứ 3 bị từ chối ở `T002` và lượt 2 lúc đang treo không sinh thêm tác vụ nền ở `T003`); so sánh trùng `REQ-008` dùng chuẩn hoá Unicode NFC không phát sinh I/O chặn (`W-01`). Không dùng broker/queue ngoài profile. |
| `ENG-01` `@ears` trace | **PASS (mức kế hoạch; code N/A)** | `TASKS.md` mục 1 và `T002`/`T003` yêu cầu gắn `/// @ears .sdd/features/wapp-file-association/SPEC.md#REQ-XXX`, ghi đầy đủ `wine-run-exe#REQ-002`/`003`/`011`/`NFR-04` (`W-03`) và chạy `/sdd-trace --feature=wapp-file-association --diff`. Chưa có tệp `.swift` để kiểm chứng trực tiếp. |
| `ENG-02` safe error contract | **PASS (mức kế hoạch)** | `SPEC.md` mục 6 & `REQ-019`, `PLAN.md` (`WappFileAssociationMessages`), `TASKS.md` (`T001`, `T006`, `T008`): không có transport HTTP; mọi `WappRejectionReason` ánh xạ sang thông điệp tiếng Việt tĩnh an toàn, không lộ stack trace hay PII, có `maskPathForLog`. |
| `ENG-03` lệnh xác minh | **PASS (mức governance)** | `TASKS.md` `T001`–`T006` chỉ dùng 3 exact approved commands (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`); không mở rộng ngoại lệ khởi tạo `ENG-03` sang C4; `T007` cấm chạy lệnh `UNVERIFIED` (XcodeGen/build) trước khi `embed-wine/T001` hoàn tất và Human duyệt lại Architecture Profile; `T008` là kiểm thử tay ghi `N/A` có lý do hợp lệ + Human checkpoint bắt buộc. Chưa chạy lệnh build/test vì chưa có `Package.swift`. |
| Độ phủ & cấu trúc artifact | **PASS** | Nhánh `feature/wapp-file-association` sạch đúng quy ước `AGENTS.md` mục 0; `SPEC.md` = 224 dòng (≤ 300), `PLAN.md` = 186 dòng (≤ 300) theo `.sdd/constraints/global.md` §3; 19/19 REQ, 4/4 NFR, 16/16 AC phủ đầy đủ giữa `SPEC`, `PLAN`, `TASKS`; 8/8 task đủ 13 mục bắt buộc, đều ≤ 3,5 giờ (`within-guideline`) và thống nhất `sequential-handoff`; `CONTEXT`, `SPEC` (`APPROVED & LOCKED`), `lint`, `PLAN`, `TASKS` đều `APPROVED`; `AGENTS.md` được ghi chính xác là v2.0.0 chờ merge PR `chore/approve-agents-edit` xuyên suốt `PLAN` và `TASKS`. |

---

## 2. Phát hiện (`WARNING` — không có lỗi Layer 1)

| ID | Vị trí | Phát hiện | Ảnh hưởng | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | `.sdd/README.md` dòng 24 | Sổ đăng ký feature cho `wapp-file-association` vẫn ghi `TASKS v1.0.0 DRAFT PENDING HUMAN REVIEW (8 task, 24 giờ, phủ 16/16 AC; chờ /sdd-review)`, chưa phản ánh `TASKS.md` đã `APPROVED` (`hyy04`, `2026-12-06T22:47:45+07:00`). | Lệch trạng thái tổng quan trong sổ đăng ký nếu commit ngay. | Chạy `/sdd-sync --feature=wapp-file-association` (và duyệt `sync-wapp-file-association.md`) trước khi commit/mở PR. |
| W-02 | `TASKS.md` mục 2 & `T007`; `PLAN.md` mục 1, 6, Q1, Q3, Q4 | (a) External blockers còn mở trước `/add-execute`: merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.0.0 → v2.1.0), `embed-wine/T001` + Human re-approval `.sdd/architecture-profile.md` (mở khoá lệnh XcodeGen/build & Bundle ID cho `T007`), nguồn trạng thái đọc D1/D5/`embed-wine`; (b) `C1`/`C2`/`C3`/`D3` chưa có SDD trong repo nên C4 giữ `Q4 APPROVED ASSUMPTION` và stub `UnavailablePackageIntakeAdapter` (`pending decision`). | Không chặn commit tài liệu SDD; chặn `/add-execute` đến khi blockers được gỡ và yêu cầu đồng bộ khi Người 2 chốt C1–C3. | Giữ nguyên external blockers ở `TASKS.md` mục 2; Người 3 (`hyy04`) đồng bộ qua `/sdd-sync` (và `/sdd-update` nếu C1/C2 đổi bản chất định dạng) khi Người 2 chốt SDD C1–C3. |
| W-03 | `CONTEXT.md` dòng 4, `PLAN.md` dòng 4, `TASKS.md` dòng 4 | Header đầu tệp còn ghi `PENDING HUMAN REVIEW` / `DRAFT` dù `Human Final Review` đã `APPROVED` (đúng hành vi chuẩn của `/sdd-review` — chỉ đổi header thành `APPROVED & LOCKED` riêng cho `SPEC.md`, không lỗi `sdd-gate.py`). | Không vi phạm `CONSTITUTION.md` hay `sdd-gate.py`. | Giữ nguyên header để không làm mất hiệu lực review đã duyệt. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/audit-wapp-file-association.md` — kiểm định read-only Constitution, Clean Architecture, EARS trace và Architecture Profile cho feature `wapp-file-association` (6 tệp SDD trên nhánh `feature/wapp-file-association`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả audit **PASS** (0 `FAIL`, 0 `CONFIGURATION GAP`, 3 `WARNING`) bằng `/sdd-review --target=.sdd/reviews/audit-wapp-file-association.md --status=APPROVED ...`; tiếp theo chạy `/sdd-trace --feature=wapp-file-association --diff` và `/sdd-sync --feature=wapp-file-association` (để xử lý W-01) trước `/git-validate --scope=commit --feature=wapp-file-association`. Giữ W-02 theo blocker ở `TASKS.md` mục 2 và audit lại khi có source code.
- Evidence: Quét secret/email trên 6 tệp (`SECRET_HITS=0`, `EMAIL_HITS=0`); kiểm tra độ dài `SPEC.md` (224 dòng ≤ 300) và `PLAN.md` (186 dòng ≤ 300); kiểm tra `Package.swift` / `Sources/` chưa tồn tại (`False`); kiểm tra `AGENTS.md` trên nhánh hiện tại (`# Version: 2.0.0`); kiểm tra `git status --short -b` xác nhận nhánh `feature/wapp-file-association` sạch; đối chiếu 19 REQ, 4 NFR, 16 AC và 8 task với `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`) và `.sdd/shared_context.md`.
- Risks and assumptions: Audit chỉ thực hiện read-only trên tài liệu SDD (chưa có `Package.swift` hay mã Swift để chạy build/test hoặc kiểm `@ears` trong code); mọi kết quả `PASS` ở mức đặc tả/kế hoạch cho `DATA-01`, `ARCH-01`, `ARCH-02`, `ENG-01`, `ENG-02` phải được audit lại sau khi triển khai code ở `T001`–`T007`.
- Alternatives considered: Sửa tay `.sdd/README.md` ngay trong bước audit để xoá W-01 — bị loại vì `/sdd-audit` là read-only và đồng bộ registry thuộc trách nhiệm `/sdd-sync`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/audit-wapp-file-association.md` qua `/sdd-review` và xác nhận lộ trình xử lý W-01 qua `/sdd-sync`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua audit PASS cho wapp-file-association (0 FAIL, 0 CONFIGURATION GAP); W-01 da dong bo qua /sdd-sync
- Reviewer: hyy04
- Reviewed at: 2026-12-06T22:53:58+07:00
- Follow-up: /sdd-review --target=.sdd/reviews/trace-wapp-file-association.md
