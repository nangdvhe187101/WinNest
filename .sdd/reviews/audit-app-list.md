# SDD Audit — app-list

- Ngày: 2026-12-04
- Phạm vi: feature `app-list` (D1 — Danh sách ứng dụng Windows đã cài), nhánh `feature/app-list`, gồm 7 tệp chưa commit trong worktree: `.sdd/features/app-list/{CONTEXT,SPEC,PLAN,TASKS}.md`, `.sdd/reviews/lint-app-list.md`, `.sdd/reviews/sync-app-list.md`, `.sdd/README.md`
- Lý do: `/git-validate --scope=commit --feature=app-list` yêu cầu `/sdd-audit` khi `PLAN.md` và `TASKS.md` thay đổi
- Profile: `.sdd/architecture-profile.md` v2.0.0 `Status: APPROVED` (`nang`, `2026-12-04T04:10:57+07:00`); 3 lệnh swift `APPROVED`; `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`)
- Kết quả: **PASS (0 `FAIL`, 0 `CONFIGURATION GAP`, 4 `WARNING` — không có lỗi chặn commit tài liệu SDD)**. Các check trên source code thực thi là `N/A` vì chưa có source code (`Package.swift` chưa khởi tạo từ `embed-wine/T001`).

---

## 1. Kết quả theo 3 tầng Constitution & Governance

| Rule / Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret & PII | **PASS** | Quét 7 tệp với mẫu `sk-ant-`, `sk-proj-`, `AKIA*`, `ghp_*`, `-----BEGIN`: 0 kết quả; quét email: 0 kết quả. `SPEC.md` (`REQ-012`, `REQ-017`, `AC-17`), `PLAN.md` (`AppListError`) và `TASKS.md` (`T001`, `T009`, `T010`) cấm lộ stack trace/username/PII và dùng đường dẫn tương đối `~/Library/Application Support/WinNest/Backups/`. |
| `SEC-02` access control | **N/A** | Ứng dụng desktop cục bộ một người dùng, không có xác thực/phân quyền (`SPEC.md` mục 2). |
| `DATA-01` dữ liệu cốt lõi | **PASS (mức đặc tả/kế hoạch)** | `SPEC.md` (`REQ-006`, `REQ-007`, `REQ-009`–`REQ-016`), `PLAN.md` (mục 5, 6, 10) và `TASKS.md` (`T004`, `T005`, `T006`): không tự xóa bản ghi mất/khó truy cập đĩa; không tự xóa bản sao lưu tệp hỏng cũ (trần 5 bản, lọc `.DS_Store`); từ chối mọi symlink (`O_NOFOLLOW` + `fstat` tránh TOCTOU); ghi tệp tạm cùng volume + replace nguyên tử; tách `schemaVersion > 1` và lỗi đọc quyền/I/O khỏi tệp hỏng; chặn ghi đè tệp đang bị bảo vệ `DATA-01` (`W-03`). Cần audit lại khi có code. |
| `ARCH-01` Clean Architecture | **PASS (mức kế hoạch)** | `PLAN.md` mục 2–3 và `TASKS.md` `T001`–`T009` giữ đúng 6 target SPM và 3 test target trong `.sdd/architecture-profile.md` mục 2.1: `WinNestDomain` độc lập; `WinNestUsecase` phụ thuộc Domain/Shared + port (`AppListSessionCoordinator` ở `T008` theo Phương án A không thêm test target ngoài profile); `WinNestInfrastructure` hiện thực port; `WinNestInterface` chỉ gọi Usecase/Coordinator; `WinNestApp` là composition root (`AppListAssembly.swift`). Cần audit lại khi có code. |
| `ARCH-02` async & reliability | **PASS (mức kế hoạch)** | `SPEC.md` (`REQ-001`, `REQ-002`, `REQ-007`, `NFR-01`, `NFR-05`), `PLAN.md` (mục 2, 10) và `TASKS.md` (`T003`, `T007`, `T008`): probe song song tối đa 16 tác vụ + timeout 3 giây từ lúc bắt đầu probe qua single guarded `withCheckedContinuation` + `DispatchQueue` + timer + dedup theo đường dẫn; tải icon tối đa 16 lượt song song + timeout 3 giây/ảnh; hủy lượt tải chồng lấn (`W-04`); ghi nguyên tử `last-write-wins` (ghi chú xem lại khi tích hợp D3/D4). Không dùng queue/broker ngoài profile. |
| `ENG-01` `@ears` trace | **PASS (mức kế hoạch; code N/A)** | `TASKS.md` mục 1 và từng task Usecase (`T002`, `T003`, `T004`, `T005`, `T008`) yêu cầu gắn `/// @ears .sdd/features/app-list/SPEC.md#REQ-XXX` và `/sdd-trace --feature=app-list --diff`. Chưa có tệp `.swift` để kiểm chứng trực tiếp. |
| `ENG-02` safe error contract | **PASS (mức kế hoạch)** | `SPEC.md` mục 6 & `REQ-017`, `PLAN.md` (`AppListError`), `TASKS.md` (`T001`, `T009`, `T010`): không có transport HTTP; mọi lỗi ánh xạ qua `AppListError` an toàn, không lộ stack trace/PII. |
| `ENG-03` lệnh xác minh | **PASS (mức governance)** | `TASKS.md` `T001`–`T009` chỉ dùng 3 exact approved commands (`swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`); không mở rộng ngoại lệ khởi tạo `ENG-03` sang `app-list` (mọi task code đều `blockedBy` `embed-wine/T001` + re-approval Architecture Profile); `T010` là kiểm thử tay ghi `N/A` có lý do hợp lệ. Chưa chạy lệnh build/test trong audit này vì chưa có `Package.swift`. |
| Độ phủ & cấu trúc artifact | **PASS** | `SPEC.md` = 218 dòng (≤ 300), `PLAN.md` = 179 dòng (≤ 300) theo `.sdd/constraints/global.md` §3; 17/17 REQ, 6/6 NFR, 17/17 AC phủ đầy đủ giữa `SPEC`, `PLAN`, `TASKS`; 10/10 task đủ 13 mục bắt buộc và ≤ 3,5 giờ (`within-guideline`); governance `team` + `direct` khớp `.sdd/shared_context.md`; `CONTEXT`, `SPEC` (`APPROVED & LOCKED`), `lint`, `PLAN`, `TASKS` đều `APPROVED`. |

