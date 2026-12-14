# SPEC — pe-header-analysis

# Version: 0.2.0
# Status: APPROVED & LOCKED
# Feature: pe-header-analysis
# Depth: DETAILED
# Risk posture: elevated
# Ngày tạo: 2026-12-08
# Ngày cập nhật: 2026-12-10

---

## 0. Nguồn và phạm vi đặc tả

- Context: `.sdd/features/pe-header-analysis/CONTEXT.md` v0.4.3, APPROVED (Bùi Ngọc Trường Giang, 2026-12-07T15:54:17+07:00). SPEC này không đổi quyết định Q1–Q17 của Context.
- Quyết định Clarification-First của Human ngày 2026-12-08: A1–A5, B1–B5, C1–C9, nguyên tắc D và phạm vi E (ghi ở mục 10).
- Quyết định Clarification-First của `/sdd-update` v0.2.0, Human ngày 2026-12-10: C-1 đến C-6, T-1 đến T-3, E-1 (ghi ở mục 10).
- Architecture Profile: `.sdd/architecture-profile.md` APPROVED (Swift 6 + SwiftUI, macOS 26.0, arm64; layer là SPM target). SPEC chỉ mô tả behavior, data contract, error và NFR; không chọn parser, package, định dạng lưu trữ hay cách hiện thực. Binding lưu trữ Analysis History: dòng “Lưu trạng thái cục bộ” ở mục 3 của profile (file JSON `Codable` trong Application Support, ghi an toàn khi app thoát đột ngột); Tech Lead nang xác nhận binding này áp dụng cho Analysis History (Human Bùi Ngọc Trường Giang truyền đạt ngày 2026-12-09, T-3). Cách ghi nguyên tử cụ thể chốt ở PLAN.
- Evidence về bản Wine ghim: `.sdd/reviews/verify-embed-wine-2026-12-04.md` (Gcenx Wine 11.21; có `lib/wine/x86_64-windows/` và `lib/wine/i386-windows/`; Notepad 64-bit đi kèm Wine đã chạy và mở được cửa sổ; `share/wine/mono` và `share/wine/gecko` có file nhưng chưa chạy thử; chưa chạy thử chương trình 32-bit).
- Phụ thuộc:
  - `wine-run-exe` SPEC v0.2.1 APPROVED & LOCKED (REQ-001 nhận file và alias, REQ-003 runtime chưa sẵn sàng, REQ-004 thông báo truy cập file, REQ-013, REQ-014 quét thư mục và danh sách chọn), TASKS v1.1.1 (T002 `RunIntakeUseCase`, T004 bắt đầu phiên, T009 giao diện chọn và kéo thả, T011 ghép vào app). Đây là luồng chạy mà feature này ghép vào (C-1).
  - `embed-wine` SPEC v1.2.2 APPROVED & LOCKED (REQ-017 khởi chạy, REQ-018 log, REQ-019, REQ-023 bản cũ, REQ-025 không hiện tên Wine, mục 5 Dữ liệu người dùng), TASKS v1.1.0 (T009a `LaunchUseCase`).
  - Chưa có code ở cả hai feature.

---

## 1. Context & Goal

Trước khi WinNest chạy một file `.exe` do người dùng chọn, feature đọc tĩnh các phần PE cần thiết và trình bày ba loại thông tin tách biệt:

1. **Facts** — dữ kiện đọc trực tiếp từ file PE.
2. **Assessment** — nhận định dựa trên Facts và evidence của bản Wine; mỗi nhận định có evidence, mức tin cậy riêng và giới hạn suy luận.
3. **Execution Preconditions** — điều kiện vận hành phải đạt trước khi chạy: cấu trúc PE bắt buộc đạt, Analysis History khả dụng và đã lưu kết quả, SHA-256 không đổi.

Ba loại không được gộp thành một trạng thái tương thích chung. Mục tiêu là giúp người dùng quyết định “Thử chạy” hay “Hủy” dựa trên căn cứ; WinNest không bảo đảm file chạy được và không tuyên bố file an toàn.

---

## 2. Actors & Roles

| Actor | Vai trò và quyền |
| :--- | :--- |
| Người dùng WinNest | Chọn file, xem kết quả, xác nhận liên kết ứng dụng, chọn “Thử chạy”/“Hủy”, xem và xóa Analysis History của mình. Là người dùng duy nhất của máy/tài khoản macOS đang chạy WinNest. |
| WinNest (feature này) | Phân tích tĩnh, đánh giá theo quy tắc R1–R3, quản lý Application ID và Analysis History, kiểm tra Execution Preconditions, chuyển file đã xác minh cho bước bắt đầu phiên chạy của `wine-run-exe`. |
| `wine-run-exe` | Nhận file từ nút chọn, kéo thả hoặc danh sách sau khi quét thư mục; kiểm tra đầu vào (REQ-001 của `wine-run-exe`); hiện thông báo truy cập file; bắt đầu và theo dõi phiên chạy. Không tham gia phân tích hay quyết định. |
| `embed-wine` | Khởi chạy file qua thành phần tương thích (REQ-017 của `embed-wine`) khi `wine-run-exe` bắt đầu phiên. Không tham gia phân tích hay quyết định. |

Phân quyền (`SEC-02`): WinNest là ứng dụng desktop một người dùng. Quyền xem/xóa Analysis History là quyền của tài khoản macOS sở hữu dữ liệu ứng dụng; feature không thêm cơ chế đăng nhập hay phân quyền riêng.

---

## 3. Functional Requirements

### 3.1 Phiên phân tích

#### REQ-001: Phân tích tĩnh trước khi chạy

WHEN người dùng đưa một file vào để chạy bằng bất kỳ cách nào của `wine-run-exe` (nút chọn file, kéo thả, hoặc chọn từ danh sách sau khi quét thư mục) và file đã qua kiểm tra đầu vào theo `wine-run-exe` REQ-001, WinNest SHALL phân tích tĩnh file đó trước khi cho phép “Thử chạy”, không thực thi file hay mã của file, không gửi file hoặc metadata ra khỏi máy, và SHALL không bắt đầu phiên chạy của `wine-run-exe` cho file đó cho tới khi người dùng chọn “Thử chạy” và đạt REQ-036 đến REQ-038. *(C-1, C-2)*

WHILE `wine-run-exe` tắt việc đưa file vào vì runtime chưa sẵn sàng (`wine-run-exe` REQ-003), WinNest SHALL không bắt đầu phiên phân tích nào. *(C-5)*

#### REQ-002: Không mở hoặc đọc được file

IF WinNest không mở hoặc không đọc được file (không có quyền, file đã bị xóa, file chưa tải về máy, lỗi đọc), hoặc lỗi đọc khiến không thực hiện được các kiểm tra S1–S5 (khác với kiểm tra thực hiện được nhưng không đạt), THEN WinNest SHALL hiển thị trạng thái “Không phân tích được” kèm nguyên nhân nếu xác định được, phân biệt rõ với trạng thái “PE không hợp lệ” (REQ-006), SHALL không hiển thị bước liên kết ứng dụng, SHALL không tạo Application ID, SHALL không lưu Analysis History và SHALL không bật “Thử chạy”.

#### REQ-003: Một phiên phân tích tại một thời điểm

WHILE một phiên phân tích chưa kết thúc, WHEN người dùng chọn file khác, WinNest SHALL hủy phiên cũ, loại bỏ kết quả tạm chưa lưu của phiên cũ và bắt đầu phiên mới. Kết quả của phiên cũ đã lưu vào Analysis History trước đó được giữ nguyên. Phiên phân tích độc lập với phiên chạy của `wine-run-exe`: khi bắt đầu, hủy hoặc kết thúc một phiên phân tích, WinNest SHALL không dừng và không thay đổi trạng thái của phiên chạy nào đã bắt đầu (`wine-run-exe` REQ-008 cho phép nhiều phiên chạy cùng lúc). *(E-1)*

#### REQ-004: Symlink và alias macOS

WHEN file người dùng chọn là symlink, WinNest SHALL lưu và hiển thị đường dẫn người dùng đã chọn, và SHALL đọc nội dung của file đích. IF không phân giải hoặc không đọc được file đích, THEN WinNest SHALL xử lý theo REQ-002. WHEN mục người dùng đưa vào là alias macOS đã được `wine-run-exe` REQ-001 phân giải tới một file `.exe` gốc, WinNest SHALL phân tích, tính SHA-256 và kiểm tra định danh theo REQ-038 trên file gốc, và SHALL lưu, hiển thị đường dẫn của file gốc làm File Path, khớp với file mà `wine-run-exe` sẽ chạy. Alias hỏng bị `wine-run-exe` REQ-001 từ chối trước khi tới bước phân tích. *(C-3)*

### 3.2 Kiểm tra cấu trúc PE bắt buộc

#### REQ-005: Bộ kiểm tra cấu trúc bắt buộc

The WinNest PE analyzer SHALL đánh giá lần lượt các kiểm tra sau; mọi phép tính offset và kích thước SHALL dùng số nguyên không dấu 64-bit có kiểm tra tràn số, và mọi vùng đọc SHALL nằm trọn trong kích thước file:

| ID | Kiểm tra | Đạt khi |
| :--- | :--- | :--- |
| S1 | DOS header | File có ít nhất 64 byte, 2 byte đầu là `MZ`, đọc được `e_lfanew` (4 byte, little-endian) tại offset `0x3C`. |
| S2 | PE signature | `e_lfanew + 4` không tràn số, không vượt kích thước file, và 4 byte tại `e_lfanew` là `PE\0\0`. |
| S3 | COFF header | 20 byte COFF header ngay sau PE signature nằm trọn trong file. |
| S4 | Optional Header | Vùng `SizeOfOptionalHeader` nằm trọn trong file; `Magic` là `0x10B` (PE32) hoặc `0x20B` (PE32+); `SizeOfOptionalHeader` không nhỏ hơn phần cố định của magic đó (96 byte với PE32, 112 byte với PE32+); `NumberOfRvaAndSizes × 8` byte của mảng Data Directory nằm trong `SizeOfOptionalHeader`. |
| S5 | Section table | `NumberOfSections × 40` byte của section table ngay sau Optional Header không tràn số và nằm trọn trong file. |

Kiểm tra sau chỉ chạy khi kiểm tra trước đạt. Đạt S1–S5 không có nghĩa file an toàn hay chạy được.

> Phân định đã chốt (O-6, Human 2026-12-08): “bảng/cấu trúc sẽ đọc nằm trong giới hạn” của Context Q1 gồm các cấu trúc PE cốt lõi bắt buộc: DOS header, PE signature, COFF header, Optional Header (gồm mảng Data Directory) và section table; lỗi ở các cấu trúc này xử lý theo REQ-006. Vùng dữ liệu tùy chọn mà Import, Delay Import hoặc CLR Runtime Header trỏ tới không phải cấu trúc bắt buộc; không đọc đầy đủ được (kể cả nằm ngoài file) thì xử lý theo REQ-016, không phải lỗi cấu trúc.

