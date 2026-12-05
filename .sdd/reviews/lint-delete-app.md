# SDD Lint — delete-app

- Target: `.sdd/features/delete-app/SPEC.md` v1.0.0 (`DRAFT`, `Depth: FORMAL`, `Risk posture: high`, 249 dòng ≤ 300 dòng theo `.sdd/constraints/global.md` §3)
- Lượt: 1 (2026-12-05)
- Kết quả: **PASS** (0 lỗi, 3 cảnh báo nhỏ chuyển `PLAN.md`, không có lỗi chặn duyệt khoá SPEC)
- Metadata: SemVer `1.0.0` hợp lệ; `Status: DRAFT`; `Depth: FORMAL` & `Risk posture: high` khớp `CONTEXT.md`; `REQ-001` đến `REQ-022` duy nhất và liên tục; 4 NFR đo được (`NFR-01`–`NFR-04`); bảng chuyển trạng thái `FORMAL` đầy đủ; 7 Safety Invariants (`INV-01`–`INV-07`); 18 Acceptance Criteria (`AC-01`–`AC-18`); đủ 8 thành phần Spec + `Feature Lock` + `Adversarial Quality Pass` + `Changelog` + `AI Agent Recommendation` + `Human Final Review` (`PENDING`).

---

## 1. Kiểm tra cú pháp EARS, độ phủ Unwanted Behavior & tính nhất quán `FORMAL`

| Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| Cú pháp 5 mẫu EARS (`REQ-001`–`REQ-022`) | **PASS** | Mỗi REQ dùng đúng 1 mẫu EARS chuẩn: Event-driven (`WHEN`): `REQ-001`, `005`, `007`, `008`, `015`, `017`, `018`; State-driven (`WHILE`): `REQ-006`, `014`; Optional (`WHERE`): `REQ-003`; Unwanted (`IF ... THEN`): `REQ-004`, `009`, `010`, `011`, `012`, `013`, `016`, `019`, `020`; Ubiquitous (`The ... SHALL`): `REQ-002`, `021`, `022`. |
| Cụm từ mơ hồ ("nhanh chóng", "giao diện đẹp", "xử lý linh hoạt", "nếu cần thiết") | **PASS** | Không phát hiện cụm từ mơ hồ; 4/4 NFR có ngưỡng đo được hoặc bất biến kiểm chứng rõ ràng. |
| Độ phủ Unwanted Behavior cho từng Happy Path | **PASS** | `REQ-001` phủ bởi `REQ-004`, `009`, `014`; `REQ-007` phủ bởi `REQ-009`, `010`, `019`; `REQ-008` phủ bởi `REQ-009`–`013`, `016`; `REQ-017` phủ bởi `REQ-020`. |
| Truy vết `REQ` / `NFR` / `INV` ↔ `AC` | **PASS** | 22/22 `REQ`, 4/4 `NFR`, 7/7 `INV` đều được ánh xạ trong `AC-01`–`AC-18`; `AC-16`–`AC-18` tách bạch từng tiêu chí độc lập. |
| Đối chiếu `CONTEXT.md`, `CONSTITUTION.md` v2.1.0, `app-list` SPEC, `wine-run-exe` SPEC | **PASS** | Nhất quán `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-02`, `wine-run-exe` `REQ-010`/`REQ-011`; không lẫn chi tiết adapter/CLI chưa approved; giữ đúng Exclusions. |

---

## 2. Lỗi (ERROR)

Không có lỗi.

---

## 3. Cảnh báo (WARNING — không chặn duyệt khoá SPEC, đề xuất chuyển `PLAN.md`)

