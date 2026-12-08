# SDD Lint — macos-release-packaging

- Target: `.sdd/features/macos-release-packaging/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 240 dòng ≤ 300 dòng theo `.sdd/constraints/global.md` §3)
- Lượt: 1 (2026-12-08)
- Kết quả: **PASS** (0 lỗi, 3 cảnh báo nhỏ chuyển `PLAN.md`/giai đoạn kiểm chứng thật trên macOS, không có lỗi chặn duyệt khoá SPEC)
- Metadata: SemVer `1.0.0` hợp lệ; `Status: DRAFT`; `Depth: DETAILED` & `Risk posture: elevated` khớp `CONTEXT.md` v0.1.0 (`APPROVED`); `Owner: Người 3 (hyy04)`; `REQ-001` đến `REQ-022` duy nhất và liên tục; 4 NFR đo được (`NFR-01`–`NFR-04`); bảng chuyển đủ 7 trạng thái vòng đời có cột vai trò thực hiện (`Drafting`, `Building`, `Signing`, `Packaging`, `VerifyingCleanMachine`, `ReleaseReady`, `Blocked`); 23 Acceptance Criteria (`AC-01`–`AC-12`, `AC-13a`–`AC-13f`, `AC-14`–`AC-18`); đủ 8 thành phần Spec + `Giới hạn đã biết` + `Feature Lock` + `Adversarial Quality Pass` (7 kịch bản) + `Changelog` + `AI Agent Recommendation` + `Human Final Review` (`PENDING`).

---

## 1. Kiểm tra cú pháp EARS, độ phủ Unwanted Behavior & tính nhất quán

| Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| Cú pháp 5 mẫu EARS (`REQ-001`–`REQ-022`) | **PASS** | 22/22 `REQ` dùng đúng khung EARS chuẩn: Ubiquitous (`The ... SHALL`): `REQ-001`, `011`, `012`, `019`; Event-driven (`WHEN`): `REQ-002`, `005`, `008`, `014`, `015`, `017`, `018`; State-driven (`WHILE`): `REQ-022`; Optional (`WHERE`): `REQ-020`; Unwanted (`IF ... THEN`): `REQ-003`, `004`, `006`, `007`, `009`, `010`, `013`, `016`, `021`. |
| Cụm từ mơ hồ & bí mật (`SEC-01`) | **PASS** | Không phát hiện cụm từ mơ hồ trong `REQ-001`–`REQ-022` (`VAGUE_HITS = 0`, `SECRET_HITS = 0`); 4/4 `NFR` có ngưỡng đo cụ thể (`WinNest.app ≤ 100 MiB`, `.dmg ≤ 80 MiB`, 0 tệp/thư mục runtime đối chiếu danh mục `embed-wine`, 0 tệp rác/bí mật/`/Users/<dev>/`, `.sha256` 2 cột chuẩn 64 hex viết thường khớp 100%, 0 chữ "Wine"/logo trên phạm vi quét `REQ-012`, 6/6 kịch bản `G4` `PASS` kèm `com.apple.quarantine` trên cả `.dmg` & `.app`). |
| Độ phủ Unwanted Behavior & tính nhất quán | **PASS** | Mọi happy path (`WHEN`) đều có nhánh lỗi tương ứng: `REQ-002` (`G1`) ↔ `REQ-003`/`004`/`013`; `REQ-005` (`G2`) ↔ `REQ-006`/`007`/`013`; `REQ-008` (`G3`) ↔ `REQ-009`/`010`/`013`; `REQ-014`/`015`/`017` (`G4`) ↔ `REQ-016` (tách lỗi sản phẩm `Blocked` và mất mạng cục bộ cho chạy lại) + `REQ-013`/`021`; `REQ-018` ↔ `REQ-016`/`021`/`022`. |
| Truy vết `REQ` / `NFR` ↔ `AC` | **PASS** | 22/22 `REQ` và 4/4 `NFR` ánh xạ đầy đủ vào 23 `AC` (`AC-01`–`AC-12`, `AC-13a`–`AC-13f`, `AC-14`–`AC-18`), gồm allow-list nội bộ `embed-wine` (`AC-12`), tách riêng từng kịch bản `G4` (`AC-13a`–`AC-13f`), ưu tiên tải trình duyệt + kéo Finder + lan truyền `com.apple.quarantine` + tách lỗi mạng môi trường (`AC-14`), nhánh chỉ sửa hướng dẫn ở `G4` (`AC-18`). |
| Technology-neutrality & đối chiếu governance | **PASS** | 0 lệnh `UNVERIFIED` (`xcodegen`, `xcodebuild`, `codesign`, `hdiutil`/`create-dmg`, `xcrun notarytool`) bị đưa thành ràng buộc cứng trong `REQ-001`–`REQ-022`; khớp `CONTEXT.md` v0.1.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0 (`SEC-01`, `DATA-01`, `ENG-03`), `.sdd/architecture-profile.md` v2.0.0 mục 4 (dừng trước `PLAN`/`TASKS`), `embed-wine` (`W-15`, `T017`, `T018`, `REQ-025`), `wine-run-exe#REQ-011` và `wapp-file-association` (`C4`). |

---

## 2. Lỗi (ERROR)

Không có lỗi.

---