#### REQ-006: Kiểm tra cấu trúc không đạt

IF một kiểm tra S1–S5 không đạt, THEN WinNest SHALL hiển thị trạng thái “PE không hợp lệ” kèm ID và mô tả từng kiểm tra không đạt, SHALL giữ các dữ kiện đã đọc được trước điểm lỗi, SHALL không bật “Thử chạy”, và SHALL không diễn giải kết quả này là “an toàn” hay “không tương thích”.

### 3.3 Facts

#### REQ-007: Dữ kiện đọc trực tiếp

WHEN S1–S5 đạt, WinNest SHALL đọc và hiển thị như dữ kiện (Facts), tách khỏi Assessment:

| ID | Dữ kiện | Nguồn |
| :--- | :--- | :--- |
| F1 | `Machine` (giá trị số và tên nếu nhận diện được) | COFF header |
| F2 | Định dạng Optional Header: PE32 hoặc PE32+ | `Magic` |
| F3 | Cờ `IMAGE_FILE_DLL` có bật hay không | COFF `Characteristics` |
| F4 | Danh sách DLL trong Import Table; với mỗi DLL: tên, số hàm import, có import theo ordinal hay không | Data Directory 1 |
| F5 | Danh sách DLL trong Delay Import; với mỗi DLL: tên, số hàm import, có import theo ordinal hay không | Data Directory 13 |
| F6 | Có CLR Runtime Header hay không | Data Directory 14 |

Data Directory có RVA và size bằng 0 SHALL được báo là “không có”. Data Directory có chỉ số lớn hơn hoặc bằng `NumberOfRvaAndSizes` SHALL được báo là “không có”.

#### REQ-008: Tên DLL đặc biệt và import theo ordinal

WHEN Import hoặc Delay Import chứa DLL dạng `api-ms-win-*` hoặc `ext-ms-*`, hàm import theo ordinal, hoặc giá trị forwarder chain khác 0, WinNest SHALL chỉ hiển thị dữ kiện như đọc được, SHALL không suy luận tương thích từ các dữ kiện này.

### 3.4 Assessment

#### REQ-009: Cấu trúc một nhận định

The WinNest assessment engine SHALL tạo mỗi nhận định với đủ các phần: ID quy tắc (R1, R2, R3, R-IMP, R-DLL hoặc R-ARCH), nội dung nhận định, các Fact được dùng, evidence (tài liệu và phiên bản thành phần tương thích của evidence), một mức tin cậy riêng cho nhận định đó, và giới hạn suy luận. Mức tin cậy SHALL không gộp thành một mức chung cho cả file.

#### REQ-010: Tiêu chí mức tin cậy

The WinNest assessment engine SHALL gán mức tin cậy theo đúng tiêu chí sau:

| Mức | Tiêu chí |
| :--- | :--- |
| `cao` | Fact đọc trực tiếp từ file, và có evidence chạy thành công trên đúng phiên bản Wine sẽ dùng để chạy. |
| `trung bình` | Fact đọc trực tiếp từ file, và có evidence tĩnh (thành phần có trong gói) từ đúng phiên bản Wine sẽ dùng để chạy. |
| `thấp` | Evidence gián tiếp, tài liệu, hoặc kết quả từ phiên bản Wine khác. |
| “chưa đủ dữ liệu” | Thiếu Fact thiết yếu cho nhận định, hoặc không có evidence nào thỏa tiêu chí của mức `cao`, `trung bình` hoặc `thấp` ở trên. |

Mức tin cậy là độ chắc chắn của nhận định, không phải xác suất chạy thành công.

#### REQ-011: Phiên bản Wine khác với evidence

IF phiên bản Wine sẽ dùng để chạy khác phiên bản Wine trong evidence của quy tắc (ví dụ sau khi `embed-wine` đổi bản ghim, hoặc đang chạy bản cũ theo `embed-wine` REQ-019, REQ-023), THEN WinNest SHALL hạ mức tin cậy của nhận định đó xuống `thấp` theo REQ-010 và SHALL nêu rõ trong giới hạn suy luận rằng evidence đến từ phiên bản Wine khác. IF không xác định được phiên bản Wine sẽ dùng để chạy, THEN nhận định SHALL là “chưa đủ dữ liệu”.

#### REQ-012: R1 — x64 + PE32+

WHEN F1 là `IMAGE_FILE_MACHINE_AMD64` (`0x8664`) và F2 là PE32+, WinNest SHALL tạo nhận định “kiến trúc thuộc dạng thành phần tương thích hiện tại chạy được” ở mức `cao`, evidence: Notepad 64-bit đi kèm Gcenx Wine 11.21 đã chạy (`verify-embed-wine-2026-12-04`; hiển thị theo REQ-043), giới hạn suy luận: chỉ nói về dạng kiến trúc, không có nghĩa toàn bộ ứng dụng chạy được.

#### REQ-013: R2 — x86 + PE32

WHEN F1 là `IMAGE_FILE_MACHINE_I386` (`0x14C`) và F2 là PE32, WinNest SHALL tạo nhận định “thành phần tương thích hiện tại có phần hỗ trợ kiến trúc này” ở mức `trung bình`, evidence: có `lib/wine/i386-windows/` trong Gcenx Wine 11.21 (hiển thị theo REQ-043), giới hạn suy luận: chưa có evidence chạy thực tế chương trình 32-bit và không có nghĩa ứng dụng chạy được.

#### REQ-014: R-ARCH — kiến trúc không khớp hoặc ngoài phạm vi

IF F1 và F2 không thuộc hai cặp của R1, R2 (gồm `Machine` không khớp `Magic`, ARM, ARM64 hoặc kiến trúc khác), THEN WinNest SHALL tạo nhận định kiến trúc ở trạng thái “chưa đủ dữ liệu”, SHALL nêu cặp giá trị đã đọc, và SHALL không dùng kết quả này làm điều kiện chặn “Thử chạy”.

#### REQ-015: R3 — CLR Runtime Header

WHEN F6 cho thấy có CLR Runtime Header, WinNest SHALL hiển thị dữ kiện “ứng dụng .NET” và tạo nhận định “thành phần tương thích hiện tại có kèm thành phần hỗ trợ .NET” ở mức `trung bình`, evidence: có `share/wine/mono` trong Gcenx Wine 11.21 (hiển thị theo REQ-043), giới hạn suy luận: chưa kiểm chứng chạy ứng dụng .NET và chưa xác định được phiên bản .NET được hỗ trợ.

#### REQ-016: Lỗi đọc thành phần không thiết yếu

IF vùng dữ liệu mà Import Table, Delay Import hoặc CLR Runtime Header trỏ tới không ánh xạ được vào section nào, nằm ngoài file, tràn số, hoặc một mục riêng lẻ không đọc được, THEN WinNest SHALL giữ các mục đã đọc và xác thực được, SHALL đánh dấu “chưa đủ dữ liệu” chỉ cho Fact và nhận định phụ thuộc phần bị lỗi, SHALL không làm mất dữ kiện hợp lệ đã đọc ở các phần khác (gồm các Data Directory còn lại), và SHALL không coi đây là lỗi cấu trúc bắt buộc.

#### REQ-017: Vượt giới hạn đọc

IF Import Table và Delay Import cộng lại có hơn 4.096 descriptor, hoặc tổng số hàm import vượt 65.536, hoặc một tên DLL dài hơn 256 byte, THEN WinNest SHALL dừng đọc phần vượt giới hạn, SHALL giữ phần đã đọc trong giới hạn, SHALL đánh dấu “chưa đủ dữ liệu” cho phần liên quan kèm lý do “vượt giới hạn đọc”, và SHALL không coi đây là lỗi cấu trúc bắt buộc.

#### REQ-018: R-IMP — Import và Delay Import

WHEN F4 hoặc F5 có dữ liệu, WinNest SHALL chỉ hiển thị tên DLL đọc được như dữ kiện và SHALL tạo nhận định tương thích của dependency ở trạng thái “chưa đủ dữ liệu”, giới hạn suy luận: v1 không đối chiếu tên DLL với nội dung bản Wine.

#### REQ-019: R-DLL — file khai báo là DLL

WHEN F3 cho thấy cờ `IMAGE_FILE_DLL` bật, WinNest SHALL hiển thị dữ kiện “file khai báo là DLL, không phải chương trình” kèm cảnh báo, SHALL tạo nhận định tương thích ở trạng thái “chưa đủ dữ liệu”, và SHALL không coi đây là lỗi cấu trúc bắt buộc hay điều kiện chặn “Thử chạy”.

#### REQ-020: Không gộp và không tuyên bố an toàn

The WinNest result view SHALL trình bày Facts, Assessment và Execution Preconditions thành ba phần riêng, SHALL không hiển thị một điểm hoặc trạng thái tương thích tổng hợp, và SHALL không dùng từ ngữ khẳng định file an toàn, không có malware hoặc chắc chắn chạy được.

### 3.5 SHA-256

#### REQ-021: Tính SHA-256 theo luồng

WHEN phiên phân tích bắt đầu và file đọc được, WinNest SHALL tính SHA-256 của nội dung file bằng cách đọc theo luồng, SHALL hiển thị tiến trình và SHALL cho phép hủy.

#### REQ-022: Hủy hoặc lỗi khi tính SHA-256

IF người dùng hủy trong lúc tính SHA-256, THEN WinNest SHALL loại bỏ kết quả tạm của phiên, SHALL không dùng giá trị hash chưa hoàn thành, SHALL không lưu History và SHALL không chạy EXE. IF S1–S5 đạt nhưng việc đọc lỗi trong lúc tính SHA-256, THEN WinNest SHALL chuyển phiên sang trạng thái “Không phân tích được”, SHALL thông báo không thể hoàn tất phân tích vì không tính được SHA-256, SHALL không hiển thị bước liên kết ứng dụng, SHALL không tạo Application ID, SHALL không lưu Analysis History, SHALL không bật “Thử chạy”, và SHALL không dùng SHA-256 “chưa biết” cho kết quả hợp lệ. IF kiểm tra S1–S5 không đạt và việc đọc lỗi trong lúc tính SHA-256, THEN SHA-256 SHALL được ghi là “chưa biết” trong kết quả “PE không hợp lệ” theo REQ-029 (Context Q16).

### 3.6 Liên kết ứng dụng

#### REQ-023: Bước liên kết ứng dụng