| ID | Vị trí | Vấn đề | Đề xuất xử lý / Disposition |
| :--- | :--- | :--- | :--- |
| W-01 | `SPEC.md` dòng 59, 73 (`REQ-008`, `REQ-012`) | Cụm "đường dẫn gốc không còn tồn tại trên đĩa (hoặc có xác nhận đích hợp lệ trong Thùng rác)" cho phép 2 cách kiểm tra ở mức Spec. | Chuyển `PLAN.md`: chốt dùng kết hợp cả hai tín hiệu khi triển khai với `FileManager.trashItem(at:resultingItemURL:)` (`resultingItemURL != nil` và `lstat` trên đường dẫn gốc trả `ENOENT` để không đi theo symlink). |
| W-02 | `SPEC.md` dòng 82, 132 (`REQ-014`, `REQ-015`, `AC-18`) | Khi tác vụ Thùng rác quá hạn chạy nền của mục A kết thúc đúng lúc người dùng đang `Confirming` hoặc `Deleting` một mục B khác (`AC-18`), cần bảo đảm việc cập nhật trạng thái mục A không làm gián đoạn state machine đang chạy cho mục B. | Chuyển `PLAN.md`: tách rõ state khoá nền theo từng `appId` (`pendingTimedOutTrashIds`) khỏi `DeleteFlowState` đang thực thi để `REQ-015` chỉ cập nhật riêng mục A mà không reset luồng của mục B. |
| W-03 | `SPEC.md` dòng 88, 97 (`REQ-017`, `REQ-020`) | Khi bấm "Thử gỡ lại khỏi danh sách" từ `Failed(diskOutcome: trashed)`, chưa ghi tường minh hai biên nhỏ: (a) `id` đã bị gỡ trước đó (từ cửa sổ khác), và (b) tệp danh sách vừa rơi vào trạng thái chặn `DATA-01`. | Chuyển `PLAN.md`: (a) xử lý idempotent như `REQ-007` (đồng bộ danh sách → `Completed`); (b) tệp danh sách bị chặn `DATA-01` → giữ nguyên đĩa và quay lại `Failed(diskOutcome: trashed)` theo `REQ-020` để người dùng vẫn có nút Đóng (làm mới `NotFoundOnDisk`). |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/lint-delete-app.md` — kết quả `/sdd-lint --feature=delete-app` cho `.sdd/features/delete-app/SPEC.md` v1.0.0 (`DRAFT`, `Depth: FORMAL`)
- Recommendation: Chấp nhận kết quả lint **PASS** (0 lỗi, 3 cảnh báo nhỏ W-01..W-03 chuyển sang `PLAN.md`), sau đó Người 3 (`hyy04`) duyệt khoá `.sdd/features/delete-app/SPEC.md` v1.0.0 thành `APPROVED & LOCKED` bằng `/sdd-review --feature=delete-app --artifact=spec --status=APPROVED ...`.
- Evidence: Kiểm tra read-only toàn bộ 249 dòng của `.sdd/features/delete-app/SPEC.md` v1.0.0 đối chiếu `.claude/skills/sdd-lint/SKILL.md`, `.sdd/features/delete-app/CONTEXT.md` (`APPROVED`), `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `.sdd/features/app-list/SPEC.md` và `.sdd/features/wine-run-exe/SPEC.md`.
- Risks and assumptions: Lint được thực hiện bởi Agent phân tích tĩnh, chưa có linter tự động trong CI. W-01..W-03 là chi tiết biên triển khai ở `PLAN.md`, không làm thay đổi hành vi cốt lõi của `SPEC.md`.
- Alternatives considered: Yêu cầu sửa trực tiếp `SPEC.md` cho W-01..W-03 — không bắt buộc vì không có lỗi EARS/metadata/coverage và cả 3 điểm đều xử lý sạch ở pha thiết kế `PLAN.md`.
- Required human decision: (1) Chấp nhận kết quả lint **PASS** và disposition chuyển W-01..W-03 sang `PLAN.md` qua `/sdd-review --target=.sdd/reviews/lint-delete-app.md`; (2) Duyệt khoá `.sdd/features/delete-app/SPEC.md` qua `/sdd-review --feature=delete-app --artifact=spec`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua lint PASS (0 ERROR, 3 WARNING) cho delete-app; chuyen W-01 (xac minh resultingItemURL != nil va lstat ENOENT), W-02 (tach pendingTimedOutTrashIds theo appId khoi DeleteFlowState) va W-03 (xu ly idempotent va chan DATA-01 cho nut Thu go lai) sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-05T10:06:27+07:00
- Follow-up: /sdd-review --feature=delete-app --artifact=spec ...
