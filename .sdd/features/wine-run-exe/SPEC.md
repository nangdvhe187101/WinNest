# SPEC — wine-run-exe

# Version: 0.2.1 (DRAFT)
# Status: APPROVED & LOCKED
# Feature: wine-run-exe
# Depth: DETAILED
# Risk posture: elevated
# Ngày tạo: 2026-12-04

---

## Nguồn và kế thừa

- `CONTEXT.md` v0.2.1 (trạng thái xem header của CONTEXT); thêm chọn và kéo thả thư mục (Q16–Q22, B1–B4).
- Báo cáo kiểm chứng Q12 `.sdd/reviews/verify-q12-wine-run-exe-2026-12-04.md` `APPROVED` (nang, 2026-12-04T15:39:48+07:00).
- `embed-wine` SPEC v1.2.2 `APPROVED & LOCKED`, PLAN v1.1.0 (Q8). Phần trùng được dẫn chiếu, không viết lại.
- Architecture Profile `.sdd/architecture-profile.md` v2.0.0 `APPROVED`. SPEC này chỉ mô tả hành vi, không chọn binding mới.
- Methodology Profile (kế thừa CONTEXT): Depth `DETAILED`; risk posture `elevated` vì chạy chương trình do người dùng cung cấp với quyền đọc ghi file trên máy; review route: Human Final Review qua `/sdd-review`; decision owner: nang.
- Clarification-First: Human trả lời S1–S8 (đều chọn a) và đồng ý assumption A1–A6 ngày 2026-12-04. Phần thư mục theo CONTEXT v0.2.0 Q16–Q22 và B1–B4.

---

## 1. Context & Goal

Người dùng macOS chạy file chương trình Windows (`.exe`) của chính họ trong WinNest bằng nút chọn hoặc kéo thả, không gõ lệnh. Khi không biết file nào cần chạy, họ đưa vào cả thư mục chương trình và chọn từ danh sách file `.exe` WinNest tìm được. WinNest dùng thành phần tương thích do `embed-wine` cài. Người dùng chỉ thấy WinNest hỗ trợ họ: trong lúc chuẩn bị họ biết WinNest đang làm việc; khi chương trình kết thúc họ thấy kết quả trung tính; khi không khởi chạy được họ biết bước tiếp theo.

---

## 2. Actors & Roles

| Actor | Vai trò |
| :--- | :--- |
| Người dùng cuối | Chọn hoặc kéo thả file `.exe` hoặc thư mục, chọn file từ danh sách, xác nhận thông báo truy cập file, xem trạng thái và log. Không cần kiến thức kỹ thuật. |
| WinNest | Nhận file hoặc thư mục, quét và xếp hạng file `.exe`, kiểm tra điều kiện, hiện thông báo và trạng thái, khởi chạy qua runtime của `embed-wine`. |
| Runtime của `embed-wine` | Thành phần tương thích đã cài; khởi chạy và ghi log theo `embed-wine` REQ-016, REQ-017, REQ-018. |

Ứng dụng desktop một người dùng; không có phân quyền.

---

## 3. Functional Requirements

Ghi chú chung: "khởi chạy" ở đây là khởi chạy theo `embed-wine` REQ-017, dùng prefix mặc định của `embed-wine` (A5), ghi log theo `embed-wine` REQ-018. "Khởi chạy thất bại" theo `embed-wine` PLAN Q8: không tạo được tiến trình; mã thoát của phần mềm Windows không bao giờ là khởi chạy thất bại.

### REQ-001: Chạy file `.exe` bằng nút chọn hoặc kéo thả

WHEN người dùng chọn đúng một file có đuôi `.exe` (không phân biệt hoa thường) bằng nút chọn file hoặc kéo thả nó vào WinNest, WinNest SHALL bắt đầu một phiên chạy cho file đó, không truyền đối số và dùng thư mục chứa file làm thư mục làm việc. IF file không có đuôi `.exe`, không còn tồn tại hoặc không đọc được, THEN WinNest SHALL không chạy và SHALL hiện lý do cho người dùng. IF mục được chọn là gói (bundle), kể cả khi tên có đuôi `.exe`, THEN WinNest SHALL không chạy và SHALL hiện lý do. WHEN mục được chọn là alias macOS trỏ tới một file `.exe` còn tồn tại và đọc được, WinNest SHALL chạy file gốc, dùng thư mục chứa file gốc làm thư mục làm việc. IF alias hỏng hoặc trỏ tới thứ không phải file `.exe` hay thư mục, THEN WinNest SHALL không chạy và SHALL hiện lý do.

> Mục được chọn là thư mục (kể cả thư mục có tên đuôi `.exe`) hoặc alias trỏ tới thư mục được xử lý theo REQ-013.

### REQ-002: Thả nhiều mục một lần

IF người dùng thả nhiều mục (file, thư mục hoặc cả hai) vào WinNest trong một lần, THEN WinNest SHALL không chạy và không quét mục nào, và SHALL hiện "Mỗi lần chỉ nhận một file `.exe` hoặc một thư mục".

### REQ-003: Runtime chưa sẵn sàng

WHILE runtime của `embed-wine` chưa sẵn sàng để chạy (chưa cài, đang tải hoặc đang cài, bị hỏng theo `embed-wine` REQ-020, hoặc bị chặn theo `embed-wine` REQ-001, REQ-003, REQ-014), WinNest SHALL tắt việc chọn file, chọn thư mục và vùng kéo thả, SHALL hiện lý do và đường tới luồng tương ứng của `embed-wine`. IF người dùng vẫn thả file hoặc thư mục vào WinNest trong trạng thái đó, THEN WinNest SHALL không chạy, không quét và không giữ mục đó để xử lý sau.

### REQ-004: Thông báo truy cập file một lần

