# SPEC — embed-wine

# Version: 1.0.0 (DRAFT)
# Status: DRAFT
# Feature: embed-wine
# Depth: DETAILED
# Risk posture: elevated
# Ngày tạo: 2026-12-04

---

## 1. Context & Goal

WinNest cung cấp môi trường chạy phần mềm Windows trên macOS mà không yêu cầu người dùng tự tải hay cấu hình Wine. Feature này quản lý toàn bộ vòng đời Wine runtime: tải, kiểm chứng, cài đặt, khởi chạy, ghi log và giữ bản cũ để rollback. Wine được dùng như chương trình riêng, không sao chép mã nguồn vào dự án.

---

## 2. Actors & Roles

| Actor | Vai trò |
| :--- | :--- |
| Người dùng cuối | Khởi động WinNest, chạy phần mềm Windows, xem thông báo lỗi; không cần biết kỹ thuật. |
| WinNest | Hệ thống chủ động tải, kiểm chứng, cài đặt và khởi chạy Wine; phát hiện điều kiện môi trường. |
| Gcenx Wine runtime | Chương trình ngoài do WinNest tải và quản lý; không tham gia quyết định. |

---

## 3. Functional Requirements

### REQ-001: Phát hiện macOS thấp hơn mức tối thiểu

IF macOS của máy người dùng thấp hơn phiên bản tối thiểu mà bản Wine đang ghim yêu cầu, THEN WinNest SHALL chặn toàn bộ luồng cài đặt và khởi chạy, hiển thị thông báo nêu rõ phiên bản macOS tối thiểu cần có, và không tiến hành bước nào tiếp theo.

### REQ-002: Cảnh báo macOS chưa được nhóm thử

IF macOS của máy người dùng đạt mức tối thiểu nhưng không nằm trong danh sách phiên bản nhóm đã xác nhận, THEN WinNest SHALL hiển thị cảnh báo nêu rõ phiên bản này chưa được thử và cho người dùng quyết định có tiếp tục không.

### REQ-003: Phát hiện và cài Rosetta 2 trên máy Apple Silicon

WHEN WinNest chạy trên máy chip Apple và Rosetta 2 chưa được cài, WinNest SHALL thử cài Rosetta 2 tự động. IF cài Rosetta 2 thất bại hoặc người dùng từ chối, THEN WinNest SHALL hiển thị hướng dẫn cài thủ công và dừng luồng thiết lập.

### REQ-004: Hiển thị dung lượng trước khi tải

WHEN WinNest chuẩn bị tải Wine runtime lần đầu, WinNest SHALL hiển thị dung lượng file sẽ tải và dung lượng đĩa cần thiết sau cài đặt trước khi bắt đầu tải.

### REQ-005: Kiểm tra dung lượng đĩa

WHEN WinNest chuẩn bị tải Wine runtime, IF dung lượng đĩa trống không đủ cho cả file tải và quá trình giải nén, THEN WinNest SHALL hiển thị thông báo nêu rõ dung lượng cần và dung lượng hiện có, và không bắt đầu tải.

### REQ-006: Tải Wine runtime với tiến trình

WHEN người dùng xác nhận tải Wine runtime, WinNest SHALL tải file từ địa chỉ được cấu hình trong WinNest (không hardcode), hiển thị tiến trình tải theo thời gian thực, và cho phép người dùng hủy bất kỳ lúc nào trong quá trình tải.

### REQ-007: Timeout khi không nhận được dữ liệu

WHILE đang tải, IF WinNest không nhận thêm dữ liệu trong 30 giây liên tiếp, THEN WinNest SHALL tính đây là lỗi kết nối và chuyển sang xử lý lỗi (REQ-010).

### REQ-008: Tải tiếp từ chỗ dở

WHEN WinNest tiếp tục tải sau khi bị gián đoạn, WinNest SHALL thử tải tiếp từ byte đã nhận bằng cơ chế HTTP range request. IF server không gửi ETag hoặc Last-Modified, giá trị ETag/Last-Modified khác với lần tải trước, hoặc server không hỗ trợ tải tiếp, THEN WinNest SHALL xóa phần đã tải và tải lại từ đầu.

### REQ-009: Hủy tải và mở lại

WHEN người dùng hủy tải hoặc đóng WinNest đang tải, WinNest SHALL dừng tải, giữ lại phần đã tải để có thể tiếp tục ở lần mở tiếp theo theo REQ-008.

### REQ-010: Thử lại tự động khi lỗi có thể tự hết

