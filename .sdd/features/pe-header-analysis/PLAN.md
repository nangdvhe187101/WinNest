# PLAN — pe-header-analysis

# Version: 0.2.0

# Status: APPROVED

# Spec: `.sdd/features/pe-header-analysis/SPEC.md` v0.2.0 APPROVED & LOCKED (Bùi Ngọc Trường Giang, 2026-12-10T06:28:00+07:00)

# Depth: DETAILED (kế thừa CONTEXT/SPEC) · Risk posture: elevated

# Ngày tạo: 2026-12-10 · Cập nhật: 2026-12-14 (v0.2.0, D-1: dùng `pe-dll-imports`)

---

## 1. Architecture Profile Reference

- Profile: `.sdd/architecture-profile.md` v2.0.0, Human Final Review `APPROVED` (nang, 2026-12-04T04:10:57+07:00).
- Binding dùng:
  - Swift 6, SwiftUI, Clean Architecture 6 SPM target (profile mục 2.1).
  - Hash SHA-256: `CryptoKit` trong `WinNestInfrastructure`.
  - Lưu trạng thái cục bộ: file JSON (`Codable`) trong Application Support, ghi file tạm rồi thay thế nguyên tử. Tech Lead nang xác nhận binding này áp dụng cho Analysis History (SPEC mục 0, T-3).
  - Đọc file, định danh file: Foundation (`FileHandle`) và `fstat`/`stat` của Darwin. Đây là thư viện hệ thống của macOS, không phải package bên thứ ba (Q7).
  - Test: Swift Testing qua `swift test`.
  - Không package bên thứ ba; không database; không mạng (NFR-05).
- Lệnh xác minh (APPROVED): `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- Không dùng lệnh `UNVERIFIED` nào của profile.
- Tình trạng repository: **chưa có `Package.swift` và `Sources/`**. Mọi task của feature này chờ `embed-wine` T001 và Human duyệt lại profile (RFC-002), như `wine-run-exe`, `app-list`.

## 2. Architectural Approach

Clean Architecture như `embed-wine` PLAN mục 2 và `wine-run-exe` PLAN mục 2:

- Quy tắc nghiệp vụ (kiểm tra S1–S5, đọc F1–F6, quy tắc R1–R3, Execution Preconditions, idempotency của History) nằm trong `WinNestUsecase`, mang `/// @ears .sdd/features/pe-header-analysis/SPEC.md#REQ-XXX` (`ENG-01`).
- Parser PE **không đọc cả file**: Usecase đọc từng vùng nhỏ qua port `ByteSourcePort` của `pe-dll-imports` (contract `byte-source-port`: đọc `count` byte tại `offset` của một file đang mở). Việc mở file thuộc port riêng của feature này, `ByteSourceOpenerPort` (mở file chỉ đọc, trả về một `ByteSourcePort` dùng cho cả phiên) (D1-1). Vì vậy parser là code thuần, test bằng mảng byte giả; adapter chỉ đọc file.
- Danh sách DLL ở F4, F5 **không tự đọc**: gọi `DLLImportListReader` của `pe-dll-imports` (contract `dll-import-list`) rồi ghép kết quả vào F4, F5 (mục 6.1).
- Mọi phép tính offset dùng `UInt64` với phép cộng, nhân có kiểm tra tràn (`addingReportingOverflow`, `multipliedReportingOverflow`) (REQ-005, NFR-04).
- Dữ liệu trong bộ nhớ của một phiên (`AnalysisSession`) là máy trạng thái thuần trong Domain.
- Feature này **không viết lại** phần của `wine-run-exe` và `embed-wine`: nhận file đã qua kiểm tra đầu vào của `wine-run-exe`, và khi "Thử chạy" đạt thì giao file cho bước bắt đầu phiên của `wine-run-exe`. Điểm ghép phụ thuộc D-5 (mục 10).

### 2.1 Dùng lại từ feature khác


| Của feature khác (task)                                                                                           | Dùng lại thế nào                                                                                                                                  |
| :----------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------- |
| `embed-wine` `ClockPort`, `SystemClock` (T003, T013d)                                                             | Thời điểm phân tích; nhịp cập nhật tiến trình hash; test bằng đồng hồ giả                                                                         |
| `embed-wine` `JSONStateStore` (T012)                                                                              | Cách ghi file tạm rồi thay thế nguyên tử; adapter History dùng cùng cách, file riêng (mục 3, Q2)                                                  |
| `embed-wine` `WineRuntimeRecord`, `RuntimeEligibility` (T003)                                                     | Nguồn "phiên bản thành phần tương thích sẽ dùng để chạy" cho REQ-011, chỉ đọc (Q3)                                                                |
| `wine-run-exe` `RunIntakeUseCase` (T002)                                                                          | Kiểm tra đầu vào (đuôi `.exe`, gói, alias, nhiều mục, runtime chưa sẵn sàng); file được chấp nhận chuyển sang phân tích thay vì chạy ngay (D-5)   |
| `wine-run-exe` `RunSessionUseCase`, `PreferencesPort` (T004)                                                      | Thông báo truy cập file (REQ-004 của `wine-run-exe`) và bắt đầu phiên chạy cho file đã xác minh (D-5, Q4)                                         |
| `pe-dll-imports` `ByteSourcePort` (T001; contract `byte-source-port`)                                             | Port đọc byte cho parser, tính hash và kiểm tra toàn vẹn; feature này không định nghĩa lại (D1-1)                                                 |
| `pe-dll-imports` `PEImportInput`, `DLLImportList`, `DLLImportListReader` (T001, T006; contract `dll-import-list`) | `PEHeaderParser` dựng `PEImportInput` sau khi S1–S5 đạt; `ImportFactsReader` gọi `DLLImportListReader` để có F4, F5 (D1-3)                        |
| `pe-dll-imports` `RVAMapper`, `BoundedReader` (T002)                                                              | Đổi RVA của CLR Runtime Header (F6) sang vị trí trong file theo đúng quy tắc của B2; chưa nằm trong shared contract, phụ thuộc ghi ở mục 7 (D1-2) |


Chưa có code ở các feature này.

## 3. Components


