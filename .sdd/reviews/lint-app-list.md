# SDD Lint — app-list

- Target: `.sdd/features/app-list/SPEC.md` v1.0.0 (`DRAFT`, 218 dòng ≤ 300 dòng theo `.sdd/constraints/global.md` §3)
- Lượt: 1 (2026-12-04)
- Kết quả: **PASS** (0 lỗi, 4 cảnh báo nhỏ, không có lỗi chặn duyệt SPEC)
- Metadata: SemVer `1.0.0` hợp lệ; `Status: DRAFT`; `Depth: DETAILED`, `Risk posture: elevated` khớp `CONTEXT.md`; `REQ-001` đến `REQ-017` duy nhất và liên tục; 6 NFR đo được (`NFR-01`–`NFR-06`); 17 Acceptance Criteria (`AC-01`–`AC-17`); đầy đủ 8 thành phần Spec, `Feature Lock`, `Adversarial Quality Pass`, `Changelog`, `AI Agent Recommendation` và `Human Final Review` (`PENDING`).

---

## 1. Kiểm tra cú pháp EARS & độ phủ Unwanted Behavior

| Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| Cú pháp 5 mẫu EARS (`REQ-001`–`REQ-017`) | **PASS** | Event-driven (`WHEN`): `REQ-001`, `REQ-003`, `REQ-004`, `REQ-005`, `REQ-014`; State-driven (`WHILE`): `REQ-002`; Unwanted (`IF ... THEN`): `REQ-006`–`REQ-013`, `REQ-015`, `REQ-016`; Ubiquitous (`The ... SHALL`): `REQ-017`. |
| Cụm từ mơ hồ ("nhanh chóng", "giao diện đẹp", "xử lý linh hoạt", "nếu cần thiết") | **PASS** | Không phát hiện cụm từ mơ hồ; 6/6 NFR có giá trị hoặc tiêu chí kiểm chứng cụ thể. |
| Độ phủ Unwanted Behavior cho từng Happy Path | **PASS** | `REQ-001`/`003`/`004`/`005` phủ bởi `REQ-006`–`REQ-013`; `REQ-014` phủ bởi `REQ-015`, `REQ-016`. |
| Truy vết `REQ` / `NFR` ↔ `AC` | **PASS** | 17/17 `REQ` và 6/6 `NFR` đều được ánh xạ trong `AC-01`–`AC-17`. |
| Đối chiếu `CONTEXT.md`, `CONSTITUTION.md` v2.1.0, `architecture-profile.md` v2.0.0 | **PASS** | Nhất quán `DATA-01`, `SEC-01`, `ENG-02`, `ARCH-01`; không có chi tiết adapter/CLI chưa approved; giữ đúng Exclusions (`D5`, `D2`–`D9`, `C4`). |

---

## 2. Lỗi (ERROR)

Không có lỗi.

---

## 3. Cảnh báo (WARNING — không chặn duyệt SPEC)