WHEN người dùng yêu cầu chạy và chưa từng xác nhận thông báo truy cập file, WinNest SHALL hiện trước khi khởi chạy thông báo "Phần mềm Windows chạy trong WinNest có thể đọc và ghi các file trên máy của bạn, kể cả thư mục cá nhân." với hai nút "Tôi hiểu, tiếp tục" và "Hủy", và SHALL chỉ khởi chạy sau khi người dùng chọn "Tôi hiểu, tiếp tục". WHEN người dùng chọn "Tôi hiểu, tiếp tục", WinNest SHALL ghi nhớ lựa chọn để không hiện lại. IF người dùng chọn "Hủy" hoặc đóng thông báo, THEN WinNest SHALL không chạy và SHALL hiện lại thông báo ở lần yêu cầu chạy sau. IF WinNest không ghi nhớ được lựa chọn, THEN WinNest SHALL vẫn chạy lần đó và SHALL hiện lại thông báo ở lần yêu cầu chạy sau.

### REQ-005: Trạng thái "Đang chuẩn bị"

WHEN một phiên chạy bắt đầu, WinNest SHALL hiện trạng thái "Đang chuẩn bị" cho phiên đó cho tới khi WinNest nhận biết chương trình của người dùng đã bắt đầu, không giới hạn thời gian và không có nút hủy. WHERE phiên chạy phải tạo môi trường Windows mới (lần chạy đầu), WinNest SHALL hiện thêm "Lần đầu có thể mất vài phút". IF khởi chạy thất bại trong lúc chuẩn bị, THEN WinNest SHALL kết thúc trạng thái "Đang chuẩn bị" của phiên đó và xử lý theo REQ-007.

### REQ-006: Chương trình kết thúc

WHEN chương trình của một phiên kết thúc, kể cả khi phiên còn ở trạng thái "Đang chuẩn bị", WinNest SHALL hiện phiên đó là "Đã kết thúc", kèm mã thoát đúng như nhận được và, trừ phiên bị bỏ output theo `embed-wine` REQ-018, đường tới log của phiên, và SHALL không gọi đó là lỗi với bất kỳ mã thoát nào. IF WinNest không lấy được mã thoát, THEN WinNest SHALL vẫn hiện "Đã kết thúc", ghi "không có mã thoát", kèm đường tới log theo quy tắc trên.

### REQ-007: Không khởi chạy được

IF WinNest không khởi chạy được phiên chạy, THEN WinNest SHALL hiện "WinNest chưa khởi chạy được phần mềm Windows" kèm mô tả sự cố và bước tiếp theo theo `embed-wine` REQ-017, và câu chữ hiện cho người dùng SHALL không chứa chữ "Wine".

### REQ-008: Nhiều phiên cùng lúc

WHILE có một hoặc nhiều phiên đang chạy, WinNest SHALL cho phép bắt đầu phiên mới, kể cả với cùng một file; mỗi phiên có trạng thái riêng và log riêng theo `embed-wine` REQ-018. IF một phiên khởi chạy thất bại hoặc kết thúc, THEN WinNest SHALL không thay đổi trạng thái của các phiên khác.

### REQ-009: Thoát WinNest khi còn phiên đang chạy

WHEN người dùng thoát WinNest trong khi còn phiên đang chạy, WinNest SHALL không dừng và không can thiệp vào các chương trình đó, và SHALL bảo đảm log của các phiên đó tiếp tục được ghi đầy đủ tới khi chương trình kết thúc, trừ phiên bị bỏ output theo `embed-wine` REQ-018 và phần output không ghi được do lỗi ghi. IF việc ghi log của một phiên thất bại sau khi WinNest đã thoát, THEN WinNest SHALL không để lỗi đó làm dừng chương trình; cách khởi chạy bảo đảm điều này do PLAN chứng minh.

### REQ-010: Mở lại WinNest

The WinNest SHALL chỉ hiện các phiên chạy được bắt đầu từ lần mở WinNest hiện tại; phiên từ lần mở trước, kể cả phiên còn đang chạy, không được hiện.

### REQ-011: Không hiện tên Wine trên giao diện WinNest

The WinNest SHALL không hiển thị chữ "Wine" hay logo Wine trên mọi màn hình, trạng thái, thông báo và hộp thoại của WinNest thuộc feature này, trừ màn hình xem log; WinNest SHALL ghi và hiện nội dung log nguyên văn, không che hay sửa tên (việc che secret theo `embed-wine` mục 5 giữ nguyên).

### REQ-012: Không để hộp thoại tự hiện lộ tên Wine

The WinNest SHALL bảo đảm trong lúc dùng bình thường (theo glossary của CONTEXT: giao diện WinNest và hộp thoại do lớp tương thích tự hiện khi cài và chạy phần mềm, không gồm màn hình xem log) người dùng không thấy hộp thoại do lớp tương thích tự hiện có chữ "Wine" hay logo Wine, gồm ít nhất hộp thoại chuẩn bị hoặc cập nhật môi trường và hộp thoại khi chương trình bị sập.

> Chưa kiểm chứng có đạt được không (báo cáo Q12: bước 6, 7 chưa kiểm). Điều kiện dừng ở mục 9.

### REQ-013: Quét thư mục chương trình

WHEN người dùng chọn hoặc kéo thả đúng một thư mục (kể cả thư mục có tên đuôi `.exe` và alias macOS trỏ tới thư mục), WinNest SHALL tìm các file có đuôi `.exe` (không phân biệt hoa thường) trong thư mục đó và các thư mục con tối đa 4 cấp, SHALL không đi theo alias hay symlink nằm bên trong, SHALL bỏ qua gói (bundle) và file, thư mục ẩn (tên bắt đầu bằng dấu chấm), và SHALL hiện trạng thái đang quét có nút hủy. IF người dùng hủy quét, THEN WinNest SHALL dừng quét, không chạy file nào và không báo lỗi. IF lượt quét đã duyệt 10.000 mục (tính cả file và thư mục) hoặc kéo dài 10 giây, THEN WinNest SHALL dừng quét và xử lý kết quả đã có theo REQ-014 hoặc REQ-015, kèm ghi chú "Chưa quét hết thư mục". IF có thư mục con không đọc được, THEN WinNest SHALL bỏ qua thư mục con đó, quét tiếp phần còn lại và hiện số thư mục con đã bỏ qua cùng kết quả.

### REQ-014: Danh sách chọn file

