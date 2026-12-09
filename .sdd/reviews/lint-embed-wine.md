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

## Lượt 5 — SPEC v1.2.0 sau `/sdd-update --bump=minor` (2026-12-05)

- Target: `.sdd/features/embed-wine/SPEC.md` v1.2.0 (DRAFT)
- Kết quả: **PASS về EARS và metadata** (0 lỗi); 4 điểm cần Human quyết trước khi duyệt.
- Metadata: SemVer `1.2.0`; `Status: DRAFT`; REQ-001 đến REQ-025 duy nhất, liên tục; AC-01 đến AC-39 liên tục; mọi REQ có ít nhất một AC; một khối Human Final Review `PENDING`.
- Phạm vi kiểm tra: phần thay đổi và chỗ liên quan; mẫu mở đầu EARS và danh sách từ mơ hồ được rà bằng script trên toàn mục 3.

### Chỗ chỉ là câu chữ, đã sửa

| ID | Vị trí | Vấn đề | Đã sửa |
| :--- | :--- | :--- | :--- |
| F-01 | REQ-025, AC-38 | "ghi và hiện nội dung log nguyên văn" chỏi với việc mask secret ở mục 5 | Đổi thành không che hay sửa tên Wine; việc che secret giữ nguyên |
| F-02 | REQ-025 | "khi cần nhắc tới Wine runtime" là điều kiện mơ hồ | Gắn vào các chỗ đã liệt kê trong cùng requirement |
| F-03 | Changelog v1.1.0 | Còn ghi "DRAFT, chờ review" dù đã được duyệt | Ghi APPROVED & LOCKED kèm thời điểm |

### Cần Human quyết định

| ID | Vị trí | Vấn đề | Đề xuất |
| :--- | :--- | :--- | :--- |
| L5-01 | REQ-014 và REQ-025 | REQ-014 hiện tên thư viện thiếu. CONTEXT nêu Mono, Gecko, tên chính thức có chữ "Wine". Danh sách ghim hiện tại (bắt buộc rỗng, phụ `libcups`) chưa gây xung đột | REQ-025 thắng: tên hiển thị trong danh mục ghim không chứa "Wine"; thêm một câu vào REQ-025 |
| L5-02 | REQ-014, REQ-025 | Trang hướng dẫn cài từ nguồn chính thức là trang ngoài, có thể nhắc tên Wine | Ghi Out of Scope: nội dung trang bên ngoài không thuộc REQ-025; chữ và nhãn liên kết trong WinNest vẫn thuộc |
| L5-03 | REQ-017, AC-39 | Agent giữ "mô tả sự cố" bên cạnh câu D2a, và thêm AC-39 cho nhánh lỗi (ngoài AC-38 đã thống nhất) | Giữ cả hai |
| L5-04 | Toàn file | `.sdd/constraints/global.md` giới hạn `SPEC.md` 300 dòng; bản v1.1.0 đã 377 dòng, bản này 411 dòng | Chấp nhận ngoại lệ cho lượt này, tách gọn bằng một lượt riêng chỉ sửa trình bày |

### Cảnh báo còn mở từ trước

Không có cảnh báo mới ngoài bảng trên. W-09 và W-13 đến W-16 đã được PLAN v1.0.0 xử lý.

## Lượt 6 — SPEC v1.2.0 sau quyết định L5-01 đến L5-04 (2026-12-05)

- Target: `.sdd/features/embed-wine/SPEC.md` v1.2.0 (DRAFT)
- Kết quả: **PASS** (0 lỗi; không còn điểm chờ Human trước khi duyệt)
- Metadata: SemVer `1.2.0`; `Status: DRAFT`; REQ-001 đến REQ-025 và AC-01 đến AC-39 liên tục; mọi REQ có AC; một khối Human Final Review `PENDING`; 413 dòng.

| ID | Quyết định của Human (2026-12-05) | Xử lý |
| :--- | :--- | :--- |
| L5-01 | Đồng ý đề xuất | Thêm một câu vào REQ-025 |
| L5-02 | Đồng ý đề xuất | Thêm một dòng vào Out of Scope |
| L5-03 | Giữ cả "mô tả sự cố" và AC-39 | Không đổi SPEC |
| L5-04 | Chấp nhận ngoại lệ độ dài lần này | Ghi việc tách gọn vào `.sdd/reviews/embed-wine-pending-changes.md` mục 9 |