IF tải thất bại do lỗi có thể tự hết (mất kết nối tạm thời, timeout), THEN WinNest SHALL tự động thử lại tối đa 3 lần, chờ lần lượt 5, 10, 20 giây giữa các lần thử, hiển thị đếm ngược và cho người dùng hủy trong thời gian chờ.

### REQ-011: Dừng thử lại tự động và hiện nút thử lại

IF WinNest đã thử lại đủ 3 lần mà vẫn thất bại, THEN WinNest SHALL dừng thử tự động, hiển thị thông báo lỗi mô tả nguyên nhân, và hiển thị nút "Thử lại" để người dùng bắt đầu một lượt thử mới.

### REQ-012: Báo lỗi ngay với lỗi không thể tự hết

IF tải thất bại do lỗi không thể tự hết (thiếu dung lượng đĩa, không tìm thấy file trên server, lỗi xác thực tải), THEN WinNest SHALL báo lỗi ngay lập tức, không thực hiện thử lại tự động, và hiển thị thông báo nêu nguyên nhân cụ thể.

### REQ-013: Kiểm tra toàn vẹn file bằng SHA-256

WHEN WinNest nhận xong toàn bộ file tải về, WinNest SHALL tính SHA-256 của file và so sánh với giá trị được ghim sẵn trong WinNest cùng phiên bản Wine đó. IF checksum không khớp, THEN WinNest SHALL xóa file, hiển thị thông báo lỗi dễ hiểu, và tính sự kiện này vào giới hạn 3 lần thử của lượt hiện tại.

### REQ-014: Kiểm tra thư viện bắt buộc

WHEN WinNest chuẩn bị khởi chạy Wine, WinNest SHALL kiểm tra sự có mặt của các thư viện bắt buộc. IF một thư viện bắt buộc bị thiếu, THEN WinNest SHALL chặn khởi chạy, hiển thị tên thư viện thiếu, hướng dẫn cài từ nguồn chính thức không yêu cầu dùng terminal, và hiển thị nút để kiểm tra lại sau khi cài.

### REQ-015: Cảnh báo thư viện phụ bị thiếu

IF một thư viện phụ bị thiếu, THEN WinNest SHALL hiển thị cảnh báo mô tả tính năng bị ảnh hưởng, ghi vào log, và vẫn cho phép tiếp tục khởi chạy Wine.

### REQ-016: Tải một lần, dùng offline

WHEN Wine runtime đã được cài thành công, WinNest SHALL khởi chạy Wine từ bản đã cài mà không cần kết nối mạng cho các lần tiếp theo.

### REQ-017: Khởi chạy phần mềm Windows qua Wine

WHEN người dùng yêu cầu chạy phần mềm Windows, WinNest SHALL khởi chạy phần mềm đó qua Wine runtime đã cài. IF Wine không khởi động được, THEN WinNest SHALL hiển thị thông báo lỗi mô tả sự cố và chỉ dẫn bước tiếp theo có thể thực hiện.

### REQ-018: Ghi log mỗi lần chạy

WHEN WinNest khởi chạy phần mềm Windows qua Wine, WinNest SHALL ghi toàn bộ stdout và stderr của Wine vào file log riêng cho mỗi phiên chạy, bao gồm đường dẫn Wine runtime đã dùng, đối số đầy đủ và biến môi trường đã đặt. Log SHALL có cơ chế rotation để giới hạn tổng dung lượng.

### REQ-019: Giữ bản Wine cũ để rollback

The WinNest runtime manager SHALL cho phép giữ lại bản Wine cũ và chuyển về dùng bản cũ khi bản mới gây lỗi.

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Timeout tải | 30 giây không nhận byte mới |
| NFR-02 | Thử lại tự động | Tối đa 3 lần; chờ 5, 10, 20 giây |
| NFR-03 | Toàn vẹn file | SHA-256 khớp giá trị ghim trong WinNest |
| NFR-04 | Khởi chạy offline | Không cần mạng sau lần cài đầu |
| NFR-05 | Địa chỉ tải có thể thay đổi | Không hardcode trong code; thay đổi được mà không build lại app |
| NFR-06 | Log rotation | Tổng dung lượng log bị giới hạn; giá trị cụ thể xác định khi thử thực tế |

> NFR-06: giá trị giới hạn log rotation là giá trị ban đầu, sẽ điều chỉnh sau khi đo thực tế qua `/sdd-update`.

---

## 5. Data Model

*Mô tả nghiệp vụ — cấu trúc lưu trữ cụ thể xác định ở PLAN sau khi binding được approve.*