WHEN lượt quét kết thúc và tìm thấy ít nhất một file `.exe`, WinNest SHALL hiện danh sách các file đó, mỗi dòng gồm tên file và đường dẫn tương đối so với thư mục được chọn, xếp theo quy tắc gợi ý ở mục 5, với nhãn "Gợi ý" ở mục đầu, và SHALL không chạy file nào cho tới khi người dùng chọn, kể cả khi danh sách chỉ có một file. WHEN người dùng chọn một file trong danh sách, WinNest SHALL xử lý file đó như REQ-001 (gồm REQ-003, REQ-004), dùng thư mục chứa file làm thư mục làm việc. IF người dùng đóng hoặc hủy danh sách, THEN WinNest SHALL không chạy file nào và không báo lỗi. IF file được chọn không còn tồn tại hoặc không đọc được, THEN WinNest SHALL không chạy và SHALL hiện lý do.

### REQ-015: Thư mục không có file `.exe`

IF lượt quét kết thúc mà không tìm thấy file `.exe` nào, THEN WinNest SHALL không chạy, SHALL hiện "Không tìm thấy file `.exe` trong thư mục này", và nếu lượt quét dừng do giới hạn của REQ-013 thì SHALL ghi thêm "Chưa quét hết thư mục".

### REQ-016: Không đọc được thư mục được chọn

IF WinNest không đọc được thư mục được chọn, kể cả khi macOS hỏi quyền truy cập và người dùng từ chối, THEN WinNest SHALL không quét, không chạy, SHALL hiện đúng lý do (không đọc được thư mục, hoặc chưa được cấp quyền truy cập), và SHALL không hiện thông báo của REQ-015. Việc macOS có hỏi quyền hay không: chưa kiểm.

### REQ-017: Mục mới trong lúc đang quét hoặc đang hiện danh sách

WHEN người dùng chọn hoặc thả một mục mới trong khi một lượt quét đang chạy hoặc danh sách chọn đang hiện, và mục mới được chấp nhận, WinNest SHALL hủy lượt quét hoặc danh sách cũ, không chạy file nào từ lượt cũ, và xử lý mục mới. IF mục mới bị từ chối theo REQ-001, REQ-002, REQ-003 hoặc REQ-016, THEN WinNest SHALL giữ nguyên lượt quét hoặc danh sách cũ và SHALL hiện lý do từ chối.

---

## 4. Non-functional Requirements

| ID | Thuộc tính | Giá trị |
| :--- | :--- | :--- |
| NFR-01 | Thời gian chuẩn bị | Không đặt chỉ tiêu (S8a). Số đã đo, mỗi số một lần trên M1 Pro, chạy trực tiếp không qua WinNest: 138,4 giây khi tạo prefix mới; 13,6 giây với prefix có sẵn. Đo lại ở `embed-wine` T016b. |
| NFR-02 | Không cần terminal | Mọi bước trong feature làm được bằng giao diện, không gõ lệnh. |
| NFR-03 | Thông báo an toàn | Thông báo cho người dùng không lộ stack trace hay thông tin kỹ thuật thô (dẫn chiếu `embed-wine` mục 6, ENG-02, SEC-01). Đường tới log là ngoại lệ được phép. |
| NFR-04 | Đường dẫn file | Chạy được file nằm trong đường dẫn có dấu cách và chữ tiếng Việt có dấu (A4; chưa kiểm). |
| NFR-05 | Giới hạn quét thư mục | Tối đa 4 cấp thư mục con, 10.000 mục đã duyệt (tính cả file và thư mục), 10 giây mỗi lượt quét. Giá trị tạm (CONTEXT Q16, Q17), chỉnh qua `/sdd-update` sau khi đo. |

---

## 5. Data Model

*Mô tả nghiệp vụ; cấu trúc lưu trữ xác định ở PLAN.*

**RunRequest** — một yêu cầu chạy:
- File `.exe` được chọn (đường dẫn), cách đưa vào (nút chọn hoặc kéo thả), thời điểm.
- Nếu mục được chọn là alias: đường dẫn file gốc; file gốc là file được chạy và quyết định thư mục làm việc.

**RunSession** — một phiên chạy, chỉ tồn tại trong lần mở WinNest hiện tại (REQ-010):
- RunRequest liên quan
- Trạng thái: `đang chuẩn bị` → `đã khởi chạy` → `đã kết thúc` (kèm mã thoát hoặc "không có mã thoát"); hoặc `đang chuẩn bị` → `khởi chạy thất bại`
- Có phải lần tạo môi trường mới không (REQ-005)
- Log của phiên: `LogSession` theo `embed-wine` mục 5

**FolderScan** — một lượt quét thư mục, không lưu lại sau lần chọn đó (CONTEXT B3):
- Thư mục được chọn (nếu là alias: thư mục gốc)
- Trạng thái: `đang quét` → `có danh sách` / `không có file .exe` / `đã hủy`; hoặc `không đọc được` (REQ-016). `đang quét` hoặc `có danh sách` → `đã hủy` khi người dùng đưa vào mục mới được chấp nhận (REQ-017)
- Danh sách file `.exe` tìm được: tên file, đường dẫn tương đối, độ sâu (thư mục được chọn là cấp 0)
- Đã quét hết hay dừng do giới hạn (REQ-013); số thư mục con bị bỏ qua

**Quy tắc gợi ý** (REQ-014, CONTEXT Q18; không bảo đảm đúng). So sánh tên không phân biệt hoa thường, xếp theo thứ tự ưu tiên:
1. Nhóm trên trước nhóm dưới. Nhóm dưới: tên file, hoặc tên một thư mục trên đường dẫn tương đối của file (chỉ các thư mục nằm bên trong thư mục được chọn, không tính chính thư mục được chọn và các thư mục bên trên nó), chứa một trong các chuỗi `uninstall`, `unins`, `update`, `crash`, `helper`, `redist`, `vcredist`, `dxsetup` (chuỗi `update` gồm cả `updater`). Tên chứa `setup` hoặc `install` không bị đưa xuống nhóm dưới, trừ khi tên file hoặc thư mục trên đường dẫn chứa một chuỗi ở trên.
2. Trong cùng nhóm: file có tên (bỏ đuôi `.exe`) trùng tên thư mục được chọn (không phân biệt hoa thường) đứng trước.
3. Sau đó: file ở cấp nông hơn đứng trước.
4. Sau đó: theo tên file, thứ tự bảng chữ cái.