| Layer / target | File (đề xuất)                                                                                                                                                                                                     | Trách nhiệm                                                                                                                                                                                                                            | REQ                                        |
| :-------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------ |
| Domain         | `Sources/WinNestDomain/PEAnalysis/PEStructure.swift`                                                                                                                                                               | ID kiểm tra S1–S5, kết quả từng kiểm tra; `Magic`, `Machine`                                                                                                                                                                           | 005, 006                                   |
| Domain         | `PEAnalysis/PEFacts.swift`                                                                                                                                                                                         | F1–F6; mục DLL (tên, số hàm, có ordinal, trạng thái “chưa đủ dữ liệu” kèm lý do), dựng từ `DLLImportList` của `pe-dll-imports`                                                                                                         | 007, 008, 016, 017                         |
| Domain         | `PEAnalysis/Assessment.swift`                                                                                                                                                                                      | Nhận định: ID quy tắc, nội dung (khóa câu chữ), Fact dùng, evidence, phiên bản evidence, mức tin cậy (`cao`, `trungBinh`, `thap`, `chuaDuDuLieu`), giới hạn suy luận                                                                   | 009, 010                                   |
| Domain         | `PEAnalysis/CompatibilityRules.swift`                                                                                                                                                                              | Bảng R1–R3 cố định (SPEC mục 5) kèm phiên bản evidence `11.21`                                                                                                                                                                         | 012, 013, 015                              |
| Domain         | `PEAnalysis/AnalysisSession.swift`                                                                                                                                                                                 | Trạng thái phiên (đang phân tích, Đã phân tích, PE không hợp lệ, Không phân tích được, đã hủy) và trạng thái lưu; chuyển trạng thái hợp lệ                                                                                             | 002, 003, 022, 023, 028                    |
| Domain         | `PEAnalysis/AnalysisHistory.swift`                                                                                                                                                                                 | `Application` (ID, tên hiển thị), `AnalysisHistoryResult`, tài liệu History (`schemaVersion`, danh sách Application, danh sách result)                                                                                                 | 024, 026, 029, 030                         |
| Domain         | `PEAnalysis/FileIdentity.swift`                                                                                                                                                                                    | Thiết bị, inode, kích thước, thời điểm sửa đổi; so sánh bằng nhau                                                                                                                                                                      | 038                                        |
| Shared         | `Sources/WinNestShared/AnalysisMessages.swift`                                                                                                                                                                     | Mọi câu chữ người dùng thấy của feature ở một chỗ; không câu nào chứa “wine” (không phân biệt hoa thường); thông báo lỗi theo loại, không lấy câu của hệ thống                                                                         | 020, 043, NFR-08                           |
| Shared         | `Sources/WinNestShared/PathMasker.swift`                                                                                                                                                                           | Thay đúng tiền tố thư mục home bằng `~`                                                                                                                                                                                                | 040, NFR-06                                |
| Usecase        | `Sources/WinNestUsecase/Ports/` mới: `ByteSourceOpenerPort`, `FileIdentityPort`, `SHA256AccumulatorPort`, `AnalysisHistoryStorePort`, `AnalysisLogPort`, `RuntimeVersionPort`, `RunHandoffPort`, `IDGeneratorPort` | Port mới; `ClockPort` dùng của `embed-wine`; `ByteSourcePort` dùng của `pe-dll-imports`                                                                                                                                                | —                                          |
| Usecase        | `PEAnalysis/PEHeaderParser.swift`                                                                                                                                                                                  | S1–S5 theo thứ tự, F1–F3, mảng Data Directory; dựng `PEImportInput` khi S1–S5 đạt                                                                                                                                                      | 005, 006, 007                              |
| Usecase        | `PEAnalysis/ImportFactsReader.swift`                                                                                                                                                                               | F4, F5: gọi `DLLImportListReader` của `pe-dll-imports` và ghép kết quả (mục 6.1); F6 (CLR): tự đọc, đổi RVA qua `RVAMapper` của `pe-dll-imports`; lỗi vùng tùy chọn chỉ đánh dấu phần đó                                               | 007, 008, 016, 017                         |
| Usecase        | `PEAnalysis/AssessmentEngine.swift`                                                                                                                                                                                | R1, R2, R3, R-ARCH, R-IMP, R-DLL; hạ mức theo phiên bản (REQ-011)                                                                                                                                                                      | 009–015, 018, 019                          |
| Usecase        | `PEAnalysis/AnalysisSessionUseCase.swift`                                                                                                                                                                          | Bắt đầu phiên từ file đã chấp nhận; mở file một lần; parse; tính SHA-256 theo luồng có tiến trình và hủy; quyết định trạng thái hoàn tất; một phiên một lúc                                                                            | 001–004, 021–023, 028, NFR-01, NFR-02      |
| Usecase        | `PEAnalysis/ApplicationLinkUseCase.swift`                                                                                                                                                                          | Gợi ý theo File Path; tạo Application mới cùng result đầu tiên trong một lần ghi; lưu idempotent theo Result ID; result lỗi tối thiểu                                                                                                  | 023–027, 029                               |
| Usecase        | `PEAnalysis/AnalysisHistoryUseCase.swift`                                                                                                                                                                          | Trạng thái kho (chưa tồn tại, đọc được, hỏng); xem; xóa một result; xóa toàn bộ có xác nhận; ghi audit log                                                                                                                             | 030–035, 041                               |
| Usecase        | `PEAnalysis/TryRunUseCase.swift`                                                                                                                                                                                   | Bảng EP-1 đến EP-5; thông báo truy cập file trước bước 1; kiểm tra toàn vẹn bốn bước; giao file                                                                                                                                        | 036–039                                    |
| Infrastructure | `Sources/WinNestInfrastructure/PEAnalysis/FileHandleByteSource.swift`                                                                                                                                              | Triển khai `ByteSourceOpenerPort` (mở file chỉ đọc, theo symlink; `fstat` của file đang mở) và `ByteSourcePort` của `pe-dll-imports` (đọc theo offset)                                                                                 | 004, 021, 038                              |
| Infrastructure | `PEAnalysis/PathFileIdentity.swift`                                                                                                                                                                                | `stat` theo đường dẫn (định danh file mà đường dẫn đang trỏ tới)                                                                                                                                                                       | 038                                        |
| Infrastructure | `PEAnalysis/CryptoKitSHA256Accumulator.swift`                                                                                                                                                                      | `SHA256` gia tăng của CryptoKit; `update(chunk)`, `finalize()`                                                                                                                                                                         | 021, 038                                   |
| Infrastructure | `PEAnalysis/JSONAnalysisHistoryStore.swift`                                                                                                                                                                        | Đọc `analysis-history.json`: không có file → rỗng; đọc hoặc giải mã lỗi → hỏng kèm vị trí; ghi file tạm rồi thay thế nguyên tử; **từ chối ghi khi lần đọc gần nhất là hỏng**                                                           | 026, 027, 031–035                          |
| Infrastructure | `PEAnalysis/FileAnalysisLog.swift`                                                                                                                                                                                 | Ghi dòng log của feature (đã che path) vào file riêng (Q1)                                                                                                                                                                             | 040, 041                                   |
| Infrastructure | `PEAnalysis/RuntimeVersionReader.swift`                                                                                                                                                                            | Đọc phiên bản thành phần tương thích sẽ dùng để chạy từ dữ liệu của `embed-wine`, chỉ đọc (Q3)                                                                                                                                         | 011                                        |
| Interface      | `Sources/WinNestInterface/Analysis/*`                                                                                                                                                                              | View và view model: tiến trình, nút hủy; ba phần Facts / Assessment / Execution Preconditions; bước chọn ứng dụng; “Thử chạy”/“Hủy”; màn History, xóa, xác nhận xóa toàn bộ; thông báo History hỏng. Câu chữ lấy từ `AnalysisMessages` | 002, 006, 020, 023, 025, 030–033, 037, 043 |
| App            | `Sources/WinNestApp/`                                                                                                                                                                                              | Nối adapter vào port; adapter `RunHandoffPort` gọi `wine-run-exe` (task ghép, bị chặn bởi D-5)                                                                                                                                         | 001, 038                                   |


