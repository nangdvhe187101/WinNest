# SDD Lint — run-stop-app

- Target: `.sdd/features/run-stop-app/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 247 dòng ≤ 300 dòng theo `.sdd/constraints/global.md` §3)
- Lượt: 1 (2026-12-05)
- Kết quả: **PASS** (0 lỗi, 3 cảnh báo nhỏ chuyển `PLAN.md`, không có lỗi chặn duyệt khoá SPEC)
- Metadata: SemVer `1.0.0` hợp lệ; `Status: DRAFT`; `Depth: DETAILED` & `Risk posture: elevated` khớp `CONTEXT.md`; `REQ-001` đến `REQ-025` duy nhất và liên tục; 4 NFR đo được (`NFR-01`–`NFR-04`); bảng chuyển 7 trạng thái đầy đủ; 18 Acceptance Criteria (`AC-01`–`AC-18`); đủ 8 thành phần Spec + `Feature Lock` + `Adversarial Quality Pass` + `Changelog` + `AI Agent Recommendation` + `Human Final Review` (`PENDING`).

---

## 1. Kiểm tra cú pháp EARS, độ phủ Unwanted Behavior & tính nhất quán

| Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| Cú pháp 5 mẫu EARS (`REQ-001`–`REQ-025`) | **PASS** | Mọi REQ dùng đúng khung EARS chuẩn: Ubiquitous (`The ... SHALL`): `REQ-001`, `002`, `024`, `025`; State-driven (`WHILE`): `REQ-003`, `010`, `023`; Event-driven (`WHEN`): `REQ-004`, `005`, `011`, `013`, `014`, `015`, `016`, `019`, `021`; Optional (`WHERE`): `REQ-018`; Unwanted (`IF ... THEN`): `REQ-006`, `007`, `008`, `009`, `012`, `017`, `020`, `022`. |
| Cụm từ mơ hồ ("nhanh chóng", "giao diện đẹp", "xử lý linh hoạt", "nếu cần thiết") | **PASS** | Không phát hiện cụm từ mơ hồ; 4/4 NFR có ngưỡng đo được (`10 giây`, `5 giây`, `≤ 200 ms`, `≤ 500 ms`, `≤ 1 MiB`) hoặc tiêu chí kiểm chứng rõ ràng. |
| Độ phủ Unwanted Behavior cho từng Happy Path | **PASS** | `REQ-004`/`005` phủ bởi `REQ-006`–`009`, `012`; `REQ-011` phủ bởi `REQ-012`, `013`; `REQ-014`/`016` phủ bởi `REQ-015`, `017`; `REQ-019` phủ bởi `REQ-015`, `020`; `REQ-021` phủ bởi `REQ-022`. |
| Truy vết `REQ` / `NFR` ↔ `AC` | **PASS** | 25/25 `REQ` và 4/4 `NFR` đều ánh xạ đầy đủ vào `AC-01`–`AC-18`; `AC-15` kiểm chứng riêng nút "Kiểm tra lại trạng thái", `AC-17` và `AC-18` tách bạch ẩn "Wine"/PII với đường dẫn tiếng Việt/thoát WinNest. |
| Đối chiếu `CONTEXT.md`, `CONSTITUTION.md` v2.1.0, `wine-run-exe` v0.2.1, `app-list` v1.0.0, `delete-app` v1.0.0 | **PASS** | Nhất quán Q1–Q5 đã chốt (không sửa schema `library.json` của D1/D5, tối đa 1 phiên/mục, không hủy khi `Preparing`, xác nhận 2 lớp dừng êm/cưỡng bức, `StopFailed` luôn chặn D5 tới khi có bằng chứng kết thúc từ A2/A7); giới hạn treo ở `Preparing`, đa cửa sổ và thoát WinNest ghi rõ tại mục 1. |

---

## 2. Lỗi (ERROR)

Không có lỗi.

---

## 3. Cảnh báo (WARNING — không chặn duyệt khoá SPEC, đề xuất chuyển `PLAN.md`)

| ID | Vị trí | Vấn đề | Đề xuất xử lý / Disposition |
| :--- | :--- | :--- | :--- |
| W-01 | `SPEC.md` dòng 51, 59, 107, 140–141, 177–178, 181 | Cách viết tắt `REQ-004` ở vài vị trí (hộp thoại thông báo truy cập tệp một lần của `wine-run-exe` `REQ-004`) trùng mã số với `REQ-004` nội bộ của `run-stop-app`, dù ngữ cảnh vẫn phân biệt được. | Chuyển `PLAN.md`: quy ước ghi rõ `wine-run-exe#REQ-004` trong thiết kế, comment `@ears` và test để loại bỏ hoàn toàn nhầm lẫn mã REQ giữa hai feature. |
| W-02 | `SPEC.md` dòng 54, 57, 123 (`REQ-006`, `REQ-007`, `NFR-03`) | Spec yêu cầu kiểm tra tệp ghi nhớ riêng ≤ 1 MiB, không theo symlink và đường dẫn tệp chạy chính phải nằm trong thư mục ứng dụng, chưa cố định cơ chế syscall cụ thể (đúng mức Spec). | Chuyển `PLAN.md`: chốt dùng `O_NOFOLLOW` + `fstat` (≤ 1 MiB) và ghi tệp tạm cùng volume + replace nguyên tử cho tệp ghi nhớ riêng D2, kết hợp `realpath`/`lstat` kiểm tra containment bên trong thư mục mục ứng dụng. |
| W-03 | `SPEC.md` dòng 101, 104, 132 (`REQ-021`, `REQ-022`, `isRevalidatingStatus`) | Chưa ấn định ngưỡng timeout cho lượt truy vấn "Kiểm tra lại trạng thái" (`REQ-021`) và xử lý race nếu sự kiện thoát muộn từ A2 (`REQ-013`) về đúng lúc đang kiểm tra A7. | Chuyển `PLAN.md`: đặt timeout ngắn cho truy vấn kiểm tra tiến trình A7 (ví dụ 3 giây, hết hạn xem như không xác nhận được → giữ `StopFailed` theo `REQ-022`) và chốt ưu tiên chuyển `Exited` sạch khi A2 phát sự kiện kết thúc giữa chừng (huỷ cờ `isRevalidatingStatus`). |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/lint-run-stop-app.md` — kết quả `/sdd-lint --feature=run-stop-app` cho `.sdd/features/run-stop-app/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả lint **PASS** (0 lỗi, 3 cảnh báo nhỏ W-01..W-03 chuyển sang `PLAN.md`) bằng `/sdd-review --target=.sdd/reviews/lint-run-stop-app.md --status=APPROVED ...`, sau đó Người 3 (`hyy04`) duyệt khoá `.sdd/features/run-stop-app/SPEC.md` v1.0.0 thành `APPROVED & LOCKED` bằng `/sdd-review --feature=run-stop-app --artifact=spec --status=APPROVED ...`.
- Evidence: Kiểm tra read-only toàn bộ 247 dòng của `.sdd/features/run-stop-app/SPEC.md` v1.0.0 đối chiếu `.claude/skills/sdd-lint/SKILL.md`, `.sdd/features/run-stop-app/CONTEXT.md` (`APPROVED`), `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `.sdd/features/wine-run-exe/SPEC.md` v0.2.1, `.sdd/features/app-list/SPEC.md` v1.0.0 và `.sdd/features/delete-app/SPEC.md` v1.0.0.
- Risks and assumptions: Lint được thực hiện bởi Agent phân tích tĩnh, chưa có linter EARS tự động trong CI. W-01..W-03 là chi tiết làm rõ ở `PLAN.md`, không làm thay đổi hành vi cốt lõi của `SPEC.md`.
- Alternatives considered: Yêu cầu sửa trực tiếp `SPEC.md` cho W-01..W-03 — không bắt buộc vì không có lỗi EARS/metadata/coverage và cả 3 cảnh báo đều xử lý sạch ở pha thiết kế `PLAN.md`.
- Required human decision: (1) Chấp nhận kết quả lint **PASS** và disposition chuyển W-01..W-03 sang `PLAN.md` qua `/sdd-review --target=.sdd/reviews/lint-run-stop-app.md`; (2) Duyệt khoá `.sdd/features/run-stop-app/SPEC.md` qua `/sdd-review --feature=run-stop-app --artifact=spec`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua lint PASS (0 ERROR, 3 WARNING) cho run-stop-app; chuyen W-01 (quy uoc ghi wine-run-exe#REQ-004), W-02 (O_NOFOLLOW + fstat <= 1 MiB + realpath/lstat containment) va W-03 (timeout 3s kiem tra lai trang thai + uu tien Exited khi A2 phat su kien ket thuc) sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-06T20:55:19+07:00
- Follow-up: /sdd-review --feature=run-stop-app --artifact=spec ...