**FileAccessNoticeAck** — xác nhận thông báo truy cập file:
- Đã xác nhận hay chưa; thời điểm xác nhận
- Thuộc "cấu hình của WinNest", là dữ liệu người dùng theo `embed-wine` mục 5.

### Chuyển trạng thái của RunSession

| Từ | Sự kiện | Tới |
| :--- | :--- | :--- |
| (chưa có) | Yêu cầu chạy hợp lệ, runtime sẵn sàng, thông báo đã xác nhận (REQ-001, REQ-003, REQ-004) | đang chuẩn bị |
| đang chuẩn bị | WinNest nhận biết chương trình đã bắt đầu | đã khởi chạy |
| đang chuẩn bị | Khởi chạy thất bại (REQ-007) | khởi chạy thất bại |
| đã khởi chạy | Chương trình kết thúc (REQ-006) | đã kết thúc |
| đang chuẩn bị | Chương trình kết thúc trước khi WinNest nhận biết đã bắt đầu | đã kết thúc |

Bất biến: mã thoát không bao giờ đưa phiên vào `khởi chạy thất bại`; phiên này không đổi trạng thái của phiên khác (REQ-008).

---

## 6. Error Handling

| Điều kiện | Hành vi | Thử lại tự động |
| :--- | :--- | :--- |
| File không có đuôi `.exe`, không còn tồn tại hoặc không đọc được | Không chạy, hiện lý do (REQ-001) | Không |
| Gói (bundle), kể cả tên có đuôi `.exe` | Không chạy, hiện lý do (REQ-001) | Không |
| Thư mục, kể cả tên có đuôi `.exe`, hoặc alias tới thư mục | Quét theo REQ-013 | — |
| Người dùng hủy quét | Dừng quét, không chạy, không báo lỗi (REQ-013) | Không |
| Quét chạm giới hạn 10.000 mục hoặc 10 giây | Dừng, xử lý kết quả đã có, ghi "Chưa quét hết thư mục" (REQ-013) | Không |
| Thư mục con không đọc được | Bỏ qua, quét tiếp, hiện số thư mục con bỏ qua (REQ-013) | Không |
| Không tìm thấy file `.exe` | Không chạy, hiện "Không tìm thấy file `.exe` trong thư mục này" (REQ-015) | Không |
| Không đọc được thư mục được chọn hoặc bị từ chối quyền | Không quét, hiện đúng lý do, không hiện như "không có file `.exe`" (REQ-016) | Không |
| Người dùng đóng hoặc hủy danh sách | Không chạy, không báo lỗi (REQ-014) | Không |
| Mục mới được chấp nhận trong lúc đang quét hoặc đang hiện danh sách | Hủy lượt cũ, xử lý mục mới (REQ-017) | — |
| Mục mới bị từ chối trong lúc đang quét hoặc đang hiện danh sách | Giữ lượt cũ, hiện lý do từ chối (REQ-017) | Không |
| File chọn trong danh sách không còn tồn tại hoặc không đọc được | Không chạy, hiện lý do (REQ-014) | Không |
| Alias trỏ tới file `.exe` còn dùng được | Chạy file gốc, thư mục làm việc là thư mục của file gốc (REQ-001) | — |
| Alias hỏng hoặc trỏ tới thứ không phải file `.exe` hay thư mục | Không chạy, hiện lý do (REQ-001) | Không |
| Thả nhiều mục một lần | Không chạy, không quét, hiện "Mỗi lần chỉ nhận một file `.exe` hoặc một thư mục" (REQ-002) | Không |
| Runtime chưa sẵn sàng | Tắt chọn file, chọn thư mục và vùng kéo thả, hiện lý do và đường tới luồng `embed-wine`; mục thả vào bị bỏ qua (REQ-003) | Không |
| Người dùng hủy thông báo truy cập file | Không chạy, hiện lại lần sau (REQ-004) | Không |
| Không ghi nhớ được xác nhận thông báo | Vẫn chạy lần đó, hiện lại lần sau (REQ-004) | Không |
| Khởi chạy thất bại | "WinNest chưa khởi chạy được phần mềm Windows", mô tả sự cố và bước tiếp theo theo `embed-wine` REQ-017 (REQ-007) | Không |
| Chương trình kết thúc với mã khác 0 | "Đã kết thúc", mã thoát, đường tới log (nếu phiên có log); không phải lỗi (REQ-006) | Không |
| Không lấy được mã thoát | "Đã kết thúc", "không có mã thoát", đường tới log (nếu phiên có log) (REQ-006) | Không |
| Không tạo được file log hoặc không ghi được phần đầu phiên | Theo `embed-wine` REQ-018: vẫn chạy, bỏ output của phiên đó, cảnh báo; phiên không có đường tới log (REQ-006) | Không |
| Dung lượng trống của ổ chứa log dưới ngưỡng, có phiên bắt đầu trong lần mở hiện tại | Theo `embed-wine` REQ-018, NFR-08: cảnh báo, không dừng chương trình | Không |
| Lỗi ghi log khác xảy ra giữa chừng | Không được phát hiện, không có cảnh báo (`embed-wine`, Giới hạn đã biết) | Không |
| Ghi log thất bại sau khi WinNest đã thoát | Chương trình tiếp tục chạy (REQ-009) | Không |

---

## 7. Acceptance Criteria

