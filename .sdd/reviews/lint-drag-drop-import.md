# SDD Lint — drag-drop-import

- Target: `.sdd/features/drag-drop-import/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 237 dòng ≤ 300 dòng theo `.sdd/constraints/global.md` §3)
- Lượt: 1 (2026-12-06)
- Kết quả: **PASS** (0 lỗi, 3 cảnh báo nhỏ chuyển `PLAN.md`, không có lỗi chặn duyệt khoá SPEC)
- Metadata: SemVer `1.0.0` hợp lệ; `Status: DRAFT`; `Depth: DETAILED` & `Risk posture: elevated` khớp `CONTEXT.md` v0.1.0 (`APPROVED`); `Owner: Người 3 (hyy04)`; `REQ-001` đến `REQ-022` duy nhất và liên tục; 4 NFR đo được (`NFR-01`–`NFR-04`); bảng chuyển trạng thái đầy đủ cho cả `ImportIntakeState` (4 trạng thái) và `DropZoneVisualState` (3 trạng thái) kèm thứ tự ưu tiên 6 mức; 18 Acceptance Criteria (`AC-01`–`AC-18`); đủ 8 thành phần Spec + `Feature Lock` + `Adversarial Quality Pass` + `Changelog` + `AI Agent Recommendation` + `Human Final Review` (`PENDING`).

---

## 1. Kiểm tra cú pháp EARS, độ phủ Unwanted Behavior & tính nhất quán

| Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| Cú pháp 5 mẫu EARS (`REQ-001`–`REQ-022`) | **PASS** | 22/22 REQ dùng đúng khung EARS chuẩn (đã tách sạch `REQ-007` `WHILE` hiển thị `Locked` và `REQ-008` `IF...THEN` từ chối thả): Ubiquitous (`The ... SHALL`): `REQ-016`, `021`, `022`; State-driven (`WHILE`): `REQ-001`, `007`; Event-driven (`WHEN`): `REQ-002`, `003`, `004`, `010`, `017`, `020`; Unwanted (`IF ... THEN`): `REQ-005`, `006`, `008`, `009`, `011`, `012`, `013`, `014`, `015`, `018`, `019`. |
| Cụm từ mơ hồ ("nhanh chóng", "giao diện đẹp", "xử lý linh hoạt", "nếu cần thiết") | **PASS** | Không phát hiện cụm từ mơ hồ; 4/4 NFR có giá trị đo được cụ thể (`3 giây`, `≤ 100 ms` phản hồi `Hovering`, `≤ 300 ms` phần xử lý D3 với kiểm tra nông short-circuit, tối đa `8 cấp`, hỗ trợ khoảng trắng và ký tự Unicode/tiếng Việt có dấu). |
| Độ phủ Unwanted Behavior cho từng Happy Path | **PASS** | `REQ-003`/`004` (kéo thả & nút chọn) phủ bởi `REQ-002`, `005`, `006`, `007`, `008`, `009`; `REQ-010` (giải liên kết & xác thực phân loại) phủ bởi `REQ-011`–`016`; `REQ-017` (TOCTOU & bàn giao `C3`/`D4`) phủ bởi `REQ-018`, `019`; `REQ-020` (`HandedOff` → `Idle` + giữ `Locked`) phủ bởi `REQ-005`, `007`, `008`, `009`. |
| Truy vết `REQ` / `NFR` ↔ `AC` | **PASS** | 22/22 `REQ` và 4/4 `NFR` đều ánh xạ đầy đủ vào `AC-01`–`AC-18`; các ca lỗi của `REQ-010` tách bạch rõ tại `AC-10` (liên kết), `AC-11` (`.exe`/sai định dạng/`.app`/thư mục `.wapp`/0 byte), `AC-12` (thư mục rỗng short-circuit), `AC-13` (thư mục cấm `realpath` không phân biệt hoa/thường), `AC-14` (không tồn tại/thiếu quyền/ổ chưa gắn/quá 3s); `AC-15` kiểm chứng trực tiếp tính nguyên vẹn `com.apple.quarantine`. |
| Đối chiếu `CONTEXT.md`, `CONSTITUTION.md` v2.1.0, `wapp-file-association` v1.0.0, `wine-run-exe` v0.2.1 | **PASS** | Nhất quán toàn bộ `Q1`–`Q5` đã chốt (`Q6` giữ `DEFERRED` đến `PLAN.md`), 11 assumption Clarification-First + 2 bổ sung + 4 điểm tinh chỉnh vòng 1; dùng định danh chéo tường minh (`wine-run-exe#REQ-002`, `#REQ-003`, `#REQ-011`, `#NFR-04`, `wapp-file-association#REQ-008`); làm rõ nguồn trạng thái bận dùng chung `C3`/`C4` vs ranh giới riêng `D4`. |

---

## 2. Lỗi (ERROR)

Không có lỗi.

---

## 3. Cảnh báo (WARNING — không chặn duyệt khoá SPEC, đề xuất chuyển `PLAN.md`)