### Ghi cho PLAN

- Câu mới của REQ-025 được AC-38 bao ở màn hình thư viện, nhưng danh mục ghim hiện tại chưa có thư viện nào tên chứa "Wine". Test cần dùng danh mục giả có thư viện như vậy.

## Lượt 7 — SPEC v1.2.1 sau `/sdd-update --bump=patch` (2026-12-05)

- Target: `.sdd/features/embed-wine/SPEC.md` v1.2.1 (DRAFT)
- Kết quả: **PASS** (0 lỗi)
- Metadata: SemVer `1.2.1`; `Status: DRAFT`; REQ-001 đến REQ-025, AC-01 đến AC-40, NFR-01 đến NFR-08 duy nhất và liên tục; mọi REQ có AC; một khối Human Final Review `PENDING`; 436 dòng.
- Phạm vi kiểm tra: REQ-018, NFR-06, NFR-08, mục 5, Error Handling, AC-15, AC-19, AC-40, Giới hạn đã biết và chỗ liên quan tới log; mẫu mở đầu EARS và từ mơ hồ được rà bằng script.
- EARS: REQ-018 có `WHEN`, nhánh `IF ... THEN` cho lỗi tạo file hoặc ghi phần đầu, và câu `WHILE ... IF ... THEN` cho dung lượng.

| ID | Mức | Vấn đề | Disposition |
| :--- | :--- | :--- | :--- |
| F-04 | Câu chữ, đã sửa | Dòng NFR-07 bị tách khỏi bảng NFR bởi một dòng trống | Gộp vào bảng |
| W-17 | Ghi nhận | AC-40 chỉ thử được qua phần theo dõi phiên của `wine-run-exe` | PLAN, TASKS đưa vào điều kiện hoàn tất `embed-wine` |
| W-18 | Ghi nhận | `SPEC.md` dài hơn giới hạn 300 dòng; ngoại lệ L5-04 được chấp nhận cho v1.2.0 | Human xác nhận lại khi duyệt v1.2.1 |

## Lượt 8 — SPEC v1.2.2 sau Q14 phương án B (2026-12-05)

- Target: `.sdd/features/embed-wine/SPEC.md` v1.2.2 (DRAFT)
- Kết quả: **PASS** (0 lỗi)
- Metadata: SemVer `1.2.2`; `Status: DRAFT`; REQ-001 đến REQ-025, AC-01 đến AC-40, NFR-01 đến NFR-08 duy nhất và liên tục; mọi REQ có AC; một khối Human Final Review `PENDING`; 444 dòng.
- Phạm vi kiểm tra: câu `WHILE` của REQ-018, NFR-08, dòng Error Handling, AC-40, Giới hạn đã biết; mẫu mở đầu EARS và từ mơ hồ rà bằng script.

| ID | Mức | Vấn đề | Disposition |
| :--- | :--- | :--- | :--- |
| F-05 | Câu chữ, đã sửa | Changelog v1.2.1 còn ghi "DRAFT, chờ review" dù đã được duyệt | Ghi APPROVED & LOCKED kèm thời điểm |
| W-18 | Ghi nhận | `SPEC.md` dài hơn giới hạn 300 dòng | Human xác nhận ngoại lệ khi duyệt v1.2.2 |

## AI Agent Recommendation
- Status: PENDING HUMAN REVIEW
- Scope: lint `.sdd/features/embed-wine/SPEC.md`: lượt 2 (v1.0.0), lượt 3 và lượt 4 (v1.1.0), lượt 5 và 6 (v1.2.0), lượt 7 (v1.2.1), lượt 8 (v1.2.2)
- Recommendation: Lượt 8 đạt; SPEC v1.2.2 sẵn sàng để Human review.
- Evidence: Đọc diff v1.2.0; script kiểm đánh số REQ/AC, REQ thiếu AC, từ mở đầu mẫu EARS, từ mơ hồ; `wc -l`; `.sdd/constraints/global.md`.
- Risks and assumptions: Phần phân tích ngữ nghĩa do Agent làm; script chỉ kiểm hình thức. REQ-025 chưa kiểm trên app thật.
- Alternatives considered: Agent tự quyết L5-01, L5-02 trong SPEC; không chọn vì thay đổi phạm vi của REQ-025.
- Required human decision: Chấp nhận kết quả lint.

## Human Final Review
- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
