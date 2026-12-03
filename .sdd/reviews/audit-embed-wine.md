# SDD Audit — embed-wine

- Ngày: 2026-12-04
- Phạm vi: feature `embed-wine`, worktree nhánh `feature/embed-wine`, gồm 6 file chưa commit: `.sdd/features/embed-wine/PLAN.md`, `.sdd/features/embed-wine/TASKS.md`, `.sdd/architecture-profile.md`, `.sdd/reviews/agents-edit.md`, `.sdd/README.md`, `.sdd/reviews/sync-embed-wine.md`
- Lý do: `/git-validate` yêu cầu `/sdd-audit` khi PLAN/TASKS của feature thay đổi
- Profile: `Status: APPROVED` (nang, 2026-12-04T04:10:57+07:00); 3 lệnh swift `APPROVED`; binding `/usr/bin/tar`, `softwareupdate` đã duyệt
- Kết quả: **Không có `FAIL`**. 6 `WARNING`, không chặn commit tài liệu. Check về code là `N/A` vì chưa có source.

## Kết quả theo rule

| Rule | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret và PII | PASS | Quét 6 file với mẫu `sk-ant-`, `sk-proj-`, private key PEM, `ghp_`, `AKIA`: không có kết quả. Quét địa chỉ email: không có kết quả. |
| `SEC-02` access control | N/A | Ứng dụng desktop một người dùng, không có danh tính hay phân quyền (SPEC mục 2). |
| `DATA-01` dữ liệu cốt lõi | PASS (mức Plan) | PLAN mục 3, 7 và TASKS T012: xóa không đi theo symlink, `Prefixes/` không bao giờ bị xóa, có test riêng. Rủi ro Wine truy cập thư mục home: xem W-01. |
| `ARCH-01` chiều phụ thuộc | PASS (mức Plan) | PLAN mục 3: Domain không phụ thuộc gì; Usecase chỉ phụ thuộc Domain và port; Infrastructure hiện thực port; Interface gọi Usecase; App là composition root. TASKS giữ đúng file boundary theo target. |
| `ARCH-02` async/reliability | PASS (mức Plan) | Tải lại có giới hạn 3 lần, chờ 5/10/20 giây, timeout 30 giây (T005, T006a, T011); cài qua staging và đổi tên nguyên tử (T007, T012). |
| `ENG-01` `@ears` trace | WARNING | Xem W-02. Chưa có business method để kiểm. |
| `ENG-02` error contract | PASS (mức Plan) | T014a yêu cầu thông báo không lộ đường dẫn hay stack trace; không có transport HTTP. |
| `ENG-03` lệnh xác minh | PASS (mức governance) | 22 task chỉ dùng 3 lệnh swift `APPROVED`. Chỉ T001 có `xcodegen generate` (`UNVERIFIED`), ghi nguyên văn trong profile mục 3.1 và T001 đúng RFC-002. `xcodebuild`, `codesign`, `notarytool` không dùng làm lệnh kiểm tra. Không lệnh nào được chạy trong audit này. |
| Độ phủ requirement | PASS | Cả 24 REQ có trong PLAN mục 4 và trong TASKS; cả 37 AC có trong TASKS. |
| Cấu trúc TASKS | PASS | 22 task đủ 13 mục bắt buộc; mọi task trừ T001 ghi `blockedBy` T001; governance `team` + `direct` khớp `.sdd/shared_context.md`. |

## Phát hiện (WARNING)

| ID | Vị trí | Phát hiện | Ảnh hưởng | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | PLAN mục 6, 10, 11 (Q1); TASKS T016 | Wine đọc/ghi được thư mục home và toàn bộ ổ đĩa qua `Z:`. Human đã chấp nhận tạm. | Phần mềm Windows chạy trong WinNest có thể sửa file thật của người dùng. | Giữ ghi chú; bắt buộc quyết định lại ở CONTEXT `app-environment` và trước khi phát hành (đã ghi trong PLAN). |
| W-02 | TASKS mục 1 | Yêu cầu `@ears` chỉ ghi một lần ở quy ước chung, không ghi theo từng task nghiệp vụ. | Dễ sót `@ears` khi làm từng task. | Kiểm bằng `/sdd-trace --feature=embed-wine --diff` sau mỗi task Usecase (đã ghi ở mục sync-back của T003–T010). |
| W-03 | `.sdd/reviews/agents-edit.md` | Đề xuất cho Agent ghi `.gitignore`, file đang chặn `.env`, `*.pem`, `*.key`, `secrets/`. | Nếu sửa sai có thể làm lộ secret khi commit. | Giữ giới hạn đã đề xuất: chỉ thêm dòng, không xóa dòng chặn secret; post-code review kiểm diff `.gitignore`. |
| W-04 | `AGENTS.md` mục 2.1 (audit A-01 cũ) | Vẫn chưa sửa; đề xuất `PENDING`. | T001 sẽ `BLOCKED` khi `/add-execute`. | Duyệt `agents-edit.md` có peer review rồi áp dụng trước T001 (đã ghi trong TASKS mục 2). |
| W-05 | profile mục 2, mục 3 (audit A-06 cũ) | Các dòng bảng binding, kể cả 2 binding mới, vẫn ghi `PENDING` dù profile `APPROVED`. | Chỉ gây nhầm khi đọc. | Human quyết khi cập nhật profile sau T001. |
| W-06 | Header `PLAN.md`, `TASKS.md` | Dòng version còn `1.0.0 (DRAFT)` trong khi `Status: APPROVED`. | Chỉ gây nhầm khi đọc. | Bỏ chữ `(DRAFT)` nếu Human muốn, trong lần cập nhật artifact sau. |

Phát hiện cũ còn mở từ `.sdd/reviews/audit-repository.md`: A-02 và A-05 xử lý trong T001; A-03 (`CLAUDE.md` còn mô tả TypeScript) và A-04 (CI `ubuntu-latest`) chưa có task trong TASKS.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: audit feature `embed-wine` (PLAN, TASKS, profile, đề xuất `agents-edit.md`, registry) trước commit "docs(sdd): add embed-wine plan and tasks"
- Recommendation: Không có `FAIL` nên commit tài liệu được tiếp tục. W-04 phải xử lý trước T001. W-01 phải quyết lại trước phát hành. A-03, A-04 cần task hoặc kế hoạch riêng ngoài `embed-wine`.
- Evidence: kết quả quét secret và email trên 6 file; đối chiếu 24 REQ và 37 AC giữa SPEC, PLAN, TASKS; kiểm 13 mục bắt buộc và `blockedBy` của 22 task; lệnh trong từng task so với profile mục 3.1; header governance trong `.sdd/shared_context.md`.
- Risks and assumptions: Audit chỉ đọc file, không chạy build hay test. Quét secret dùng mẫu phổ biến. Kết quả `PASS` của `DATA-01`, `ARCH-01`, `ARCH-02`, `ENG-02` chỉ ở mức Plan; phải audit lại khi có code.
- Alternatives considered: Coi W-04 là `FAIL`; không chọn vì commit này chỉ có tài liệu, chưa ghi vào `Sources/`.
- Required human decision: Chấp nhận kết quả audit; quyết định có tạo task cho A-03, A-04 không.

## Human Final Review

- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
