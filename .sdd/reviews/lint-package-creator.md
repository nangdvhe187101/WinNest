# SDD Lint — package-creator

- Target: `.sdd/features/package-creator/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 251 dòng ≤ 300 dòng theo `.sdd/constraints/global.md` §3)
- Lượt: 1 (2026-12-07)
- Kết quả: **PASS** (0 lỗi, 3 cảnh báo nhỏ chuyển `PLAN.md`, không có lỗi chặn duyệt khoá SPEC)
- Metadata: SemVer `1.0.0` hợp lệ; `Status: DRAFT`; `Depth: DETAILED` & `Risk posture: elevated` khớp `CONTEXT.md` v0.1.0 (`APPROVED`); `Owner: Người 3 (hyy04)`; `REQ-001` đến `REQ-025` duy nhất và liên tục; 4 NFR đo được (`NFR-01`–`NFR-04`); bảng chuyển đủ 7 trạng thái vòng đời (`Idle`, `Analyzing`, `Editing`, `Packaging`, `Completed`, `Failed`, `Unavailable`); 19 Acceptance Criteria (`AC-01`–`AC-19`); đủ 8 thành phần Spec + `Feature Lock` + `Adversarial Quality Pass` + `Changelog` + `AI Agent Recommendation` + `Human Final Review` (`PENDING`).

---

## 1. Kiểm tra cú pháp EARS, độ phủ Unwanted Behavior & tính nhất quán

| Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| Cú pháp 5 mẫu EARS (`REQ-001`–`REQ-025`) | **PASS** | 25/25 REQ dùng đúng khung EARS chuẩn: Ubiquitous (`The ... SHALL`): `REQ-006`, `024`, `025`; State-driven (`WHILE`): `REQ-002`, `009`; Event-driven (`WHEN`): `REQ-001`, `005`, `010`, `012`, `013`, `017`, `018`, `020`, `022`; Unwanted (`IF ... THEN`): `REQ-003`, `004`, `007`, `008`, `011`, `014`, `015`, `016`, `019`, `021`, `023`. |
| Cụm từ mơ hồ ("nhanh chóng", "giao diện đẹp", "xử lý linh hoạt", "nếu cần thiết") | **PASS** | Không phát hiện cụm từ mơ hồ; 4/4 NFR có ngưỡng đo cụ thể (`30 giây`, `≤ 200 ms`, `≤ 5 giây`, `≤ 100 ms`, `≤ 5 MiB`, hỗ trợ đường dẫn khoảng trắng và Unicode/tiếng Việt). |
| Độ phủ Unwanted Behavior cho từng Happy Path | **PASS** | `REQ-001` phủ bởi `REQ-003`, `004`; `REQ-005` phủ bởi `REQ-007`, `008`; `REQ-010` phủ bởi `REQ-011`, `023`; `REQ-012` phủ bởi `REQ-013`, `014`, `015`, `016`, `023`; `REQ-017`/`018` phủ bởi `REQ-019`, `020`, `021`; `REQ-022` phủ bởi `REQ-023`. |
| Truy vết `REQ` / `NFR` ↔ `AC` | **PASS** | 25/25 `REQ` và 4/4 `NFR` đều ánh xạ đầy đủ vào `AC-01`–`AC-19`; `AC-12`/`AC-13` tách bạch vị trí lưu cấm, thiếu dung lượng và TOCTOU nguồn/`.exe`; `AC-16`/`AC-17` tách bạch race huỷ-vừa-hoàn-tất (`REQ-020`) với bảo vệ `sessionID` sau 5s (`REQ-021`). |
| Đối chiếu `CONTEXT.md`, `CONSTITUTION.md` v2.1.0, `drag-drop-import` v1.0.0, `wine-run-exe` v0.2.1 | **PASS** | Nhất quán toàn bộ `Q1`–`Q5` đã chốt (`Q6` giữ `DEFERRED` đến `PLAN.md`), 11 assumption Clarification-First + 3 bổ sung + 3 nhóm tinh chỉnh vòng 1; khớp trực tiếp `isBusy`/`activeResolvedPath` với `FolderPackageIntakePort.currentStatus()` của D3; dùng định danh chéo tường minh (`drag-drop-import#REQ-007`/`#REQ-009`, `run-stop-app#REQ-006`, `wine-run-exe#REQ-011`/`#NFR-04`). |

---

## 2. Lỗi (ERROR)

Không có lỗi.

---

## 3. Cảnh báo (WARNING — không chặn duyệt khoá SPEC, đề xuất chuyển `PLAN.md`)

