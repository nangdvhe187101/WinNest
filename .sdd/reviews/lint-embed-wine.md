# SDD Lint — embed-wine

- Target: `.sdd/features/embed-wine/SPEC.md` v1.0.0 (DRAFT), bản trong worktree ngày 2026-12-04, chưa commit
- Lượt: 2 (lượt 1 FAIL với 2 lỗi và 9 cảnh báo)
- Kết quả: **PASS** (0 lỗi, 1 cảnh báo còn mở, không chặn việc duyệt)
- Metadata: SemVer `1.0.0` hợp lệ; có `Status: DRAFT`; REQ-001 đến REQ-022 duy nhất và liên tục; 32 acceptance criteria.

## Xử lý các phát hiện của lượt 1

| ID | Xử lý |
| :--- | :--- |
| L-01 | Đã sửa: điều kiện loại trừ REQ-001, REQ-003, REQ-014 được gộp vào trigger `WHEN` của cả hai câu kiểm tra trong REQ-020. |
| L-02 | Đã sửa: REQ-018 đổi thành "WinNest SHALL xoay vòng log…". |
| W-01 | Đã sửa theo quyết định Human: thêm REQ-022 (cài đặt runtime và xử lý cài đặt thất bại), AC-30 đến AC-32. |
| W-02 | Đã sửa theo quyết định Human: REQ-019 để người dùng tự chọn rollback; WinNest đề nghị nhưng không tự làm (AC-29). |
| W-03 | Đã sửa theo quyết định Human: runtime chỉ bị coi là hỏng khi kiểm tra toàn vẹn đầy đủ lỗi; thêm nhánh "kiểm tra nhanh lỗi, toàn vẹn đạt" (AC-28). |
| W-04 | Đã sửa: danh sách file bắt buộc chuyển sang mục 8. |
| W-05 | Đã sửa: REQ-010 thêm hành vi khi hủy, khớp REQ-021. |
| W-06 | Đã sửa theo quyết định Human: dung lượng tải và dung lượng sau giải nén ghim sẵn cùng phiên bản và SHA-256 (REQ-004, REQ-005, Data Model). |
| W-07 | Đã sửa: REQ-006 thêm nhánh địa chỉ tải thiếu hoặc không hợp lệ (AC-27). |
| W-08 | Đã sửa: REQ-013 nêu cụ thể nội dung thông báo. |
| W-09 | Còn mở, xem bên dưới. |

## Cảnh báo còn mở

| ID | Vị trí | Vấn đề | Disposition |
| :--- | :--- | :--- | :--- |
| W-09 | REQ-021 | "dấu hiệu rõ là giới hạn tần suất" mới có ví dụ, chưa có danh sách đóng. | Chờ kiểm chứng V5 trước PLAN; đã ghi ở mục 8 và mục 9. Không chặn duyệt SPEC. |

## Điểm kỹ thuật chuyển cho PLAN (đã ghi ở mục 9 của SPEC)

- Nguồn file cho "cài lại thủ công" ở REQ-020, vì file tải về bị xóa sau khi cài thành công.
- Cài đặt xong nhưng ghi thông tin toàn vẹn thất bại (REQ-022).
- Không lưu được phần đã tải khi hủy hoặc đóng app (REQ-009).
- Tiêu chí "bản cũ dùng được", log nào người dùng xem, dọn phần cài dở, giá trị ghim bị thiếu khi phát hành, thứ tự kiểm tra lúc mở app.

## Ghi chú

- REQ-005 (`WHEN … IF … THEN`) và REQ-007 (`WHILE … IF … THEN`) là dạng EARS phức hợp hợp lệ.
- REQ-004 không có nhánh `IF` vì dữ liệu dung lượng được ghim sẵn; trường hợp bản phát hành thiếu giá trị ghim là lỗi quy trình release, đã ghi ở mục 9.
- Không còn cụm từ mơ hồ trong danh sách kiểm tra.

## Lượt 3 — SPEC v1.1.0 (2026-12-04)

- Target: `.sdd/features/embed-wine/SPEC.md` v1.1.0 (DRAFT), sau `/sdd-update --bump=minor`
- Kết quả: **PASS** (0 lỗi, 3 cảnh báo mới; W-09 vẫn mở như lượt 2)
- Metadata: SemVer `1.1.0` hợp lệ; `Status: DRAFT`; REQ-001 đến REQ-023 duy nhất và liên tục; 34 acceptance criteria; có Changelog và Change Impact Record.
- Phạm vi kiểm tra: phần thay đổi (REQ-001, REQ-023, AC-01, AC-33, AC-34, Error Handling, Feature Lock) và chỗ liên quan tới chúng. Phần không đổi đã đạt ở lượt 2.

### Cảnh báo (WARNING)

| ID | Vị trí | Vấn đề | Đề xuất |
| :--- | :--- | :--- | :--- |
| W-10 | REQ-016, REQ-019 so với REQ-001, REQ-023 | Runtime đang dùng bị hỏng (REQ-016 cho tải lại runtime) hoặc rollback thất bại (REQ-019 cho tải lại bản cũ) trong khi macOS thấp hơn mức bản Wine ghim yêu cầu. Chưa rõ WinNest tải lại bản nào: bản đang ghim thì không chạy được trên máy; bản cũ thì REQ-001 lại chặn mọi luồng cài đặt khi không còn bản dùng được. | Human quyết định: (a) chặn theo REQ-001, không cho tải lại; hoặc (b) cho tải lại đúng bản cũ đã từng cài, với SHA-256 đã ghim của bản đó. Phương án (b) là hành vi mới. |
| W-11 | SPEC mục 9 | Ghi chú "Tiêu chí 'bản cũ dùng được' cho REQ-019" vẫn để PLAN quyết, trong khi REQ-023 đã định nghĩa "còn dùng được". | Làm rõ câu chữ: REQ-019 dùng định nghĩa của REQ-023 và bỏ ghi chú ở mục 9. Không đổi hành vi nếu Human đồng ý REQ-019 dùng cùng định nghĩa. |
| W-12 | REQ-023, đoạn thứ hai | Câu định nghĩa "còn dùng được" không theo mẫu EARS. Đây là định nghĩa chứ không phải requirement, nhưng nằm trong thân REQ. | Chuyển định nghĩa sang mục 5, cạnh định nghĩa "Dữ liệu người dùng", và để REQ-023 tham chiếu tới đó. Chỉ đổi vị trí, không đổi hành vi. |

