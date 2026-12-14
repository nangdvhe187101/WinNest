# PLAN — pe-dll-imports

# Version: 0.1.0
# Status: APPROVED
# Spec: `.sdd/features/pe-dll-imports/SPEC.md` v0.1.0 APPROVED & LOCKED (Bùi Ngọc Trường Giang, 2026-12-14T00:56:17+07:00)
# Depth: DETAILED (kế thừa) · Risk posture: elevated
# Ngày tạo: 2026-12-14

---

## 1. Architecture Profile Reference

- Profile: `.sdd/architecture-profile.md` v2.0.0 APPROVED (nang, 2026-12-04T04:10:57+07:00).
- Binding dùng: Swift 6, Clean Architecture 6 SPM target (profile mục 2.1); test bằng Swift Testing qua `swift test`. Không package bên thứ ba, không lưu trữ, không mạng, không giao diện.
- Lệnh xác minh (APPROVED): `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- Repository chưa có `Package.swift`, `Sources/`: mọi task chờ `embed-wine`/T001 và Human duyệt lại profile (RFC-002), như `pe-header-analysis`.

## 2. Architectural Approach

- B2 là code thuần trong `WinNestUsecase` (thuật toán đọc) và `WinNestDomain` (kiểu dữ liệu). Không có adapter Infrastructure, view hay nối ở App riêng: bên gọi (B1, D4) tự mở file và truyền nguồn đọc byte.
- Đọc byte qua port `ByteSourcePort` (đọc `count` byte tại `offset`; trả số byte thật đọc được). Vì vậy test chỉ cần mảng byte giả, không cần file thật (Q1).
- Mọi phép tính vị trí dùng `UInt64` với `addingReportingOverflow`, `multipliedReportingOverflow` (REQ-005, REQ-007, NFR-04).
- Một bộ đếm giới hạn (`ReadBudget`) dùng chung cho Import và Delay Import để giới hạn 4.096 descriptor và 65.536 hàm là giới hạn gộp (REQ-018).
- Hủy: dùng cơ chế hủy của Swift Concurrency; kiểm `Task.isCancelled` ngay trước mỗi lần gọi `ByteSourcePort` (REQ-021).
- Mỗi hàm nghiệp vụ mang `/// @ears .sdd/features/pe-dll-imports/SPEC.md#REQ-XXX` (`ENG-01`).

## 3. Components