WHEN phiên phân tích hoàn tất với trạng thái “Đã phân tích” hoặc “PE không hợp lệ”, WinNest SHALL hiển thị kết quả cùng bước chọn ứng dụng gồm: danh sách ứng dụng hiện có, lựa chọn thêm ứng dụng mới và lựa chọn hủy (với “PE không hợp lệ”: bỏ qua). Phiên chỉ hoàn tất với trạng thái “Đã phân tích” khi đọc PE header thành công (S1–S5 đạt, Facts và Assessment đã tạo) và SHA-256 đã tính xong (REQ-021); phiên hoàn tất với trạng thái “PE không hợp lệ” khi đã đánh giá xong S1–S5 và việc tính SHA-256 đã kết thúc (tính xong, hoặc “chưa biết” theo REQ-022, REQ-029). SHA-256 “chưa biết” chỉ được phép ở nhánh “PE không hợp lệ” (Context Q16); S1–S5 đạt mà SHA-256 thất bại thì phiên không hoàn tất và xử lý theo REQ-022. *(W-05, Human xác nhận 2026-12-08.)* WHEN File Path hiện tại khớp File Path đã lưu trong một History result của một Application ID, WinNest SHALL chọn sẵn ứng dụng đó làm gợi ý và người dùng SHALL vẫn phải xác nhận; người dùng có thể đổi sang ứng dụng khác hoặc thêm ứng dụng mới.

#### REQ-024: Thêm ứng dụng mới

WHEN người dùng chọn thêm ứng dụng mới và xác nhận, WinNest SHALL tạo Application ID mới do WinNest quản lý với tên hiển thị ban đầu là tên file EXE. WinNest SHALL không tự liên kết theo tên, File Path hoặc SHA-256; cùng SHA-256 được phép thuộc nhiều Application ID. Việc tạo Application mới và lưu result đầu tiên của nó SHALL là một thao tác duy nhất: hoặc cả hai được ghi, hoặc không có gì được ghi. IF lưu result đầu tiên của Application mới thất bại hoặc không xác nhận được đã lưu, THEN WinNest SHALL hoàn tác việc tạo Application đó, SHALL không để lại Application ID, ứng dụng rỗng hay dữ liệu dở dang, và SHALL báo lỗi theo REQ-027; lần thử lưu lại SHALL dùng cùng Result ID và cùng Application ID dự kiến để không tạo bản trùng.

#### REQ-025: Hủy hoặc bỏ qua liên kết

IF người dùng hủy bước liên kết (hoặc bỏ qua với “PE không hợp lệ”), THEN WinNest SHALL loại bỏ kết quả tạm, SHALL không tạo Application ID, SHALL không lưu History và SHALL không chạy EXE.

### 3.7 Analysis History

#### REQ-026: Lưu History sau khi xác nhận

WHEN người dùng xác nhận liên kết, WinNest SHALL lưu kết quả vào Analysis History của Application ID đó dưới dạng một result mới, idempotent theo Result ID được tạo khi phiên phân tích bắt đầu. Mỗi phiên phân tích tạo một result riêng; WinNest SHALL không ghi đè hay gộp result kể cả khi Application ID, File Path và SHA-256 trùng result cũ.

#### REQ-027: Lưu History thất bại hoặc chưa rõ kết quả

IF lưu thất bại hoặc không xác nhận được đã lưu, THEN WinNest SHALL báo lỗi, SHALL không tuyên bố lưu thành công, SHALL không chạy EXE, SHALL giữ kết quả tạm trong phiên và cho phép thử lưu lại với cùng Result ID; lần thử lại SHALL không tạo bản ghi trùng.

#### REQ-028: Đóng phiên khi chưa lưu

WHEN người dùng đóng hoặc hủy phiên khi kết quả chưa được lưu, WinNest SHALL loại bỏ kết quả tạm, SHALL không lưu History và SHALL không chạy EXE; lần chọn sau SHALL phân tích lại từ đầu.

#### REQ-029: Result lỗi tối thiểu khi PE không hợp lệ

WHEN kết quả có trạng thái “PE không hợp lệ” và người dùng xác nhận liên kết, WinNest SHALL lưu một result lỗi tối thiểu gồm: Result ID, Application ID, thời điểm, File Path và SHA-256 (trường không đọc được ghi “chưa biết”), trạng thái “PE không hợp lệ”, danh sách kiểm tra không đạt, và các Fact đọc được trước điểm lỗi. Result lỗi SHALL không chứa parser dump hay nội dung file.

#### REQ-030: Xem History

WHEN người dùng mở History của một ứng dụng, WinNest SHALL hiển thị các result theo thời gian phân tích, mỗi result gồm File Path đầy đủ, SHA-256, thời điểm, trạng thái, Facts, Assessment đã lưu và phiên bản thành phần tương thích của evidence. IF không đọc được History, THEN WinNest SHALL xử lý theo REQ-033.

#### REQ-031: Xóa một result

WHEN người dùng xóa một result riêng lẻ, WinNest SHALL xóa result đó ngay, không hỏi xác nhận và không có hoàn tác. IF xóa thất bại, THEN WinNest SHALL báo lỗi và result SHALL còn nguyên.

#### REQ-032: Xóa toàn bộ History của một ứng dụng

WHEN người dùng yêu cầu xóa toàn bộ History của một ứng dụng, WinNest SHALL hiển thị bước xác nhận cuối nêu tên ứng dụng và số result sẽ bị xóa; WHEN người dùng xác nhận, WinNest SHALL xóa mọi result của ứng dụng đó và SHALL giữ Application ID cùng tên hiển thị. IF người dùng không xác nhận, THEN WinNest SHALL không xóa gì. IF xóa thất bại, THEN WinNest SHALL báo lỗi và History của ứng dụng SHALL còn nguyên như trước thao tác.

#### REQ-033: History bị hỏng

IF file Analysis History tồn tại nhưng không đọc hoặc không giải mã được, THEN WinNest SHALL hiển thị thông báo lỗi nêu: Analysis History bị lỗi, vị trí file bị lỗi (để người dùng khôi phục thủ công), file không bị ghi đè hay tự động thay thế, và các chức năng bị hạn chế (không liên kết ứng dụng, không lưu kết quả, không “Thử chạy”) trong khi phân tích và xem kết quả vẫn dùng được; SHALL không sửa, không ghi đè, không xóa, không đổi tên file đó, SHALL không tự tạo History mới, SHALL không hiển thị bước liên kết ứng dụng, SHALL không lưu result nào và SHALL không bật “Thử chạy” cho bất kỳ EXE nào cho đến khi History đọc được trở lại. WHILE History ở trạng thái hỏng, WinNest SHALL vẫn cho phép chọn file, phân tích và hiển thị kết quả phân tích (Facts, Assessment, Execution Preconditions).

#### REQ-034: History chưa tồn tại

WHEN WinNest cần History nhưng file Analysis History chưa tồn tại, WinNest SHALL coi History là rỗng, SHALL không coi đây là History hỏng, SHALL hoạt động bình thường và tạo History ở lần lưu đầu tiên. *(A-2, Human xác nhận 2026-12-08.)*

#### REQ-035: Bảo vệ History

WinNest SHALL chỉ xóa dữ liệu Analysis History qua REQ-031 hoặc REQ-032; các luồng khác của WinNest (gồm cài, tải lại, rollback Wine runtime) SHALL không xóa hay ghi đè Analysis History.

### 3.8 Execution Preconditions và chạy

#### REQ-036: Điều kiện bật “Thử chạy”

WinNest SHALL chỉ bật “Thử chạy” khi đạt đủ Execution Preconditions:

| ID | Điều kiện | Nguồn phê duyệt |
| :--- | :--- | :--- |
| EP-1 | File đọc được (REQ-002) và S1–S5 đạt (REQ-005). | Context Q1, Q4; C1 |
| EP-2 | SHA-256 lúc phân tích đã tính xong (REQ-021). | A3 (cần hash lúc phân tích để so lúc chạy); Context Q16, B2 |
| EP-3 | Analysis History đọc được, không ở trạng thái hỏng (REQ-033); History chưa tồn tại không tính là hỏng (REQ-034). | A4, O-5 |
| EP-4 | Result của phiên này đã được lưu và xác nhận (REQ-026). | Context Q15, C9 |
| EP-5 | Kiểm tra toàn vẹn lúc chạy đạt (REQ-038). | A3, O-1 |

Phân định với Context Q4 (O-2, Human 2026-12-08): Q4 quy định điều kiện chặn dựa trên kết quả đánh giá cấu trúc PE (EP-1). EP-2 đến EP-5 là Execution Preconditions, nhóm điều kiện vận hành riêng do Human phê duyệt rõ ràng (A3, A4, C1, cùng Q15 đã có trong Context). WinNest SHALL không thêm điều kiện chặn nào khác: Assessment, kiến trúc ngoài phạm vi, “chưa đủ dữ liệu”, cờ DLL và mọi metadata khác SHALL không chặn “Thử chạy”. Điều kiện riêng của `wine-run-exe` và `embed-wine` (runtime sẵn sàng theo `wine-run-exe` REQ-003, thông báo truy cập file theo `wine-run-exe` REQ-004) vẫn áp dụng theo SPEC của các feature đó.

#### REQ-037: Lựa chọn của người dùng

WHEN kết quả đã lưu, WinNest SHALL cho người dùng chọn “Thử chạy” hoặc “Hủy” và SHALL không tự chạy. WHEN người dùng chọn “Hủy”, WinNest SHALL không chạy EXE và SHALL giữ result đã lưu.

#### REQ-038: EP-5 — Kiểm tra toàn vẹn ngay trước khi chạy

WHEN người dùng chọn “Thử chạy” và chưa từng xác nhận thông báo truy cập file của `wine-run-exe` REQ-004, WinNest SHALL hiện thông báo đó trước bước 1 dưới đây. IF người dùng chọn “Hủy” ở thông báo đó, THEN WinNest SHALL không chạy EXE, SHALL không thực hiện các bước dưới đây và SHALL giữ result đã lưu. *(C-4: thông báo không được hiện giữa bước 4 và lúc giao file, để không nới rộng khe hở TOCTOU.)*

WHEN người dùng đã chọn “Thử chạy” và thông báo truy cập file đã được xác nhận (lần này hoặc trước đó), WinNest SHALL thực hiện theo thứ tự:

1. Mở file theo đường dẫn đã phân tích và ghi định danh hệ thống file của file đang mở (thiết bị, inode, kích thước, thời điểm sửa đổi).
2. Tính lại SHA-256 bằng cách đọc qua chính file đang mở đó, không mở lại theo đường dẫn.
3. Sau khi tính xong, đọc lại định danh của file đang mở và định danh của file mà đường dẫn hiện trỏ tới.
4. Ngay trước khi giao đường dẫn cho bước bắt đầu phiên chạy của `wine-run-exe` (khởi chạy qua `embed-wine` REQ-017), kiểm tra lại định danh của file mà đường dẫn trỏ tới.

