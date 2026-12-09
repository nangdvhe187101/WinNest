# SDD Lint — log-viewer-diagnostics

- Target: `.sdd/features/log-viewer-diagnostics/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 244 dòng ≤ 300 dòng theo `.sdd/constraints/global.md` §3)
- Lượt: 1 (2026-12-07)
- Kết quả: **PASS** (0 lỗi, 3 cảnh báo nhỏ chuyển `PLAN.md`, không có lỗi chặn duyệt khoá SPEC)
- Metadata: SemVer `1.0.0` hợp lệ; `Status: DRAFT`; `Depth: DETAILED` & `Risk posture: elevated` khớp `CONTEXT.md` v0.1.0 (`APPROVED`); `Owner: Người 3 (hyy04)`; `REQ-001` đến `REQ-022` duy nhất và liên tục; 4 NFR đo được (`NFR-01`–`NFR-04`); bảng chuyển đủ 2 trục trạng thái độc lập (5 trạng thái đọc `Empty`/`Loading`/`Loaded`/`Truncated`/`ReadFailed` + 6 trạng thái chẩn đoán `Idle`/`Diagnosing`/`Diagnosed`/`NoIssueDetected`/`DiagnosisUnavailable`/`DiagnosisFailed`); 18 Acceptance Criteria (`AC-01`–`AC-18`); đủ 8 thành phần Spec + `Feature Lock` + `Adversarial Quality Pass` (7 kịch bản) + `Changelog` + `AI Agent Recommendation` + `Human Final Review` (`PENDING`).

---

## 1. Kiểm tra cú pháp EARS, độ phủ Unwanted Behavior & tính nhất quán

| Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| Cú pháp 5 mẫu EARS (`REQ-001`–`REQ-022`) | **PASS** | 22/22 REQ dùng đúng khung EARS chuẩn: Ubiquitous (`The ... SHALL`): `REQ-001`, `004`, `010`, `020`, `021`; State-driven (`WHILE`): `REQ-011`, `012`, `013`; Event-driven (`WHEN`): `REQ-005`, `006`, `007`, `009`, `014`, `015`, `017`, `019`, `022`; Unwanted (`IF ... THEN`): `REQ-002`, `003`, `008`, `016`, `018`. |
| Cụm từ mơ hồ ("nhanh chóng", "giao diện đẹp", "xử lý linh hoạt", "nếu cần thiết") | **PASS** | Không phát hiện cụm từ mơ hồ (`VAGUE_HITS = 0`, `SECRET_HITS = 0`); 4/4 NFR có ngưỡng đo cụ thể (`5 giây`, `10 giây`, `≤ 200 ms`, `≤ 150 ms`, `512 KiB`, `4 KiB`, `1.000+`, tiếng Việt NFC/NFD). |
| Độ phủ Unwanted Behavior & thống nhất chuyển trạng thái | **PASS** | Đã vá hoàn toàn mâu thuẫn "Làm mới" lúc `Loading` (`REQ-009`, `REQ-010`, Bảng Trục 1 thống nhất bỏ qua khi `Loading`, chỉ đổi phiên mới huỷ lượt đọc); tách rõ `canRetryRead` (`REQ-008` có "Thử tải lại" vs `REQ-003`/`004` không có); mọi happy path đều có nhánh lỗi tương ứng (`REQ-001`→`002`/`003`/`004`/`008`/`010`, `REQ-005`/`006`→`004`/`007`/`008`, `REQ-013`→`014`, `REQ-015`/`017`→`016`/`018`/`019`). |
| Truy vết `REQ` / `NFR` ↔ `AC` | **PASS** | 22/22 `REQ` và 4/4 `NFR` đều ánh xạ đầy đủ vào `AC-01`–`AC-18`, gồm cả kiểm chứng nhánh Làm mới/`Empty`/`ReadFailed` huỷ `F3` (`AC-10`), `sessionID` ngoài top 50 (`AC-01`), mở tệp chỉ đọc nguyên tử (`AC-04`), bidi `U+202E` & dòng đơn 512 KiB (`AC-06`/`AC-07`), tìm kiếm NFC/NFD `"1.000+"` (`AC-12`), che PII tuyến tính + nhắc best-effort/`Truncated` (`AC-13`/`AC-14`), tooltip/accessibility 0 "Wine" (`AC-11`). |
| Đối chiếu `CONTEXT.md`, `CONSTITUTION.md` v2.1.0, `embed-wine`, `wine-run-exe`, `run-stop-app` | **PASS** | Nhất quán toàn bộ `Q1`–`Q5` đã chốt (`Q6` giữ `DEFERRED` đến `PLAN.md`), 11 assumption Clarification-First + 3 bổ sung + 6 nhóm vá vòng 1; tuân thủ tuyệt đối ngoại lệ nguyên văn `wine-run-exe#REQ-011` / `embed-wine#REQ-025`, chế độ chỉ đọc `DATA-01`, và mẫu che PII `.sdd/constraints/business.md` §2. |

---

## 2. Lỗi (ERROR)

Không có lỗi.

---

## 3. Cảnh báo (WARNING — không chặn duyệt khoá SPEC, đề xuất chuyển `PLAN.md`)