| AC | Tiêu chí | REQ |
| :--- | :--- | :--- |
| AC-01 | Chọn Notepad++ portable bằng nút chọn file → chạy được, không gõ lệnh, không nhập đối số; thư mục làm việc là thư mục chứa file | REQ-001, NFR-02 |
| AC-02 | Kéo thả cùng file đó → chạy được | REQ-001 |
| AC-03 | File đuôi `.EXE` viết hoa được nhận | REQ-001 |
| AC-04 | File `.msi`, `.bat`, `.lnk`, file đã bị xóa sau khi chọn, file không đọc được → không chạy, có lý do | REQ-001 |
| AC-05 | Thả hai file, hai thư mục, hoặc một file cùng một thư mục trong một lần → không chạy, không quét, hiện đúng câu của REQ-002 | REQ-002 |
| AC-06 | Runtime chưa cài, đang tải hoặc hỏng → chọn file, chọn thư mục và vùng kéo thả bị tắt, có lý do và đường tới luồng `embed-wine`; thả file hoặc thư mục vào không chạy, không quét | REQ-003 |
| AC-07 | Lần chạy đầu hiện thông báo truy cập file đúng câu và hai nút; "Hủy" → không chạy, lần sau hiện lại; "Tôi hiểu, tiếp tục" → chạy, các lần sau không hiện | REQ-004 |
| AC-08 | Trong lúc chuẩn bị có trạng thái "Đang chuẩn bị", không có nút hủy; lần tạo môi trường mới có thêm "Lần đầu có thể mất vài phút" | REQ-005 |
| AC-09 | Chương trình kết thúc với mã 0 và với mã khác 0 → đều hiện "Đã kết thúc", đúng mã thoát, đường tới log; không có chữ "lỗi"; phiên bị bỏ output → không hiện đường tới log | REQ-006 |
| AC-10 | Giả lập không tạo được tiến trình → hiện "WinNest chưa khởi chạy được phần mềm Windows", mô tả sự cố và bước tiếp theo; không có chữ "Wine" | REQ-007 |
| AC-11 | Chạy hai chương trình (hoặc hai lần cùng file) cùng lúc → hai phiên, hai log riêng; một phiên kết thúc không đổi trạng thái phiên kia | REQ-008 |
| AC-12 | Thoát WinNest khi chương trình còn chạy → chương trình vẫn chạy; sau khi chương trình kết thúc, log của phiên (phiên không bị bỏ output và không gặp lỗi ghi) có đủ nội dung tới lúc kết thúc | REQ-009 |
| AC-13 | Mở lại WinNest khi chương trình từ lần trước còn chạy → phiên đó không hiện | REQ-010 |
| AC-14 | Rà mọi màn hình, trạng thái, thông báo của feature (trừ màn hình log) → không có chữ "Wine" hay logo Wine; nội dung log giữ nguyên (trừ phần secret được che theo `embed-wine` mục 5) | REQ-011 |
| AC-15 | Tạo môi trường mới và làm một chương trình bị sập trong lúc dùng bình thường → không có hộp thoại nào có chữ "Wine" hay logo Wine | REQ-012 |
| AC-16 | Chạy file nằm trong thư mục có dấu cách và chữ tiếng Việt có dấu → chạy được | REQ-001, NFR-04 |
| AC-17 | Nghiệm thu: Notepad++ portable chạy được trên máy M1 Pro qua WinNest | REQ-001 |
| AC-18 | Chọn hoặc kéo thả gói có tên đuôi `.exe` → không chạy, có lý do | REQ-001 |
| AC-19 | Alias macOS trỏ tới file `.exe` thật → chạy file gốc; thư mục làm việc là thư mục của file gốc (chưa kiểm) | REQ-001 |
| AC-20 | Alias hỏng (file gốc đã xóa) và alias trỏ tới file không phải `.exe` → không chạy, có lý do (chưa kiểm) | REQ-001 |
| AC-21 | Đóng thông báo truy cập file mà không bấm nút → không chạy, lần sau hiện lại | REQ-004 |
| AC-22 | Giả lập không ghi nhớ được xác nhận → lần đó vẫn chạy, lần yêu cầu chạy sau hiện lại thông báo | REQ-004 |
| AC-23 | Giả lập không lấy được mã thoát → hiện "Đã kết thúc", "không có mã thoát" và đường tới log | REQ-006 |
| AC-24 | Chương trình kết thúc khi phiên còn "Đang chuẩn bị" → hiện "Đã kết thúc", không phải khởi chạy thất bại | REQ-006 |
| AC-25 | Thoát WinNest, rồi giả lập ghi log thất bại → chương trình vẫn chạy | REQ-009 |
| AC-26 | Kéo thả thư mục Notepad++ portable đã giải nén (đặt tên `Notepad++`) → danh sách có `notepad++.exe` ở đầu với nhãn "Gợi ý", `updater/GUP.exe` ở nhóm dưới (do thư mục `updater`); mỗi dòng có tên file và đường dẫn tương đối | REQ-013, REQ-014 |
| AC-27 | Chọn thư mục chỉ có một file `.exe` → vẫn hiện danh sách, không tự chạy | REQ-014 |
| AC-28 | Chọn một file trong danh sách → qua thông báo truy cập file nếu chưa xác nhận, rồi chạy; thư mục làm việc là thư mục chứa file đó | REQ-014, REQ-004 |
| AC-29 | Đóng danh sách không chọn → không chạy, không báo lỗi | REQ-014 |
| AC-30 | File trong danh sách bị xóa trước khi người dùng chọn → không chạy, có lý do | REQ-014 |
| AC-31 | Thư mục có `unins000.exe`, `setup.exe` và `app.exe` → `unins000.exe` ở cuối; `setup.exe` không bị xếp xuống nhóm dưới | REQ-014 |
| AC-32 | File `.exe` ở cấp 4 có trong danh sách; file ở cấp 5 không có | REQ-013, NFR-05 |
| AC-33 | Thư mục con là symlink hoặc alias, và gói `.app` bên trong → không được quét | REQ-013 |
| AC-34 | Thư mục có tên đuôi `.exe`, và alias trỏ tới thư mục → được quét như thư mục | REQ-013 |
| AC-35 | Bấm hủy khi đang quét → dừng, không chạy, không báo lỗi | REQ-013 |
| AC-36 | Thư mục vượt 10.000 mục → dừng quét, hiện file đã tìm được và "Chưa quét hết thư mục"; nếu chưa tìm được file nào thì hiện câu của REQ-015 kèm ghi chú đó | REQ-013, REQ-015 |
| AC-37 | Thư mục có một thư mục con không đọc được → các file còn lại vẫn có trong danh sách, có số thư mục con bị bỏ qua | REQ-013 |
| AC-38 | Thư mục không có file `.exe` → hiện "Không tìm thấy file `.exe` trong thư mục này", không chạy | REQ-015 |
| AC-39 | Thư mục được chọn không đọc được → hiện lý do không đọc được, không hiện câu của REQ-015 | REQ-016 |
| AC-40 | macOS hỏi quyền truy cập thư mục và người dùng từ chối → hiện lý do chưa được cấp quyền, không hiện câu của REQ-015 (chưa kiểm macOS có hỏi không) | REQ-016 |
| AC-41 | Chọn thư mục tên `Updater` chứa `app.exe` → `app.exe` không bị xếp nhóm dưới vì tên chính thư mục được chọn không được xét | REQ-014 |
| AC-42 | Thư mục có `.hidden/app.exe` và `.tool.exe` → cả hai không có trong danh sách | REQ-013 |
| AC-43 | Danh sách đang hiện, người dùng thả một thư mục khác → danh sách cũ đóng, thư mục mới được quét; không file nào từ danh sách cũ được chạy | REQ-017 |
| AC-44 | Đang quét, người dùng thả file `.msi` hoặc hai mục cùng lúc → lượt quét cũ tiếp tục, hiện lý do từ chối | REQ-017 |
| AC-45 | Thư mục có 9.000 file và 1.500 thư mục con (dưới 10.000 nếu chỉ đếm file, trên 10.000 khi đếm cả hai) → chạm giới hạn, ghi "Chưa quét hết thư mục" | REQ-013, NFR-05 |