Dữ liệu trên máy (Application Support/WinNest): `analysis-history.json` (mới, của feature này); log của feature theo Q1. Không đụng `state.json`, `Runtimes/`, `Prefixes/`, `Logs/` của `embed-wine` (chỉ đọc `state.json` theo Q3).

## 4. REQ-to-Component Mapping

Mọi kiểm tra dùng `swift test` với port giả và file mẫu sinh trong test (mảng byte), trừ khi ghi khác.


| REQ      | Thành phần                                                              | Cách kiểm tra                                                                                                                                                                                      |
| :-------- | :----------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 001      | `AnalysisSessionUseCase`; ghép qua `wine-run-exe` `RunIntakeUseCase`    | Port giả: không tạo tiến trình, không gọi mạng (AC-01, AC-33); AC-47 thử sau khi ghép (D-5)                                                                                                        |
| 002      | `AnalysisSessionUseCase`, `ByteSourceOpenerPort`, `ByteSourcePort`      | Port giả lỗi mở/đọc → “Không phân tích được”, không có bước liên kết (AC-06)                                                                                                                       |
| 003      | `AnalysisSessionUseCase`                                                | Phiên mới hủy phiên cũ (AC-15); phiên chạy giả không đổi (AC-48)                                                                                                                                   |
| 004      | `FileHandleByteSource`, `AnalysisSessionUseCase`                        | Test adapter với symlink, alias thật trong thư mục tạm (AC-16)                                                                                                                                     |
| 005, 006 | `PEHeaderParser`                                                        | Một file mẫu hỏng cho mỗi kiểm tra, gồm `e_lfanew` gần `2^32` (AC-05)                                                                                                                              |
| 007, 008 | `PEHeaderParser`, `ImportFactsReader`                                   | AC-01, AC-10; Data Directory ngoài `NumberOfRvaAndSizes` → “không có”                                                                                                                              |
| 009, 010 | `AssessmentEngine`, `Assessment`                                        | Đủ trường của nhận định (AC-01, AC-02, AC-04)                                                                                                                                                      |
| 011      | `AssessmentEngine`, `RuntimeVersionPort`                                | Phiên bản giả khác 11.21 → `thấp`; không có → “chưa đủ dữ liệu” (AC-13)                                                                                                                            |
| 012–015  | `AssessmentEngine`, `CompatibilityRules`                                | AC-01 đến AC-04                                                                                                                                                                                    |
| 016, 017 | `ImportFactsReader` (F4, F5 qua `pe-dll-imports`; F6 tự đọc)            | AC-07, AC-08, AC-09, AC-37 với `DLLImportListReader` thật và mảng byte giả; phần đọc import đã được `pe-dll-imports` kiểm riêng (AC-01–23 của B2)                                                  |
| 018, 019 | `AssessmentEngine`                                                      | AC-10, AC-11                                                                                                                                                                                       |
| 020      | `AnalysisMessages`, view                                                | Test duyệt danh sách câu: không có “an toàn”, không điểm tổng hợp; post-code review view (AC-12)                                                                                                   |
| 021, 022 | `AnalysisSessionUseCase`, `SHA256AccumulatorPort`, `ClockPort`          | Đồng hồ giả: tiến trình ≥ 1 lần/giây; hủy → không đọc khối tiếp theo, không có hash (AC-14); lỗi đọc giữa chừng (AC-42)                                                                            |
| 023      | `AnalysisSessionUseCase`, `ApplicationLinkUseCase`                      | Trạng thái hoàn tất; gợi ý theo File Path (AC-17)                                                                                                                                                  |
| 024      | `ApplicationLinkUseCase`, `AnalysisHistoryStorePort`                    | Application mới và result đầu tiên trong một lần ghi; lỗi → không có Application mới (AC-18, AC-43)                                                                                                |
| 025, 028 | `ApplicationLinkUseCase`, `AnalysisSession`                             | AC-19, AC-38                                                                                                                                                                                       |
| 026, 027 | `ApplicationLinkUseCase`                                                | Hai result riêng (AC-20); kho giả lỗi, rồi “đã ghi nhưng báo lỗi” → thử lại không trùng (AC-21)                                                                                                    |
| 029      | `ApplicationLinkUseCase`                                                | Result lỗi tối thiểu, “chưa biết” (AC-22)                                                                                                                                                          |
| 030      | `AnalysisHistoryUseCase`, view                                          | AC-39                                                                                                                                                                                              |
| 031, 032 | `AnalysisHistoryUseCase`, `JSONAnalysisHistoryStore`                    | AC-23, AC-24; test adapter: ghi lỗi giữa chừng → file cũ còn nguyên                                                                                                                                |
| 033, 034 | `AnalysisHistoryUseCase`, `JSONAnalysisHistoryStore`                    | Test adapter: file hỏng giữ nguyên byte-for-byte, kho từ chối ghi (AC-25); không có file → rỗng (AC-26)                                                                                            |
| 035      | `JSONAnalysisHistoryStore` (file riêng)                                 | AC-40: luồng giả của `embed-wine` ghi `state.json`, `Runtimes/` → `analysis-history.json` không đổi; D-1 vẫn mở                                                                                    |
| 036, 037 | `TryRunUseCase`                                                         | Bảng EP; “Hủy” giữ result (AC-03, AC-11, AC-29)                                                                                                                                                    |
| 038, 039 | `TryRunUseCase`, `ByteSourcePort`, `FileIdentityPort`, `RunHandoffPort` | Port giả: hash khác, inode khác, không đọc được → không gọi `RunHandoffPort` (AC-27, AC-28, AC-34); thứ tự thông báo (AC-46); câu chữ không tuyên bố bảo đảm tuyệt đối (AC-35); AC-30 sau khi ghép |
| 040, 041 | `PathMasker`, `AnalysisLogPort`, `AnalysisHistoryUseCase`               | AC-31; log giả lỗi → vẫn xóa, cảnh báo (AC-44)                                                                                                                                                     |
| 042      | Bộ lọc `.exe` của `wine-run-exe`                                        | AC-36 (bộ lọc của hộp chọn), AC-47 sau khi ghép                                                                                                                                                    |
| 043      | `AnalysisMessages`, view                                                | Test: không câu nào chứa “wine”, kể cả câu R1–R3 và thông báo lỗi; File Path chứa “wine” hiện nguyên (AC-45)                                                                                       |


