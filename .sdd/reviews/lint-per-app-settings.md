# SDD Lint — per-app-settings

- Target: `.sdd/features/per-app-settings/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 230 dòng ≤ 300 dòng theo `.sdd/constraints/global.md` §3)
- Lượt: 1 (2026-12-08)
- Kết quả: **PASS** (0 lỗi, 3 cảnh báo nhỏ chuyển `PLAN.md`, không có lỗi chặn duyệt khoá SPEC)
- Metadata: SemVer `1.0.0` hợp lệ; `Status: DRAFT`; `Depth: DETAILED` & `Risk posture: elevated` khớp `CONTEXT.md` v0.1.0 (`APPROVED`); `Owner: Người 3 (hyy04)`; `REQ-001` đến `REQ-022` duy nhất và liên tục; 4 NFR đo được (`NFR-01`–`NFR-04`); bảng chuyển đủ 6 trạng thái vòng đời (`Idle`, `Loading`, `Editing`, `Saving`, `Blocked`, `Failed`); 19 Acceptance Criteria (`AC-01`–`AC-19`); đủ 8 thành phần Spec + `Feature Lock` + `Adversarial Quality Pass` (7 kịch bản) + `Changelog` + `AI Agent Recommendation` + `Human Final Review` (`PENDING`).

---

## 1. Kiểm tra cú pháp EARS, độ phủ Unwanted Behavior & tính nhất quán

| Hạng mục | Kết quả | Evidence |
| :--- | :--- | :--- |
| Cú pháp 5 mẫu EARS (`REQ-001`–`REQ-022`) | **PASS** | 22/22 REQ dùng đúng khung EARS chuẩn: Ubiquitous (`The ... SHALL`): `REQ-001`, `003`, `017`, `020`, `021`, `022`; State-driven (`WHILE`): `REQ-005`, `006`, `007`, `010`, `019`; Optional (`WHERE`): `REQ-018`; Event-driven (`WHEN`): `REQ-002`, `004`, `009`, `011`; Unwanted (`IF ... THEN`): `REQ-008`, `012`, `013`, `014`, `015`, `016`. |
| Cụm từ mơ hồ ("nhanh chóng", "giao diện đẹp", "xử lý linh hoạt", "nếu cần thiết") | **PASS** | Không phát hiện cụm từ mơ hồ (`VAGUE_HITS = 0`, `SECRET_HITS = 0`); 4/4 NFR có ngưỡng đo cụ thể (`tổng 3 giây` nạp, `3 giây` ghi, `≤ 200 ms`, `≤ 100 ms`, `2 MiB`, `200 ứng dụng` ≈ `200–400 KiB`, trần `2 bản sao lưu`, `1.024 grapheme clusters`, `64 đối số`). |
| Độ phủ Unwanted Behavior & tính nhất quán | **PASS** | Đã tách bạch `REQ-014` (phục hồi `< 2` bản sao lưu khớp mẫu tên cố định) và `REQ-015` (đạt trần 2 bản / lỗi sao lưu / lỗi tạo tệp mới → `Blocked`); mọi happy path đều có nhánh lỗi tương ứng (`REQ-001`/`002`→`007`/`008`/`013`/`014`/`015`, `REQ-004`/`005`→chặn đầu vào, `REQ-010`/`011`→`012`/`016`/`019`, `REQ-017`→fallback mặc định không chặn `D2`). |
| Truy vết `REQ` / `NFR` ↔ `AC` | **PASS** | 22/22 `REQ` và 4/4 `NFR` đều ánh xạ đầy đủ vào `AC-01`–`AC-19`, gồm cả `'` giữa từ (`C:\Users\O'Brien\app.cfg`, `AC-04`), đọc nguyên tử + `D6` tách sẵn `argv` cho `D2` (`AC-17`), tách `AC-14`/`AC-15` cho 2 nhánh phục hồi tệp hỏng, khoá JSON chỉ dùng `appId` (`AC-03`, `AC-19`). |
| Đối chiếu `CONTEXT.md`, `CONSTITUTION.md` v2.1.0, `D1`/`D2`/`D5`, `wine-run-exe` | **PASS** | Nhất quán toàn bộ `Q1`–`Q5` đã chốt (`Q6` giữ `DEFERRED` đến `PLAN.md`), 11 assumption Clarification-First + 5 bổ sung + vòng vá ngày 2026-12-08; tuyệt đối không sửa `library.json` (`D1`/`D5`) hay tệp `.exe` (`D2`), giữ 0 "Wine"/logo ở 100% UI và JSON (`wine-run-exe#REQ-011`, `embed-wine#REQ-025`). |

---

## 2. Lỗi (ERROR)

Không có lỗi.

---

## 3. Cảnh báo (WARNING — không chặn duyệt khoá SPEC, đề xuất chuyển `PLAN.md`)