---

## 8. Out of Scope

- Phần đã có trong `embed-wine`: tải, kiểm chứng, cài, rollback runtime; cơ chế khởi chạy cơ bản và log (REQ-016, REQ-017, REQ-018); câu thay cho "Wine không khởi động được" ở `embed-wine` REQ-020, AC-28 (đã sửa ở SPEC `embed-wine` v1.2.2, D1a).
- A3/A4 (môi trường ứng dụng): nhiều prefix, cấu hình prefix; phím tắt kiểu Mac (Cmd+C, V, X, A, Z, S, F, W) và Cmd+Q thoát ứng dụng (Cmd+Q chưa chứng minh làm được); quyết định lại rủi ro truy cập file trước phát hành.
- A5 (thư viện runtime). A6 (đồ họa): font, menu xuống dòng, ô vuông thay ký tự, độ nét trên Retina.
- A7/A8 (dừng và log): dừng chương trình bị kẹt hoặc phiên cũ từ trong WinNest; tiến trình còn chạy sau khi đóng cửa sổ; tính năng xem và quản lý log.
- Đóng gói app: đổi tên và icon mà macOS hiện trên Dock, Cmd+Tab và menu trên cùng.
- `.msi`, `.bat`, `.lnk`; mở trực tiếp từ Finder; đối số dòng lệnh; chọn thư mục làm việc.
- File nén (`.zip`, `.7z`, …): không mở, không quét bên trong.
- Danh sách ứng dụng đã cài vào môi trường Windows qua trình cài đặt: đề xuất giao A3/A4.
- Icon của từng file `.exe` trong danh sách chọn: cải tiến để sau, chưa kiểm.
- Giới hạn quyền truy cập file của chương trình Windows.
- Ẩn tên Wine trong nội dung log. Trang Giấy phép (feature riêng, Q15a).
- Tự build hoặc sửa Wine.
- Mac Intel; chương trình 32-bit (chưa kiểm, không cam kết).

---

## Giới hạn đã biết (theo báo cáo Q12)

- Yêu cầu sản phẩm của Human: người dùng không thấy tên Wine ở bất kỳ đâu, họ chỉ biết đó là phần mềm do WinNest hỗ trợ, và ứng dụng Windows giữ icon riêng.
- Icon trên Dock: Notepad++ giữ được icon riêng; Notepad đi kèm Wine hiện icon có ly rượu vang; ứng dụng không có icon riêng: chưa kiểm.
- Tên "wine" trên Dock, Cmd+Tab và tên "Wine", `Hide Wine`, `Quit Wine` ở menu trên cùng: **chưa đạt**, chưa có feature nhận. SPEC này không có yêu cầu nào làm thay đổi các chỗ đó.
- Giới hạn về log theo `embed-wine` (mục "Giới hạn đã biết" của SPEC đó), gồm lỗi ghi giữa chừng không được phát hiện và cảnh báo dung lượng chỉ áp cho phiên bắt đầu trong lần mở hiện tại: phải xem lại trước phát hành.
- Đề xuất (chưa phải yêu cầu, chưa tạo feature, chưa thử nghiệm): lập feature riêng "đóng gói và đổi tên hiển thị", gồm đổi tên Wine thành WinNest trên Dock, Cmd+Tab, menu, và trang Giấy phép (Q15a). Cách đổi, ví dụ chỉnh bản Wine do WinNest phát hành rồi ký lại, chưa kiểm. Nếu sửa Wine thì phải tính nghĩa vụ LGPL.

---

## 9. Ghi chú chuyển cho PLAN

- Cách WinNest nhận biết chương trình đã bắt đầu để kết thúc "Đang chuẩn bị" (Q5, REQ-005), và cách nhận biết phiên phải tạo môi trường mới.
- Q14 (REQ-009): cách ghi log đầy đủ sau khi WinNest thoát. Nếu PLAN không chứng minh được một cách đơn giản thì **dừng và hỏi Human**; không tự đổi sang chấp nhận log dừng. Ngoại lệ theo `embed-wine` REQ-018 ở REQ-009 đã được Human đồng ý (2026-12-05).
- REQ-012: chứng minh cách che hộp thoại tự hiện. Nếu cách che cần cấu hình thuộc A3/A4 hoặc phải sửa Wine thì **dừng** và cập nhật SPEC bằng `/sdd-update`.
- Mã thoát nhận được có thể đến từ việc tiến trình bị dừng, không chỉ do chương trình (báo cáo Q12: `wineserver -k` cho exit 1). Q7 vẫn DEFERRED tới `embed-wine` T016b.
- Nơi ghi nhớ xác nhận thông báo (REQ-004).
- Không lập task trùng `embed-wine` T009a, T009b, T014b, T016a, T016b.

---

## Rủi ro