NFR:

- NFR-01: benchmark trên file 1 GiB sinh tạm (AC-32), thử tay trên Mac dev.
- NFR-02: AC-14.
- NFR-03: hằng số `ReadBudget` của `pe-dll-imports` (B2 NFR-03 khớp NFR-03 của feature này); AC-09 kiểm lại ở đây.
- NFR-04: parser chỉ đọc vùng header; test đếm byte đã đọc qua `ByteSourcePort` giả không tăng theo kích thước file (AC-32).
- NFR-05: không target nào của feature import framework mạng; AC-33.
- NFR-06: `PathMasker` (AC-31).
- NFR-07: không có code xóa tự động (AC-40).
- NFR-08: `AnalysisMessages` (AC-41).

## 5. Data Flow

1. **Nhận file** (REQ-001, 042; C-1, C-2, C-5): `wine-run-exe` `RunIntakeUseCase` chấp nhận một file `.exe` (từ nút chọn, kéo thả hoặc danh sách quét; alias đã giải) → thay vì chạy, chuyển URL file cho `AnalysisSessionUseCase`. Khi runtime chưa sẵn sàng, `wine-run-exe` đã tắt việc đưa file vào nên không có phiên phân tích. *(Cần `wine-run-exe` sửa REQ-001, D-5.)*
2. **Phân tích** (REQ-002–023): `AnalysisSessionUseCase` tạo Result ID và Application ID dự kiến qua `IDGeneratorPort` → `ByteSourceOpenerPort.open` (một `ByteSourcePort` cho cả phiên) → `PEHeaderParser` (S1–S5, đọc vùng nhỏ; dựng `PEImportInput`) → `ImportFactsReader` (F4, F5 qua `DLLImportListReader` của `pe-dll-imports`; F6 tự đọc) → `AssessmentEngine` (lấy phiên bản qua `RuntimeVersionPort`) → tính SHA-256: đọc khối 1 MiB qua chính handle đó, `SHA256AccumulatorPort.update`, kiểm hủy trước mỗi lần đọc, phát tiến trình khi `ClockPort` báo đã qua ≥ 0,5 giây → quyết định trạng thái hoàn tất → đóng handle. Mọi thứ chỉ ở trong bộ nhớ.
3. **Liên kết và lưu** (REQ-023–029, 033, 034): `ApplicationLinkUseCase` đọc kho qua `AnalysisHistoryStorePort` (hỏng → dừng, không có bước liên kết) → gợi ý theo File Path → người dùng xác nhận → dựng tài liệu mới (thêm result; nếu là Application mới thì thêm Application trong cùng tài liệu) → ghi một lần, nguyên tử. Lỗi hoặc không rõ → đọc lại: có Result ID → coi là đã lưu; chưa có → báo lỗi, cho thử lại với cùng Result ID và Application ID dự kiến.
4. **Thử chạy** (REQ-036–039; C-4): “Thử chạy” → `RunHandoffPort` hỏi thông báo truy cập file đã xác nhận chưa; chưa → hiện thông báo (“Hủy” → dừng, giữ result) → `ByteSourceOpenerPort.open` lại, ghi định danh (bước 1) → hash qua handle (bước 2) → so định danh handle và đường dẫn (bước 3) → `FileIdentityPort` ngay trước khi giao (bước 4) → `RunHandoffPort.start(fileURL)`; lệch ở bất kỳ bước nào → hủy, yêu cầu phân tích lại, không gọi `start`.
5. **History** (REQ-030–035, 041): View → `AnalysisHistoryUseCase` → kho → xóa một result hoặc xóa toàn bộ (sau xác nhận) bằng một lần ghi nguyên tử → `AnalysisLogPort` ghi dòng audit (không File Path); ghi log lỗi → vẫn xong việc xóa, hiện cảnh báo.
6. **Log** (REQ-040): mọi dòng log của feature đi qua `PathMasker`; không ghi nội dung file PE.

## 6. Thiết kế cho các điểm khó

### 6.1 Parser an toàn với file độc (REQ-005, 016, 017; NFR-03, NFR-04)

