# CONTEXT — pe-dll-imports

# Version: 0.1.0 (DRAFT)

# Status: PENDING HUMAN REVIEW

# Feature: pe-dll-imports (B2 — Lấy danh sách DLL import)

# Ngày tạo: 2026-12-10

---

## Intent Packet

- WHAT: Từ một file PE đã qua kiểm tra cấu trúc bắt buộc, WinNest lấy được danh sách DLL mà file đó import, bằng cách đọc Import Directory Table (và Delay Import) và chuyển địa chỉ ảo tương đối (RVA) sang vị trí trong file. Kết quả là dữ kiện đọc trực tiếp, dùng chung cho mọi phần của WinNest cần danh sách DLL (B1 `pe-header-analysis`, D4 `package-creator`, B7 đoán thư viện sau này).
- WHY: Nhiều chức năng cần biết file `.exe` phụ thuộc DLL nào. Nếu mỗi chức năng tự đọc bảng import thì code trùng lặp và dễ cho kết quả khác nhau trên cùng một file. Human chọn làm B2 thành thành phần dùng chung (quyết định 2026-12-10).
- Definition of Done:
  - Với file PE hợp lệ có Import Table, WinNest trả về danh sách DLL theo đúng thứ tự trong bảng; mỗi DLL có tên, nguồn (Import hoặc Delay Import), số hàm import và có import theo ordinal hay không.
  - Mọi RVA được chuyển sang vị trí trong file theo quy tắc SPEC định nghĩa; RVA không chuyển được thì phần phụ thuộc là “chưa đủ dữ liệu”, không đoán.
  - File không có Import Table (RVA và size bằng 0, hoặc chỉ số ngoài `NumberOfRvaAndSizes`) cho kết quả “không có”, không phải lỗi.
  - Lỗi ở một DLL riêng lẻ không làm mất các DLL đọc được; vượt giới hạn đọc thì giữ phần trong giới hạn và đánh dấu “chưa đủ dữ liệu — vượt giới hạn đọc”.
  - Hành vi khớp `pe-header-analysis` SPEC v0.2.0 (REQ-007 F4/F5, REQ-008, REQ-016, REQ-017, NFR-03, NFR-04) để B1 dùng B2 mà không phải đổi SPEC của B1.
  - Chỉ đọc tĩnh, không thực thi file, không nạp DLL, không gửi dữ liệu ra ngoài máy.
- Boundaries (bao gồm):
  - Đầu vào: file PE mà phần cấu trúc cốt lõi (DOS header, PE signature, COFF header, Optional Header, section table) đã được đọc và đạt kiểm tra bắt buộc. B2 dùng lại section table và Data Directory đã đọc, không tự làm lại các kiểm tra S1–S5 của B1 (assumption Q3).
  - Data Directory 1 (Import Table) và 13 (Delay Import), PE32 và PE32+.
  - Chuyển RVA sang vị trí trong file qua section table.
  - Đọc tên DLL, đếm số hàm import, nhận biết import theo ordinal; báo dữ kiện `api-ms-win-*`, `ext-ms-*`, forwarder chain như đọc được, không suy luận.
- Exclusions:
  - Không suy luận tương thích, không đánh giá DLL có sẵn trong Wine hay không (thuộc B1 và B7).
  - Không có giao diện riêng, không lưu dữ liệu, không ghi History: bên gọi tự hiển thị hoặc lưu.
  - Không đọc Bound Import, Export Table, Resource, IAT lúc chạy, không phân giải API set hoặc forwarder sang DLL thật.
  - Không tìm DLL trên đĩa, không quét thư mục ứng dụng.
  - Không phát hiện malware.
- Decision owner: Bùi Ngọc Trường Giang (Human, chủ feature).

## Bối cảnh dự án và quyết định đã nêu