| Rủi ro | Ảnh hưởng | Xử lý |
| :--- | :--- | :--- |
| Chương trình Windows mở và ghi được file thật trong thư mục cá nhân (đã xác nhận ở Q12) | Mất hoặc sửa nhầm dữ liệu người dùng | REQ-004 thông báo; giới hạn quyền thuộc A3/A4, quyết định lại trước phát hành |
| Người dùng chưa dừng được chương trình bị kẹt (S3: không có nút hủy, không giới hạn thời gian) hoặc phiên cũ không hiện sau khi mở lại WinNest (S7) | Chương trình treo chạy mãi, không có cách dừng từ trong WinNest | Chuyển cho A7/A8 |
| REQ-012 có thể không đạt được nếu không cấu hình prefix (A3/A4) hoặc sửa Wine | Yêu cầu ẩn tên không đạt | Điều kiện dừng ở mục 9 |
| Tên "wine" trên Dock, Cmd+Tab, menu chưa có feature nhận | Người dùng vẫn thấy tên Wine | Đề xuất feature đóng gói ở mục Giới hạn đã biết |
| Log tiếp tục sau khi thoát WinNest chưa có cách được chứng minh | REQ-009 có thể không đạt | Q14, mục 9 |
| Gợi ý xếp hạng sai, người dùng chạy nhầm file (ví dụ file gỡ cài đặt) | Gỡ nhầm hoặc chạy nhầm chương trình | Không tự chạy (REQ-014); file gỡ cài đặt xếp dưới; nhãn chỉ là "Gợi ý" |
| Ứng dụng đã cài qua trình cài đặt không có cách mở lại từ WinNest | Người dùng phải tự tìm thư mục trong ổ C ảo | Đề xuất giao A3/A4 |
| Giới hạn quét là giá trị tạm | Thư mục lớn bị quét thiếu hoặc chờ lâu | Ghi "Chưa quét hết thư mục"; đo và chỉnh qua `/sdd-update` (NFR-05) |
| macOS có thể hỏi quyền khi đọc thư mục cá nhân | Người dùng từ chối và tưởng thư mục trống | REQ-016 báo đúng lý do; hành vi macOS chưa kiểm |

---

## Feature Lock