EP-5 chỉ đạt khi SHA-256 ở bước 2 bằng SHA-256 lúc phân tích, và mọi định danh ở bước 1, 3, 4 trùng nhau. WinNest SHALL không sao chép EXE sang thư mục khác để chạy.

> Giới hạn kỹ thuật đã được Human chấp nhận (O-1, 2026-12-08): `embed-wine` chạy bằng `<wineRoot>/bin/wine <path>`, Wine tự mở lại file theo đường dẫn sau bước 4. Khe hở giữa bước 4 và lúc Wine mở file là rủi ro TOCTOU tồn dư. WinNest SHALL không tuyên bố, trên giao diện, log hay tài liệu, rằng nội dung Wine thực tế mở được bảo đảm tuyệt đối giống nội dung đã xác minh. Kiểm tra chỉ áp dụng cho file EXE; DLL và file đi kèm cạnh EXE không được xác minh.

#### REQ-039: File thay đổi hoặc bị thay thế lúc chạy

IF SHA-256 tính lại khác SHA-256 lúc phân tích, hoặc định danh file ở các bước của REQ-038 không trùng nhau, hoặc không mở/đọc được file lúc tính lại, THEN WinNest SHALL hủy thao tác chạy, SHALL không giao file cho `wine-run-exe` (không có phiên chạy nào được bắt đầu), SHALL báo file đã thay đổi, bị thay thế hoặc không đọc được kể từ lúc phân tích, và SHALL yêu cầu phân tích lại; result đã lưu SHALL giữ nguyên.

### 3.9 Ghi log

#### REQ-040: Che đường dẫn trong log

WinNest SHALL thay chính xác tiền tố thư mục home của người dùng bằng `~` ở mọi đường dẫn được ghi vào log của feature này, và SHALL không ghi nội dung file PE vào log. Giao diện và Analysis History SHALL vẫn lưu và hiển thị đường dẫn đầy đủ.

#### REQ-041: Ghi log thao tác xóa

WHEN WinNest xóa result theo REQ-031 hoặc REQ-032, WinNest SHALL ghi một dòng log gồm loại thao tác, Application ID, số result đã xóa, thời điểm và kết quả; log SHALL không chứa File Path. *(A-3, audit của `DATA-01`, Human xác nhận 2026-12-08.)* IF ghi dòng log này thất bại, THEN WinNest SHALL vẫn hoàn tất thao tác xóa đã được người dùng xác nhận, SHALL hiển thị cảnh báo rằng đã xóa nhưng không ghi được audit log, và SHALL không báo thao tác hoàn tất bình thường.

### 3.10 Chọn file

#### REQ-042: Chỉ nhận `.exe`

WHEN người dùng mở hộp chọn file để chạy, WinNest SHALL chỉ cho chọn file có phần mở rộng `.exe`, không phân biệt chữ hoa và chữ thường (`.exe`, `.EXE`, `.Exe` đều được), theo `wine-run-exe` REQ-001. IF mục được đưa vào bằng bất kỳ cách nào (gồm kéo thả và alias) không có phần mở rộng `.exe` theo quy tắc trên, THEN WinNest SHALL không phân tích mục đó; việc từ chối và lý do hiển thị theo `wine-run-exe` REQ-001. *(C-2)*

### 3.11 Tên hiển thị

#### REQ-043: Không hiển thị tên Wine

WinNest SHALL không hiển thị chữ “Wine” hay logo Wine trên mọi màn hình, trạng thái, thông báo và hộp thoại của feature này (gồm Facts, Assessment, Execution Preconditions, History và thông báo lỗi); SHALL gọi Wine runtime là “thành phần tương thích” và chỉ hiện số phiên bản; SHALL gọi Wine Mono là “thành phần hỗ trợ .NET”; và SHALL không hiện đường dẫn bên trong thành phần tương thích (như `lib/wine/i386-windows/`, `share/wine/mono`) làm evidence trên giao diện. Quy tắc này không áp dụng cho File Path và tên file do người dùng cung cấp, nội dung log của feature này và tài liệu SDD. IF câu chữ hiển thị được ghép từ nguồn có thể chứa chữ “Wine” (thông báo của hệ thống hoặc của thành phần tương thích), THEN WinNest SHALL dùng câu chữ của WinNest thay cho nguồn đó. *(C-6, theo `embed-wine` REQ-025 và `wine-run-exe` REQ-011)*

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Thời gian đọc PE header và tạo Facts/Assessment, không tính SHA-256 | ≤ 1 giây cho file ≤ 1 GiB trên Mac dev (Apple Silicon, macOS 26). Giá trị tạm, benchmark thực tế và chỉnh qua `/sdd-update`. |
| NFR-02 | SHA-256 | Đọc theo luồng; tiến trình cập nhật ít nhất mỗi 1 giây; khi người dùng bấm hủy, giao diện tiếp nhận và phản hồi trong tối đa 1 giây; sau khi nhận yêu cầu hủy không bắt đầu lượt đọc tiếp theo, thao tác I/O đang chạy thì dừng xử lý ngay khi nó trả về; SHA-256 chưa hoàn chỉnh bị loại bỏ hoàn toàn, không dùng và không lưu. Giá trị tạm, benchmark và chỉnh qua `/sdd-update`; không cam kết mọi thao tác I/O của hệ điều hành kết thúc trong 1 giây. |
| NFR-03 | Giới hạn đọc | ≤ 4.096 descriptor (Import + Delay Import), ≤ 65.536 hàm import, tên DLL ≤ 256 byte (REQ-017). |
| NFR-04 | Kích thước file | Không đặt trần. Offset/size dùng số nguyên không dấu 64-bit có kiểm tra tràn số. Không tải toàn bộ file vào bộ nhớ để phân tích header: bộ nhớ dùng cho phân tích header không tăng theo kích thước file. |
| NFR-05 | Offline | Phân tích, đánh giá và Analysis History không tạo kết nối mạng nào. |
| NFR-06 | Che PII trong log | 0 đường dẫn chứa tiền tố thư mục home chưa thay bằng `~` trong log của feature (`SEC-01`). |
| NFR-07 | Retention | Analysis History giữ vô thời hạn cho đến khi người dùng xóa (REQ-031, REQ-032). |
| NFR-08 | Thông báo lỗi | Không lộ stack trace, chi tiết parser hay thông tin kỹ thuật thô (`ENG-02`). |

---

## 5. Data Model

*Mô tả nghiệp vụ; cấu trúc lưu trữ cụ thể xác định ở PLAN sau khi binding lưu trữ được approve.*

**Application** — ứng dụng logic do WinNest quản lý:
- Application ID (WinNest tạo, không suy ra từ tên, path hay hash)
- Tên hiển thị (ban đầu là tên file EXE; đổi tên ngoài phạm vi v1)

**AnalysisSession** (tạm, chỉ trong bộ nhớ, không lưu nếu chưa xác nhận liên kết):
- Result ID (tạo khi phiên bắt đầu; là khóa idempotent khi lưu)
- File Path người dùng chọn
- Trạng thái: đang phân tích / Đã phân tích / PE không hợp lệ / Không phân tích được / đã hủy
- Kết quả S1–S5, Facts, Assessment, SHA-256 (hoặc “chưa biết”), tiến trình hash
- Trạng thái lưu: chưa lưu / đang lưu / đã lưu / lưu thất bại hoặc chưa rõ

**AnalysisHistoryResult** (append-only, mỗi phiên một result):
- Result ID, Application ID, thời điểm phân tích
- File Path đầy đủ (là PII; xem REQ-040), SHA-256 hoặc “chưa biết”
- Trạng thái: Đã phân tích / PE không hợp lệ
- Kiểm tra cấu trúc: danh sách S1–S5 và kết quả
- Facts F1–F6 (F4, F5 lưu tên DLL, số hàm, có ordinal hay không; không lưu danh sách tên hàm) *(A-1, Human xác nhận 2026-12-08)*
- Assessment: mỗi nhận định gồm ID quy tắc, nội dung, Fact dùng, evidence, phiên bản Wine của evidence và phiên bản Wine lúc đánh giá, mức tin cậy, giới hạn suy luận
- Không lưu parser dump hay nội dung file

**Analysis History store** — trạng thái: chưa tồn tại (coi là rỗng) / đọc được / hỏng (REQ-033).

**Quy tắc tương thích v1** (dữ liệu cố định trong phiên bản app):

| ID | Điều kiện | Nhận định | Mức | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| R1 | x64 + PE32+ | Kiến trúc thuộc dạng bản Wine ghim chạy được | `cao` | Notepad 64-bit chạy trên Gcenx Wine 11.21 |
| R2 | x86 + PE32 | Bản Wine ghim có thành phần hỗ trợ kiến trúc này | `trung bình` | Có `lib/wine/i386-windows/` |
| R3 | Có CLR Runtime Header | Bản Wine ghim có kèm Wine Mono | `trung bình` | Có `share/wine/mono` |
| R-ARCH | Cặp kiến trúc khác | — | “chưa đủ dữ liệu” | Không có |
| R-IMP | Có Import/Delay Import | — | “chưa đủ dữ liệu” | Không có |
| R-DLL | Cờ `IMAGE_FILE_DLL` | Cảnh báo file là DLL | “chưa đủ dữ liệu” | Không có |

Mức trong bảng áp dụng khi phiên bản Wine sẽ dùng để chạy là Gcenx Wine 11.21; khác thì theo REQ-011.

**Dữ liệu người dùng**: Analysis History và danh sách Application là dữ liệu người dùng; WinNest không xóa chúng ngoài REQ-031, REQ-032 (REQ-035).

**DATA-01**: retention vô thời hạn (NFR-07); recovery: không có hoàn tác cho xóa, History hỏng được giữ nguyên để khôi phục thủ công (REQ-033); authorization: tài khoản macOS sở hữu dữ liệu (mục 2); audit: REQ-041.

---

## 6. Error Handling

