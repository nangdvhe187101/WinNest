# SDD Audit — drag-drop-import

- Ngày: 2026-12-06
- Phạm vi: feature `drag-drop-import` (D3 — Kéo thả thư mục hoặc gói `.wapp` vào cửa sổ WinNest kèm nút chọn thay thế), nhánh `feature/drag-drop-import`, gồm 6 tệp tài liệu SDD hiện có trong worktree: `.sdd/features/drag-drop-import/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/lint-drag-drop-import.md`, `.sdd/README.md`
- Lý do: Kiểm định read-only tuân thủ `CONSTITUTION.md` v2.1.0, Clean Architecture, EARS trace và `.sdd/architecture-profile.md` v2.0.0 cho bộ artifact `DETAILED` / `elevated` của `drag-drop-import` trước `/sdd-trace`, `/sdd-sync` và commit tài liệu
- Profile: `.sdd/architecture-profile.md` v2.0.0 `Status: APPROVED` (`nang`, `2026-12-04T04:10:57+07:00`); 3 lệnh swift `APPROVED`; không sử dụng bất kỳ lệnh `UNVERIFIED` nào (`XcodeGen`, `xcodebuild`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`)
- Kết quả: **PASS (0 `FAIL`, 0 `CONFIGURATION GAP`, 3 `WARNING` — không có lỗi Layer 1 chặn duyệt audit; cần xử lý W-01 qua `/sdd-sync` trước khi commit)**. Các check trên source code thực thi là `N/A` vì chưa có mã Swift (`Package.swift` và `Sources/` chưa khởi tạo từ `embed-wine/T001`).

---

## 1. Kết quả theo 3 tầng Constitution & Governance

| Rule / Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret & PII | **PASS** | Quét 6 tệp theo các mẫu bí mật, token, private key (`SEC-01`, `.sdd/constraints/safety.md` §3): `SECRET_HITS = 0`; quét email: `EMAIL_HITS = 0`. `SPEC.md` (`REQ-006`, `REQ-010`–`016`, `REQ-021`, `REQ-022`, `AC-06`, `AC-10`–`15`, `AC-18`), `PLAN.md` (`ForbiddenDirectoryPolicy`, `LocalImportInputValidator`, `DragDropImportMessages`) và `TASKS.md` (`T001`, `T004`, `T006b`, `T007`) chặn non-`file://`, giải liên kết tối đa 8 cấp chống vòng lặp, chặn đầy đủ danh sách thư mục hệ thống/gốc/`/Users`/`/Volumes/<TenO>`/`$HOME`/vùng WinNest trên `realpath` không phân biệt hoa/thường, giữ nguyên vẹn `com.apple.quarantine`, cấm lộ chữ/logo "Wine", stack trace, username/PII và tuyệt đối không tự chạy tệp `.exe` đơn lẻ hay giải nén gói. |
| `SEC-02` access control | **N/A** | Ứng dụng desktop cục bộ một người dùng, không có xác thực/phân quyền (`SPEC.md` mục 2). |
| `DATA-01` dữ liệu cốt lõi | **PASS (mức đặc tả/kế hoạch)** | D3 chỉ thao tác đọc (`open(O_RDONLY)`, POSIX `opendir`/`readdir` short-circuit, không chạm xattr `com.apple.quarantine`, không sửa `library.json` hay file nguồn của C4/D1/D2/D5), chia sẻ chung 1 nguồn trạng thái bận `.wapp` với C4 (`PackageIntakePort` + `ExternalIntakeActivityPort`), chặn khi D5 đang `Deleting` hoặc D1 bị chặn `DATA-01` (`REQ-007`/`008`), kiểm tra chống TOCTOU cả trên đĩa (`REQ-017`/`018`) lẫn từ chối nguyên tử `.busy` tại `C3`/`D4`, và ràng buộc `T007` chỉ dùng tệp/thư mục mẫu thử nghiệm an toàn sau Human checkpoint. Phải audit lại khi có code. |
| `ARCH-01` Clean Architecture | **PASS (mức kế hoạch)** | `PLAN.md` mục 2–3 và `TASKS.md` `T001`–`T006b` giữ đúng 6 target SPM và đúng 3 test target trong `.sdd/architecture-profile.md` mục 2.1 (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`): `WinNestDomain` 0 dependency; `WinNestUsecase` chứa port thuần dữ liệu (`ImportPickerPort`, `FolderPackageIntakePort`, `ExternalIntakeActivityPort` — 0 SwiftUI/AppKit), `ValidateAndHandoffImportUseCase` và `DragDropImportFlowController`; `WinNestInfrastructure` chứa `LocalImportInputValidator`, stub `UnavailableFolderIntakeAdapter` và `ExternalIntakeActivityAdapter`; `WinNestInterface` bọc mỏng `@MainActor` + `DropPayloadExtractor`; `WinNestApp` cách ly `NSOpenPanel` (`beginSheetModal`) trong `DragDropImportAssembly.swift`. Phải audit lại khi có code. |
| `ARCH-02` async & reliability | **PASS (mức kế hoạch)** | `SPEC.md` (`NFR-01`–`04`, `REQ-001`–`020`), `PLAN.md` (mục 2, 5, 7, 10) và `TASKS.md` (`T002`–`T004`, `T006a`, `T006b`): I/O xác thực chạy trên hàng đợi nền tách biệt dùng `.withoutUI`/`.withoutMounting` (ổ chưa gắn → `AC-14`) và `opendir`/`readdir` short-circuit (`O(1)` bảo đảm ≤ 300 ms); timeout **3 giây** gắn `requestID`/`generation` + `maxInFlightBackgroundValidations = 2` (tối đa 2 tác vụ nền đồng thời, lượt 3 bị từ chối ngay) + dedup; timeout trích xuất 0,5 giây/item trong `DropPayloadExtractor` (chi tiết thực thi chống treo UI); khoá chủ động bằng `Locked`/`isPickerOpen` không dựa vào modal; so sánh trùng `REQ-009` dùng `WappPathNormalizer` (Unicode NFC) không I/O chặn. Không dùng broker/queue ngoài profile. |
| `ENG-01` `@ears` trace | **PASS (mức kế hoạch; code N/A)** | `TASKS.md` mục 1 và `T002`/`T003` yêu cầu gắn `/// @ears .sdd/features/drag-drop-import/SPEC.md#REQ-XXX`, ghi đầy đủ mã chéo feature (`wine-run-exe#REQ-002`/`003`/`011`/`NFR-04`, `wapp-file-association#REQ-008`) và chạy `/sdd-trace --feature=drag-drop-import --diff`. Chưa có tệp `.swift` để kiểm chứng trực tiếp. |
| `ENG-02` safe error contract | **PASS (mức kế hoạch)** | `SPEC.md` mục 6 & `REQ-022`, `PLAN.md` (`DragDropImportMessages`), `TASKS.md` (`T001`, `T006b`, `T007`): không có transport HTTP; mọi `ImportRejectionReason` ánh xạ sang thông điệp tiếng Việt tĩnh an toàn, không lộ stack trace hay PII, dùng chung `maskPathForLog`. |
| `ENG-03` lệnh xác minh | **PASS (mức governance)** | `TASKS.md` `T001`–`T006b` chỉ dùng 3 exact approved commands (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`); không mở rộng ngoại lệ khởi tạo `ENG-03` và không dùng bất kỳ lệnh `UNVERIFIED` nào; `T007` là kiểm thử tay ghi `N/A` có lý do hợp lệ + Human checkpoint bắt buộc. Chưa chạy build/test vì chưa có `Package.swift`. |
| Độ phủ & cấu trúc artifact | **PASS** | Nhánh `feature/drag-drop-import` sạch đúng quy ước `AGENTS.md` mục 0; `SPEC.md` = 237 dòng (≤ 300), `PLAN.md` = 176 dòng (≤ 300) theo `.sdd/constraints/global.md` §3; 22/22 REQ, 4/4 NFR, 18/18 AC phủ đầy đủ giữa `SPEC`, `PLAN`, `TASKS`; 8/8 task đủ 13 mục bắt buộc, đều ≤ 3,5 giờ (`within-guideline`) và thống nhất `sequential-handoff`; `CONTEXT`, `SPEC` (`APPROVED & LOCKED`), `lint`, `PLAN`, `TASKS` đều `APPROVED`; `AGENTS.md` được ghi chính xác là v2.0.0 chờ merge PR `chore/approve-agents-edit` xuyên suốt `PLAN` và `TASKS`. |

---

## 2. Phát hiện (`WARNING` — không có lỗi Layer 1)

| ID | Vị trí | Phát hiện | Ảnh hưởng | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | `.sdd/README.md` dòng 25 | Sổ đăng ký feature cho `drag-drop-import` vẫn ghi `TASKS v1.0.0 DRAFT PENDING HUMAN REVIEW (8 task, 24,5 giờ, phủ 18/18 AC; chờ /sdd-review)`, chưa phản ánh `TASKS.md` đã `APPROVED` (`hyy04`, `2026-12-06T23:41:27+07:00`). | Lệch trạng thái tổng quan trong sổ đăng ký nếu commit ngay. | Chạy `/sdd-sync --feature=drag-drop-import` (và duyệt `sync-drag-drop-import.md`) trước khi commit/mở PR. |
| W-02 | `TASKS.md` mục 2; `PLAN.md` mục 1, 6, Q1 | (a) External blockers còn mở trước `/add-execute`: merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.0.0 → v2.1.0), `embed-wine/T001` + Human re-approval `.sdd/architecture-profile.md`, thành phần dùng chung của `wapp-file-association` (C4) và nguồn trạng thái đọc D1/D5/`embed-wine`; (b) `C3` và `D4` chưa có SDD trong repo nên `PackageIntakePort` và hợp đồng mới `FolderPackageIntakePort` giữ `pending decision` (dùng stub an toàn ở bản dựng trung gian). | Không chặn commit tài liệu SDD; chặn `/add-execute` và yêu cầu đồng bộ hợp đồng khi lập SDD D4 và khi Người 2 chốt B/C1–C3. | Giữ nguyên external blockers ở `TASKS.md` mục 2; Người 3 (`hyy04`) đồng bộ qua `/sdd-sync` khi lập SDD D4 và khi Người 2 chốt B/C1–C3. |
| W-03 | `CONTEXT.md` dòng 4, `PLAN.md` dòng 4, `TASKS.md` dòng 4 | Header đầu tệp còn ghi `PENDING HUMAN REVIEW` / `DRAFT` dù `Human Final Review` đã `APPROVED` (đúng hành vi chuẩn của `/sdd-review` — chỉ đổi header thành `APPROVED & LOCKED` riêng cho `SPEC.md`, không lỗi `sdd-gate.py`). | Không vi phạm `CONSTITUTION.md` hay `sdd-gate.py`. | Giữ nguyên header để không làm mất hiệu lực review đã duyệt. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/audit-drag-drop-import.md` — kiểm định read-only Constitution, Clean Architecture, EARS trace và Architecture Profile cho feature `drag-drop-import` (6 tệp SDD trên nhánh `feature/drag-drop-import`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả audit **PASS** (0 `FAIL`, 0 `CONFIGURATION GAP`, 3 `WARNING`) bằng `/sdd-review --target=.sdd/reviews/audit-drag-drop-import.md --status=APPROVED ...`; tiếp theo chạy `/sdd-trace --feature=drag-drop-import --diff` và `/sdd-sync --feature=drag-drop-import` (để xử lý W-01) trước `/git-validate --scope=commit --feature=drag-drop-import`. Giữ W-02 theo blocker ở `TASKS.md` mục 2 và audit lại khi có source code.
- Evidence: Quét secret/email trên 6 tệp (`SECRET_HITS=0`, `EMAIL_HITS=0`); kiểm tra độ dài `SPEC.md` (237 dòng ≤ 300) và `PLAN.md` (176 dòng ≤ 300); kiểm tra `Package.swift` / `Sources/` chưa tồn tại (`False`); kiểm tra `AGENTS.md` trên nhánh hiện tại (`# Version: 2.0.0`); kiểm tra `git status --short -b` xác nhận nhánh `feature/drag-drop-import` sạch; đối chiếu 22 REQ, 4 NFR, 18 AC và 8 task với `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`) và `.sdd/shared_context.md`.
- Risks and assumptions: Audit chỉ thực hiện read-only trên tài liệu SDD (chưa có `Package.swift` hay mã Swift để chạy build/test hoặc kiểm `@ears` trong code); mọi kết quả `PASS` ở mức đặc tả/kế hoạch cho `DATA-01`, `ARCH-01`, `ARCH-02`, `ENG-01`, `ENG-02` phải được audit lại sau khi triển khai code ở `T001`–`T006b`.
- Alternatives considered: Sửa tay `.sdd/README.md` ngay trong bước audit để xoá W-01 — bị loại vì `/sdd-audit` là read-only và đồng bộ registry thuộc trách nhiệm `/sdd-sync`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/audit-drag-drop-import.md` qua `/sdd-review` và xác nhận lộ trình xử lý W-01 qua `/sdd-sync`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua audit PASS cho drag-drop-import (0 FAIL, 0 CONFIGURATION GAP); W-01 da dong bo qua /sdd-sync
- Reviewer: hyy04
- Reviewed at: 2026-12-06T23:47:11+07:00
- Follow-up: /sdd-review --target=.sdd/reviews/trace-drag-drop-import.md