| Layer / target | File | Trách nhiệm | REQ |
| :--- | :--- | :--- | :--- |
| Domain | `Sources/WinNestDomain/PEAnalysis/DLLImports/PEImportInput.swift` | Đầu vào: PE32/PE32+, `NumberOfRvaAndSizes`, Data Directory 1 và 13, danh sách `PESectionHeader` (4 trường), kích thước file (Q2) | 001 |
| Domain | `PEAnalysis/DLLImports/DLLImportList.swift` | `DLLImportList`, `DLLImportEntry`, trạng thái nguồn (`co`, `khongCo`, `chuaDuDuLieu(lyDo)`), `ReadIssueReason` (6 lý do), kết quả `daHuy` | SPEC mục 5, 019 |
| Usecase | `Sources/WinNestUsecase/Ports/ByteSourcePort.swift` | Port đọc byte (Q1) | 001, 020 |
| Usecase | `PEAnalysis/DLLImports/RVAMapper.swift` | Chọn section đầu tiên chứa RVA; tính vị trí; kiểm vượt dữ liệu thô, ngoài file, tràn số | 005, 006, 007 |
| Usecase | `PEAnalysis/DLLImports/BoundedReader.swift` | Đọc `n` byte tại RVA: gọi `RVAMapper`, kiểm hủy, gọi port, coi đọc thiếu/lỗi là `ngoai-du-lieu` | 020, 021 |
| Usecase | `PEAnalysis/DLLImports/ReadBudget.swift` | Đếm descriptor, hàm gộp hai nguồn; báo vượt | 018 |
| Usecase | `PEAnalysis/DLLImports/DLLNameReader.swift` | Đọc tối đa 257 byte đến byte 0; kiểm 1–256 byte, `0x20`–`0x7E` | 013, 014 |
| Usecase | `PEAnalysis/DLLImports/ThunkCounter.swift` | Đếm mục khác 0 (4 hoặc 8 byte), cờ ordinal theo bit cao; dừng ở 0, lỗi hoặc hết budget | 010, 012, 018 |
| Usecase | `PEAnalysis/DLLImports/ImportTableReader.swift` | Descriptor 20 byte, dừng ở descriptor 0 (không dùng size); `OriginalFirstThunk` rồi `FirstThunk`; cờ forwarder (khác 0 và khác `0xFFFFFFFF`) | 008, 009, 011 |
| Usecase | `PEAnalysis/DLLImports/DelayImportTableReader.swift` | Descriptor 32 byte; bit 0 `Attributes`; kiểu cũ → `dinh-dang-cu` | 015, 016, 017 |
| Usecase | `PEAnalysis/DLLImports/DLLImportListReader.swift` | Điểm vào công khai `read(input:source:) async -> DLLImportListResult`; “không có” theo REQ-004; Import rồi Delay, độc lập; ghép kết quả; không suy luận | 002, 003, 004, 019, 021 |
| Test | `Tests/WinNestUsecaseTests/PEAnalysis/DLLImports/*Tests.swift` | Test theo AC-01 đến AC-23 | tất cả |
| Test | `Tests/WinNestUsecaseTests/PEAnalysis/DLLImports/Fixtures/PEImportSampleBuilder.swift` | Dựng `PEImportInput` và mảng byte cho từng AC; nguồn byte giả có thể giả kích thước 1 GiB, đếm byte đã đọc, trả thiếu byte theo kịch bản (Q4) | AC-01–23 |

Không có tệp trong `WinNestInfrastructure`, `WinNestInterface`, `WinNestApp`.

## 4. REQ-to-Component Mapping

| REQ | Thành phần | Kiểm tra (AC) |
| :--- | :--- | :--- |
| 001 | `PEImportInput`, `ByteSourcePort` | Mọi AC dựng đầu vào theo REQ-001; test AC-01 ghi `@ears` cho REQ-001 (lint W-01) |
| 002 | `DLLImportListReader` (không có nhánh suy luận), cấu trúc target | AC-01, AC-22: kết quả không có trường nhận định; target không import framework mạng |
| 003 | `DLLImportListReader` | AC-04, AC-16 |
| 004 | `DLLImportListReader` | AC-03; thêm test RVA = 0 / size ≠ 0 và RVA ≠ 0 / size = 0 (lint I-01) |
| 005 | `RVAMapper` | AC-07; test `VirtualSize` = 0 dùng `SizeOfRawData` |
| 006 | `RVAMapper` | AC-04 |
| 007 | `RVAMapper`, `BoundedReader` | AC-05, AC-06 |
| 008 | `ImportTableReader` | AC-01, AC-08 |
| 009 | `ImportTableReader` | AC-10 |
| 010 | `ThunkCounter` | AC-01, AC-02, AC-09 |
| 011 | `ImportTableReader` | AC-13 |
| 012 | `ThunkCounter` | AC-12 |
| 013, 014 | `DLLNameReader` | AC-05, AC-11, AC-19 |
| 015 | `DelayImportTableReader` | AC-14 |
| 016 | `DelayImportTableReader` | AC-15 |
| 017 | `DelayImportTableReader` | AC-16 |
| 018 | `ReadBudget`, `ThunkCounter`, readers | AC-17, AC-18 |
| 019 | `DLLImportListReader` | AC-14, AC-19 |
| 020 | `BoundedReader` | AC-20 |
| 021 | `BoundedReader`, `DLLImportListReader` | AC-21 |