**WineRuntimeRecord** — một bản ghi cho mỗi phiên bản Wine được quản lý:
- Phiên bản (version string)
- Trạng thái: đang dùng / đang tải / sẵn có / bị giữ để rollback
- SHA-256 đã ghim
- Địa chỉ tải
- Phiên bản macOS tối thiểu và danh sách phiên bản nhóm đã thử
- Danh sách thư viện bắt buộc và thư viện phụ (phân loại xác định khi thử thực tế)

**DownloadSessionRecord** — trạng thái một lượt tải:
- Byte đã nhận
- ETag / Last-Modified của lần tải trước (dùng cho resume)
- Số lần đã thử trong lượt hiện tại
- Trạng thái: đang tải / bị gián đoạn / hoàn thành / thất bại

**LogSession** — một file log cho mỗi lần chạy phần mềm Windows:
- Wine runtime đã dùng
- Phần mềm được khởi chạy và đối số
- Biến môi trường đã đặt (đã mask secret nếu có)
- stdout + stderr của Wine

---

## 6. Error Handling

| Điều kiện | Hành vi | Thử lại tự động |
| :--- | :--- | :--- |
| macOS thấp hơn tối thiểu | Chặn, nêu phiên bản tối thiểu | Không |
| Rosetta 2 thiếu — cài thất bại hoặc từ chối | Hướng dẫn thủ công, dừng | Không |
| Dung lượng đĩa không đủ | Báo ngay, nêu số cụ thể | Không (REQ-012) |
| File không tìm thấy trên server | Báo ngay | Không (REQ-012) |
| Mất kết nối tạm thời / timeout | Thử lại tối đa 3 lần, chờ 5/10/20 giây | Có (REQ-010) |
| Hết 3 lần thử | Dừng, hiện nút "Thử lại" | Người dùng khởi động lại |
| Checksum không khớp | Xóa file, báo lỗi dễ hiểu, tính vào giới hạn thử | Có (REQ-013) |
| File đổi khi resume | Xóa phần dở, tải lại từ đầu | Có (REQ-008) |
| Thư viện bắt buộc thiếu | Chặn, hướng dẫn cài, nút kiểm tra lại | Không (người dùng cài rồi nhấn kiểm tra lại) |
| Thư viện phụ thiếu | Cảnh báo, ghi log, tiếp tục | Không |
| Wine không khởi động | Thông báo lỗi, chỉ dẫn bước tiếp theo | Không |

Mọi thông báo lỗi hiển thị cho người dùng SHALL không lộ stack trace, đường dẫn hệ thống nội bộ hoặc thông tin kỹ thuật thô (theo ENG-02, SEC-01).

---

## 7. Acceptance Criteria

| ID | Tiêu chí | Điều kiện |
| :--- | :--- | :--- |
| AC-01 | macOS thấp hơn tối thiểu → chặn và nêu phiên bản tối thiểu | REQ-001 |
| AC-02 | macOS đạt tối thiểu nhưng chưa thử → cảnh báo, người dùng quyết | REQ-002 |
| AC-03 | Apple Silicon thiếu Rosetta → thử cài tự động; thất bại/từ chối → hướng dẫn thủ công | REQ-003 |
| AC-04 | Dung lượng hiển thị trước khi tải; thiếu chỗ → báo rõ, không tải | REQ-004, REQ-005 |
| AC-05 | Tiến trình tải hiển thị; hủy được bất kỳ lúc nào | REQ-006 |
| AC-06 | Mất mạng 30 giây → tự thử lại tối đa 3 lần, đếm ngược hiển thị, hủy được | REQ-007, REQ-010 |
| AC-07 | Hết 3 lần → dừng, hiện nút "Thử lại"; bấm nút → bắt đầu lượt mới | REQ-011 |
| AC-08 | Lỗi không thể tự hết (thiếu dung lượng, không tìm thấy file) → báo ngay, không thử lại | REQ-012 |
| AC-09 | Checksum không khớp → xóa file, báo lỗi, tính vào giới hạn thử | REQ-013 |
| AC-10 | Đóng app giữa chừng → lần sau mở lại tải tiếp hoặc tải lại từ đầu theo REQ-008 | REQ-009, REQ-008 |
| AC-11 | Thư viện bắt buộc thiếu → chặn, hướng dẫn cài, nút kiểm tra lại; không yêu cầu terminal | REQ-014 |
| AC-12 | Thư viện phụ thiếu → cảnh báo, ghi log, vẫn chạy được | REQ-015 |
| AC-13 | Lần sau mở WinNest không cần mạng, chạy được Notepad có trong Wine | REQ-016, REQ-017 |
| AC-14 | Chạy được Notepad++ | REQ-016, REQ-017 |
| AC-15 | Log mỗi phiên chạy có đủ thông tin; rotation hoạt động | REQ-018 |
| AC-16 | Có thể giữ bản Wine cũ và chuyển về dùng | REQ-019 |
| AC-17 | Địa chỉ tải thay đổi được mà không build lại app | NFR-05 |