- Locked scope: REQ-001 đến REQ-017, NFR-01 đến NFR-05, AC-01 đến AC-45: chạy `.exe` (gồm alias) bằng nút chọn hoặc kéo thả, chọn thư mục rồi chọn file từ danh sách có gợi ý, kiểm tra đầu vào, chặn khi runtime chưa sẵn sàng, thông báo truy cập file một lần, trạng thái phiên, nhiều phiên, hành vi khi thoát và mở lại WinNest, ẩn tên Wine trên giao diện WinNest và hộp thoại tự hiện.
- Deferred work: mọi mục ở Out of Scope; đề xuất feature "đóng gói và đổi tên hiển thị"; Q7.
- Change path: `/sdd-update --feature=wine-run-exe --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Chỉ feature này; không khóa `embed-wine` hay công việc khác.

---

## Adversarial Quality Pass

| # | Tình huống | Disposition |
| :--- | :--- | :--- |
| 1 | Pre-mortem: chương trình Windows sửa file thật của người dùng ngoài ý muốn (đã xảy ra khi kiểm chứng Q12) | Approved assumption: rủi ro chấp nhận tạm (CONTEXT Q10b), thông báo REQ-004; giới hạn quyền deferred A3/A4 |
| 2 | Pre-mortem: lần đầu chuẩn bị hơn 2 phút, người dùng tưởng treo và mở lại nhiều lần | Clarified rule: REQ-005 thêm câu "Lần đầu có thể mất vài phút"; REQ-008 cho nhiều phiên, không chặn |
| 3 | Pre-mortem: chương trình treo, không có cách dừng | Deferred: A7/A8 (mục Rủi ro) |
| 4 | Error flow: mã thoát khác 0 bị hiện như lỗi | Clarified rule: REQ-006, bất biến ở mục 5 |
| 5 | Boundary: thả nhiều file, file sai đuôi, file bị xóa giữa chừng | Clarified rule: REQ-001, REQ-002 |
| 6 | State: runtime hỏng giữa hai lần chạy | Clarified rule: REQ-003 dẫn chiếu `embed-wine` REQ-020 |
| 7 | Concurrency: cùng một file chạy hai lần | Approved assumption A2: hai phiên riêng (REQ-008) |
| 8 | Lifecycle: thoát WinNest khi chương trình còn chạy, log bị cắt | Clarified rule: REQ-009; cách làm chờ PLAN, điều kiện dừng Q14 |
| 9 | Lifecycle: phiên cũ sau khi mở lại WinNest | Clarified rule: REQ-010 (S7a); hệ quả về dừng chương trình deferred A7/A8 |
| 10 | Ẩn tên: hộp thoại tự hiện chưa kiểm | Blocking-at-PLAN: REQ-012 với điều kiện dừng ở mục 9 |
| 11 | Ẩn tên: Dock, Cmd+Tab, menu | Deferred: đóng gói app; ghi ở Giới hạn đã biết |
| 12 | Không ghi nhớ được xác nhận thông báo | Approved assumption (Human giữ khi duyệt lint, 2026-12-04): vẫn chạy lần đó, hiện lại lần sau (REQ-004) |
| 14 | Mục được chọn là gói hoặc alias | Clarified rule (Human, lint L-06; CONTEXT Q21): gói bị từ chối; alias tới `.exe` chạy file gốc; alias tới thư mục được quét; alias hỏng hoặc sai đích bị từ chối. Hành vi alias chưa kiểm (AC-19, AC-20) |
| 15 | Người dùng không biết file nào là chương trình chính | Clarified rule (CONTEXT v0.2.0): chọn thư mục, danh sách có gợi ý, không tự chạy (REQ-013, REQ-014) |
| 16 | Gợi ý đưa file gỡ cài đặt lên đầu | Clarified rule: quy tắc gợi ý mục 5; AC-31 |
| 17 | Quét vòng lặp qua symlink, hoặc thư mục rất lớn | Clarified rule: không đi theo alias, symlink; giới hạn NFR-05 (giá trị tạm) |
| 18 | Từ chối quyền bị hiểu là thư mục trống | Clarified rule: REQ-016 (CONTEXT Q20) |
| 19 | Đưa mục mới khi đang quét hoặc đang chọn | Clarified rule (Human, lint L3-06): REQ-017 |
| 20 | File phụ nằm trong thư mục `updater`, `redist` vẫn được gợi ý | Clarified rule (Human, lint L3-04): xét cả tên thư mục trên đường dẫn, trong phạm vi thư mục được chọn |
| 13 | Đường dẫn tiếng Việt, có dấu cách | Approved assumption A4: NFR-04, AC-16 (chưa kiểm) |

---

## Changelog

### v0.2.1 (2026-12-05) — DRAFT, chờ review

- Khớp `embed-wine` SPEC v1.2.2, không thêm hành vi: REQ-006, REQ-009 nêu ngoại lệ cho phiên bị bỏ output và lỗi ghi; bảng Error Handling tách ba trường hợp lỗi log; sửa AC-09, AC-12; thêm giới hạn về log; cập nhật dẫn chiếu phiên bản, tên task và bỏ rủi ro câu chữ `embed-wine` REQ-020 đã xử lý. Theo CONTEXT v0.2.1: REQ-007, AC-10 thêm mô tả sự cố; REQ-011, AC-14 nêu che secret.

### v0.2.0 (2026-12-04) — DRAFT, chờ review

- Theo CONTEXT v0.2.0 (APPROVED, nang, 2026-12-04T21:48:26+07:00): thêm REQ-013 đến REQ-016 (quét thư mục, danh sách chọn có gợi ý, không có file `.exe`, không đọc được thư mục), NFR-05, quy tắc gợi ý và FolderScan ở mục 5, AC-26 đến AC-40; sửa REQ-001 (thư mục chuyển sang REQ-013, gói vẫn bị từ chối), REQ-002 (nhiều mục), REQ-003 (tắt cả chọn thư mục); sửa AC-05, AC-06, AC-18, AC-20; thêm Out of Scope và rủi ro.
- Hai báo cáo lint trước (`lint-wine-run-exe.md`, `lint-wine-run-exe-r2.md`) áp dụng cho v0.1.0; v0.2.0 cần lint lại.
- Sửa theo lint lượt 3 đã duyệt (`lint-wine-run-exe-r3.md`, nang, 2026-12-04T21:52:57+07:00): L3-02 (đếm cả file và thư mục), L3-03 (giữ thứ tự gợi ý), L3-04 (xét tên thư mục trên đường dẫn), L3-05 (bỏ qua file, thư mục ẩn), L3-06 (thêm REQ-017), N-01 (câu REQ-009); thêm AC-41 đến AC-45, sửa AC-26.

### v0.1.0 (2026-12-04) — DRAFT

- Tạo SPEC từ CONTEXT v0.1.0 và báo cáo Q12 đã duyệt; Clarification-First S1–S8 (a), A1–A6.
- Sửa theo lint đã duyệt (`.sdd/reviews/lint-wine-run-exe.md`): L-01 (REQ-009), L-02 (REQ-011), L-03 (REQ-012), L-05 (REQ-006), L-06 (REQ-001 thư mục, gói, alias), L-07 (AC-21 đến AC-25); thêm AC-18 đến AC-20. L-04, L-08 để PLAN.

---

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: khớp `embed-wine` SPEC v1.2.2 (audit `audit-sdd-fix-embed-wine.md` W-01, W-02). REQ-006: phiên bị bỏ output không có đường tới log. REQ-009: ngoại lệ cho phiên bị bỏ output và phần không ghi được do lỗi ghi. REQ-007, AC-10: thêm mô tả sự cố; REQ-011, AC-14: che secret giữ nguyên (đều là đòi hỏi sẵn có của `embed-wine`). Error Handling, AC-09, AC-12, dẫn chiếu, rủi ro. Bump `patch`.
- Feature Lock boundary affected: no change. REQ-009 hứa hẹp hơn trước; chưa có code.
- Material state-change classification: none.
- Downstream artifacts invalidated: review SPEC v0.2.0; PLAN v0.1.0 (cập nhật cùng đợt); TASKS v1.1.0 (dẫn chiếu phiên bản cũ; T005, T010, T012 cần khớp). CONTEXT sửa cùng đợt (v0.2.1).
- Required trace, test, and sync actions: `/sdd-lint --feature=wine-run-exe`; `/sdd-sync --feature=wine-run-exe`; `/sdd-trace` khi có code.
- Review follow-up: Human review CONTEXT v0.2.1, SPEC v0.2.1, PLAN v0.2.0, TASKS v1.1.1.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 DRAFT
- Recommendation: Duyệt CONTEXT v0.2.1 trước, rồi SPEC này, PLAN, TASKS. Ghi ngoại lệ độ dài khi duyệt.
- Evidence: `embed-wine` SPEC v1.2.2 APPROVED & LOCKED (REQ-018, NFR-08, Giới hạn đã biết); PLAN v1.1.0, TASKS v1.1.0 APPROVED; `audit-sdd-fix-embed-wine.md`; lint lượt 5 (`lint-wine-run-exe-r5.md`).
- Risks and assumptions: Assumption: phiên bị bỏ output không hiện đường tới log. SPEC dài hơn giới hạn 300 dòng (đã quá từ v0.2.0); Human đồng ý ngoại lệ cho bản này, việc tách gọn ghi ở `.sdd/reviews/embed-wine-pending-changes.md` mục 11. Chưa kiểm: REQ-009, REQ-012 qua WinNest, hành vi alias, giá trị quét, macOS hỏi quyền.
- Alternatives considered: Giữ nguyên REQ-009 "ghi đầy đủ" không ngoại lệ (mâu thuẫn `embed-wine` REQ-018); vẫn hiện đường tới file log dở khi không ghi được phần đầu (`embed-wine` nói bỏ output).
- Required human decision: Approve hoặc REVISE SPEC v0.2.1, gồm ngoại lệ độ dài.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt SPEC wine-run-exe v0.2.1; chấp nhận ngoại lệ SPEC dài quá 300 dòng cho bản này, tách gọn ở lượt riêng
- Reviewer: nang
- Reviewed at: 2026-12-05T09:35:21+07:00
- Follow-up: Duyệt PLAN wine-run-exe v0.2.0

Lần duyệt trước (v0.2.0): APPROVED, nang, 2026-12-04T21:55:20+07:00, "Duyet SPEC wine-run-exe v0.2.0, giu cach xu ly thu muc khong doc duoc o REQ-017. REQ-012, hanh vi alias, cac gia tri tam ve quet thu muc va viec macOS hoi quyen chua kiem chung"; hết hiệu lực do cập nhật v0.2.1.