| Điều kiện | Hành vi | Ảnh hưởng “Thử chạy” | REQ |
| :--- | :--- | :--- | :--- |
| File không có phần mở rộng `.exe` | Không phân tích; từ chối và báo lý do theo `wine-run-exe` REQ-001 | Không chạy | REQ-042 |
| Runtime chưa sẵn sàng, `wine-run-exe` tắt việc đưa file vào | Không bắt đầu phiên phân tích | Không chạy | REQ-001 |
| Người dùng chọn “Hủy” ở thông báo truy cập file sau khi bấm “Thử chạy” | Không chạy, không kiểm tra lại, giữ result | Không chạy | REQ-038 |
| Không mở/đọc được file | “Không phân tích được”, nêu nguyên nhân nếu xác định được; không liên kết, không tạo Application ID, không lưu History | Không bật | REQ-002 |
| S1–S5 không đạt | “PE không hợp lệ”, nêu kiểm tra không đạt | Không bật | REQ-006 |
| Vùng Import/Delay/CLR lỗi hoặc ngoài file | Giữ phần đọc được, phần lỗi “chưa đủ dữ liệu” | Không ảnh hưởng | REQ-016 |
| Vượt giới hạn đọc | Giữ phần trong giới hạn, “chưa đủ dữ liệu — vượt giới hạn đọc” | Không ảnh hưởng | REQ-017 |
| Kiến trúc không khớp/ngoài phạm vi | “chưa đủ dữ liệu” | Không ảnh hưởng | REQ-014 |
| Cờ DLL | Dữ kiện + cảnh báo, “chưa đủ dữ liệu” | Không ảnh hưởng | REQ-019 |
| Hủy khi tính SHA-256 | Bỏ kết quả tạm | Không chạy | REQ-022 |
| Đọc lỗi khi tính SHA-256, S1–S5 đạt | “Không phân tích được — không tính được SHA-256”; không liên kết, không tạo Application ID, không lưu History | Không bật | REQ-022 |
| Đọc lỗi khi tính SHA-256, PE không hợp lệ | SHA-256 “chưa biết” trong result lỗi tối thiểu | Không bật | REQ-022, REQ-029 |
| Tạo ứng dụng mới nhưng lưu result đầu tiên lỗi/chưa rõ | Hoàn tác tạo ứng dụng, không để lại dữ liệu dở dang, báo lỗi theo REQ-027 | Không bật | REQ-024 |
| Hủy/bỏ qua liên kết | Bỏ kết quả tạm, không tạo Application ID | Không chạy | REQ-025 |
| Lưu History lỗi/chưa rõ | Báo lỗi, giữ kết quả tạm, thử lưu lại cùng Result ID | Không bật | REQ-027 |
| History hỏng | Báo lỗi kèm vị trí file, giữ nguyên file, không tạo mới; vẫn phân tích và hiển thị kết quả; không liên kết, không lưu | Không bật cho mọi EXE | REQ-033 |
| History chưa tồn tại | Coi là rỗng, hoạt động bình thường | Không ảnh hưởng | REQ-034 |
| Xóa result/toàn bộ thất bại | Báo lỗi, dữ liệu giữ nguyên | Không ảnh hưởng | REQ-031, REQ-032 |
| Xóa thành công nhưng ghi audit log lỗi | Vẫn xóa, cảnh báo đã xóa nhưng không ghi được audit log | Không ảnh hưởng | REQ-041 |
| SHA-256 lúc chạy khác lúc phân tích | Hủy chạy, yêu cầu phân tích lại | Không chạy | REQ-039 |
| Định danh file thay đổi trong lúc kiểm tra (file bị thay thế) | Hủy chạy, không giao cho `wine-run-exe`, yêu cầu phân tích lại | Không chạy | REQ-039 |
| Không đọc được file lúc chạy | Hủy chạy, yêu cầu phân tích lại | Không chạy | REQ-039 |
| Không xác định được phiên bản Wine sẽ dùng | Nhận định R1–R3 “chưa đủ dữ liệu” | Không ảnh hưởng | REQ-011 |
| Câu chữ hiển thị lấy từ nguồn có chữ “Wine” | Dùng câu chữ của WinNest thay thế | Không ảnh hưởng | REQ-043 |

Mọi thông báo lỗi hiển thị SHALL không lộ stack trace, chi tiết parser hay thông tin kỹ thuật thô (`ENG-02`, `SEC-01`). Riêng REQ-033 hiển thị vị trí file History trên giao diện vì người dùng cần nó để khôi phục.

---

## 7. Acceptance Criteria

Kiểm bằng file mẫu tạo cho test (không phải phần mềm có bản quyền), độc lập với `embed-wine` và `wine-run-exe` trừ AC-27, AC-28, AC-30, AC-46, AC-47.

| ID | Tiêu chí | REQ |
| :--- | :--- | :--- |
| AC-01 | File PE x64/PE32+ hợp lệ → S1–S5 đạt, Facts F1–F6 đúng, có nhận định R1 mức `cao` gồm đủ ID quy tắc, Fact dùng, evidence, mức tin cậy và giới hạn suy luận; trong lúc phân tích không có tiến trình con nào được tạo từ file | REQ-001, REQ-005, REQ-007, REQ-009, REQ-010, REQ-012 |
| AC-02 | File PE x86/PE32 hợp lệ → nhận định R2 mức `trung bình`, giới hạn nêu chưa có evidence chạy | REQ-010, REQ-013 |
| AC-03 | `Machine` AMD64 + `Magic` PE32, và file ARM64 → “chưa đủ dữ liệu”, “Thử chạy” vẫn bật khi EP đạt | REQ-014, REQ-036 |
| AC-04 | File có CLR Runtime Header → dữ kiện “ứng dụng .NET”, R3 mức `trung bình`, giới hạn nêu chưa kiểm chứng chạy và chưa xác định phiên bản .NET | REQ-010, REQ-015 |
| AC-05 | Với mỗi kiểm tra S1–S5, một file mẫu chỉ hỏng kiểm tra đó (file < 64 byte, không có `MZ`, `e_lfanew` ngoài file, `e_lfanew` gần `2^32` gây tràn, COFF cắt cụt, `Magic` lạ, `SizeOfOptionalHeader` quá nhỏ, section table cắt cụt) → “PE không hợp lệ”, nêu đúng ID, “Thử chạy” không bật | REQ-005, REQ-006 |
| AC-06 | File không có quyền đọc → “Không phân tích được”, khác “PE không hợp lệ”; không có bước liên kết, không có Application ID mới, không có History; “Thử chạy” không bật | REQ-002 |
| AC-07 | Import directory trỏ ra ngoài file → S1–S5 vẫn đạt, F4 “chưa đủ dữ liệu”, “Thử chạy” không bị chặn vì lý do này | REQ-016 |
| AC-08 | Một tên DLL không đọc được giữa các DLL hợp lệ → giữ các DLL khác, chỉ DLL lỗi “chưa đủ dữ liệu” | REQ-016 |
| AC-09 | 4.097 descriptor / 65.537 hàm / tên DLL 257 byte → phần vượt “chưa đủ dữ liệu — vượt giới hạn đọc”, không phải lỗi cấu trúc | REQ-017, NFR-03 |
| AC-10 | Import có `api-ms-win-*`, ordinal → hiển thị dữ kiện, nhận định “chưa đủ dữ liệu” | REQ-008, REQ-018 |
| AC-11 | `.exe` có cờ DLL → dữ kiện + cảnh báo, “chưa đủ dữ liệu”, “Thử chạy” bật khi EP đạt | REQ-019 |
| AC-12 | Giao diện có ba phần Facts / Assessment / Execution Preconditions; không có điểm tổng hợp hay chữ “an toàn” | REQ-020 |
| AC-13 | Phiên bản Wine sẽ dùng giả lập khác 11.21 (cấp qua port của Usecase) → R1–R3 mức `thấp`; không xác định được phiên bản → “chưa đủ dữ liệu” | REQ-010, REQ-011 |
| AC-14 | Tính SHA-256 file lớn: tiến trình cập nhật ít nhất mỗi 1 giây; bấm hủy → giao diện phản hồi trong ≤ 1 giây, không bắt đầu lượt đọc mới, không có result, không History, không có SHA-256 nào được lưu | REQ-021, REQ-022, NFR-02 |
| AC-15 | Chọn file thứ hai khi phiên thứ nhất chưa lưu → phiên thứ nhất bị hủy, không có History | REQ-003 |
| AC-16 | Symlink → History lưu path của symlink, Facts từ file đích; symlink hỏng → “Không phân tích được”; alias macOS tới file `.exe` → Facts, SHA-256 và kiểm tra định danh REQ-038 trên file gốc, File Path là đường dẫn file gốc | REQ-004 |
| AC-17 | Chọn lại EXE ở path đã có result → ứng dụng đó được chọn sẵn, vẫn cần xác nhận; đổi sang ứng dụng khác được | REQ-023 |
| AC-18 | Thêm ứng dụng mới → Application ID mới, tên = tên file EXE; cùng SHA-256 liên kết được với hai ứng dụng | REQ-024 |
| AC-19 | Hủy liên kết, và bỏ qua liên kết với PE không hợp lệ → không có Application ID mới, không History | REQ-025 |
| AC-20 | Phân tích cùng file, cùng app hai lần → hai result riêng | REQ-026 |
| AC-21 | Port lưu giả lập lỗi, rồi giả lập “đã ghi nhưng báo lỗi” → không chạy; thử lại không tạo bản trùng | REQ-027 |
| AC-22 | PE không hợp lệ + xác nhận liên kết → result lỗi tối thiểu, trường không đọc được là “chưa biết” | REQ-029 |
| AC-23 | Xóa một result → mất ngay, không hỏi; xóa thất bại → result còn | REQ-031 |
| AC-24 | Xóa toàn bộ → có xác nhận nêu số result; không xác nhận → không xóa; xác nhận → History rỗng, Application ID còn; xóa thất bại → History nguyên vẹn | REQ-032 |
| AC-25 | File History hỏng → báo lỗi kèm vị trí, file giữ nguyên byte-for-byte, không tạo History mới; vẫn phân tích và hiển thị kết quả; không có bước liên kết; “Thử chạy” không bật | REQ-033 |
| AC-26 | Chưa có file History → không báo lỗi History, lưu result đầu tiên thành công | REQ-034 |
| AC-27 | Sửa file sau khi phân tích, rồi “Thử chạy” → hủy chạy, không có phiên chạy nào được bắt đầu, yêu cầu phân tích lại *(cần `wine-run-exe` T004)* | REQ-038, REQ-039 |
| AC-28 | Xóa file sau khi phân tích, rồi “Thử chạy” → hủy chạy, không có phiên chạy nào được bắt đầu *(cần `wine-run-exe` T004)* | REQ-039 |
| AC-29 | Chọn “Hủy” sau khi lưu → không chạy, result còn | REQ-037 |
| AC-30 | Đủ EP-1 đến EP-5 → file được giao cho bước bắt đầu phiên chạy của `wine-run-exe` và khởi chạy qua `embed-wine` *(cần `wine-run-exe` T004, T011 và `embed-wine` T009a)* | REQ-036, REQ-038 |
| AC-31 | Log của một phiên phân tích và một lần xóa → không chứa tiền tố thư mục home, không chứa nội dung file | REQ-040, REQ-041, NFR-06 |
| AC-32 | Benchmark trên file 1 GiB → phần header ≤ 1 giây; bộ nhớ phân tích header không tăng theo kích thước file | NFR-01, NFR-04 |
| AC-33 | Chạy phân tích khi không có mạng → kết quả giống khi có mạng; không có kết nối mạng nào được tạo | REQ-001, NFR-05 |
| AC-34 | Thay file bằng file khác cùng nội dung qua đổi tên (inode khác) giữa bước 1 và bước 4 của REQ-038, giả lập qua port hệ thống file → hủy chạy, không giao cho `wine-run-exe` | REQ-038, REQ-039 |
| AC-35 | Giao diện, log và tài liệu người dùng không chứa tuyên bố nội dung Wine mở được bảo đảm tuyệt đối giống nội dung đã xác minh | REQ-038 |
| AC-36 | Hộp chọn file cho chọn `.exe`, `.EXE`, `.Exe`; không cho chọn `.com`, `.scr`, `.dll`, file không có phần mở rộng | REQ-042 |
| AC-37 | Import directory trỏ ra ngoài file nhưng CLR Runtime Header hợp lệ → F4 “chưa đủ dữ liệu”, F6 và R3 vẫn đúng | REQ-016 |
| AC-38 | Phân tích xong nhưng đóng phiên trước khi lưu → không có result trong History; chọn lại cùng file → phân tích lại từ đầu (Result ID mới) | REQ-028 |
| AC-39 | Ứng dụng có 3 result → màn History hiện đủ 3 result theo thời gian phân tích, mỗi result có File Path đầy đủ, SHA-256, thời điểm, trạng thái, Facts, Assessment và phiên bản thành phần tương thích của evidence | REQ-030 |
| AC-40 | Có History; giả lập luồng cài, tải lại và rollback Wine runtime, rồi khởi động lại WinNest → mọi result và Application còn nguyên | REQ-035, NFR-07 |
| AC-41 | Với từng điều kiện lỗi ở mục 6, thông báo hiển thị không chứa stack trace, tên kiểu lỗi nội bộ, offset thô của parser hay đường dẫn hệ thống nội bộ (trừ vị trí file History ở REQ-033) | NFR-08 |
| AC-42 | File mẫu có S1–S5 đạt, giả lập lỗi đọc giữa lúc tính SHA-256 (qua port hệ thống file) → “Không phân tích được — không tính được SHA-256”; không có bước liên kết, không có Application ID mới, không History, “Thử chạy” không bật | REQ-022 |
| AC-43 | Chọn thêm ứng dụng mới, giả lập lưu result đầu tiên thất bại và giả lập “đã ghi nhưng báo lỗi” → không còn Application mới nào trong dữ liệu sau thất bại; thử lưu lại thành công → đúng một Application và một result | REQ-024, REQ-027 |
| AC-44 | Giả lập ghi audit log thất bại khi xóa một result → result đã bị xóa; cảnh báo “đã xóa nhưng không ghi được audit log”; không có thông báo hoàn tất bình thường | REQ-041 |
| AC-45 | Rà mọi màn hình, trạng thái, thông báo và hộp thoại của feature (Facts, Assessment R1–R3, Execution Preconditions, History, mọi điều kiện lỗi ở mục 6) → không có chữ “Wine” hay logo Wine; runtime được gọi “thành phần tương thích” kèm số phiên bản, R3 dùng “thành phần hỗ trợ .NET”, không hiện `lib/wine/...` hay `share/wine/...`; File Path người dùng chứa “wine” vẫn hiện nguyên; log của feature giữ nguyên tên | REQ-043 |
| AC-46 | Lần đầu bấm “Thử chạy” → thông báo truy cập file hiện trước bước 1 của REQ-038; chọn “Hủy” → không chạy, không tính lại SHA-256, result còn; chọn “Tôi hiểu, tiếp tục” → REQ-038 chạy rồi giao file, không có thông báo nào hiện sau bước 4 *(cần `wine-run-exe` T004)* | REQ-038 |
| AC-47 | Đưa file bằng nút chọn, bằng kéo thả và bằng chọn từ danh sách sau khi quét thư mục → cả ba đều phân tích trước, không phiên chạy nào bắt đầu trước khi “Thử chạy” và EP đạt; runtime chưa sẵn sàng → không có phiên phân tích *(cần `wine-run-exe` T002, T009)* | REQ-001, REQ-042 |
| AC-48 | Có một phiên chạy đang chạy (giả lập qua port), bắt đầu rồi hủy một phiên phân tích mới → trạng thái phiên chạy không đổi | REQ-003 |