| ID | Vị trí | Vấn đề | Đề xuất xử lý / Disposition |
| :--- | :--- | :--- | :--- |
| W-01 | `SPEC.md` `REQ-011`, `REQ-013`, `REQ-014`, `REQ-015` | Spec khoá tệp cấu hình riêng ≤ 2 MiB, không theo symlink, thay thế tệp nguyên tử và đổi tên bản hỏng theo mẫu tên cố định để đếm trần 2 bản, chưa cố định đường dẫn tệp JSON, mẫu tên sao lưu và cơ chế POSIX cụ thể (đúng mức Spec, `Q6` `DEFERRED`). | Chuyển `PLAN.md`: chốt đường dẫn `Application Support/WinNest/per-app-settings.json`, mẫu sao lưu cố định `per-app-settings.corrupt.<yyyyMMddTHHmmssZ>.json` (thêm hậu tố chống trùng trong cùng giây) cùng thư mục để đếm chính xác trần 2 bản; đọc nguyên tử bằng `open(O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK)` + `fstat` (`S_ISREG` & `st_size ≤ 2 MiB`) + `pread`, và ghi tệp tạm cùng thư mục + `fsync` + `rename` nguyên tử. |
| W-02 | `SPEC.md` `REQ-004` | Spec khoá quy tắc tách `argv` giữ nguyên `\` thường cho đường dẫn Windows, chỉ escape `\"` trong `"`, dấu `'`/`"` chỉ mở chuỗi trích dẫn ở đầu đối số hoặc ngay sau `=`, chưa chốt hết mọi ca biên tokenizer (ví dụ khoảng trắng/tab liên tiếp, chuỗi rỗng `""`, chuỗi đối số kết thúc `\` trước `"` trong `"..."` — đúng mức Spec). | Chuyển `PLAN.md`: chốt finite-state tokenizer tuyến tính `O(n)` trong `LaunchArgumentsPolicy` (`WinNestDomain`) định nghĩa rõ từng ca biên (`--file="a b"`, `"C:\Game\data.cfg"`, `C:\Users\O'Brien\app.cfg`, `\"`, `""`, tab/space liên tiếp) kèm bảng unit test đầy đủ ở `WinNestDomainTests`. |
| W-03 | `SPEC.md` `REQ-001`, `REQ-002`, `REQ-006`–`REQ-008`, `REQ-012`, `REQ-017`, `REQ-019` | Spec yêu cầu đọc-sửa-ghi nguyên tử cô lập, đóng màn hình an toàn lúc `Saving`, đồng bộ trạng thái `D1`/`D2`/`D5` và cung cấp ranh giới đọc nhất quán 1 lần cho `D2` tại `Preparing`, chưa cố định chữ ký protocol và cơ chế tuần tự hoá trong tiến trình (đúng mức Spec, `Q6` `DEFERRED`). | Chuyển `PLAN.md`: chốt 3 port thuần dữ liệu trong `WinNestUsecase` (`PerAppSettingsStorePort`, `PerAppSettingsReadPort`, `PerAppStatusQueryPort` đọc `D1`/`D2`/`D5` không sửa file nguồn đã khoá) cùng `actor`/hàng đợi tuần tự tại `JSONPerAppSettingsStore` bảo đảm mọi thao tác đọc-sửa-ghi trong tiến trình hoàn tất nguyên tử kể cả khi đóng màn hình lúc `Saving`. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/lint-per-app-settings.md` — kết quả `/sdd-lint --feature=per-app-settings` cho `.sdd/features/per-app-settings/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Chấp nhận kết quả lint **PASS** (0 lỗi, 3 cảnh báo nhỏ W-01..W-03 chuyển sang `PLAN.md`) bằng `/sdd-review --target=.sdd/reviews/lint-per-app-settings.md --status=APPROVED ...`, sau đó Người 3 (`hyy04`) duyệt khoá `.sdd/features/per-app-settings/SPEC.md` v1.0.0 thành `APPROVED & LOCKED` bằng `/sdd-review --feature=per-app-settings --artifact=spec --status=APPROVED ...`.
- Evidence: Kiểm tra read-only toàn bộ 230 dòng của `.sdd/features/per-app-settings/SPEC.md` v1.0.0 (`22 REQ`, `4 NFR`, `19 AC`, `SECRET_HITS=0`, `VAGUE_HITS=0`) đối chiếu `.claude/skills/sdd-lint/SKILL.md`, `.sdd/features/per-app-settings/CONTEXT.md` v0.1.0 (`APPROVED`), `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`), `D1`/`D2`/`D5` v1.0.0 và `wine-run-exe` v0.2.1.
- Risks and assumptions: Lint được thực hiện bởi Agent phân tích tĩnh (chưa có linter EARS tự động trong CI). W-01..W-03 là các chi tiết gia cố kỹ thuật thuộc `PLAN.md`, không làm thay đổi hành vi đã nêu trong `SPEC.md`.
- Alternatives considered: Sửa trực tiếp `SPEC.md` để đưa tên tệp JSON cụ thể, `O_NOFOLLOW | O_NONBLOCK` và `actor` Swift vào Spec — không phù hợp vì `SPEC.md` cần giữ technology-neutral và không có lỗi EARS/metadata/coverage.
- Required human decision: (1) Chấp nhận kết quả lint **PASS** và disposition chuyển W-01..W-03 sang `PLAN.md` qua `/sdd-review --target=.sdd/reviews/lint-per-app-settings.md`; (2) Duyệt khoá `.sdd/features/per-app-settings/SPEC.md` qua `/sdd-review --feature=per-app-settings --artifact=spec`.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan ket qua sdd-lint PASS (0 ERROR) va chuyen W-01..W-03 sang PLAN.md
- Reviewer: hyy04
- Reviewed at: 2026-12-08T14:54:52+07:00
- Follow-up: Duyet khoa SPEC.md v1.0.0 thanh APPROVED & LOCKED