---

## 8. Out of Scope

- Tự build Wine từ mã nguồn.
- Chuyển phần mềm Windows thành app Mac độc lập.
- Giao diện quản lý bottle.
- Hỗ trợ D3DMetal / Apple Game Porting Toolkit.
- Phân loại cụ thể thư viện nào bắt buộc / phụ (xác định khi thử thực tế, trước PLAN).
- Xác nhận GitHub Releases hỗ trợ ETag, Last-Modified và HTTP range request (kiểm chứng trước PLAN — V5 theo gate RFC-001).
- Mac Intel: chưa có máy thử, deferred.
- Giá trị giới hạn log rotation cụ thể (đo sau bản thử đầu).
- Giá trị ngưỡng dung lượng tải chấp nhận được (đo sau bản thử đầu).

---

## Feature Lock

- Locked scope: Tải, kiểm chứng và cài đặt Wine runtime lần đầu; phát hiện và xử lý lỗi môi trường (macOS, Rosetta, dung lượng, kết nối, thư viện); khởi chạy phần mềm Windows qua Wine; ghi log; giữ bản cũ để rollback.
- Deferred work: Tự build Wine; tạo app Mac riêng; quản lý bottle; D3DMetal; Mac Intel; phân loại thư viện bắt buộc/phụ chính xác; giá trị log rotation và ngưỡng dung lượng.
- Change path: `/sdd-update --feature=embed-wine --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature embed-wine only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| Scenario | Tác động | Disposition |
| :--- | :--- | :--- |
| Người dùng bị mất điện giữa chừng khi cài (giải nén) | Cài dở, Wine runtime không dùng được | REQ-013 + REQ-016 bao: checksum toàn file trước khi cài; nếu chưa cài xong thì runtime chưa sẵn sàng. Chi tiết cài đặt atomic là concern của PLAN. |
| Checksum ghim trong app bị sai do lỗi publish | Người dùng không tải được dù file đúng | Rủi ro quy trình release; không phải behavior của feature. Ghi vào constraint release. |
| File tải về đúng checksum nhưng Wine bị nhiễm độc từ nguồn Gcenx | Wine chạy code độc hại | Rủi ro chuỗi cung ứng ngoài phạm vi feature; phụ thuộc vào uy tín Gcenx và quy trình verify của nhóm khi ghim bản. Ghi như assumption đã chấp nhận. |
| Server GitHub Releases trả 200 thay vì 206 khi range request | Resume không hoạt động, tải lại từ đầu | REQ-008 bao: fallback tải lại từ đầu. Không là lỗi — chỉ kém tối ưu. |
| Người dùng có nhiều phiên bản macOS khác nhau trong nhóm thử | REQ-002 cần danh sách phiên bản nhóm đã thử được cập nhật đúng | Dữ liệu này thuộc WineRuntimeRecord, cập nhật theo từng bản phát hành. |
| Log ghi quá nhiều với app lỗi, đầy đĩa | App bị treo hoặc crash | REQ-018 yêu cầu rotation; giá trị cụ thể deferred nhưng cơ chế bắt buộc. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/embed-wine/SPEC.md` v1.0.0 (tạo lần đầu)
- Recommendation: Review và approve SPEC này; sau approval chạy `/sdd-review --feature=embed-wine --artifact=spec --status=APPROVED --decision="..." --reviewer="..." --follow-up="/sdd-plan --feature=embed-wine"`. Lưu ý: PLAN bị block cho đến khi V5 (GitHub ETag/range) và phân loại thư viện được kiểm chứng (đều ghi trong Out of Scope).
- Evidence: CONTEXT.md APPROVED; clarification câu A và B đã có câu trả lời Human; RFC-001 APPROVED; CONSTITUTION.md v2.0.0; 19 requirements EARS, 17 acceptance criteria, adversarial pass ghi 6 scenario.
- Risks and assumptions: Giá trị log rotation và ngưỡng dung lượng deferred — sẽ điều chỉnh qua `/sdd-update`. Phân loại thư viện bắt buộc/phụ chưa xác định — PLAN không được tự phân loại. Chuỗi cung ứng Wine phụ thuộc quy trình verify của nhóm khi ghim bản.
- Alternatives considered: Tách thành hai SPEC (tải vs. khởi chạy) — không chọn vì phạm vi vừa trong 300 dòng và hai phần có dependency chặt.
- Required human decision: Approve SPEC hoặc REVISE với chỗ cần sửa.

## Human Final Review

- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
