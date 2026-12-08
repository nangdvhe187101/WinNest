# SDD Audit — per-app-settings

- Ngày: 2026-12-08
- Phạm vi: feature `per-app-settings` (D6 — Cài đặt từng app: phiên bản Windows, đồ hoạ, tham số), nhánh `feature/per-app-settings`, gồm 6 tệp tài liệu SDD hiện có trong worktree: `.sdd/features/per-app-settings/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/lint-per-app-settings.md`, `.sdd/README.md`
- Lý do: Kiểm định read-only tuân thủ `CONSTITUTION.md` v2.1.0, Clean Architecture, EARS trace và `.sdd/architecture-profile.md` v2.0.0 cho bộ artifact `DETAILED` / `elevated` của `per-app-settings` trước `/sdd-trace`, `/sdd-sync` và commit tài liệu
- Profile: `.sdd/architecture-profile.md` v2.0.0 `Status: APPROVED` (`nang`, `2026-12-04T04:10:57+07:00`); 3 lệnh swift `APPROVED`; không sử dụng lệnh `UNVERIFIED` (`XcodeGen`, `xcodebuild`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`)
- Kết quả: **PASS (0 `FAIL`, 0 `CONFIGURATION GAP`, 2 `WARNING` — không có lỗi Layer 1 chặn duyệt audit)**. Các check trên source code thực thi là `N/A` vì chưa có mã Swift (`Package.swift` và `Sources/` chưa khởi tạo từ `embed-wine/T001`).

---

## 1. Kết quả theo 3 tầng Constitution & Governance

| Rule / Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret & PII | **PASS** | Quét 6 tệp theo các mẫu bí mật, token và private key (`SEC-01`, `.sdd/constraints/safety.md` §3): `SECRET_HITS = 0`; quét email thật: `EMAIL_HITS = 0`. `SPEC.md` (`REQ-003`, `004`, `013`, `020`, `021`), `PLAN.md` (`LaunchArgumentsPolicy`, `JSONPerAppSettingsStore`, `PerAppSettingsMessages`) và `TASKS.md` (`T001`, `T002`, `T004`, `T005a`, `T006`) hoãn biến môi trường tuỳ chỉnh ở bản đầu (cắt bề mặt injection biến hệ thống; ưu tiên allowlist nếu mở rộng sau), tách `argv` tuyến tính 0 shell (chặn toàn bộ ký tự điều khiển không in được & bidi `U+202E`, giữ `\` Windows & `'` giữa từ), đọc tệp chống symlink/FIFO `O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK`, bảo đảm 0 "Wine"/logo ở 100% UI (tooltip, menu, accessibility) và toàn bộ khoá/giá trị JSON (`appId` làm khoá duy nhất), 0 stack trace/PII trong thông báo lỗi (hướng dẫn dọn bản sao lưu dùng đường dẫn tương đối `~/Library/Application Support/WinNest/`). |
| `SEC-02` access control | **N/A** | Ứng dụng desktop cục bộ một người dùng, không có xác thực/phân quyền (`SPEC.md` mục 2). |
| `DATA-01` dữ liệu cốt lõi | **PASS (mức đặc tả/kế hoạch)** | D6 lưu cô lập hoàn toàn tại `per-app-settings.json` (không sửa schema `library.json` của D1/D5, không sửa tệp ghi nhớ `.exe` của D2 và không sửa file nguồn đã khoá của D1/D2/D5); đọc-sửa-ghi nguyên tử (`fsync` + `rename`, `lstat` chống symlink) trong Swift `actor` bảo toàn toàn bộ `appId` khác; tách rành mạch `Blocked` (`> 2 MiB`, `schemaVersion > 1`, symlink/FIFO, lỗi đọc) không ghi đè tệp gốc với phục hồi hỏng cú pháp trần 2 bản khớp mẫu cố định `per-app-settings.corrupt.<yyyyMMddTHHmmssZ>(-<n>)?.json`; lỗi tệp D6 (kể cả sửa tay sai `launchArgumentsRaw`) không làm sập WinNest và không chặn `D2` chạy mặc định; `T006` kiểm thử tay chỉ dùng thư mục cấu hình mẫu cô lập sau Human checkpoint. Phải audit lại khi có code. |
| `ARCH-01` Clean Architecture | **PASS (mức kế hoạch)** | `PLAN.md` mục 2–3 và `TASKS.md` `T001`–`T005b` giữ đúng 6 target SPM và đúng 3 test target trong `.sdd/architecture-profile.md` mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`): `WinNestDomain` 0 dependency (`PerAppSettingsModels`, `PerAppSettingsPolicy`, `LaunchArgumentsPolicy`); `WinNestUsecase` chứa 3 port thuần dữ liệu (0 SwiftUI/AppKit), 3 UseCase và `PerAppSettingsFlowController` (≤ 200 dòng); `WinNestInfrastructure` chứa `JSONPerAppSettingsStore` (`actor`) và `AppStatusQueryAdapter`; `WinNestInterface` bọc mỏng `@MainActor`; `WinNestApp` lắp ghép `PerAppSettingsAssembly.swift` (0 AppKit cho D6). Phải audit lại khi có code. |
| `ARCH-02` async & reliability | **PASS (mức kế hoạch)** | `SPEC.md` (`NFR-01`–`04`, `REQ-001`–`019`), `PLAN.md` (mục 2, 5, 7, 10) và `TASKS.md` (`T002`, `T003a`, `T003b`, `T004`): kiểm tra biểu mẫu & tách `argv` tuyến tính `O(n)` thuần RAM (`≤ 100 ms`, `utf8.count <= 4_096`); tổng timeout nạp **3 giây** & ghi **3 giây** bất đồng bộ; `loadRequestID` bỏ kết quả muộn; `actor` tuần tự hoá 1 tiến trình hoàn tất gọn khi đóng màn hình lúc `Saving`; ghi nhận rõ giới hạn đa tiến trình `last-write-wins` & vai trò truy vết của `revision`. Không dùng broker/queue ngoài profile. |
| `ENG-01` `@ears` trace | **PASS (mức kế hoạch; code N/A)** | `TASKS.md` mục 1 và `T003a`/`T003b` yêu cầu gắn `/// @ears .sdd/features/per-app-settings/SPEC.md#REQ-XXX`, ghi đầy đủ mã chéo feature (`wine-run-exe#REQ-011`, `embed-wine#REQ-025`, `app-list#NFR-05`, `run-stop-app#REQ-013`) và chạy `/sdd-trace --feature=per-app-settings --diff`. Chưa có tệp `.swift` để kiểm chứng trực tiếp. |
| `ENG-02` safe error contract | **PASS (mức kế hoạch)** | `SPEC.md` mục 6 & `REQ-021`, `PLAN.md` (`PerAppSettingsMessages`), `TASKS.md` (`T001`, `T005b`, `T006`): không có transport HTTP; mọi `PerAppSettingsBlockedReason` và lỗi ghi `Failed` ánh xạ sang thông điệp tiếng Việt tĩnh an toàn, phân tách `canRetry`, không lộ stack trace hay PII, dùng chung `maskPathForLog`. |
| `ENG-03` lệnh xác minh | **PASS (mức governance)** | `TASKS.md` `T001`–`T005b` chỉ dùng 3 exact approved commands (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`); không mở rộng ngoại lệ khởi tạo `ENG-03` và không dùng lệnh `UNVERIFIED`; `T006` là kiểm thử tay ghi `N/A` có lý do hợp lệ + Human checkpoint bắt buộc; ghi rõ POSIX test chỉ có giá trị trên macOS. |
| Độ phủ & cấu trúc artifact | **PASS** | Nhánh `feature/per-app-settings` sạch đúng quy ước `AGENTS.md` mục 0; `SPEC.md` = 230 dòng (≤ 300), `PLAN.md` = 177 dòng (≤ 300) theo `.sdd/constraints/global.md` §3; 22/22 REQ, 4/4 NFR, 6 trạng thái, 19/19 AC phủ đầy đủ giữa `SPEC`, `PLAN`, `TASKS`; 8/8 task đủ 13 mục bắt buộc, đều ≤ 3,5 giờ (`within-guideline`, tổng 25 giờ), đã đối chiếu chính xác 9 mã task `blockedBy` chéo feature (`embed-wine`, `wapp-file-association`, `app-list`, `delete-app`, `run-stop-app`); `CONTEXT`, `SPEC` (`APPROVED & LOCKED`), `lint`, `PLAN`, `TASKS` đều `APPROVED`; `AGENTS.md` ghi chính xác là v2.0.0 chờ merge PR `chore/approve-agents-edit`. |

---

## 2. Phát hiện (`WARNING` — không có lỗi Layer 1)

| ID | Vị trí | Phát hiện | Ảnh hưởng | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | `TASKS.md` mục 2, 5; `PLAN.md` mục 1, 6, 10 | (a) External blockers còn mở trước `/add-execute`: merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.0.0 → v2.1.0), `embed-wine/T001` + Human re-approval `.sdd/architecture-profile.md`, và các task dùng chung `embed-wine/{T003,T013d}`, `wapp-file-association/T001`, `app-list/{T008,T009}`, `delete-app/{T002,T004}`, `run-stop-app/T004`; (b) `D2` đã khoá SDD và `A5` chưa có SDD nên `PerAppSettingsReadPort` giữ `pending decision` (chỉ nối sẵn trong `PerAppSettingsAssembly`, kiểm thử end-to-end truyền `argv` từ D6 qua `D2` sang tiến trình Windows thực hiện sau khi đồng bộ nối `D2`/`A5`). | Không chặn commit tài liệu SDD; chặn `/add-execute` và yêu cầu đồng bộ hợp đồng khi nối `D2`/`A5`. | Giữ nguyên external blockers ở `TASKS.md` mục 2; đồng bộ sổ đăng ký qua `/sdd-sync --feature=per-app-settings` và đồng bộ `.sdd/shared_context.md` (kèm `/sdd-update` nhẹ cho `D2` hoặc giao `A5`) khi tích hợp. |
| W-02 | `CONTEXT.md` dòng 4, `PLAN.md` dòng 4, `TASKS.md` dòng 4 | Header đầu tệp còn ghi `PENDING HUMAN REVIEW` / `DRAFT` dù `Human Final Review` đã `APPROVED` (đúng hành vi chuẩn của `/sdd-review` — chỉ đổi header thành `APPROVED & LOCKED` riêng cho `SPEC.md`, không lỗi `sdd-gate.py`). | Không vi phạm `CONSTITUTION.md` hay `sdd-gate.py`. | Giữ nguyên header để không làm mất hiệu lực review đã duyệt. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/audit-per-app-settings.md` — kiểm định read-only Constitution, Clean Architecture, EARS trace và Architecture Profile cho feature `per-app-settings` (6 tệp SDD trên nhánh `feature/per-app-settings`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả audit **PASS** (0 `FAIL`, 0 `CONFIGURATION GAP`, 2 `WARNING`) bằng `/sdd-review --target=.sdd/reviews/audit-per-app-settings.md --status=APPROVED ...`; duyệt tiếp `trace-per-app-settings.md` và `sync-per-app-settings.md` trước `/git-validate --scope=commit --feature=per-app-settings`. Giữ W-01 theo blocker ở `TASKS.md` mục 2 và audit lại khi có source code.
- Evidence: Quét secret/email trên 6 tệp (`SECRET_HITS=0`, `EMAIL_HITS=0`); kiểm tra độ dài `SPEC.md` (230 dòng ≤ 300) và `PLAN.md` (177 dòng ≤ 300); kiểm tra `Package.swift` / `Sources/` chưa tồn tại (`False`); kiểm tra `AGENTS.md` trên nhánh hiện tại (`# Version: 2.0.0`); kiểm tra nhánh `feature/per-app-settings` sạch; đối chiếu 22 REQ, 4 NFR, 6 trạng thái, 19 AC và 8 task với `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`) và `.sdd/shared_context.md`.
- Risks and assumptions: Audit chỉ thực hiện read-only trên tài liệu SDD (chưa có `Package.swift` hay mã Swift để chạy build/test hoặc kiểm `@ears` trong code); mọi kết quả `PASS` ở mức đặc tả/kế hoạch cho `DATA-01`, `ARCH-01`, `ARCH-02`, `ENG-01`, `ENG-02` phải được audit lại sau khi triển khai code ở `T001`–`T005b` (trong đó `T002`/`T003b`/`T004` bắt buộc post-code review mức sâu).
- Alternatives considered: Không áp ngoại lệ `ENG-03` và không dùng kết quả Linux cho POSIX `O_NOFOLLOW`/`fsync`/`rename` để bảo toàn tính trung thực kiểm định.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/audit-per-app-settings.md` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua sdd-audit PASS (0 FAIL, 0 CONFIGURATION GAP, giu W-01 theo external blockers muc 2 va audit lai khi co code)
- Reviewer: hyy04
- Reviewed at: 2026-12-08T15:39:34+07:00
- Follow-up: Duyet trace-per-app-settings.md