| ID | Vị trí | Vấn đề | Đề xuất xử lý / Disposition |
| :--- | :--- | :--- | :--- |
| W-01 | `SPEC.md` `REQ-004`, `REQ-005`, `REQ-006`, `REQ-008` | Spec yêu cầu xác thực không theo symlink, tệp thường, nằm trong ranh giới kho log và quyết định `Empty`/`Loaded`/`Truncated` trên cùng một lượt mở tệp chỉ đọc nguyên tử, đồng thời không sinh vô hạn tác vụ đọc nền khi I/O cũ treo quá 5 giây, chưa cố định cơ chế POSIX và hằng số giới hạn nền cụ thể (đúng mức Spec). | Chuyển `PLAN.md`: chốt đọc tệp tại `WinNestInfrastructure` dùng `open(O_RDONLY | O_NOFOLLOW)` + `fstat` (`S_ISREG` + `st_size`) + xác thực `realpath`/`F_GETPATH` thuộc ranh giới kho `Logs/` và `pread` trực tiếp trên cùng file descriptor đó (chống TOCTOU và race kích thước tuyệt đối); chốt bộ đếm giới hạn tác vụ nền đang treo (ví dụ `maxInFlightReadTasks = 1` / hạn mức chung `maxInFlightBackgroundTasks = 2`) kèm test biên. |
| W-02 | `SPEC.md` `REQ-007`, `REQ-012`, `REQ-013`, `NFR-03` | Spec yêu cầu lọc PII tuyến tính (`≤ 200 ms`, không catastrophic backtracking), tìm kiếm NFC/NFD (`≤ 150 ms`) và hiển thị an toàn không treo UI với dòng đơn dài 512 KiB không có `\n`, chưa cố định kỹ thuật triển khai chi tiết (đúng mức Spec). | Chuyển `PLAN.md`: chốt `LogCopyRedactor` (`WinNestDomain`) cài đặt scanner tuyến tính/regex không lồng quantifier cho toàn bộ mẫu `.sdd/constraints/business.md` §2; `LogSearchEngine` chuẩn hoá NFC/NFD trong RAM có kiểm `Task.isCancelled`; và tầng SwiftUI chia đoạn hiển thị mềm (soft-wrap/chunking theo đoạn cố định cho dòng quá dài) để không treo layout khi gặp dòng đơn 512 KiB không có `\n`. |
| W-03 | `SPEC.md` `REQ-001`, `REQ-013`, `REQ-015`–`REQ-017`, `REQ-020` | Spec quy định chỉ nhận `sessionID` (không path thô), dùng clipboard khi bấm "Sao chép" và gọi dịch vụ `F3` 100% cục bộ offline, chưa cố định chữ ký các port và cơ chế tích hợp `LogStorePort`/`LogSession` của `embed-wine` (đúng mức Spec, `Q6` `DEFERRED`). | Chuyển `PLAN.md`: chốt 3 port thuần dữ liệu trong `WinNestUsecase` (0 AppKit/SwiftUI): `LogSessionReaderPort` (tương thích `LogStorePort`/`LogSession` của `embed-wine`, chỉ phân giải `sessionID` trong `Logs/`), `LogDiagnosticsPort` cho `F3` (kèm stub an toàn `UnavailableLogDiagnosticsAdapter` → `DiagnosisUnavailable`) và `ClipboardCopyPort` (`NSPasteboard` chỉ ở `WinNestApp`). |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/lint-log-viewer-diagnostics.md` — kết quả `/sdd-lint --feature=log-viewer-diagnostics` cho `.sdd/features/log-viewer-diagnostics/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả lint **PASS** (0 lỗi, 3 cảnh báo nhỏ W-01..W-03 chuyển sang `PLAN.md`) bằng `/sdd-review --target=.sdd/reviews/lint-log-viewer-diagnostics.md --status=APPROVED ...`, sau đó Người 3 (`hyy04`) duyệt khoá `.sdd/features/log-viewer-diagnostics/SPEC.md` v1.0.0 thành `APPROVED & LOCKED` bằng `/sdd-review --feature=log-viewer-diagnostics --artifact=spec --status=APPROVED ...`.
- Evidence: Kiểm tra read-only toàn bộ 244 dòng của `.sdd/features/log-viewer-diagnostics/SPEC.md` v1.0.0 (`22 REQ`, `4 NFR`, `18 AC`, `SECRET_HITS=0`, `VAGUE_HITS=0`) đối chiếu `.claude/skills/sdd-lint/SKILL.md`, `.sdd/features/log-viewer-diagnostics/CONTEXT.md` v0.1.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `.sdd/constraints/business.md` §2, `embed-wine` v1.2.2 và `wine-run-exe` v0.2.1.
- Risks and assumptions: Lint được thực hiện bởi Agent phân tích tĩnh (chưa có linter EARS tự động trong CI). W-01..W-03 là các chi tiết gia cố kỹ thuật thuộc `PLAN.md`, không làm thay đổi hành vi đã nêu trong `SPEC.md`.
- Alternatives considered: Sửa trực tiếp `SPEC.md` để đưa chi tiết POSIX `O_NOFOLLOW`/`fstat`/`pread`, chunking SwiftUI và `NSPasteboard` vào Spec — không phù hợp vì `SPEC.md` cần giữ technology-neutral và không có lỗi EARS/metadata/coverage.
- Required human decision: (1) Chấp nhận kết quả lint **PASS** và disposition chuyển W-01..W-03 sang `PLAN.md` qua `/sdd-review --target=.sdd/reviews/lint-log-viewer-diagnostics.md`; (2) Duyệt khoá `.sdd/features/log-viewer-diagnostics/SPEC.md` qua `/sdd-review --feature=log-viewer-diagnostics --artifact=spec`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua sdd-lint PASS (0 ERROR) va chuyen W-01..W-03 sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-07T15:41:19+07:00
- Follow-up: Duyet khoa SPEC.md v1.0.0 thanh APPROVED & LOCKED