| ID | Vị trí | Vấn đề | Đề xuất xử lý / Disposition |
| :--- | :--- | :--- | :--- |
| W-01 | `SPEC.md` dòng 59 (`REQ-008`) | Cụm "định dạng ảnh được hỗ trợ" chưa liệt kê danh sách đóng, và chưa nêu biểu tượng nằm trên ổ rời chậm có áp dụng tải bất đồng bộ/giới hạn thời gian tương tự kiểm tra đĩa hay không. | Chuyển `PLAN.md`: chốt tập định dạng ảnh gốc của macOS (`NSImage` / ImageIO) và tải biểu tượng bất đồng bộ không chặn danh sách (lỗi hoặc quá hạn rơi về ảnh mặc định). |
| W-02 | `SPEC.md` dòng 68, 77 (`REQ-011`, `REQ-014`) | `REQ-011` kiểm tra `id`/`name` rỗng và trùng `id` sau khi cắt khoảng trắng đầu/cuối, nhưng chưa nêu tường minh khi đọc một tệp hợp lệ có `id`/`name` chứa khoảng trắng thừa ở đầu/cuối thì hiển thị/chuẩn hóa theo chuỗi đã cắt hay giữ nguyên. | Chuyển `PLAN.md`: khi giải mã vào `AppEntry` chuẩn hóa cắt khoảng trắng đầu/cuối cho `id`, `name`, `version` nhất quán với `REQ-014`, đồng thời giữ nguyên chuỗi gốc `bundlePath` và `iconPath`. |
| W-03 | `SPEC.md` dòng 77, 83 (`REQ-014`, `REQ-016`) | Chưa nêu tường minh hai biên của tác vụ lưu nội bộ: (a) gọi lưu lần đầu khi chưa có tệp danh sách trên đĩa (tạo mới với `schemaVersion = 1`), và (b) gọi lưu trực tiếp khi tệp hiện có trên đĩa đang bị hỏng nhưng có `< 5` bản sao lưu (chưa qua luồng mở UI `REQ-011`). | Chuyển `PLAN.md` (hoặc bổ sung nếu Human muốn): (a) chưa có tệp → tạo mới `schemaVersion = 1`; (b) tệp hiện có đang hỏng bất kể số bản sao lưu → từ chối ghi đè và trả lỗi an toàn để bảo vệ `DATA-01` (không tự sao lưu/reset từ tác vụ ghi). |
| W-04 | `SPEC.md` dòng 38 (`REQ-001`) | Nếu xảy ra hai lần gọi tải danh sách chồng lấn nhau về mặt kỹ thuật, cần bảo đảm kết quả tải cũ không ghi đè kết quả mới hơn. | Chuyển `PLAN.md`: chốt cơ chế hủy tác vụ tải trước hoặc bỏ qua yêu cầu trùng khi đang ở trạng thái `Loading`. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/lint-app-list.md` — kết quả `/sdd-lint --feature=app-list` cho `.sdd/features/app-list/SPEC.md` v1.0.0 (`DRAFT`)
- Recommendation: Chấp nhận kết quả lint **PASS** (0 lỗi, 4 cảnh báo nhỏ W-01..W-04 chuyển sang `PLAN.md`), sau đó Human reviewer tiến hành duyệt khóa `.sdd/features/app-list/SPEC.md` v1.0.0 thành `APPROVED & LOCKED` bằng `/sdd-review --feature=app-list --artifact=spec --status=APPROVED ...`.
- Evidence: Kiểm tra read-only toàn bộ 218 dòng của `.sdd/features/app-list/SPEC.md` v1.0.0 đối chiếu `.claude/skills/sdd-lint/SKILL.md`, `.sdd/features/app-list/CONTEXT.md` (`APPROVED`), `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`) và `.sdd/constraints/global.md`.
- Risks and assumptions: Lint được thực hiện bởi Agent phân tích tĩnh, chưa có linter tự động trong CI. Riêng W-03 nhánh (b) nên được xác nhận rõ (từ chối ghi đè khi tệp hiện có hỏng) để giữ tuyệt đối nguyên tắc `DATA-01` ở `PLAN.md`.
- Alternatives considered: Yêu cầu sửa trực tiếp `SPEC.md` ngay cho W-01..W-04 — không bắt buộc vì không có lỗi EARS/metadata/coverage, 3/4 điểm là chi tiết triển khai cho `PLAN.md` và W-03 có thể ghi thành quyết định khi duyệt hoặc chuyển `PLAN.md`.
- Required human decision: (1) Xác nhận chấp nhận kết quả lint **PASS** và disposition chuyển W-01..W-04 sang `PLAN.md` (hoặc yêu cầu `REVISE` để bổ sung vào `SPEC.md` trước khi khóa); (2) Duyệt `.sdd/features/app-list/SPEC.md` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua lint PASS (0 ERROR, 4 WARNING); chuyen W-01, W-02, W-04 sang PLAN.md; chot W-03: tac vu luu tao moi schemaVersion=1 khi chua co tep va tu choi ghi de khi tep dang hong du <5 ban sao luu (DATA-01)
- Reviewer: hyy04
- Reviewed at: 2026-12-04T21:39:09+07:00
- Follow-up: /sdd-review --feature=app-list --artifact=spec ...