| ID | Vị trí | Vấn đề | Đề xuất xử lý / Disposition |
| :--- | :--- | :--- | :--- |
| W-01 | `SPEC.md` dòng 77, 80 (`REQ-014`, `REQ-015`) | Tệp `.wapp` đích mới chọn chưa tồn tại trên đĩa nên `realpath` trực tiếp lên đường dẫn tệp sẽ thất bại; đồng thời cần quy ước biên khi hệ điều hành không trả dung lượng trống của ổ mạng cho `REQ-015`. | Chuyển `PLAN.md`: chốt trong `PackageDestinationValidator` resolve `realpath` trên **thư mục cha tồn tại gần nhất** của tệp đích rồi ghép lại tên tệp trước khi so sánh ranh giới `/` với thư mục nguồn và vùng WinNest; với `REQ-015`, chỉ chặn sớm khi cả dung lượng nguồn ước lượng từ nhóm `B` lẫn dung lượng trống ổ đích đều đọc được xác định (`availableBytes < estimatedSourceBytes`), trường hợp không đọc được từ ổ mạng thì để `C2` kiểm tra và xử lý lỗi qua `REQ-019`. |
| W-02 | `SPEC.md` dòng 59, 95, 98 (`REQ-008`, `REQ-020`, `REQ-021`) | Spec đã khoá xử lý race huỷ-vừa-hoàn-tất và `sessionID` bảo vệ sau 5 giây, chưa cố định hợp đồng token huỷ nguyên tử bên trong `C2` và giới hạn số tác vụ nền còn treo khi người dùng huỷ/mở phiên mới liên tiếp (đúng mức Spec). | Chuyển `PLAN.md`: chốt `WappPackageBuilderPort` nhận `sessionID` + `PackageBuildCancellationToken` kiểm tra nguyên tử ngay trước bước `rename`/replace tệp đích (trả phân biệt `.completed` vs `.cancelled` để giải quyết chính xác race `REQ-020`); áp dụng giới hạn tác vụ nền đang dở (ví dụ `maxInFlightBackgroundTasks = 2`) tương đồng D3/C4 để chống tích tụ thread khi tác vụ treo quá 5s. |
| W-03 | `SPEC.md` dòng 71, 86 (`REQ-012`, `REQ-017`) | Spec yêu cầu mở hộp thoại lưu gợi ý tên `.wapp` an toàn và ghi tệp tạm + thay thế nguyên tử, chưa quy định cơ chế sheet `NSSavePanel` và quy ước đặt tệp tạm cùng volume (đúng mức Spec). | Chuyển `PLAN.md`: chốt cổng thuần dữ liệu `PackageSaveDestinationPort` (0 AppKit trong Usecase; `WinNestApp` triển khai `NSSavePanel` dùng `beginSheetModal`, tự gắn đuôi `.wapp` nếu thiếu, khoá chủ động bằng `isSavePanelOpen` cho `REQ-023` không dựa vào modal); quy định trong hợp đồng `WappPackageBuilderPort` tệp tạm luôn tạo cùng thư mục/volume với tệp đích (`.<name>.wapp.tmp-<sessionID>`) để thay thế nguyên tử luôn cùng filesystem và dễ dọn khi huỷ/lỗi. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/lint-package-creator.md` — kết quả `/sdd-lint --feature=package-creator` cho `.sdd/features/package-creator/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả lint **PASS** (0 lỗi, 3 cảnh báo nhỏ W-01..W-03 chuyển sang `PLAN.md`) bằng `/sdd-review --target=.sdd/reviews/lint-package-creator.md --status=APPROVED ...`, sau đó Người 3 (`hyy04`) duyệt khoá `.sdd/features/package-creator/SPEC.md` v1.0.0 thành `APPROVED & LOCKED` bằng `/sdd-review --feature=package-creator --artifact=spec --status=APPROVED ...`.
- Evidence: Kiểm tra read-only toàn bộ 251 dòng của `.sdd/features/package-creator/SPEC.md` v1.0.0 đối chiếu `.claude/skills/sdd-lint/SKILL.md`, `.sdd/features/package-creator/CONTEXT.md` v0.1.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `.sdd/features/drag-drop-import/SPEC.md` v1.0.0 (`APPROVED & LOCKED`) và `.sdd/features/wine-run-exe/SPEC.md` v0.2.1.
- Risks and assumptions: Lint được thực hiện bởi Agent phân tích tĩnh (chưa có linter EARS tự động trong CI). W-01..W-03 là các chi tiết gia cố kỹ thuật thuộc `PLAN.md`, không làm thay đổi hành vi đã nêu trong `SPEC.md`.
- Alternatives considered: Sửa trực tiếp `SPEC.md` để đưa chi tiết `NSSavePanel`, `volumeAvailableCapacityForImportantUsage`, `rename` cùng volume vào Spec — không phù hợp vì `SPEC.md` cần giữ ở mức nghiệp vụ technology-neutral và không có lỗi EARS/metadata/coverage.
- Required human decision: (1) Chấp nhận kết quả lint **PASS** và disposition chuyển W-01..W-03 sang `PLAN.md` qua `/sdd-review --target=.sdd/reviews/lint-package-creator.md`; (2) Duyệt khoá `.sdd/features/package-creator/SPEC.md` qua `/sdd-review --feature=package-creator --artifact=spec`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua lint PASS (0 ERROR, 3 WARNING) cho package-creator; chuyen W-01 (resolve realpath tren thu muc cha gan nhat cho tep .wapp moi va kiem dung luong khi ca hai gia tri xac dinh), W-02 (sessionID + PackageBuildCancellationToken kiem nguyen tu truoc rename/replace + maxInFlightBackgroundTasks=2) va W-03 (PackageSaveDestinationPort thuan du lieu + tep tam cung thu muc/volume) sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-07T14:24:04+07:00
- Follow-up: /sdd-review --feature=package-creator --artifact=spec ...