---

## 8. Out of Scope

- R4: đối chiếu tên DLL với danh sách DLL của bản Wine ghim.
- Quy tắc tương thích ngoài R1–R3; nguồn dữ liệu tương thích bên ngoài (Q13).
- Tùy chọn chạy ngoài “Thử chạy”/“Hủy” (Q12).
- Đổi tên ứng dụng; xóa hẳn Application ID.
- Hoàn tác thao tác xóa; công cụ sửa History hỏng trong app.
- Phát hiện malware, chấm điểm an toàn, sandbox/VM, disassembly, decompilation.
- Đọc các trường PE ngoài S1–S5 và F1–F6 (gồm Export Table, Resource, chữ ký số, phiên bản .NET).
- Phân tích nhiều file cùng lúc.
- Đường dẫn ngoài thư mục home trong log (REQ-040 chỉ thay tiền tố home).
- File có phần mở rộng khác `.exe` (REQ-042).
- Sao chép EXE sang thư mục riêng để chạy; bảo đảm tuyệt đối nội dung Wine mở trùng nội dung đã xác minh (rủi ro TOCTOU tồn dư đã được chấp nhận, REQ-038).
- Xác minh DLL và file đi kèm cạnh EXE.
- Sửa định nghĩa “Dữ liệu người dùng” hoặc REQ-018 của `embed-wine`.
- Sửa artifact của `wine-run-exe`, gồm REQ-001 (D-5 do chủ feature `wine-run-exe` quyết).
- Ẩn tên Wine ở Dock, Cmd+Tab và menu trên cùng (thuộc giới hạn đã ghi ở `embed-wine`, `wine-run-exe`).

---

## 9. Ghi chú chuyển cho PLAN

Không đổi behavior đã nêu; PLAN phải giải quyết và ghi evidence.

- Lưu trữ Analysis History dùng binding “Lưu trạng thái cục bộ” của Architecture Profile (Tech Lead nang xác nhận, T-3). PLAN chốt vị trí file và cách ghi nguyên tử để REQ-026, REQ-031, REQ-032 không để trạng thái nửa vời. Đề xuất nang bổ sung Analysis History vào cột evidence của dòng binding đó.
- Điểm ghép với `wine-run-exe`: chèn bước phân tích giữa kiểm tra đầu vào (`wine-run-exe` T002 `RunIntakeUseCase`) và bắt đầu phiên (`wine-run-exe` T004); bị chặn tới khi `wine-run-exe` REQ-001 được sửa (D-5).
- Cách lấy “phiên bản Wine sẽ dùng để chạy” từ `embed-wine` cho REQ-011 khi chưa có code `embed-wine`.
- REQ-038: API macOS để lấy định danh file từ file đang mở và từ đường dẫn, và cách giao đường dẫn cho `wine-run-exe` T004 (khởi chạy qua `embed-wine` T009a) sao cho khoảng giữa bước 4 và lúc Wine mở file ngắn nhất có thể.
- Port cho hệ thống file, đồng hồ, phiên bản Wine và lưu trữ để AC-13, AC-21 kiểm được bằng giá trị giả.
- File mẫu cho AC-01 đến AC-11 do test tự tạo, không commit binary có bản quyền.
- REQ-043: cách kiểm bằng `swift test` rằng câu chữ hiển thị không chứa “Wine”, theo cách `embed-wine` dùng cho REQ-025.

---

## 10. Quyết định Clarification-First (Human, 2026-12-08)

| ID | Quyết định | REQ |
| :--- | :--- | :--- |
| A1 | Bốn mức tin cậy theo evidence trên đúng bản Wine ghim; mức áp dụng cho từng nhận định | REQ-009, REQ-010, REQ-011 |
| A2 | R1 `cao`, R2 `trung bình`, R3 `trung bình`; R4 không làm; Import/Delay chỉ báo dữ kiện | REQ-012 đến REQ-015, REQ-018 |
| A3 | Tính lại SHA-256 ngay trước khi chạy; khác thì hủy và phân tích lại; nội dung chạy phải là nội dung đã xác minh | REQ-038, REQ-039 |
| A4 | Phương án B: History hỏng → báo lỗi, giữ nguyên file, không tạo mới, không cho chạy | REQ-033 |
| A5 | Cờ DLL là dữ kiện + cảnh báo, không phải lỗi cấu trúc | REQ-019 |
| B1–B5 | NFR thời gian, SHA-256, giới hạn đọc, kích thước file, che path trong log | NFR-01 đến NFR-06, REQ-017, REQ-040 |
| C1–C9 | Tình huống hiếm và luồng chính | REQ-002, REQ-003, REQ-004, REQ-023 đến REQ-025, REQ-031, REQ-032, REQ-008, REQ-036, REQ-037 |
| D | Tách Facts / Assessment / Execution Preconditions | REQ-020, REQ-036 |

### Quyết định Human lần 2 (2026-12-08): O-1 đến O-6

| ID | Vấn đề | Quyết định | REQ |
| :--- | :--- | :--- | :--- |
| O-1 | `embed-wine` chạy bằng `<wineRoot>/bin/wine <path>`, Wine tự mở lại file theo đường dẫn (TOCTOU) | Phương án (b): tính lại SHA-256 qua file đang mở; so định danh file trước và sau khi xác minh và ngay trước khi giao cho Wine; lệch thì hủy chạy; không sao chép EXE. Human chấp nhận rủi ro TOCTOU tồn dư giữa lúc giao đường dẫn và lúc Wine mở file; không được tuyên bố bảo đảm tuyệt đối. | REQ-038, REQ-039 |
| O-2 | Context Q4 ghi “điều kiện chặn duy nhất” trong khi A3, A4, C1 thêm điều kiện không cho chạy | Q4 quy định điều kiện chặn dựa trên đánh giá cấu trúc PE. Execution Preconditions là nhóm điều kiện vận hành riêng định nghĩa trong SPEC; các điều kiện đã phê duyệt là A3, A4, C1 (cùng Q15 có sẵn trong Context). Không thêm điều kiện chặn khác. Giữ nguyên Q4 trong Context, không chạy `/sdd-update` chỉ để sửa câu chữ. | REQ-036 |
| O-3 | File không đọc được | Không hiện bước liên kết, không tạo Application ID, không lưu History, không cho “Thử chạy”; báo không phân tích được kèm nguyên nhân nếu xác định được; phân biệt với “PE không hợp lệ”. | REQ-002 |
| O-4 | File có phần mở rộng khác `.exe` | Hộp chọn file chỉ nhận `.exe`, không phân biệt hoa thường; phần mở rộng khác không chọn được trong v1. | REQ-042 |
| O-5 | History hỏng thì có phân tích không | Vẫn chọn file, phân tích và hiển thị kết quả; không liên kết, không lưu, không cho chạy; không sửa, xóa, ghi đè file History; báo lỗi kèm vị trí file. | REQ-033 |
| O-6 | Vùng Import, Delay Import, CLR nằm ngoài file | Chỉ đánh dấu phần dữ liệu tương ứng “chưa đủ dữ liệu”. Lỗi ở cấu trúc cốt lõi (DOS header, PE signature, COFF header, Optional Header, section table) xử lý theo lỗi cấu trúc. Lỗi ở vùng tùy chọn không làm mất dữ kiện hợp lệ ở phần khác. | REQ-005, REQ-016 |

