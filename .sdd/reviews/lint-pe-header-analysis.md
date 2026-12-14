# Lint Report — pe-header-analysis

- Target: `.sdd/features/pe-header-analysis/SPEC.md` v0.1.0 (`Status: DRAFT`)
- Ngày lint: 2026-12-08
- Công cụ: `/sdd-lint --feature=pe-header-analysis` (read-only, không sửa SPEC)
- Kết quả lần 1: **PASS có warning** — 0 error, 12 warning (3 gap hành vi cần Human disposition, 9 chỉnh câu chữ/trace)
- Kết quả lần 2 (sau disposition, mục 6): **PASS** — 0 error, 0 warning mở

---

## 1. Metadata và REQ

| Kiểm tra | Kết quả |
| :--- | :--- |
| Header `Version` SemVer hợp lệ | PASS (`0.1.0`) |
| Header `Status` | PASS (`DRAFT`) |
| `REQ-XXX` duy nhất, liên tục | PASS (REQ-001 đến REQ-042, không trùng, không thiếu) |
| `AC-XX` duy nhất, liên tục | PASS (AC-01 đến AC-37) |
| Mọi FR có `SHALL` và thuộc mẫu EARS | PASS (42/42) |
| NFR có giá trị đo được | PASS có warning (W-08) |
| Mỗi happy path `WHEN` có `IF … THEN` tương ứng | PASS có warning (W-01 đến W-03) |

## 2. Gap hành vi (cần Human disposition — sửa sẽ đổi behavior)

| ID | Dòng | Vấn đề | Đề xuất EARS (chờ Human quyết) |
| :--- | :--- | :--- | :--- |
| W-01 | REQ-022 (176), REQ-026 (196) | File đọc được lúc phân tích header nhưng lỗi đọc giữa lúc tính SHA-256: REQ-022 ghi SHA-256 “chưa biết” và không bật “Thử chạy”, nhưng không nói kết quả hợp lệ đó có hiện bước liên kết và được lưu History với SHA-256 “chưa biết” không. Context Q16 chỉ cho phép “chưa biết” trong result lỗi PE không hợp lệ. | Phương án (a): `IF việc đọc lỗi giữa lúc tính SHA-256, THEN WinNest SHALL chuyển phiên sang trạng thái “Không phân tích được” và xử lý theo REQ-002.` Phương án (b): cho liên kết và lưu result với SHA-256 “chưa biết”. Agent đề xuất (a), khớp O-3. |
| W-02 | REQ-024 (186) | Không có `IF` cho trường hợp tạo Application ID mới thất bại, hoặc tạo được Application nhưng lưu result đầu tiên thất bại (để lại ứng dụng rỗng). | `IF tạo Application mới hoặc lưu result đầu tiên của nó thất bại, THEN WinNest SHALL xử lý theo REQ-027 và SHALL không để lại Application mới không có result nào.` |
| W-03 | REQ-041 (279) | Không có `IF` cho trường hợp ghi dòng log audit xóa thất bại: thao tác xóa vẫn tiếp tục hay bị hủy. (`embed-wine` chọn “ghi log thất bại → tiếp tục, cảnh báo”.) | `IF ghi log thao tác xóa thất bại, THEN WinNest SHALL vẫn hoàn tất thao tác xóa và SHALL hiển thị cảnh báo không ghi được log.` (theo tiền lệ `embed-wine`) |

## 3. Warning câu chữ và EARS (không đổi behavior)