- `ByteSourcePort.read(offset:count:)` (của `pe-dll-imports`) trả đúng số byte đã đọc; parser coi đọc thiếu là “nằm ngoài file”.
- Mọi phép cộng, nhân offset dùng `UInt64` và kiểm tràn; tràn = không đạt kiểm tra đó (cấu trúc cốt lõi) hoặc “chưa đủ dữ liệu” (vùng tùy chọn).
- F4, F5 do `pe-dll-imports` đọc: RVA → offset (RVA không thuộc section nào → “chưa đủ dữ liệu”, khớp O-6), giới hạn 4.096 descriptor gộp, 65.536 hàm, tên ≤ 256 byte, Import và Delay Import độc lập (AC-37). Feature này không đọc lại bảng import.
- Ghép `DLLImportList` → F4, F5 (D1-3): entry `import` → F4, entry `delay-import` → F5, giữ thứ tự; mỗi DLL lấy tên, số hàm, cờ ordinal (A-1); bỏ qua `forwarderChainNonZero`; trạng thái `chua-du-du-lieu` và mã lý do (`khong-anh-xa`, `ngoai-du-lieu`, `tran-so`, `ten-khong-hop-le`, `dinh-dang-cu`, `vuot-gioi-han`) → “chưa đủ dữ liệu” kèm lý do tương ứng trong `AnalysisMessages`; `vuot-gioi-han` → “chưa đủ dữ liệu — vượt giới hạn đọc” (REQ-017); `da-huy` → xử lý như người dùng hủy phiên (REQ-022).
- F6 (CLR): đổi RVA qua `RVAMapper`, đọc qua `BoundedReader` của `pe-dll-imports`; lỗi F6 không làm mất F4, F5 và ngược lại (AC-37).

### 6.2 SHA-256, tiến trình và hủy (REQ-021, 022; NFR-02)

- Chạy trong một `Task`; trước mỗi lần đọc khối kiểm `Task.isCancelled`. Khối 1 MiB: trên SSD một lần đọc ngắn hơn nhiều so với 1 giây, nên bấm hủy có hiệu lực trong ≤ 1 giây trong trường hợp thường. Lần đọc của hệ điều hành đang chạy không bị ngắt (giới hạn đã ghi ở NFR-02).
- Hủy hoặc lỗi → bỏ bộ cộng dồn, không có giá trị hash nào ra khỏi Usecase.
- Lỗi đọc trong lúc hash: S1–S5 đạt → “Không phân tích được” (REQ-022, W-01); S1–S5 không đạt → SHA-256 “chưa biết” (Q16).

### 6.3 Ghi History nguyên tử và idempotent (REQ-024, 026, 027, 031, 032)

- Một file JSON duy nhất cho toàn bộ History. Mỗi thao tác (lưu result, tạo Application kèm result đầu tiên, xóa một, xóa toàn bộ) = đọc tài liệu → sửa trong bộ nhớ → ghi file tạm → `fsync` → thay thế nguyên tử. Không bao giờ có trạng thái nửa vời trên đĩa.
- Một `actor` trong Usecase giữ thứ tự ghi; WinNest là app một cửa sổ chính nên không có hai tiến trình ghi cùng lúc (giả thiết ghi ở Q2).
- Idempotent: trước khi thêm, kiểm Result ID đã có chưa; có → thành công không ghi. Application ID dự kiến tạo khi bắt đầu phiên, nên thử lại không tạo Application thứ hai.
- Kho nhớ kết quả lần đọc gần nhất; nếu là “hỏng” thì từ chối mọi lệnh ghi (phòng thủ cho REQ-033). Chỉ khi đọc lại thành công mới ghi được.
- `schemaVersion: 1` trong tài liệu; gặp phiên bản lạ → coi là hỏng (không ghi đè dữ liệu của bản app mới hơn).

### 6.4 Kiểm tra toàn vẹn lúc chạy (REQ-038, 039; O-1)

- Định danh = (`st_dev`, `st_ino`, `st_size`, `st_mtimespec`). Bước 1 và 3 dùng `fstat` trên handle; bước 3 và 4 dùng `stat` trên đường dẫn (theo symlink, vì Wine cũng mở theo đường dẫn).
- Bước 4 đặt sát lời gọi `RunHandoffPort.start`, không có hộp thoại hay `await` giao diện nào giữa hai bước (C-4).
- Rủi ro tồn dư sau bước 4 giữ nguyên như SPEC; câu chữ không tuyên bố bảo đảm tuyệt đối (AC-35).

### 6.5 Không hiện tên Wine (REQ-043)

- Nhận định lưu **khóa câu chữ** và tham số (phiên bản), không lưu câu hoàn chỉnh; `AnalysisMessages` dựng câu khi hiển thị. Evidence nội bộ (`lib/wine/...`) chỉ nằm trong `CompatibilityRules` và log, không có trong câu chữ.
- Test duyệt mọi câu trong `AnalysisMessages` như cách `embed-wine` kiểm REQ-025. View không tự đặt câu chữ (kiểm ở post-code review, vì không có test target giao diện).

## 7. State-change classification


| Luồng                                                     | Category                                                                    | Checkpoint                                                                           |
| :--------------------------------------------------------- | :--------------------------------------------------------------------------- | :------------------------------------------------------------------------------------ |
| Phân tích, tính hash, đánh giá                            | none (chỉ đọc file người dùng chọn)                                         | —                                                                                    |
| Ghi `analysis-history.json` (lưu result, tạo Application) | persistence schema/business-data mutation (cục bộ)                          | Schema (mục 6.3) duyệt cùng TASKS; post-code review                                  |
| Xóa result, xóa toàn bộ History                           | business-data mutation, không hoàn tác được                                 | Xác nhận theo REQ-032; audit REQ-041; post-code review; thử tay chỉ trên dữ liệu thử |
| Ghi log của feature                                       | persistence (cục bộ)                                                        | Q1; post-code review kiểm che path                                                   |
| Giao file cho `wine-run-exe` để chạy                      | external side effect, không hoàn tác được (chương trình sửa được file thật) | Thông báo truy cập file của `wine-run-exe`; thử tay chỉ khi Human cho phép           |
| Đọc `state.json` của `embed-wine`                         | none (chỉ đọc)                                                              | Q3                                                                                   |


Shared-contract impact:

- `.sdd/shared_context.md`: chưa có mục nào về file trong Application Support; feature này thêm `analysis-history.json`. Đề xuất ghi vào shared context qua `/sdd-sync` sau khi PLAN được duyệt (owner: Bùi Ngọc Trường Giang).
- Consumer của contract `dll-import-list` và `byte-source-port` (`.sdd/shared_context.md`, Producer `pe-dll-imports`, cả hai DRAFT v0.1.0; owner Bùi Ngọc Trường Giang). Ngoài contract, feature này dùng `RVAMapper`, `BoundedReader` của `pe-dll-imports` (cùng target Usecase); nếu B2 đổi hai thành phần này thì phải xem lại F6 (D1-2).
- Phụ thuộc nội bộ, phía cung cấp là feature khác: `wine-run-exe` (nang) cung cấp lối vào file, thông báo truy cập file và bắt đầu phiên — cần sửa REQ-001 (D-5); `embed-wine` (Human project owner) cung cấp phiên bản runtime đang dùng (Q3). Feature này không sửa artifact của hai feature đó.
- “Dữ liệu người dùng” của `embed-wine` chưa có Analysis History (D-1): file riêng giảm rủi ro nhưng chưa có ràng buộc ở phía `embed-wine`.

## 8. Consistency Map

Task dự kiến; TASKS chốt lại. Mọi task chờ `embed-wine` T001 và Human duyệt lại profile. Lệnh “3 lệnh swift” = `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`.


| Task                                                                                                       | REQ / NFR                                  | Phụ thuộc                                                         | Ước tính | Lệnh                  | Evidence                                             | `/sdd-sync`                                     | Post-code review |
| :---------------------------------------------------------------------------------------------------------- | :------------------------------------------ | :----------------------------------------------------------------- | :-------- | :--------------------- | :---------------------------------------------------- | :----------------------------------------------- | :---------------- |
| W01 Domain: S1–S5, F1–F6, Assessment, bảng quy tắc, phiên, History, định danh file; `ByteSourceOpenerPort` | 005–010, 023, 026                          | `embed-wine` T001; `pe-dll-imports` T001 (`ByteSourcePort`)       | 3 giờ    | 3 lệnh swift          | Test kiểu và chuyển trạng thái                       | Không                                           | Có               |
| W02 `PEHeaderParser` (S1–S5, F1–F3, dựng `PEImportInput`)                                                  | 005–007                                    | W01                                                               | 4 giờ    | 3 lệnh swift          | AC-05, phần AC-01                                    | Không                                           | Có               |
| W03 `ImportFactsReader` (F4, F5 qua `pe-dll-imports`; F6)                                                  | 007, 008, 016, 017, NFR-03, NFR-04         | W02; `pe-dll-imports` T006                                        | 2 giờ    | 3 lệnh swift          | AC-07–10, 37                                         | Không                                           | Có               |
| W04 `AssessmentEngine`, `AnalysisMessages`, `PathMasker`                                                   | 009–015, 018–020, 040, 043, NFR-06, NFR-08 | W01                                                               | 4 giờ    | 3 lệnh swift          | AC-01–04, 11–13, 41, 45                              | Không                                           | Có               |
| W05 `AnalysisSessionUseCase` (phiên, hash, tiến trình, hủy)                                                | 001–004, 021–023, 028, NFR-01, NFR-02      | W02–W04; `embed-wine` T003 (`ClockPort`)                          | 4 giờ    | 3 lệnh swift          | AC-06, 14, 15, 38, 42, 48                            | Không                                           | Có               |
| W06 `ApplicationLinkUseCase`, `AnalysisHistoryUseCase`                                                     | 023–035, 041                               | W05                                                               | 4 giờ    | 3 lệnh swift          | AC-17–26, 39, 43, 44                                 | Không                                           | Có               |
| W07 `TryRunUseCase`                                                                                        | 036–039                                    | W05, W06                                                          | 3 giờ    | 3 lệnh swift          | AC-03, 11, 27–29, 34, 35, 46 (port giả)              | Không                                           | Có               |
| W08 Adapter đọc file, định danh, SHA-256                                                                   | 004, 021, 038, NFR-04                      | W01; `embed-wine` T001                                            | 3 giờ    | 3 lệnh swift          | AC-16; test adapter với symlink, alias, file đổi tên | Không                                           | Có               |
| W09 Adapter History, log, phiên bản runtime                                                                | 011, 026, 027, 031–035, 041                | W06; `embed-wine` T003, T012                                      | 4 giờ    | 3 lệnh swift          | AC-25, 26, 31, 40; ghi lỗi giữa chừng                | Có (`analysis-history.json` vào shared context) | Có               |
| W10 Giao diện phân tích, liên kết, History                                                                 | 002, 006, 020, 023, 025, 030–033, 037, 043 | W05–W07                                                           | 4 giờ    | `swift build`, lint   | Post-code review; thử tay                            | Không                                           | Có               |
| W11 Ghép vào `wine-run-exe` và app                                                                         | 001, 038, 042                              | W07–W10; D-5; `wine-run-exe` T002, T004, T011; `embed-wine` T009a | 3 giờ    | 3 lệnh swift          | AC-30, 36, 47                                        | Có                                              | Có               |
| W12 Thử tay trên Mac                                                                                       | AC-27, 28, 30, 32, 33, 45–47               | W11                                                               | 3 giờ    | Không có lệnh tự động | Báo cáo trong `.sdd/reviews/`                        | Có                                              | Không            |


Tổng ước tính 41 giờ (W03 giảm từ 4 xuống 2 giờ vì phần đọc import chuyển sang `pe-dll-imports`). W01–W10 không cần D-5; W11, W12 bị chặn tới khi `wine-run-exe` sửa REQ-001. Ước tính chỉ để thấy task nào quá lớn, không phải cam kết.

## 9. Dependencies

1. Duyệt PLAN này.
2. `embed-wine` T001 (khung dự án), sau đó Human duyệt lại profile.
3. W01 → W02 → W03; W04 song song với W02, W03; W08 song song sau W01. W01 cần `pe-dll-imports` T001; W03 cần `pe-dll-imports` T006 (D1-5).
4. W05 → W06 → W07; W09 sau W06; W10 sau W05–W07.
5. D-5: nang sửa `wine-run-exe` REQ-001 qua `/sdd-update` → W11 → W12.
6. Phụ thuộc ngoài feature: `pe-dll-imports` T001, T002, T006 (contract `dll-import-list`, `byte-source-port`); `embed-wine` T003 (`ClockPort`, `WineRuntimeRecord`), T012 (`JSONStateStore`), T009a; `wine-run-exe` T002, T004, T011.