- `pe-header-analysis` (B1) SPEC v0.2.0 APPROVED & LOCKED đã định nghĩa F4, F5 và các quy tắc lỗi, giới hạn; PLAN v0.1.0 đặt việc này ở `ImportReader` (T003); PR #22 chưa merge. Nhánh `feature/pe-dll-imports` tạo từ `feature/pe-header-analysis`.
- `package-creator` (D4) CONTEXT dòng 46 liệt kê “DLL import” trong nhóm B1–B8 chưa có SDD; D4 chỉ tiêu thụ kết quả nhóm B qua ranh giới trừu tượng.
- Human chốt (2026-12-10): B2 là thành phần dùng chung, sở hữu việc đọc Import Directory Table và chuyển RVA; B1 và các feature khác gọi B2. Việc sửa PLAN, TASKS của `pe-header-analysis` để T003 dùng B2 đi qua `/sdd-update` của feature đó sau khi SPEC B2 được duyệt.
- Stack: Swift 6, macOS, Clean Architecture 6 target SPM (`.sdd/architecture-profile.md` v2.0.0 APPROVED). Context không chọn binding.
- Governance: `Project Ownership: team`, `Agent Execution: direct`.

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Import Directory Table | Bảng các mục mô tả, mỗi mục ứng với một DLL file cần; Data Directory 1 trỏ tới bảng này. Kết thúc bằng một mục toàn số 0. |
| Delay Import | Bảng DLL được nạp khi cần lần đầu; Data Directory 13. Cùng ý nghĩa “phụ thuộc DLL” nhưng cấu trúc mục khác Import. |
| RVA | Địa chỉ ảo tương đối: vị trí khi file đã nạp vào bộ nhớ, tính từ địa chỉ gốc của ảnh. Không phải vị trí trong file. |
| Vị trí trong file (file offset) | Số byte tính từ đầu file. Có được bằng cách tìm section chứa RVA rồi đổi theo địa chỉ ảo và vị trí dữ liệu thô của section đó. |
| Section table | Bảng các section của file PE (đã đọc ở B1, kiểm tra S5); mỗi section có địa chỉ ảo, kích thước ảo, vị trí và kích thước dữ liệu thô. |
| Import theo ordinal | Hàm được import bằng số thứ tự thay vì tên. |
| DLL Import Entry | Một dòng kết quả: tên DLL, nguồn (Import/Delay), số hàm, có ordinal, trạng thái đọc (đọc được / “chưa đủ dữ liệu” kèm lý do). |
| “chưa đủ dữ liệu” | Không đọc hoặc không xác thực được phần đó; không có nghĩa DLL không tồn tại. |

## Entity / trạng thái

- DLL Import List: kết quả cho một file gồm trạng thái từng nguồn (có / “không có” / “chưa đủ dữ liệu”), danh sách DLL Import Entry, và lý do khi dừng sớm (vượt giới hạn).
- Trạng thái mỗi nguồn: “có” (đọc được ít nhất một phần), “không có” (Data Directory rỗng hoặc không tồn tại), “chưa đủ dữ liệu” (bảng trỏ ra ngoài file, không ánh xạ được, tràn số).

## Stakeholder và decision maker

- Người dùng WinNest: thấy danh sách DLL gián tiếp qua B1 (màn hình phân tích) và D4 (màn hình tạo gói).
- Chủ các feature tiêu thụ: B1 (Bùi Ngọc Trường Giang), D4 (hyy04), B7 (chưa có chủ).
- Tech Lead nang: duyệt Architecture Profile và vị trí component dùng chung.
- Decision maker: Bùi Ngọc Trường Giang.

## Ràng buộc và rủi ro

- File là input không đáng tin: RVA, size, số mục có thể bị đặt để gây tràn số, đọc ngoài file hoặc lặp vô hạn. Dùng giới hạn của B1 NFR-03 (≤ 4.096 descriptor gộp Import và Delay, ≤ 65.536 hàm, tên DLL ≤ 256 byte) và quy tắc số nguyên 64-bit có kiểm tra tràn của NFR-04.
- Không tải toàn bộ file vào bộ nhớ (B1 NFR-04).
- Không được làm lệch hành vi đã khóa trong SPEC B1; nếu B2 cần khác thì phải `/sdd-update` SPEC B1 do chủ feature quyết.
- Phụ thuộc giao hàng: code chờ `embed-wine`/T001 (`Package.swift`) và profile duyệt lại, như B1.
- Ranh giới với D4: D4 đang dùng port trừu tượng kèm stub; khi B2 có SPEC, chủ D4 quyết định có nối vào qua `/sdd-sync`.

## Open questions và disposition

| # | Câu hỏi | Disposition |
| --- | --- | --- |
| Q1 | Mỗi DLL trả về những gì: chỉ tên, hay thêm số hàm, cờ ordinal, danh sách tên hàm? | APPROVED ASSUMPTION (chờ Human xác nhận khi duyệt): tên, nguồn, số hàm, có ordinal — đúng F4/F5 của B1. Danh sách tên hàm DEFERRED: B1 không lưu (A-1) và chưa feature nào yêu cầu. |
| Q2 | Có gồm Delay Import không? | APPROVED ASSUMPTION: có (B1 F5 cần). |
| Q3 | B2 tự đọc DOS/PE header và section table hay nhận từ B1? | APPROVED ASSUMPTION: nhận cấu trúc cốt lõi đã đạt S1–S5 (section table, Data Directory, PE32/PE32+); B2 không lặp lại kiểm tra cấu trúc. Ảnh hưởng nếu sai: B2 phải chứa bộ kiểm tra riêng, trùng với B1. |
| Q4 | Quy tắc chuyển RVA sang vị trí trong file: RVA thuộc vùng header, RVA trong phần kích thước ảo nhưng vượt dữ liệu thô, section chồng nhau? | DEFERRED tới SPEC (không chặn Context). SPEC phải chốt từng trường hợp; nguyên tắc: không đọc được chắc chắn thì “chưa đủ dữ liệu”. |
| Q5 | Giới hạn đọc và cách xử lý lỗi có giữ đúng B1 không? | RESOLVED: giữ đúng REQ-016, REQ-017, NFR-03, NFR-04 của B1. |
| Q6 | Thứ tự danh sách và DLL trùng tên (xuất hiện nhiều lần, khác hoa thường)? | APPROVED ASSUMPTION: giữ thứ tự trong bảng, Import trước Delay; không gộp DLL trùng tên (báo như đọc được). SPEC chốt. |
| Q7 | Có làm code cho feature này không, hay chỉ tài liệu như B1? | DEFERRED: Human quyết khi duyệt TASKS; không ảnh hưởng nội dung Context. |
| Q8 | Đổi PLAN/TASKS của B1 để dùng B2 lúc nào? | RESOLVED: sau khi SPEC B2 được duyệt, qua `/sdd-update --feature=pe-header-analysis --artifact=plan` rồi `tasks`; SPEC B1 không đổi. |

