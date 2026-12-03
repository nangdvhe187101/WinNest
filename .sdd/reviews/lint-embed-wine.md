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

## AI Agent Recommendation
- Status: PENDING HUMAN REVIEW
- Scope: lint lượt 2 của `.sdd/features/embed-wine/SPEC.md` v1.0.0 DRAFT
- Recommendation: Lint đạt. SPEC đủ điều kiện để Human review; W-09 được chấp nhận là hoãn đến V5.
- Evidence: Đọc lại REQ-001 đến REQ-022, mục 4 đến 9 và Acceptance Criteria; đối chiếu 5 mẫu EARS và danh sách cụm từ mơ hồ của `/sdd-lint`.
- Risks and assumptions: Lint do Agent phân tích, không có công cụ tự động. PLAN vẫn bị chặn đến khi V1, V4, V5 được kiểm chứng và Architecture Profile được duyệt.
- Alternatives considered: Chốt danh sách tín hiệu giới hạn tần suất ngay. Không chọn vì chưa có dữ liệu thật từ GitHub Releases.
- Required human decision: Chấp nhận kết quả lint và disposition của W-09.

## Human Final Review
- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