NFR: NFR-01 → AC-23 đo thời gian trên Mac dev, trong ngân sách B1 NFR-01; NFR-02 → AC-23 (đếm byte đọc qua nguồn giả 1 GiB; bộ nhớ không theo kích thước file); NFR-03 → hằng số trong `ReadBudget`, `DLLNameReader` (AC-17); NFR-04 → AC-06; NFR-05 → AC-22 (chạy hai lần so sánh bằng nhau); NFR-06 → AC-22.

## 5. Data Flow

1. Bên gọi (B1 `AnalysisSessionUseCase`, D4 sau này) đã có cấu trúc cốt lõi đạt S1–S5 → dựng `PEImportInput` → gọi `DLLImportListReader.read(input:source:)` với `ByteSourcePort` đang mở (REQ-001).
2. Với từng nguồn (DD 1, rồi DD 13): REQ-004 kiểm “không có” → nếu có, reader tương ứng đọc descriptor qua `BoundedReader` → `RVAMapper` → `ByteSourcePort` (REQ-003, 005–008, 015).
3. Mỗi descriptor: `DLLNameReader` (REQ-013, 014) và `ThunkCounter` (REQ-010, 012); mọi lần đọc đi qua `ReadBudget` (REQ-018).
4. Lỗi một descriptor dừng nguồn đó (REQ-011, 017); lỗi tên hoặc danh sách hàm chỉ đánh dấu entry (REQ-012, 014).
5. Ghép Import rồi Delay theo thứ tự (REQ-019) → trả `DLLImportList`; nếu hủy → `daHuy` (REQ-021).
6. Bên gọi hiển thị, lưu hoặc suy luận; B2 không làm (REQ-002).

## 6. Thiết kế cho các điểm khó

- **Tràn số:** `RVAMapper` trả kết quả ba trạng thái (`viTri(UInt64)`, `khongAnhXa`, `ngoaiDuLieu`/`tranSo`) thay vì ném lỗi; mọi reader chỉ đọc qua `BoundedReader`, không tự tính vị trí.
- **Vòng lặp vô hạn:** không có vòng `while` nào không đi qua `ReadBudget`; budget hết thì dừng với `vuot-gioi-han` (AC-17, AC-18).
- **Tên 257 byte:** đọc đúng 257 byte một lần (hoặc ít hơn nếu gần cuối dữ liệu thô); không đọc từng byte để tránh 257 lần gọi port.
- **Đọc thiếu ở cuối file:** port trả ít byte hơn yêu cầu → `ngoai-du-lieu`; riêng tên DLL, nếu đã có byte 0 trong phần đọc được thì tên vẫn hợp lệ.
- **Bộ nhớ (NFR-02):** chỉ giữ các entry (≤ 4.096) và một bộ đệm ≤ 257 byte; không lưu bảng thô.

## 7. State-change classification

| Flow | Category | Checkpoint |
| :--- | :--- | :--- |
| Đọc DLL Import List | `none` (chỉ đọc, không ghi file, không đổi trạng thái) | Không cần checkpoint material |
| Tạo `ByteSourcePort` trong `WinNestUsecase/Ports` | shared/public contract (port dùng chung với B1) | Human duyệt Q1; B1 `/sdd-update` (D-1) |
| Kiểu `DLLImportList` dùng bởi B1, D4 | shared/public contract | `/sdd-sync` ghi record DRAFT (Q3) |

## 8. Shared-contract impact

- Contract `dll-import-list` v0.1.0: Producer `pe-dll-imports`; Consumers `pe-header-analysis` (F4, F5), `package-creator` (sau khi chủ D4 đồng ý); Owner Bùi Ngọc Trường Giang; Shape theo SPEC mục 5 (không gắn công nghệ); Compatibility: compatible với `pe-header-analysis` SPEC v0.2.0.
- Contract `byte-source-port`: Producer `pe-dll-imports` (Q1); Consumer `pe-header-analysis`.
- Sync-back owner: Bùi Ngọc Trường Giang; chạy `/sdd-sync --feature=pe-dll-imports` sau khi PLAN APPROVED để thêm hai record DRAFT vào `.sdd/shared_context.md` mục 3 (Q3).