## 3. Cảnh báo (WARNING — không chặn duyệt khoá SPEC, chuyển `PLAN.md` / kiểm chứng thật trên macOS)

| ID | Vị trí | Vấn đề | Đề xuất xử lý / Disposition |
| :--- | :--- | :--- | :--- |
| W-01 | `SPEC.md` Mục 1, `REQ-002`–`REQ-010`, Mục 8 | Toàn bộ công cụ thực thi `G1`–`G3` (`xcodegen`, `xcodebuild`, `codesign`, công cụ tạo `.dmg`, CI `macos-latest`) đang `UNVERIFIED` hoặc chưa có binding trong `.sdd/architecture-profile.md` v2.0.0 và `embed-wine/T001` chưa tạo `project.yml` (đúng mức Spec technology-neutral, `Q6` `DEFERRED`). | Giữ cổng dừng cứng sau Pha 1; chỉ mở `/sdd-plan` và `/sdd-tasks` sau khi `embed-wine/T001` hoàn tất và các công cụ đóng gói được kiểm chứng thật trên macOS và phê duyệt lại trong `.sdd/architecture-profile.md`. |
| W-02 | `SPEC.md` `REQ-011`, `REQ-014`–`REQ-017`, `NFR-01`, Mục 8 | Thao tác vượt Gatekeeper trên macOS 26.x thật và 2 ngưỡng dung lượng ban đầu (`WinNest.app ≤ 100 MiB`, `.dmg ≤ 80 MiB`) chưa có dữ liệu đo/kiểm thực tế trên máy Mac (và nhóm chỉ có 1 máy Mac duy nhất). | Kiểm chứng trực tiếp trên macOS 26.x thật tại `G4`, ghi đầy đủ giới hạn môi trường vào biên bản `G4` và cập nhật ngưỡng/bước qua `/sdd-update` nếu kết quả đo thực tế khác giá trị ban đầu. |
| W-03 | `SPEC.md` `REQ-004`, `REQ-012`, `NFR-02` | Spec đã chốt rành mạch phạm vi quét bề mặt người dùng, allow-list nội bộ `embed-wine` và tiêu chí 0 tệp/thư mục đặc trưng runtime, nhưng chưa cố định danh sách khoá cụ thể trong `Info.plist` hay cơ chế script kiểm tự động (đúng mức Spec). | Chuyển `PLAN.md`: cụ thể hoá bộ kiểm định tự động danh sách khoá hiển thị `Info.plist`, đối chiếu tên tệp bắt buộc từ `Resources/wine-releases.json` (`embed-wine/T015`) và kiểm tự động cấu trúc `.dmg`/`.sha256`. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/lint-macos-release-packaging.md` — kết quả `/sdd-lint --feature=macos-release-packaging` cho `.sdd/features/macos-release-packaging/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả lint **PASS** (0 lỗi, 3 cảnh báo W-01..W-03 giữ disposition chuyển `PLAN.md`/kiểm chứng macOS thật) qua `/sdd-review --target=.sdd/reviews/lint-macos-release-packaging.md --status=APPROVED ...`, sau đó Người 3 (`hyy04`) duyệt khoá `.sdd/features/macos-release-packaging/SPEC.md` v1.0.0 thành `APPROVED & LOCKED` qua `/sdd-review --feature=macos-release-packaging --artifact=spec --status=APPROVED ...` và **dừng trước `/sdd-plan` và `/sdd-tasks`**.
- Evidence: Kiểm tra read-only toàn bộ 240 dòng của `.sdd/features/macos-release-packaging/SPEC.md` v1.0.0 (`22 REQ`, `4 NFR`, `23 AC`, `SECRET_HITS=0`, `VAGUE_HITS=0`, 0 lệnh `UNVERIFIED` trong `REQ-*`) đối chiếu `.claude/skills/sdd-lint/SKILL.md`, `.sdd/features/macos-release-packaging/CONTEXT.md` v0.1.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `embed-wine`, `wine-run-exe` và `wapp-file-association`.
- Risks and assumptions: Lint thực hiện bằng phân tích tĩnh (chưa có linter EARS tự động trong CI). W-01..W-03 là planning blockers / điểm đo kiểm thực tế đã được ghi minh bạch, không có khiếm khuyết EARS hay mâu thuẫn trong `SPEC.md`.
- Alternatives considered: Đưa trực tiếp danh sách khoá `Info.plist` và cờ lệnh `codesign`/`hdiutil` vào `SPEC.md` — không phù hợp vì `SPEC.md` phải giữ 100% technology-neutral và các công cụ đóng gói đang `UNVERIFIED`.
- Required human decision: (1) Chấp nhận kết quả lint **PASS** qua `/sdd-review --target=.sdd/reviews/lint-macos-release-packaging.md`; (2) Duyệt khoá `.sdd/features/macos-release-packaging/SPEC.md` v1.0.0 qua `/sdd-review --feature=macos-release-packaging --artifact=spec`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua sdd-lint PASS (0 ERROR, 3 WARNING W-01..W-03 giu dung planning blockers va do kiem thuc te macOS)
- Reviewer: hyy04
- Reviewed at: 2026-12-08T16:13:06+07:00
- Follow-up: Duyet khoa SPEC.md v1.0.0 thanh APPROVED & LOCKED