### Assumption đã được Human xác nhận (2026-12-08)

| ID | Nội dung | REQ |
| :--- | :--- | :--- |
| A-1 | History lưu tên DLL và số hàm (cùng cờ có import theo ordinal); không lưu danh sách tên hàm | Mục 5 |
| A-2 | File History chưa tồn tại được coi là rỗng, hoạt động bình thường, không phải History hỏng | REQ-034 |
| A-3 | Audit của `DATA-01` là một dòng log cho mỗi thao tác xóa, không chứa File Path | REQ-041 |
| A-4 | Gợi ý ứng dụng (Q11) lấy từ File Path trong các result đã lưu; xóa toàn bộ History của ứng dụng thì mất gợi ý | REQ-023 |
| A-5 | “Bản Wine ghim” là bản Wine thực sự dùng để chạy tại thời điểm đánh giá, kể cả bản cũ khi `embed-wine` rollback | REQ-010, REQ-011 |

### Quyết định Human lần 3 (2026-12-10): đồng bộ với `main`

| ID | Vấn đề | Quyết định | REQ |
| :--- | :--- | :--- | :--- |
| C-1 | Luồng chạy `.exe` nay thuộc `wine-run-exe` | Chèn phân tích sau kiểm tra đầu vào của `wine-run-exe` REQ-001; “Thử chạy” giao file đã xác minh cho bước bắt đầu phiên của `wine-run-exe` (T004), khởi chạy qua `embed-wine` T009a | REQ-001, REQ-038, REQ-039 |
| C-2 | Lối vào file | Phân tích áp dụng cho nút chọn, kéo thả và chọn từ danh sách sau khi quét thư mục; quy tắc nhận `.exe` dẫn chiếu `wine-run-exe` REQ-001 | REQ-001, REQ-042 |
| C-3 | Alias macOS | Phân tích, SHA-256 và kiểm tra định danh trên file gốc | REQ-004 |
| C-4 | Thứ tự với thông báo truy cập file | Thông báo hiện sau khi bấm “Thử chạy”, trước bước 1 của REQ-038 | REQ-038 |
| C-5 | Runtime chưa sẵn sàng | Không phân tích khi `wine-run-exe` REQ-003 đã tắt việc đưa file vào | REQ-001 |
| C-6 | Ẩn tên Wine | Áp quy tắc của `embed-wine` REQ-025 và `wine-run-exe` REQ-011: “thành phần tương thích” kèm số phiên bản; “thành phần hỗ trợ .NET”; log và tài liệu giữ nguyên | REQ-009, REQ-012, REQ-013, REQ-015, REQ-030, REQ-043 |
| T-1 | Tham chiếu cũ | Cập nhật lên `embed-wine` SPEC v1.2.2, TASKS v1.1.0 (T009 → T009a; bỏ T014b); thêm task của `wine-run-exe` | Mục 0, 7, 9 |
| T-2 | Dependency | D-1, D-2 vẫn đúng với `embed-wine` v1.2.2; thêm D-5 với `wine-run-exe` | Mục 10 |
| T-3 | Binding lưu trữ | Tech Lead nang xác nhận binding “Lưu trạng thái cục bộ” áp dụng cho Analysis History; Human Bùi Ngọc Trường Giang truyền đạt ngày 2026-12-09 | Mục 0, 9 |
| E-1 | Nhiều phiên chạy song song | Giữ một phiên phân tích một lúc; phiên phân tích không ảnh hưởng phiên chạy đã bắt đầu | REQ-003 |

Không còn quyết định mở hay assumption chưa xác nhận.

### Dependency cần phối hợp với chủ feature `embed-wine` và `wine-run-exe`

Feature này không sửa artifact của `embed-wine` hay `wine-run-exe`. Nếu cần thay đổi, chủ feature tương ứng thực hiện `/sdd-update --feature=<slug> --artifact=spec` và phê duyệt riêng.

| ID | Vấn đề | Ảnh hưởng tới feature này |
| :--- | :--- | :--- |
| D-1 | `embed-wine` SPEC mục 5 “Dữ liệu người dùng” chưa có Analysis History và danh sách Application | REQ-035 chỉ ràng buộc feature này; luồng cài, tải lại, rollback runtime của `embed-wine` chưa có ràng buộc không xóa History |
| D-2 | `embed-wine` REQ-018 (v1.2.2) ghi đường dẫn runtime, đối số đầy đủ và biến môi trường vào log, có thể chứa đường dẫn đầy đủ (PII theo `SEC-01`) | REQ-040 chỉ áp dụng cho log của feature này |
| D-3 | REQ-033 chặn mọi lần chạy qua luồng phân tích khi History hỏng | Ảnh hưởng trải nghiệm REQ-017 của `embed-wine`; đã thông báo, không cần đổi `embed-wine` |
| D-4 | REQ-038 giao đường dẫn cho bước bắt đầu phiên của `wine-run-exe` (T004, khởi chạy qua `embed-wine` T009a); REQ-011 cần biết phiên bản thành phần tương thích sẽ dùng | Điểm ghép chốt ở PLAN; code các task này chưa có (Context Q14) |
| D-5 | `wine-run-exe` REQ-001 (v0.2.1) bắt đầu phiên chạy ngay khi người dùng chọn file, không có bước phân tích | Hai SPEC mâu thuẫn tới khi chủ feature `wine-run-exe` (nang) sửa REQ-001 qua `/sdd-update` để chèn bước phân tích (REQ-001, REQ-036 đến REQ-038 của feature này). Task ghép luồng chạy bị chặn tới khi đó; các phần phân tích, History không bị chặn |

---

## Feature Lock

