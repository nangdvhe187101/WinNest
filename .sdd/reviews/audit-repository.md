# SDD Audit — repository

- Ngày: 2026-12-04
- Phạm vi: toàn repository, worktree nhánh `feature/embed-wine` (gồm thay đổi chưa commit: `CONSTITUTION.md` v2.1.0, RFC-002, `.sdd/architecture-profile.md`, `.sdd/README.md`, `.sdd/reviews/sync-embed-wine.md`)
- Lý do: `/git-validate` yêu cầu `/sdd-audit` khi `CONSTITUTION.md` thay đổi
- Profile: `.sdd/architecture-profile.md` `Status: APPROVED` (nang, 2026-12-04T04:00:30+07:00); binding Swift 6 + SwiftUI + SPM; ba lệnh swift `APPROVED`
- Kết quả: **Không có `FAIL`**. 6 `WARNING`, không chặn commit tài liệu này. Một số check là `N/A` vì repository chưa có source.

## Kết quả theo rule

| Rule | Kết quả | Evidence |
| :--- | :--- | :--- |
| `SEC-01` secret và PII | PASS | Quét mọi file được git theo dõi với mẫu `sk-ant-`, `sk-proj-`, private key PEM, `ghp_`, `AKIA`: không có kết quả. Quét địa chỉ email: không có kết quả ngoài ví dụ mẫu. `.gitignore` chặn `.env`, `*.pem`, `*.key`, `secrets/`. |
| `SEC-02` access control | N/A | `embed-wine` là ứng dụng desktop một người dùng, không có danh tính hay phân quyền (SPEC mục 2). |
| `DATA-01` dữ liệu cốt lõi | PASS (mức Spec) | SPEC v1.1.0 mục 5 định nghĩa "Dữ liệu người dùng" và REQ-016, REQ-019, REQ-022, REQ-024 yêu cầu giữ nguyên. Chưa có code để kiểm. |
| `ARCH-01` chiều phụ thuộc | N/A | Chưa có source: `src/` và `tests/` chỉ chứa `.gitkeep`. |
| `ARCH-02` async/reliability | N/A | Chưa có source. |
| `ENG-01` `@ears` trace | N/A | Chưa có business method. |
| `ENG-02` error contract | N/A | Chưa có source; không có transport HTTP. |
| `ENG-03` lệnh xác minh | PASS (mức governance) | Ba lệnh swift `APPROVED` trong profile mục 3.1; chưa có manifest nên chưa chạy trong repository, theo ngoại lệ khởi tạo (RFC-002). Không lệnh nào được chạy trong audit này. |
| Thay đổi Constitution | PASS | `CONSTITUTION.md` v2.1.0 khớp nguyên văn RFC-002 §2.1 (ngoại lệ `ENG-03`) và §2.2 (Self-Check mục 9), kiểm bằng so khớp chuỗi. RFC-002 `APPROVED` (nang, 2026-12-04T03:58:03+07:00). Rule khác không đổi. |

## Phát hiện (WARNING)

| ID | Vị trí | Phát hiện | Ảnh hưởng | Cách gỡ đề xuất |
| :--- | :--- | :--- | :--- | :--- |
| A-01 | `AGENTS.md` mục 2.1 | Path được ghi chỉ gồm `src/`, `tests/`, `.sdd/`, `.claude/skills/`, `docs/`, `scripts/`. Layout Swift đã duyệt dùng `Sources/`, `Tests/`, `Package.swift`, `project.yml` ở thư mục gốc. Mục "chỉ đọc" còn `package.json`, `tsconfig.json`. | **Sẽ chặn T001** khi `/add-execute`: Agent không được ghi `Package.swift`, `Sources/`. Không chặn commit tài liệu. | Sửa `AGENTS.md` theo RFC-001 Migration Plan bước 6, cần peer review (AGENTS.md mục 8), trước T001. |
| A-02 | `tests/.gitkeep` so với `Tests/` | macOS mặc định không phân biệt hoa thường: `tests/` và `Tests/` là cùng một thư mục trên máy, nhưng Git coi là hai path khác. | Dễ gây trùng lặp hoặc mất file khi T001 tạo `Tests/`. | PLAN quyết định bỏ `tests/` và `src/` template (xóa cần Human xác nhận) hoặc đổi tên trong T001. |
| A-03 | `CLAUDE.md` dòng 29–30, 66 | Còn mô tả layout `src/` và "thuần TypeScript". | Người đọc hiểu sai kiến trúc. | Sửa theo RFC-001 Migration Plan bước 4 bằng `/sdd-claude-edit`. |
| A-04 | `.github/workflows/sdd-gate.yml` dòng 9 | CI chạy `ubuntu-latest`, chưa build Swift. | Không có CI cho code Swift; CI macOS còn `UNVERIFIED` trong profile. | Theo RFC-001 R3, R7; ngoài phạm vi T001. |
| A-05 | `.gitignore` | Chưa có `.build/` và `*.xcodeproj` (profile mục 3 đã ghi rủi ro này). | File build hoặc project sinh ra có thể bị commit nhầm. | Thêm trong T001, ghi trong file boundary của task. |
| A-06 | `.sdd/architecture-profile.md` mục 2, mục 3 | Các dòng trong bảng binding vẫn ghi `PENDING` dù profile đã `APPROVED`; protocol dùng tiêu đề `## Approved verification commands`, profile dùng `### 3.1 Lệnh xác minh`. | Chỉ gây nhầm khi đọc; `scripts/self-heal.sh` tìm `- Command:` trên toàn file nên vẫn hoạt động. Human đã quyết không sửa thêm lúc duyệt. | Human quyết khi cập nhật profile sau T001. |

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: audit toàn repository trước commit `CONSTITUTION.md` v2.1.0, RFC-002 và Architecture Profile
- Recommendation: Không có `FAIL` nên commit tài liệu được tiếp tục. A-01 và A-02 phải xử lý trước khi `/add-execute` T001; PLAN `embed-wine` cần nêu cách xử lý. A-03 đến A-06 xử lý sau.
- Evidence: kết quả quét secret, email, `.gitignore`, `runs-on` của CI; nội dung `AGENTS.md`, `CLAUDE.md`; so khớp nguyên văn RFC-002 với `CONSTITUTION.md`; danh sách file được git theo dõi (chỉ `.gitkeep` trong `src/`, `tests/`).
- Risks and assumptions: Audit đọc file, không chạy lệnh build hay test. Quét secret dùng mẫu phổ biến, không chứng minh không có mọi loại secret. Hành vi phân biệt hoa thường của ổ đĩa máy dev chưa kiểm (A-02 dựa trên mặc định của macOS).
- Alternatives considered: Coi A-01 là `FAIL` chặn commit; không chọn vì commit này chỉ có tài liệu, chưa ghi vào `Sources/`.
- Required human decision: Chấp nhận kết quả audit; quyết định thời điểm sửa `AGENTS.md` (A-01) và cách xử lý `src/`, `tests/` template (A-02).

## Human Final Review

- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