| ID | Dòng | Vấn đề | Đề xuất |
| :--- | :--- | :--- | :--- |
| W-04 | REQ-023 (182) | `IF File Path hiện tại khớp…` dùng mẫu Unwanted cho điều kiện bình thường (gợi ý ứng dụng), không phải lỗi. | Đổi thành `WHEN File Path hiện tại khớp File Path đã lưu…, WinNest SHALL chọn sẵn…`. |
| W-05 | REQ-023 (182) | “phiên phân tích hoàn tất” chưa định nghĩa có gồm SHA-256 xong hay không. | Thêm: “hoàn tất = S1–S5 đã đánh giá, Facts/Assessment đã tạo và SHA-256 đã tính xong (REQ-021)”. |
| W-06 | REQ-010 (124) | “không có evidence phù hợp” mơ hồ. | “không có evidence thuộc tiêu chí của mức `cao`, `trung bình` hoặc `thấp`”. |
| W-07 | REQ-033 (224) | “báo lỗi rõ ràng” mơ hồ. | “báo lỗi nêu Analysis History không đọc được và vị trí file”. |
| W-08 | NFR-02 | Không có giá trị số cho tần suất cập nhật tiến trình và thời gian phản hồi khi hủy. | Thêm giá trị tạm (ví dụ: tiến trình cập nhật ít nhất mỗi giây; hủy có hiệu lực trong ≤ 1 giây), đo lại sau. Cần Human chọn giá trị. |
| W-09 | REQ-003, 004, 023, 030, 031, 032, 033, 037, 042 | Một REQ chứa nhiều mẫu EARS (WHEN + IF, WHILE + WHEN). Đọc được và cùng quy ước với `embed-wine` SPEC đã APPROVED, nhưng khó trace từng nhánh. | Giữ nguyên (khuyến nghị), hoặc tách nhánh `IF` thành REQ riêng — tách sẽ đánh số lại REQ. |
| W-10 | REQ-035, 036, 040 | `The WinNest SHALL` thiếu danh từ hệ thống. | `The WinNest app SHALL`, hoặc `WinNest SHALL` như các REQ khác. |
| W-11 | Mục 7 | REQ không có AC tham chiếu trực tiếp: REQ-001, REQ-009, REQ-010, REQ-021, REQ-028, REQ-030, REQ-035. NFR không có AC: NFR-02, NFR-03, NFR-06, NFR-07, NFR-08 (một số được kiểm gián tiếp qua AC-09, AC-31). | Thêm REQ/NFR vào cột tham chiếu của AC hiện có (AC-01, AC-04, AC-09, AC-13, AC-14, AC-31, AC-33) và thêm AC cho REQ-028 (đóng phiên chưa lưu), REQ-030 (xem History), REQ-035 (luồng khác không xóa History), NFR-08 (thông báo lỗi không lộ chi tiết kỹ thuật). |
| W-12 | Mục 9 (446) | “ngắn nhất có thể” mơ hồ (ghi chú PLAN, không phải requirement). | Chấp nhận ở ghi chú PLAN; PLAN ghi cách làm cụ thể. |

## 4. Kiểm tra đã đạt (không có finding)

- Giá trị kỹ thuật: chỉ số Data Directory (Import 1, Delay Import 13, CLR 14), kích thước phần cố định Optional Header (PE32 96 byte, PE32+ 112 byte), `Magic` `0x10B`/`0x20B`, `Machine` `0x14C`/`0x8664` khớp đặc tả PE.
- Biên giới hạn REQ-017 (“hơn 4.096”) khớp NFR-03 (“≤ 4.096”) và AC-09 (4.097).
- Execution Preconditions EP-1 đến EP-5 đều có nguồn phê duyệt; không có điều kiện chặn ngoài A3, A4, C1, Q4, Q15.
- Không có cụm mơ hồ “nhanh chóng”, “linh hoạt”, “nếu cần thiết” trong REQ.

## 5. Residual risk

- W-01 đến W-03 là gap hành vi: để nguyên thì PLAN/implementation phải tự đoán, trái nguyên tắc “Fix the Spec, not the Code”.
- Sửa W-04 đến W-12 chỉ đổi câu chữ/trace, không đổi behavior; vẫn cần Human đồng ý vì SPEC đổi nội dung.

## 6. Disposition của Human và lint lại (2026-12-08)