### Ghi chú

- REQ-001 mới (`IF … và … THEN … SHALL`) và ba vế của REQ-023 đúng mẫu EARS.
- Đoạn "> Phạm vi" dưới REQ-001 là ghi chú giải thích, không phải requirement. Nó không đặt hành vi mới, nên không tính là lỗi.
- Không có cụm từ mơ hồ mới.
- AC-01, AC-33, AC-34 có cách kiểm thử rõ (macOS giả qua port của Usecase).

## Lượt 4 — SPEC v1.1.0 sau quyết định W-10, W-11, W-12 (2026-12-04)

- Target: `.sdd/features/embed-wine/SPEC.md` v1.1.0 (DRAFT)
- Kết quả: **PASS** (0 lỗi; không có điểm chặn việc duyệt; 4 cảnh báo nhỏ đã ghi vào mục 9 của SPEC cho PLAN)
- Metadata: SemVer `1.1.0` (giữ nguyên theo Human); `Status: DRAFT`; REQ-001 đến REQ-024 duy nhất và liên tục; 37 acceptance criteria; Human Final Review `PENDING`.

### Xử lý cảnh báo lượt 3

| ID | Xử lý |
| :--- | :--- |
| W-10 | Đã sửa theo phương án (b) của Human: thêm REQ-024; REQ-001, REQ-016, REQ-019 tham chiếu REQ-024; thêm AC-35 đến AC-37 và 2 dòng Error Handling. |
| W-11 | Đã sửa: REQ-019 dùng định nghĩa "còn dùng được" ở mục 5; bỏ ghi chú tương ứng ở mục 9. |
| W-12 | Đã sửa: định nghĩa "còn dùng được" chuyển sang mục 5; thêm định nghĩa "phiên bản đủ điều kiện tải lại". |

### Kiểm tra phần mới

- REQ-024 có nhánh `WHEN … SHALL` và nhánh lỗi `IF … THEN … SHALL` (không có phiên bản đủ điều kiện, file không còn ở nguồn tải, thiếu SHA-256 ghim).
- Tham chiếu REQ-024 trong REQ-016 và REQ-019 nằm trong vế `THEN` của câu `IF` sẵn có, không tạo câu ngoài mẫu EARS.
- REQ-001 và REQ-024 không mâu thuẫn: REQ-001 chặn mọi luồng trừ tải lại theo REQ-024; nhánh lỗi của REQ-024 dùng cùng thông báo về phiên bản macOS cần có.
- Không có cụm từ mơ hồ mới.

### Cảnh báo nhỏ, ghi cho PLAN (mục 9 của SPEC)

| ID | Vị trí | Vấn đề | Disposition |
| :--- | :--- | :--- | :--- |
| W-13 | REQ-024 | Nhiều phiên bản đủ điều kiện tải lại: chọn phiên bản nào. | Ghi mục 9 cho PLAN |
| W-14 | REQ-024 | "File không còn ở nguồn tải" khác lỗi mạng thế nào. Đề xuất: chỉ khi máy chủ báo không tìm thấy (REQ-012). | Ghi mục 9 cho PLAN |
| W-15 | REQ-024 | Phiên bản cũ thiếu giá trị dung lượng đã ghim. | Ghi mục 9 cho PLAN (lỗi quy trình phát hành) |
| W-16 | REQ-024, mục 5 | Nơi lưu giá trị ghim của các phiên bản đã từng cài để còn khi runtime bị hỏng hoặc bị xóa. | Ghi mục 9 cho PLAN |

W-09 vẫn mở, hoãn tới PLAN theo quyết định Human.

## AI Agent Recommendation
- Status: PENDING HUMAN REVIEW
- Scope: lint `.sdd/features/embed-wine/SPEC.md`: lượt 2 (v1.0.0), lượt 3 và lượt 4 (v1.1.0)
- Recommendation: Lượt 4 đạt, không có lỗi và không có điểm chặn việc duyệt SPEC v1.1.0. W-10, W-11, W-12 đã xử lý theo quyết định Human. W-13 đến W-16 và W-09 để PLAN giải quyết.
- Evidence: Đọc lại REQ-001 đến REQ-022, mục 4 đến 9 và Acceptance Criteria; đối chiếu 5 mẫu EARS và danh sách cụm từ mơ hồ của `/sdd-lint`.
- Risks and assumptions: Lint do Agent phân tích, không có công cụ tự động. PLAN vẫn bị chặn đến khi V1, V4, V5 được kiểm chứng và Architecture Profile được duyệt.
- Alternatives considered: Chốt danh sách tín hiệu giới hạn tần suất ngay. Không chọn vì chưa có dữ liệu thật từ GitHub Releases.
- Required human decision: Chấp nhận kết quả lint và disposition của W-13 đến W-16.

## Human Final Review
- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