## 9. Consistency Map

| Task dự kiến | REQ / NFR | Phụ thuộc | Ước tính | Lệnh | Evidence | `/sdd-sync` | Post-code review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| W01 Kiểu Domain + `ByteSourcePort` + fixture builder | 001, mục 5, 019 | `embed-wine`/T001 | 3 giờ | 3 lệnh swift | build + lint; test dựng fixture | Có (Q3) | Có |
| W02 `RVAMapper` + `BoundedReader` | 005–007, 020, 021, NFR-04 | W01 | 3,5 giờ | 3 lệnh swift | AC-04–07, 20, 21 | Không | Có |
| W03 `DLLNameReader` + `ReadBudget` + `ThunkCounter` | 010, 012–014, 018, NFR-03 | W02 | 4 giờ | 3 lệnh swift | AC-02, 09, 11, 12, 17–19 | Không | Có |
| W04 `ImportTableReader` | 008, 009, 011 | W03 | 3 giờ | 3 lệnh swift | AC-01, 08, 10, 13 | Không | Có |
| W05 `DelayImportTableReader` | 015–017 | W03 | 3 giờ | 3 lệnh swift | AC-14–16 | Không | Có |
| W06 `DLLImportListReader` + NFR | 002–004, 019, 021, NFR-01, 02, 05, 06 | W04, W05 | 3,5 giờ | 3 lệnh swift | AC-03, 22, 23; `/sdd-trace --diff` | Có (đóng băng contract) | Có |

Tổng khoảng 20 giờ; mỗi task ≤ 4 giờ. W04 và W05 có thể làm song song (khác file).

## 10. Dependencies

| ID | Phụ thuộc | Ảnh hưởng |
| :--- | :--- | :--- |
| D-1 | `pe-header-analysis` PLAN, TASKS: T003 gọi B2; `ByteSourcePort` lấy từ B2; parser B1 dựng `PEImportInput` | `/sdd-update --feature=pe-header-analysis --artifact=plan` rồi `tasks` sau khi PLAN này APPROVED |
| D-2 | `package-creator` nối vào B2 | Chủ D4 (hyy04) quyết |
| D-3 | `embed-wine`/T001 (`Package.swift`), profile duyệt lại, `AGENTS.md` mục 2.1 | Chặn mọi task code |

## 11. Risks & Mitigations

| Rủi ro | Tác động | Giảm thiểu |
| :--- | :--- | :--- |
| Sai công thức RVA với file có section lạ (`VirtualSize` = 0, chồng nhau) | Đọc sai DLL | Test riêng từng trường hợp (AC-07, test `VirtualSize` = 0); một chỗ tính duy nhất (`RVAMapper`) |
| Tràn số hoặc vòng lặp với file độc | Crash, treo | `UInt64` có kiểm tra tràn; mọi vòng lặp đi qua `ReadBudget` (AC-06, 17, 18) |
| B1 và B2 lệch nhau trong lúc B1 chưa sửa PLAN | Hai bộ đọc import | D-1 làm ngay sau khi PLAN này duyệt; B1 chưa có code nên chưa có lệch thực tế |
| Kiểm hủy quá thưa | Hủy chậm | Kiểm trước mỗi lần đọc; số lần đọc có trần nhờ budget |
| Fixture byte viết tay sai | Test xanh nhưng sai thực tế | Builder dựng từ các trường có tên; một test so với bố cục PE công khai (offset trường theo tài liệu PE của Microsoft) |

## Questions for Human reviewer

### Q1: Ai sở hữu `ByteSourcePort`
- **Điều chưa rõ**: B1 PLAN định nghĩa `ByteSourcePort`; B2 cũng cần đúng port đó. SPEC không nói ai tạo.
- **Assumption hiện tại**: B2 tạo `ByteSourcePort` (task W01); B1 dùng lại qua D-1.
- **Ảnh hưởng nếu assumption sai**: Nếu B1 giữ quyền tạo thì W01 phải chờ task của B1.
- **Câu hỏi cụ thể**: Đồng ý để B2 tạo `ByteSourcePort` không?