| ID | Vị trí | Vấn đề | Đề xuất xử lý / Disposition |
| :--- | :--- | :--- | :--- |
| W-01 | `SPEC.md` dòng 64, 79 (`REQ-009`, `REQ-014`) | Chưa nêu chi tiết kỹ thuật so sánh prefix containment có ranh giới dấu `/` và chuẩn hoá trailing slash/Unicode NFC để tránh chặn nhầm thư mục anh em cùng tiền tố (ví dụ `~/Downloads2/MyApp` khi cấm `~/Downloads`) — đúng mức Spec. | Chuyển `PLAN.md`: tái sử dụng `WappPathNormalizer` (Unicode NFC, bỏ trailing slash trừ `/`) cho `REQ-009`; trong `ForbiddenDirectoryPolicy` (`WinNestDomain`), chuẩn hoá cả danh sách cấm lẫn đích qua `realpath` + `lowercased()`, phân tách rõ exact-match (cho `/`, `/Users`, `/Volumes`, `/Volumes/<1-segment>`, `$HOME`, `~/Desktop\|Downloads\|Documents\|Library`) với containment theo ranh giới dấu `/` (`path == root \|\| path.hasPrefix(root + "/")` và chiều ngược cho vùng lưu trữ WinNest). |
| W-02 | `SPEC.md` dòng 49, 76, 82, 111–112 (`REQ-004`, `REQ-013`, `REQ-015`, `NFR-01`, `NFR-02`) | Spec yêu cầu nút chọn khoá cả modal lẫn sheet không modal, kiểm tra nông dừng sớm (short-circuit) và timeout 3 giây bất đồng bộ chống treo UI, chưa quy định API POSIX/AppKit cụ thể và cơ chế chống tích tụ thread nền (đúng mức Spec). | Chuyển `PLAN.md`: chốt cổng thuần dữ liệu `ImportPickerPort` (triển khai `NSOpenPanel` với `canChooseFiles = true`, `canChooseDirectories = true`, `allowsMultipleSelection = false`, `treatsFilePackagesAsDirectories = false` ở tầng Interface/App, 0 AppKit trong Usecase); kiểm tra nông bằng POSIX `opendir`/`readdir` dừng ngay ở mục đầu tiên khác `.`, `..` và không bắt đầu bằng `.` (O(1) trên thư mục lớn); áp dụng `requestID`/`generation` + `maxInFlightBackgroundValidations = 2` + dedup đường dẫn giống C4 để huỷ kết quả muộn sau 3s và chống tích tụ thread. |
| W-03 | `SPEC.md` dòng 52, 55 (`REQ-005`, `REQ-006`) | Khi kéo thả nội dung từ trình duyệt/ứng dụng ngoài trên macOS, một mục duy nhất có thể mang nhiều representation (vừa text vừa URL); cần phân biệt rõ số lượng item với số lượng representation để không kích hoạt nhầm `REQ-005` (> 1 mục) thay vì `REQ-006` (non-`file://`). | Chuyển `PLAN.md`: tại adapter kéo thả (`WinNestInterface`/`WinNestApp`), đếm theo số lượng `NSItemProvider` (item) cho `REQ-005`, trích xuất representation `public.file-url` cho từng item với timeout trích xuất ngắn rồi đẩy mảng `[String]` thuần sang `DragDropImportFlowController`. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/lint-drag-drop-import.md` — kết quả `/sdd-lint --feature=drag-drop-import` cho `.sdd/features/drag-drop-import/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả lint **PASS** (0 lỗi, 3 cảnh báo nhỏ W-01..W-03 chuyển sang `PLAN.md`) bằng `/sdd-review --target=.sdd/reviews/lint-drag-drop-import.md --status=APPROVED ...`, sau đó Người 3 (`hyy04`) duyệt khoá `.sdd/features/drag-drop-import/SPEC.md` v1.0.0 thành `APPROVED & LOCKED` bằng `/sdd-review --feature=drag-drop-import --artifact=spec --status=APPROVED ...`.
- Evidence: Kiểm tra read-only toàn bộ 237 dòng của `.sdd/features/drag-drop-import/SPEC.md` v1.0.0 đối chiếu `.claude/skills/sdd-lint/SKILL.md`, `.sdd/features/drag-drop-import/CONTEXT.md` v0.1.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `.sdd/features/wapp-file-association/SPEC.md` v1.0.0 (`APPROVED & LOCKED`) và `.sdd/features/wine-run-exe/SPEC.md` v0.2.1.
- Risks and assumptions: Lint được thực hiện bởi Agent phân tích tĩnh (chưa có linter EARS tự động trong CI). W-01..W-03 là các chi tiết gia cố kỹ thuật thuộc `PLAN.md`, không làm thay đổi hành vi đã nêu trong `SPEC.md`.
- Alternatives considered: Sửa trực tiếp `SPEC.md` để đưa chi tiết `opendir`/`readdir`, `NSOpenPanel`, `NSItemProvider` vào Spec — không phù hợp vì `SPEC.md` cần giữ ở mức nghiệp vụ technology-neutral và không có lỗi EARS/metadata/coverage.
- Required human decision: (1) Chấp nhận kết quả lint **PASS** và disposition chuyển W-01..W-03 sang `PLAN.md` qua `/sdd-review --target=.sdd/reviews/lint-drag-drop-import.md`; (2) Duyệt khoá `.sdd/features/drag-drop-import/SPEC.md` qua `/sdd-review --feature=drag-drop-import --artifact=spec`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua lint PASS (0 ERROR, 3 WARNING) cho drag-drop-import; chuyen W-01 (WappPathNormalizer + ranh gioi dau / tranh chan nham thu muc anh em), W-02 (ImportPickerPort thuan du lieu, opendir/readdir short-circuit, maxInFlightBackgroundValidations=2) va W-03 (dem theo NSItemProvider cho REQ-005) sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-06T23:23:25+07:00
- Follow-up: /sdd-review --feature=drag-drop-import --artifact=spec ...