- Locked scope: Phân tích tĩnh PE trước khi chạy (S1–S5, F1–F6); Assessment theo R1, R2, R3, R-ARCH, R-IMP, R-DLL với bốn mức tin cậy; tách Facts / Assessment / Execution Preconditions; SHA-256 theo luồng; kiểm tra lại SHA-256 và định danh file trước khi giao cho Wine (với rủi ro TOCTOU tồn dư đã được chấp nhận); chỉ nhận `.exe` theo `wine-run-exe` REQ-001, phân tích ở mọi lối vào của `wine-run-exe` (gồm alias, phân tích trên file gốc); thông báo truy cập file trước kiểm tra toàn vẹn; không hiển thị tên Wine; liên kết Application ID có xác nhận; Analysis History append-only, lưu idempotent, xem, xóa một result, xóa toàn bộ có xác nhận, xử lý History hỏng (vẫn phân tích, không lưu, không chạy) và History chưa tồn tại; che đường dẫn home trong log.
- Deferred work: R4; quy tắc tương thích mới; phần mở rộng khác `.exe`; sao chép EXE để chạy; tùy chọn chạy khác; đổi tên/xóa ứng dụng; hoàn tác xóa; sửa History hỏng trong app; ghép vào luồng chạy trước khi `wine-run-exe` sửa REQ-001 (D-5) và `wine-run-exe` T002, T004, `embed-wine` T009a có code.
- Change path: `/sdd-update --feature=pe-header-analysis --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature pe-header-analysis only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| Scenario | Tác động | Disposition |
| :--- | :--- | :--- |
| File độc đặt `e_lfanew` hoặc RVA gần `2^32` để gây tràn số và đọc ngoài vùng | Crash hoặc đọc bộ nhớ sai | Clarified rule: REQ-005 (số nguyên 64-bit kiểm tra tràn), REQ-016, AC-05 |
| File có hàng triệu import descriptor để làm treo app | Treo hoặc hết bộ nhớ | Clarified rule: REQ-017, NFR-03, AC-09 |
| File 50 GiB | Tốn bộ nhớ, chờ lâu | Clarified rule: NFR-04 (không tải cả file), REQ-021 (hash có tiến trình, hủy được) |
| Người dùng (hoặc tiến trình khác) thay file sau khi phân tích | Chạy nội dung chưa phân tích | REQ-038, REQ-039 (O-1): hash qua file đang mở, so định danh file bốn bước |
| File bị thay sau bước kiểm tra cuối, trước khi Wine mở theo đường dẫn | Wine chạy nội dung chưa xác minh | Rủi ro tồn dư Human chấp nhận (O-1); REQ-038 cấm tuyên bố bảo đảm tuyệt đối; AC-35 |
| `embed-wine` đổi bản Wine ghim nhưng bảng quy tắc vẫn ghi 11.21 | Nhận định `cao` sai | Clarified rule: REQ-011 hạ xuống `thấp` |
| Đang chạy bản Wine cũ do rollback | Nhận định dựa trên bản khác | A-5 (Human xác nhận), REQ-011 |
| History hỏng giữa lúc ghi (mất điện) | Mất toàn bộ History, hoặc chặn mọi lần chạy | REQ-033 giữ file; ghi nguyên tử là ghi chú PLAN (mục 9) |
| Lưu xong nhưng báo lỗi, người dùng bấm lưu lại | Bản ghi trùng | Clarified rule: REQ-027 idempotent theo Result ID, AC-21 |
| Ứng dụng Windows hợp lệ bị đánh dấu “PE không hợp lệ” vì kiểm tra quá chặt | Người dùng không chạy được app chạy được | Q4/Q5 giới hạn chặn vào S1–S5; vùng không thiết yếu không chặn (O-6) |
| Người dùng hiểu “`cao`” là “chắc chắn chạy” | Kỳ vọng sai | REQ-009, REQ-012 nêu giới hạn suy luận; REQ-020 cấm điểm tổng hợp |
| Path chứa tên tài khoản lọt vào log | Lộ PII | REQ-040, NFR-06, AC-31; log của `embed-wine` ghi ở mục 10 theo dõi chéo |
| Hai cửa sổ cùng phân tích và cùng lưu | Trạng thái lẫn lộn | REQ-003 một phiên một lúc; lưu idempotent |
| Xóa toàn bộ bị gián đoạn giữa chừng | Mất một phần History | REQ-032: thất bại thì giữ nguyên; cơ chế ở PLAN |
| `.exe` thật ra là DLL | Người dùng chạy file không chạy được | REQ-019 cảnh báo, không chặn (A5) |
| File không đọc được bị gộp với “PE không hợp lệ” | Báo sai nguyên nhân | REQ-002 tách trạng thái, không liên kết, không lưu History (O-3) |
| `wine-run-exe` chạy ngay khi chọn file, bỏ qua bước phân tích | Chạy file chưa kiểm cấu trúc, không có History | Blocking dependency D-5: chủ feature `wine-run-exe` sửa REQ-001; REQ-001 của feature này cấm bắt đầu phiên chạy trước REQ-036 đến REQ-038 |
| Người dùng dừng lâu ở thông báo truy cập file sau bước kiểm tra cuối | Khe hở TOCTOU rộng ra | Clarified rule: REQ-038 hiện thông báo trước bước 1 (C-4), AC-46 |
| Alias bị đổi trỏ sang file khác sau khi phân tích | Chạy file khác file đã phân tích | REQ-004 phân tích file gốc (C-3); REQ-038 kiểm định danh file gốc |
| Giao diện lộ tên Wine qua evidence hoặc thông báo hệ thống | Trái quy tắc ẩn tên của `embed-wine`, `wine-run-exe` | Clarified rule: REQ-043 (C-6), AC-45 |
| Kéo thả hoặc chọn từ danh sách quét đi đường khác, bỏ qua phân tích | Chạy file chưa phân tích | Clarified rule: REQ-001 áp mọi lối vào (C-2), AC-47 |

Domain walkthrough (cập nhật v0.2.0: lối vào và điểm ghép với `wine-run-exe`): luồng chính (C9) → REQ-001, REQ-005, REQ-007, REQ-009, REQ-021, REQ-023, REQ-026, REQ-036, REQ-037, REQ-038; luồng lỗi → mục 6; chuyển trạng thái → `AnalysisSession` mục 5; quyền → mục 2; trùng lặp/đồng thời → REQ-003, REQ-026, REQ-027; vòng đời dữ liệu → REQ-031 đến REQ-035, NFR-07.

---

## Changelog

### v0.2.0 (2026-12-10) — DRAFT

- `/sdd-update --bump=minor` sau khi merge `main`: đồng bộ với `wine-run-exe` SPEC v0.2.1 và `embed-wine` SPEC v1.2.2, TASKS v1.1.0; quyết định Human C-1 đến C-6, T-1 đến T-3, E-1 (2026-12-10).
- Sửa REQ-001 (mọi lối vào của `wine-run-exe`, không bắt đầu phiên chạy trước EP; không phân tích khi runtime chưa sẵn sàng), REQ-003 (phiên phân tích không ảnh hưởng phiên chạy), REQ-004 (alias macOS), REQ-009, REQ-012, REQ-013, REQ-015, REQ-030 (tên hiển thị không có “Wine”), REQ-036 (điều kiện của `wine-run-exe`), REQ-038 (thông báo truy cập file trước bước 1; giao file cho `wine-run-exe`), REQ-039, REQ-042 (dẫn chiếu `wine-run-exe` REQ-001). Thêm REQ-043 (không hiển thị tên Wine).
- Sửa AC-16, AC-27, AC-28, AC-30, AC-34, AC-39; thêm AC-45 đến AC-48. Cập nhật mục 0, 2, 6, 8, 9, 10 (thêm D-5), Feature Lock, Adversarial Pass.
- Binding lưu trữ Analysis History không còn là planning blocker (T-3). Tổng 43 REQ, 8 NFR, 48 AC.

### v0.1.0 (2026-12-08) — DRAFT

- Tạo SPEC từ Context v0.4.3 (APPROVED) và quyết định Clarification-First A1–A5, B1–B5, C1–C9, D, E của Human ngày 2026-12-08.
- 41 requirement EARS, 8 NFR, 33 acceptance criteria; 6 quyết định mở O-1 đến O-6, 5 assumption A-1 đến A-5.
- Cập nhật cùng ngày theo quyết định Human lần 2 (vẫn v0.1.0 DRAFT, chưa từng được review): chốt O-1 đến O-6, xác nhận A-1 đến A-5. Sửa REQ-002, REQ-005 (ghi chú), REQ-016, REQ-033, REQ-034, REQ-036, REQ-038, REQ-039, REQ-041; thêm REQ-042; thêm AC-34 đến AC-37; ghi dependency D-1 đến D-4 với `embed-wine`. Tổng 42 REQ, 8 NFR, 37 AC.
- Cập nhật theo lint `.sdd/reviews/lint-pe-header-analysis.md` và quyết định Human cùng ngày: W-01 (REQ-022: lỗi tính SHA-256 khi PE hợp lệ → “Không phân tích được”), W-02 (REQ-024: tạo ứng dụng mới và lưu result đầu tiên là một thao tác, lỗi thì hoàn tác), W-03 (REQ-041: ghi audit log lỗi vẫn xóa, cảnh báo), W-08 (NFR-02 giá trị tạm 1 giây); sửa câu chữ W-04, W-05 (REQ-023), W-06 (REQ-010), W-07 (REQ-033), W-10 (REQ-035, 036, 040); W-11 thêm tham chiếu AC và AC-38 đến AC-44. Giữ nguyên W-09, W-12. Tổng 42 REQ, 8 NFR, 44 AC.

---

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: Điểm ghép luồng chạy chuyển từ `embed-wine` T009/T014b sang `wine-run-exe` (T002, T004, T011; khởi chạy qua `embed-wine` T009a). Phân tích áp dụng cho mọi lối vào của `wine-run-exe` và alias. Thông báo truy cập file hiện trước kiểm tra toàn vẹn. Thêm quy tắc không hiển thị tên Wine (REQ-043). Binding lưu trữ Analysis History được Tech Lead xác nhận. Không đổi quyết định nào của Context; không thêm điều kiện chặn mới ngoài EP-1 đến EP-5.
- Spec revision required: yes, v0.1.0 → v0.2.0 (minor: thêm hành vi tương thích ngược, chưa có code).
- Feature Lock boundary affected: Locked scope thêm lối vào của `wine-run-exe`, alias, thứ tự thông báo truy cập file, ẩn tên Wine. Deferred work: điều kiện ghép luồng chạy đổi sang D-5 và task của `wine-run-exe`, `embed-wine` T009a.
- Material state-change classification: none (chỉ sửa artifact; chưa có schema, code hay dữ liệu).
- Downstream artifacts invalidated: Review SPEC v0.1.0 (Bùi Ngọc Trường Giang, 2026-12-08) và báo cáo lint `.sdd/reviews/lint-pe-header-analysis.md` (áp dụng cho v0.1.0). Chưa có PLAN, TASKS, code, test hay contract nên không có gì khác bị ảnh hưởng. Context v0.4.3 vẫn đúng: Q14 nêu `embed-wine` T009, T014b là thông tin lịch sử; SPEC này thay điểm ghép, không đổi intent.
- Required trace, test, and sync actions: `/sdd-lint --feature=pe-header-analysis` lại cho v0.2.0; cập nhật `.sdd/README.md`; `/sdd-trace` N/A (chưa có PLAN, code). Báo nang (chủ `wine-run-exe`) về D-5 để sửa REQ-001 qua `/sdd-update`.
- Review follow-up: Human review lint v0.2.0, rồi review SPEC v0.2.0.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/pe-header-analysis/SPEC.md` v0.2.0 DRAFT — 43 REQ, 8 NFR, 48 AC; đồng bộ với `wine-run-exe` SPEC v0.2.1 và `embed-wine` SPEC v1.2.2; quyết định C-1 đến C-6, T-1 đến T-3, E-1; dependency D-1 đến D-5.
- Recommendation: Duyệt báo cáo lint v0.2.0, rồi duyệt SPEC v0.2.0 bằng `/sdd-review --feature=pe-header-analysis --artifact=spec --status=APPROVED --decision="..." --reviewer="..." --follow-up="/sdd-plan --feature=pe-header-analysis"`. Song song, nhờ nang sửa `wine-run-exe` REQ-001 (D-5) và bổ sung Analysis History vào evidence của binding “Lưu trạng thái cục bộ” trong Architecture Profile. PLAN lập được; task ghép luồng chạy ở trạng thái chặn tới khi D-5 xong.
- Evidence: Merge `origin/main` vào nhánh (commit `f6e9a62`); `wine-run-exe` SPEC v0.2.1 (REQ-001, REQ-003, REQ-004, REQ-008, REQ-011, REQ-013, REQ-014), TASKS v1.1.1 (T002, T004, T009, T011); `embed-wine` SPEC v1.2.2 (REQ-017, REQ-018, REQ-019, REQ-023, REQ-025, mục 5), TASKS v1.1.0 (T009a; T014b là giao diện runtime); `.sdd/architecture-profile.md` v2.0.0 APPROVED mục 3; quyết định Human 2026-12-10; xác nhận của Tech Lead nang do Human truyền đạt 2026-12-09.
- Risks and assumptions: Tới khi `wine-run-exe` sửa REQ-001, hai SPEC đã khóa mâu thuẫn; nếu `wine-run-exe` được code trước theo REQ-001 hiện tại thì luồng chạy bỏ qua phân tích. Xác nhận binding của Tech Lead chỉ có trong SPEC này, chưa có trong Architecture Profile. Rủi ro TOCTOU tồn dư (O-1) giữ nguyên.
- Alternatives considered: Chờ `wine-run-exe` sửa REQ-001 rồi mới cập nhật SPEC (Human không chọn); giữ điểm ghép ở `embed-wine` (không còn khớp `main`, vì luồng chạy `.exe` thuộc `wine-run-exe`); hiện thông báo truy cập file sau bước 4 của REQ-038 (nới khe hở TOCTOU, Human không chọn); giữ tên Wine trong evidence trên giao diện (trái quy tắc ẩn tên của hai feature kia, Human không chọn).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED` SPEC v0.2.0.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt SPEC v0.2.0: 43 REQ, 8 NFR, 48 AC; đồng bộ với wine-run-exe v0.2.1 và embed-wine v1.2.2 theo C-1 đến C-6, T-1 đến T-3, E-1; lint lần 2 PASS; D-5 chờ chủ feature wine-run-exe
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-10T06:28:00+07:00
- Follow-up: /sdd-plan --feature=pe-header-analysis
