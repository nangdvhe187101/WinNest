# SDD Lint — wapp-file-association

- Target: `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 224 dòng ≤ 300 dòng theo `.sdd/constraints/global.md` §3)
- Lượt: 1 (2026-12-06)
- Kết quả: **PASS** (0 lỗi, 3 cảnh báo nhỏ chuyển `PLAN.md`, không có lỗi chặn duyệt khoá SPEC)
- Metadata: SemVer `1.0.0` hợp lệ; `Status: DRAFT`; `Depth: DETAILED` & `Risk posture: elevated` khớp `CONTEXT.md` v0.1.0 (`APPROVED`); `Owner: Người 3 (hyy04)`; `REQ-001` đến `REQ-019` duy nhất và liên tục; 4 NFR đo được (`NFR-01`–`NFR-04`); bảng chuyển 4 trạng thái (`Idle`, `Validating`, `HandedOff` tức thời về `Idle`, `Rejected`) kèm thứ tự ưu tiên `REQ-004` → `REQ-008` → `REQ-007`; 16 Acceptance Criteria (`AC-01`–`AC-16`); đủ 8 thành phần Spec + `Feature Lock` + `Adversarial Quality Pass` + `Changelog` + `AI Agent Recommendation` + `Human Final Review` (`PENDING`).

---

## 1. Kiểm tra cú pháp EARS, độ phủ Unwanted Behavior & tính nhất quán

| Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| Cú pháp 5 mẫu EARS (`REQ-001`–`REQ-019`) | **PASS** | 19/19 REQ dùng đúng khung EARS chuẩn: Ubiquitous (`The ... SHALL`): `REQ-001`, `013`, `018`, `019`; Event-driven (`WHEN`): `REQ-002`, `003`, `009`, `014`, `017`; Unwanted (`IF ... THEN`): `REQ-004`, `005`, `006`, `007`, `008`, `010`, `011`, `012`, `015`, `016`. |
| Cụm từ mơ hồ ("nhanh chóng", "giao diện đẹp", "xử lý linh hoạt", "nếu cần thiết") | **PASS** | Không phát hiện cụm từ mơ hồ; 4/4 NFR có giá trị đo được cụ thể (`3 giây`, `≤ 300 ms` / `≤ 500 ms` phần xử lý C4, tối đa `8 cấp`, hỗ trợ khoảng trắng và ký tự Unicode/tiếng Việt có dấu). |
| Độ phủ Unwanted Behavior cho từng Happy Path | **PASS** | `REQ-002` (warm launch) phủ bởi `REQ-004`, `005`, `007`, `008`; `REQ-003` (cold launch) phủ bởi `REQ-004`, `005`, `006`, `007`; `REQ-009` (giải liên kết & xác thực sơ bộ) phủ bởi `REQ-010`, `011`, `012`, `013`; `REQ-014` (TOCTOU & bàn giao) phủ bởi `REQ-015`, `016`; `REQ-017` (`HandedOff` → `Idle` tức thời) phủ bởi `REQ-004`, `007`, `008`. |
| Truy vết `REQ` / `NFR` ↔ `AC` | **PASS** | 19/19 `REQ` và 4/4 `NFR` đều ánh xạ đầy đủ vào `AC-01`–`AC-16`; `AC-02` kiểm chứng đủ 3 biến thể `.wapp`/`.Wapp`/`.WAPP` với biên đo phần C4; `AC-09`/`AC-10`/`AC-11` tách bạch từng ca lỗi của `REQ-009`; `AC-12` kiểm chứng trực tiếp tính nguyên vẹn thuộc tính quarantine trên đĩa. |
| Đối chiếu `CONTEXT.md`, `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0, `wine-run-exe` v0.2.1 | **PASS** | Nhất quán toàn bộ `Q1`–`Q5` đã chốt (`Q4 APPROVED ASSUMPTION` đồng bộ qua `/sdd-sync` khi Người 2 chốt C1/C2; `Q6` giữ `DEFERRED` đến `PLAN.md`), 10 assumption Clarification-First + 3 bổ sung (`EC-01`, `EC-03`, `EC-04`), phân biệt rạch ròi `REQ-004` (1 sự kiện > 1 URL) vs `REQ-006` (2 sự kiện liên tiếp lúc cold launch), và nguồn trạng thái bận/đường dẫn do ranh giới `C3`/`D3` cung cấp. |

---

## 2. Lỗi (ERROR)

Không có lỗi.

---

## 3. Cảnh báo (WARNING — không chặn duyệt khoá SPEC, đề xuất chuyển `PLAN.md`)