Không còn câu hỏi BLOCKING.

## Methodology Profile

- Depth: DETAILED
- Rationale: Đọc file không đáng tin, có tính toán địa chỉ dễ tràn số; là thành phần dùng chung nên sai một chỗ ảnh hưởng nhiều feature. Không đụng tiền, dữ liệu người dùng hay hành động không hoàn tác nên chưa cần FORMAL.
- Risk posture: elevated
- High-risk review route: Human Final Review qua `/sdd-review`; mọi khác biệt so với SPEC B1 cần chủ B1 quyết.
- Unresolved-decision owner: Bùi Ngọc Trường Giang.

## Describe-back record

- WHAT understood: Một thành phần dùng chung, nhận file PE đã đạt kiểm tra cấu trúc, đọc Import Table và Delay Import, đổi RVA sang vị trí trong file qua section table, trả danh sách DLL (tên, nguồn, số hàm, cờ ordinal, trạng thái đọc).
- WHY understood: Tránh mỗi feature tự đọc bảng import và cho kết quả lệch nhau; B1, D4, B7 dùng chung một kết quả.
- Definition of Done understood: Đúng thứ tự; “không có” khác “chưa đủ dữ liệu”; lỗi một DLL không làm mất DLL khác; vượt giới hạn giữ phần đã đọc; khớp hành vi đã khóa của B1; chỉ đọc tĩnh, offline.
- Boundaries and exclusions understood: Chỉ DD 1 và DD 13, PE32/PE32+; không suy luận tương thích, không UI, không lưu, không Bound Import/Export/Resource, không phân giải API set/forwarder, không tìm DLL trên đĩa.
- Assumptions and unknowns: Q1, Q2, Q3, Q6 là assumption chờ Human xác nhận; Q4 và Q7 deferred. Tác động lớn nhất là Q3 (B2 phụ thuộc phần đọc cấu trúc của B1).
- Material questions and disposition: Xem bảng; không còn BLOCKING.
- Consistency check: Khớp B1 SPEC v0.2.0 (F4/F5, REQ-008, REQ-016, REQ-017, NFR-03, NFR-04, A-1); khớp D4 CONTEXT (nhóm B qua ranh giới trừu tượng); không thêm binding ngoài Architecture Profile v2.0.0.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/pe-dll-imports/CONTEXT.md` v0.1.0 — B2 thành phần dùng chung lấy danh sách DLL import.
- Recommendation: Duyệt Context, xác nhận assumption Q1, Q2, Q3, Q6; sau đó `/sdd-spec --feature=pe-dll-imports` để chốt quy tắc RVA (Q4).
- Evidence: Quyết định Human 2026-12-10 (B2 dùng chung, nhánh từ `feature/pe-header-analysis`); `pe-header-analysis` SPEC v0.2.0 REQ-007, REQ-008, REQ-016, REQ-017, NFR-03, NFR-04, A-1; PLAN v0.1.0 `ImportReader`; `package-creator` CONTEXT dòng 46; Architecture Profile v2.0.0.
- Risks and assumptions: Q3 gắn B2 với phần đọc cấu trúc của B1; PR #22 chưa merge nên PR của B2 sẽ kèm commit B1; B1 PLAN/TASKS phải sửa sau.
- Alternatives considered: B2 dùng lại code B1 (Human không chọn); hai bản độc lập (Human không chọn); B2 tự đọc toàn bộ header (không đề xuất vì trùng S1–S5).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED`; xác nhận Q1, Q2, Q3, Q6.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt CONTEXT v0.1.0; đồng ý assumption Q1 (tên, nguồn, số hàm, cờ ordinal; chưa lấy tên hàm), Q2 (có Delay Import), Q3 (nhận cấu trúc đã kiểm tra từ B1), Q6 (giữ thứ tự, không gộp DLL trùng) sau khi được giải thích
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-11T08:27:37+07:00
- Follow-up: /sdd-spec --feature=pe-dll-imports