### Q2: Kiểu đầu vào `PEImportInput` đặt ở B2
- **Điều chưa rõ**: SPEC REQ-001 liệt kê dữ liệu đầu vào nhưng không nói kiểu dữ liệu thuộc feature nào.
- **Assumption hiện tại**: B2 định nghĩa `PEImportInput`, `PESectionHeader` trong Domain; parser B1 dựng chúng.
- **Ảnh hưởng nếu assumption sai**: B2 phải phụ thuộc kiểu của B1.
- **Câu hỏi cụ thể**: Đồng ý không?

### Q3: Ghi shared contract khi nào
- **Điều chưa rõ**: `DLLImportList` và `ByteSourcePort` dùng chung giữa nhiều feature.
- **Assumption hiện tại**: Sau khi PLAN duyệt, `/sdd-sync` ghi hai record trạng thái DRAFT vào `.sdd/shared_context.md`; đổi sang FROZEN khi có code (W06).
- **Ảnh hưởng nếu assumption sai**: Chờ đến khi có code thì D4 không có chỗ tham chiếu chính thức.
- **Câu hỏi cụ thể**: Ghi DRAFT ngay sau khi duyệt PLAN không?

### Q4: Bộ dựng file mẫu riêng
- **Điều chưa rõ**: B1 có `PESampleBuilder` (T003 của B1); B2 cần dựng bảng import chi tiết hơn.
- **Assumption hiện tại**: B2 có `PEImportSampleBuilder` riêng; B1 có thể dùng lại sau.
- **Ảnh hưởng nếu assumption sai**: Nếu dùng chung một builder thì W01 phụ thuộc B1.
- **Câu hỏi cụ thể**: Đồng ý builder riêng không?

### Q5: Thư mục
- **Điều chưa rõ**: Đặt code ở `PEAnalysis/DLLImports/` hay thư mục ngang hàng `DLLImports/`.
- **Assumption hiện tại**: `PEAnalysis/DLLImports/` (cùng nhóm phân tích PE).
- **Ảnh hưởng nếu assumption sai**: Chỉ đổi đường dẫn.
- **Câu hỏi cụ thể**: Đồng ý không?

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/pe-dll-imports/PLAN.md` v0.1.0 — 21 REQ, 6 NFR vào 2 kiểu Domain, 1 port, 8 thành phần Usecase; 6 task dự kiến (~20 giờ).
- Recommendation: Duyệt PLAN với assumption Q1–Q5; sau đó `/sdd-tasks --feature=pe-dll-imports`, `/sdd-sync` (Q3) và `/sdd-update` PLAN, TASKS của B1 (D-1).
- Evidence: SPEC v0.1.0 APPROVED & LOCKED; lint APPROVED; `pe-header-analysis` PLAN v0.1.0 (mục 2, 3, 6.1); Architecture Profile v2.0.0.
- Risks and assumptions: Mục 11; Q1–Q5.
- Alternatives considered: Đặt toàn bộ trong một tệp `ImportReader` như B1 (khó test, quá 200 dòng theo `.sdd/constraints/global.md` §3); thêm adapter Infrastructure riêng cho B2 (trùng `FileHandleByteSource` của B1).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED`; trả lời Q1–Q5.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt PLAN v0.1.0; đồng ý Q1 (B2 tạo ByteSourcePort), Q2 (B2 định nghĩa PEImportInput), Q3 (ghi shared contract DRAFT ngay sau khi duyệt), Q4 (PEImportSampleBuilder riêng), Q5 (thư mục PEAnalysis/DLLImports/)
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-14T00:59:36+07:00
- Follow-up: /sdd-tasks --feature=pe-dll-imports; /sdd-sync --feature=pe-dll-imports (Q3); /sdd-update PLAN, TASKS của pe-header-analysis (D-1)