| Finding | Disposition Human | Đã áp dụng trong SPEC |
| :--- | :--- | :--- |
| W-01 | Chấp nhận phương án (a) | REQ-022: S1–S5 đạt nhưng lỗi tính SHA-256 → “Không phân tích được”, không liên kết, không lưu, không chạy; PE không hợp lệ vẫn theo REQ-029 (Q16); AC-42 |
| W-02 | Chấp nhận, hoàn tác tạo ứng dụng | REQ-024: tạo Application mới và lưu result đầu tiên là một thao tác; lỗi thì hoàn tác, thử lại idempotent; AC-43 |
| W-03 | Chấp nhận | REQ-041: ghi audit log lỗi vẫn xóa, cảnh báo, không báo hoàn tất bình thường; AC-44 |
| W-08 | Chốt giá trị tạm | NFR-02: tiến trình ≥ 1 lần/giây, phản hồi hủy ≤ 1 giây, không đọc tiếp sau hủy, bỏ hash chưa hoàn chỉnh; AC-14 |
| W-04, W-05 | Đồng ý sửa | REQ-023 |
| W-06 | Đồng ý sửa | REQ-010 |
| W-07 | Đồng ý sửa | REQ-033 |
| W-10 | Đồng ý sửa | REQ-035, REQ-036, REQ-040 |
| W-11 | Đồng ý sửa | Thêm tham chiếu ở AC-01, 02, 04, 09, 13, 14, 31, 33; thêm AC-38 đến AC-41 (và AC-42 đến AC-44 cho W-01 đến W-03) |
| W-09, W-12 | Giữ nguyên | Không đổi |

Lint lại sau khi sửa: **PASS** — 42 REQ liên tục, 44 AC liên tục, mọi REQ có `SHALL`, mọi REQ-001 đến REQ-042 và NFR-01 đến NFR-08 có ít nhất một AC tham chiếu, không còn `The WinNest SHALL`, không còn `IF` dùng cho điều kiện bình thường ở REQ-023, không còn cụm mơ hồ trong REQ. 0 error, 0 warning mở.

Ghi chú W-05: Human yêu cầu “phiên hoàn tất chỉ khi cả đọc PE header và tính SHA-256 đều thành công”. Áp dụng nguyên văn cho trạng thái “Đã phân tích”. Với “PE không hợp lệ”, Context Q16 (APPROVED) cho phép SHA-256 “chưa biết” trong result lỗi tối thiểu, nên SPEC giữ Q16: phiên “PE không hợp lệ” hoàn tất khi đã đánh giá S1–S5 và việc tính SHA-256 đã kết thúc. Human xác nhận cách xử lý này ngày 2026-12-08: giữ nguyên Q16, không mở rộng SHA-256 “chưa biết” sang kết quả PE hợp lệ; lỗi đọc khiến không thực hiện được S1–S5 xử lý theo C1/O-3 (REQ-002).

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: Lint `.sdd/features/pe-header-analysis/SPEC.md` v0.1.0 DRAFT — EARS, REQ/AC metadata, unwanted-behavior coverage, trace AC.
- Recommendation: Human đã disposition toàn bộ W-01 đến W-12; Agent đã áp dụng vào SPEC v0.1.0 và lint lại PASS. Ghi chú W-05 đã được Human xác nhận; Human review SPEC bằng `/sdd-review --feature=pe-header-analysis --artifact=spec ...`.
- Evidence: SPEC v0.1.0 dòng 52–288 (REQ), mục 4 (NFR), mục 7 (AC); kiểm tra tự động REQ/AC liên tục và trace REQ→AC; `embed-wine` SPEC v1.1.0 (tiền lệ REQ ghép WHEN + IF, xử lý ghi log thất bại).
- Risks and assumptions: Lint không kiểm tính đúng nghiệp vụ ngoài EARS/trace; giá trị PE được đối chiếu theo đặc tả PE/COFF công khai, chưa có file mẫu chạy thử.
- Alternatives considered: Ghi finding trực tiếp vào SPEC (không chọn vì lint là read-only); tách mọi REQ ghép thành REQ đơn (không khuyến nghị vì phải đánh số lại và trái quy ước `embed-wine`).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED` cho báo cáo lint này.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt báo cáo lint SPEC v0.1.0: disposition W-01 đến W-12 đã áp dụng, lint lần 2 PASS, ghi chú W-05 đã xác nhận
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-08T14:20:13+07:00
- Follow-up: /sdd-plan --feature=pe-header-analysis