---

## 2. Phát hiện (`WARNING` — không chặn commit tài liệu)

| ID | Vị trí | Phát hiện | Ảnh hưởng | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | `PLAN.md` mục 3, 8 vs `TASKS.md` `T005`, `T008` | `TASKS.md` (đã `APPROVED`) bổ sung chi tiết thiết kế mức task (`AppListSessionCoordinator.swift` ở `T008` theo Phương án A, tùy chọn `AppLibraryRecovery.swift` ở `T005`, `O_NOFOLLOW`/`fstat` ở `T006`, dedup probe ở `T003`, giới hạn 16 icon loader ở `T007`) mà `PLAN.md` mục 3/8 chưa liệt kê tên file tương ứng. | Không vi phạm `ARCH-01` hay `SPEC.md` (đều thuộc `WinNestUsecase/AppList/` và `WinNestInfrastructure/AppList/`); chỉ là lệch nhỏ danh sách file giữa `PLAN` và `TASKS`. | Chấp nhận cho commit tài liệu hiện tại (`TASKS.md` làm chuẩn boundary khi `/add-execute`), hoặc đồng bộ `PLAN.md` qua `/sdd-update --feature=app-list --artifact=plan` trước khi thực thi code nếu muốn khớp 100%. |
| W-02 | `CONTEXT.md` dòng 4, `PLAN.md` dòng 4, `TASKS.md` dòng 4 | Header đầu tệp còn ghi `PENDING HUMAN REVIEW` / `DRAFT` trong khi khối `## Human Final Review` đã `APPROVED` (do `/sdd-review` chỉ sửa 5 trường review và chỉ đổi header `SPEC.md` sang `APPROVED & LOCKED`). | Không ảnh hưởng `scripts/sdd-gate.py`, chỉ dễ gây nhầm nhẹ khi đọc nhanh (tương tự W-06 của `embed-wine`). | Ghi nhận; giữ nguyên để không làm mất hiệu lực review đã duyệt. |
| W-03 | `TASKS.md` mục 2; `CONTEXT.md` Q1; `.sdd/shared_context.md` | (a) External blockers (`AGENTS.md` A-01, `embed-wine/T001`, re-approval `.sdd/architecture-profile.md`) còn mở; (b) `AppEntry` (`Q1 APPROVED ASSUMPTION`) chưa có đồng thuận Người 2 & Tech Lead để đóng băng trong `.sdd/shared_context.md`. | Không chặn commit tài liệu SDD; chặn `/add-execute` và tiềm ẩn rủi ro chỉnh trường khi ghép D3/D4. | Giữ nguyên external blockers ở `TASKS.md` mục 2; chạy `/sdd-sync --feature=app-list` khi Người 2 & Tech Lead chốt `manifest.json`. |
| W-04 | `.sdd/reviews/sync-app-list.md` | Báo cáo sync lượt 1 (registry-only) đang có `Human Final Review: PENDING`. | Không phải lỗi Layer 1, nhưng có thể tạo warning khi chạy `/git-validate --scope=pr --strict`. | Duyệt `.sdd/reviews/sync-app-list.md` cùng báo cáo audit này trước khi commit/mở PR. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/audit-app-list.md` — kiểm định read-only Constitution, Clean Architecture, EARS trace và Architecture Profile cho feature `app-list` (7 tệp SDD trước commit tài liệu)
- Recommendation: Chấp nhận kết quả audit **PASS** (0 `FAIL`, 0 `CONFIGURATION GAP`, 4 `WARNING` không chặn commit tài liệu) bằng `/sdd-review --target=.sdd/reviews/audit-app-list.md --status=APPROVED ...`; giữ W-03 là external blocker trước `/add-execute` và audit lại khi có source code.
- Evidence: Quét secret/email trên 7 tệp (`SECRET_HITS=0`, `EMAIL_HITS=0`); kiểm tra độ dài `SPEC.md` (218 dòng) và `PLAN.md` (179 dòng); đối chiếu 17 REQ, 6 NFR, 17 AC giữa `CONTEXT.md`, `SPEC.md`, `PLAN.md`, `TASKS.md`; đối chiếu 10 task với `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`) và `.sdd/shared_context.md`.
- Risks and assumptions: Audit chỉ thực hiện read-only trên tài liệu SDD (chưa có `Package.swift` hay mã Swift để chạy build/test hoặc kiểm `@ears` trong code); mọi đánh giá `PASS` cho `DATA-01`, `ARCH-01`, `ARCH-02`, `ENG-01`, `ENG-02` ở mức đặc tả/kế hoạch phải được audit lại sau khi triển khai code ở T001–T009.
- Alternatives considered: Chặn commit tài liệu vì W-01 hoặc W-03 — bị loại vì không có vi phạm Layer 1 hay `ARCH-01`, W-03 đã được khóa rõ ở `TASKS.md` mục 2 trước `/add-execute`.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/reviews/audit-app-list.md` và quyết định có đồng bộ `PLAN.md` theo W-01 hay giữ nguyên như hiện tại.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua audit PASS (0 FAIL, 0 CONFIGURATION GAP) cho app-list; chap nhan W-01..W-03 khong chan commit tai lieu va giai quyet W-04 bang viec duyet sync-app-list.md
- Reviewer: hyy04
- Reviewed at: 2026-12-04T22:44:28+07:00
- Follow-up: /sdd-trace --feature=app-list --diff