## 10. Risks & Mitigations


| Rủi ro                                                                                                              | Mức                                   | Giảm thiểu                                                                                                                                                  |
| :------------------------------------------------------------------------------------------------------------------- | :------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `wine-run-exe` được code trước theo REQ-001 hiện tại (chạy ngay), luồng chạy bỏ qua phân tích                       | Cao                                   | D-5; W11 bị chặn tới khi REQ-001 được sửa; báo nang trước khi `wine-run-exe` bắt đầu T002, T004                                                             |
| File độc làm parser tràn số, đọc ngoài file hoặc treo                                                               | Cao                                   | Mục 6.1; test với file mẫu hỏng cho mỗi biên (AC-05, AC-09); post-code review riêng cho parser; phần bảng import do `pe-dll-imports` kiểm (AC-01–23 của B2) |
| `pe-dll-imports` đổi contract `dll-import-list`/`byte-source-port` (đang DRAFT) hoặc đổi `RVAMapper` làm F4–F6 lệch | Trung bình                            | Cùng owner; mọi thay đổi qua `/sdd-update` của B2 và `/sdd-sync`; W03 chỉ bắt đầu sau B2 T006 (contract FROZEN)                                             |
| History hỏng làm mất dữ liệu hoặc bị ghi đè                                                                         | Trung bình                            | Mục 6.3: ghi nguyên tử, kho từ chối ghi khi hỏng, file hỏng giữ nguyên (AC-25)                                                                              |
| Rủi ro TOCTOU tồn dư sau bước 4                                                                                     | Trung bình, **Human chấp nhận (O-1)** | Mục 6.4; không có tương tác giao diện giữa bước 4 và lúc giao                                                                                               |
| Hủy hash không có hiệu lực trong 1 giây trên ổ mạng hoặc ổ chậm                                                     | Thấp                                  | Khối 1 MiB; giới hạn đã ghi ở NFR-02; thử tay ở W12                                                                                                         |
| Hai khái niệm “ứng dụng”: Application của feature này và danh sách ứng dụng đã cài của `app-list` (`library.json`)  | Trung bình                            | Q6                                                                                                                                                          |
| Đọc `state.json` của `embed-wine` làm hai feature phụ thuộc định dạng của nhau                                      | Trung bình                            | Q3: đọc qua thành phần của `embed-wine`, không tự giải mã file                                                                                              |
| `embed-wine` thêm thao tác dọn dữ liệu xóa nhầm History (D-1)                                                       | Thấp                                  | File riêng ngoài `Runtimes/`, `Prefixes/`, `Logs/`; AC-40                                                                                                   |
| Một người có Mac để build, thử                                                                                      | Cao                                   | W01–W09 chủ yếu là test thuần, viết được trước; thử tay gom vào W12                                                                                         |


## 11. Questions for Human reviewer

Human (Bùi Ngọc Trường Giang) trả lời ngày 2026-12-10: đồng ý assumption đề xuất của cả Q1–Q7. Không còn câu hỏi mở.

### Q1: Nơi ghi log của feature

- **Điều chưa rõ**: SPEC REQ-040, REQ-041 yêu cầu log (gồm audit xóa) nhưng không nói ghi ở đâu. `Logs/` của `embed-wine` là log phiên chạy và bị xoay vòng khi vượt 50 MiB, có thể xóa mất audit.
- **Assumption hiện tại**: Ghi vào file riêng `Application Support/WinNest/analysis.log`, ngoài `Logs/`; khi file vượt 5 MiB thì đổi tên thành `analysis.log.1` (giữ một bản cũ).
- **Ảnh hưởng nếu assumption sai**: `FileAnalysisLog` và vị trí audit; nếu phải giữ audit lâu dài thì không được xoay vòng.
- **Câu hỏi cụ thể**: Đồng ý file riêng với giới hạn 5 MiB và một bản cũ không?

### Q2: File và định dạng Analysis History

- **Điều chưa rõ**: Binding chỉ nói “file JSON trong Application Support”.
- **Assumption hiện tại**: Một file `Application Support/WinNest/analysis-history.json` riêng (không gộp vào `state.json` của `embed-wine`), có `schemaVersion: 1`; một actor ghi tuần tự; chỉ một tiến trình WinNest chạy cùng lúc.
- **Ảnh hưởng nếu assumption sai**: `JSONAnalysisHistoryStore`; nếu gộp vào `state.json` thì History hỏng kéo theo runtime hỏng và ngược lại.
- **Câu hỏi cụ thể**: Đồng ý file riêng `analysis-history.json` không?

### Q3: Lấy phiên bản thành phần tương thích sẽ dùng (REQ-011)

- **Điều chưa rõ**: `embed-wine` có `WineRuntimeRecord` và `RuntimeEligibility` nhưng chưa có hàm công khai trả “phiên bản sẽ dùng để chạy”.
- **Assumption hiện tại**: `RuntimeVersionReader` gọi `RuntimeEligibility` của `embed-wine` (chỉ đọc) để lấy bản dùng được hiện tại, không tự đọc `state.json`. Nếu `embed-wine` cần thêm hàm, nhờ chủ `embed-wine` thêm.
- **Ảnh hưởng nếu assumption sai**: Phải đọc trực tiếp `state.json` (phụ thuộc định dạng) hoặc REQ-011 luôn ra “chưa đủ dữ liệu”.
- **Câu hỏi cụ thể**: Đồng ý lấy qua `RuntimeEligibility` của `embed-wine` không?

### Q4: Giao tiếp với `wine-run-exe` sau D-5

- **Điều chưa rõ**: SPEC cần `wine-run-exe` (a) chuyển file đã chấp nhận sang phân tích thay vì chạy, (b) cho hỏi riêng và hiện riêng thông báo truy cập file, (c) bắt đầu phiên cho file đã xác minh mà không hiện lại thông báo.
- **Assumption hiện tại**: Ba điểm này nằm trong lần `/sdd-update` của nang cho `wine-run-exe`. Feature này định nghĩa `RunHandoffPort` gồm `isAccessNoticeConfirmed()`, `showAccessNotice() -> Bool`, `start(fileURL:)`; adapter ở `WinNestApp` gọi `wine-run-exe`.
- **Ảnh hưởng nếu assumption sai**: W11 và thứ tự C-4.
- **Câu hỏi cụ thể**: Bạn sẽ chuyển ba điểm (a), (b), (c) cho nang cùng D-5 chứ?