| ID | Vị trí | Vấn đề | Đề xuất xử lý / Disposition |
| :--- | :--- | :--- | :--- |
| W-01 | `SPEC.md` dòng 38, 53, 62, 106 (`REQ-005`, `REQ-008`, `NFR-04`) | Chưa nêu tường minh trường hợp biên mảng rỗng `0 URL` từ OS, vị trí kiểm tra `REQ-005` (non-`file://`) so với `REQ-008`/`REQ-007`, và chuẩn hoá Unicode NFD/NFC trên APFS khi so sánh đường dẫn không I/O cho `REQ-008`. | Chuyển `PLAN.md`: quy định mảng `0 URL` là `no-op` không đổi trạng thái; kiểm tra 1 URL non-`file://` (`REQ-005`) ngay sau `REQ-004` (trước khi truy vấn cổng bận); và chuẩn hoá chuỗi đường dẫn bằng canonical Unicode (`precomposedStringWithCanonicalMapping` + `standardizedFileURL.path`) trong bộ so sánh `REQ-008` để đường dẫn tiếng Việt NFD/NFC khớp ổn định không phát sinh I/O. |
| W-02 | `SPEC.md` dòng 65, 68, 74, 80, 103 (`REQ-009`, `REQ-010`, `REQ-012`, `NFR-01`, `NFR-03`) | Spec yêu cầu giải cả macOS Finder Alias lẫn POSIX symlink tối đa 8 cấp chống vòng lặp và timeout bất đồng bộ 3 giây không kẹt `Validating`, nhưng chưa cố định cơ chế API không bật hộp thoại hệ thống và chống bàn giao muộn sau timeout (đúng mức Spec). | Chuyển `PLAN.md`: chốt trong `LocalWappFileValidator` giải từng hop (tối đa 8 cấp + `Set` đường dẫn đã duyệt chống vòng lặp) dùng cờ không bật UI/không tự mount ổ mạng (`.withoutUI`, `.withoutMounting`) cho Finder Alias, chạy I/O chặn trên hàng đợi nền tách biệt và gắn `requestID`/`generation` để mọi kết quả hoàn tất sau ngưỡng 3 giây bị huỷ hoàn toàn, không rò rỉ lệnh bàn giao muộn. |
| W-03 | `SPEC.md` dòng 32, 50, 59, 92, 106 | Một số tham chiếu sang `wine-run-exe` (`REQ-002`, `REQ-003`, `REQ-011`, `NFR-04`) dùng cùng dải mã với `REQ`/`NFR` nội bộ của `wapp-file-association`, dù ngữ cảnh vẫn phân biệt được. | Chuyển `PLAN.md`: quy ước ghi rõ `wine-run-exe#REQ-002`, `wine-run-exe#REQ-003`, `wine-run-exe#REQ-011`, `wine-run-exe#NFR-04` trong tài liệu thiết kế, comment `@ears` và bộ test để tránh mọi nhầm lẫn mã giữa hai feature. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/lint-wapp-file-association.md` — kết quả `/sdd-lint --feature=wapp-file-association` cho `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả lint **PASS** (0 lỗi, 3 cảnh báo nhỏ W-01..W-03 chuyển sang `PLAN.md`) bằng `/sdd-review --target=.sdd/reviews/lint-wapp-file-association.md --status=APPROVED ...`, sau đó Người 3 (`hyy04`) duyệt khoá `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 thành `APPROVED & LOCKED` bằng `/sdd-review --feature=wapp-file-association --artifact=spec --status=APPROVED ...`.
- Evidence: Kiểm tra read-only toàn bộ 224 dòng của `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 đối chiếu `.claude/skills/sdd-lint/SKILL.md`, `.sdd/features/wapp-file-association/CONTEXT.md` v0.1.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`) và `.sdd/features/wine-run-exe/SPEC.md` v0.2.1.
- Risks and assumptions: Lint được thực hiện bởi Agent phân tích tĩnh (chưa có linter EARS tự động trong CI). W-01..W-03 là các chi tiết gia cố kỹ thuật thuộc `PLAN.md`, không làm thay đổi yêu cầu hành vi đã nêu trong `SPEC.md`.
- Alternatives considered: Sửa trực tiếp `SPEC.md` để đưa chi tiết API alias/queue/Unicode NFD-NFC vào Spec — không phù hợp vì `SPEC.md` cần giữ ở mức nghiệp vụ technology-neutral và không có lỗi EARS/metadata/coverage.
- Required human decision: (1) Chấp nhận kết quả lint **PASS** và disposition chuyển W-01..W-03 sang `PLAN.md` qua `/sdd-review --target=.sdd/reviews/lint-wapp-file-association.md`; (2) Duyệt khoá `.sdd/features/wapp-file-association/SPEC.md` qua `/sdd-review --feature=wapp-file-association --artifact=spec`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua lint PASS (0 ERROR, 3 WARNING) cho wapp-file-association; chuyen W-01 (0 URL la no-op, kiem non-file:// sau REQ-004, chuan hoa Unicode NFD/NFC cho REQ-008), W-02 (giai Finder Alias/symlink dung .withoutUI/.withoutMounting + requestID huy sau timeout 3s) va W-03 (ghi day du wine-run-exe#REQ-XXX) sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-06T22:24:51+07:00
- Follow-up: /sdd-review --feature=wapp-file-association --artifact=spec ...