### Q5: Vị trí giao diện

- **Điều chưa rõ**: SPEC không nói kết quả phân tích và History hiện ở đâu.
- **Assumption hiện tại**: Kết quả phân tích hiện trong một sheet trên màn hình chọn file của `wine-run-exe`; History mở từ menu “Lịch sử phân tích”, liệt kê Application rồi tới result.
- **Ảnh hưởng nếu assumption sai**: W10 và điểm gắn ở W11.
- **Câu hỏi cụ thể**: Đồng ý sheet + mục menu riêng không?

### Q6: Application của feature này và danh sách ứng dụng của `app-list`

- **Điều chưa rõ**: `app-list` (D1) có danh sách ứng dụng đã cài trong `library.json`. Feature này có Application ID riêng để nhóm kết quả phân tích. Hai khái niệm khác nhau nhưng cùng chữ “ứng dụng” trên giao diện.
- **Assumption hiện tại**: Giữ tách biệt trong v1; trên giao diện của feature này gọi là “ứng dụng đã phân tích”; không đọc, không ghi `library.json`.
- **Ảnh hưởng nếu assumption sai**: Nếu phải gắn với mục của `app-list` thì đổi Data Model, cần `/sdd-update` SPEC.
- **Câu hỏi cụ thể**: Đồng ý giữ tách biệt trong v1 không?

### Q7: `fstat`/`stat` của Darwin

- **Điều chưa rõ**: Profile ghi “framework có sẵn của Apple” nhưng không liệt kê API lấy inode của file đang mở.
- **Assumption hiện tại**: Dùng `fstat`/`stat` (Darwin, có sẵn trong macOS) trong `WinNestInfrastructure`; không cần thêm binding.
- **Ảnh hưởng nếu assumption sai**: REQ-038 không làm được bằng `FileManager` vì nó chỉ đọc theo đường dẫn, không theo file đang mở.
- **Câu hỏi cụ thể**: Đồng ý không cần sửa profile cho việc này?

Giả thiết khác (không cần trả lời nếu đồng ý): file mẫu PE do test tự sinh bằng mảng byte, không commit binary; khối đọc hash 1 MiB; tiến trình phát mỗi 0,5 giây; benchmark AC-32 dùng file 1 GiB sinh tạm và xóa sau khi đo.

---

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: v0.2.0 (D-1 của `pe-dll-imports`, Human đồng ý D1-1 đến D1-6 ngày 2026-12-14): F4, F5 lấy từ `DLLImportListReader` của `pe-dll-imports`; `ByteSourcePort` lấy từ `pe-dll-imports`, feature này thêm `ByteSourceOpenerPort` để mở file; `ImportReader` đổi thành `ImportFactsReader` (ghép F4, F5; tự đọc F6 qua `RVAMapper` của B2); `PEHeaderParser` dựng `PEImportInput`; W01 phụ thuộc B2 T001, W03 phụ thuộc B2 T006, W03 còn 2 giờ (tổng 41 giờ). Không đổi requirement: giới hạn đọc, quy tắc RVA (O-6), độc lập Import/Delay Import (AC-37) và dữ liệu lưu (A-1) khớp SPEC `pe-dll-imports` v0.1.0.
- Feature Lock boundary affected: no change; Spec revision required: no (SPEC v0.2.0 giữ nguyên hành vi).
- Material state-change classification: shared/public contract (feature này thành consumer của `dll-import-list`, `byte-source-port`); các mục khác ở mục 7 không đổi.
- Downstream artifacts invalidated: `TASKS.md` v0.1.0 (T001, T002, T003, T005, T007, T008 nhắc `ByteSourcePort`/`ImportReader`); `.sdd/reviews/audit-pe-header-analysis.md`, `trace-pe-header-analysis.md` lập trên PLAN v0.1.0 (lập lại trước khi code). Chưa có code, test.
- Required trace, test, and sync actions: `/sdd-update --feature=pe-header-analysis --artifact=tasks`; `/sdd-sync --feature=pe-dll-imports` cập nhật Compatibility của `byte-source-port` sau khi PLAN, TASKS này được duyệt; `/sdd-trace` khi có code.
- Review follow-up: Human review PLAN v0.2.0.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/pe-header-analysis/PLAN.md` v0.2.0 DRAFT — áp D-1: dùng `pe-dll-imports` cho F4, F5 và `ByteSourcePort`.
- Recommendation: Duyệt PLAN v0.2.0 bằng `/sdd-review --feature=pe-header-analysis --artifact=plan --status=APPROVED --decision="..." --reviewer="..." --follow-up="/sdd-update --feature=pe-header-analysis --artifact=tasks"`.
- Evidence: `pe-dll-imports` SPEC v0.1.0 APPROVED & LOCKED, PLAN v0.1.0 APPROVED (Q1, Q2, Q3), TASKS v0.1.0 APPROVED; `.sdd/shared_context.md` record `dll-import-list`, `byte-source-port` DRAFT (sync APPROVED 2026-12-14T13:27:10+07:00); SPEC `pe-header-analysis` v0.2.0 mục 4 (F4, F5), A-1, O-6, NFR-03, AC-37.
- Risks and assumptions: Mục 10 (dòng mới về contract B2). F6 dùng `RVAMapper` ngoài contract (D1-2). Code của feature này chờ thêm B2 T001, T006.
- Alternatives considered: Giữ `ImportReader` tự đọc (hai bản cùng quy tắc, dễ lệch); thêm `open` vào `byte-source-port` (contract to hơn, D4/B7 phải mang theo việc mở file); B1 tự giữ bộ đổi RVA cho F6 (hai bản quy tắc).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED` PLAN v0.2.0.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt PLAN v0.2.0 (D-1): đồng ý D1-1 đến D1-6; F4, F5 và ByteSourcePort lấy từ pe-dll-imports; thêm ByteSourceOpenerPort; ImportFactsReader; không sửa SPEC
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-14T13:31:56+07:00
- Follow-up: /sdd-update --feature=pe-header-analysis --artifact=tasks (D1-5)
