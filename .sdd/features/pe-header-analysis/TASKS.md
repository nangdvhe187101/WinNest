# TASKS — pe-header-analysis

# Version: 0.2.0
# Status: APPROVED
# Plan: `.sdd/features/pe-header-analysis/PLAN.md` v0.2.0 APPROVED (Bùi Ngọc Trường Giang, 2026-12-14T13:31:56+07:00)
# Spec: `.sdd/features/pe-header-analysis/SPEC.md` v0.2.0 APPROVED & LOCKED
# Depth: DETAILED · Risk posture: elevated
# Phụ thuộc: `embed-wine` TASKS v1.1.0; `wine-run-exe` TASKS v1.1.1; `pe-dll-imports` TASKS v0.1.0
# Ngày tạo: 2026-12-10 · Cập nhật: 2026-12-14 (v0.2.0, D-1)

---

## 1. Quy ước chung

- **Lệnh kiểm tra đã duyệt** (profile mục 3.1): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`, gọi tắt là **"3 lệnh swift"**, chạy đủ và đúng thứ tự trên máy Mac có Swift 6.3 (máy dev của profile). Task chỉ có giao diện cũng chạy đủ 3 lệnh.
- **`@ears` (`ENG-01`):** mọi business method trong `WinNestUsecase` mang `/// @ears .sdd/features/pe-header-analysis/SPEC.md#REQ-XXX`. Task thêm business method chạy `/sdd-trace --feature=pe-header-analysis --diff`.
- **Phụ thuộc:** `embed-wine`/T0xx, `wine-run-exe`/T0xx, `pe-dll-imports`/T0xx là task của feature khác; T0xx không có tiền tố là task của feature này. Không dùng ngoại lệ khởi tạo `ENG-03`; mọi task chờ `embed-wine`/T001 và Human duyệt lại profile.
- **Ranh giới file:** code của feature nằm trong thư mục con `PEAnalysis/` của từng target; test trong `Tests/<Target>Tests/PEAnalysis/`. Source file tối đa 200 dòng, hàm tối đa 50 dòng (theo quy ước của `wine-run-exe`).
- **File mẫu PE:** test tự sinh bằng mảng byte (`Tests/WinNestUsecaseTests/PEAnalysis/Fixtures/PESampleBuilder.swift`, tạo ở T002); không commit binary.
- **Nhánh:** code chỉ trên `feature/pe-header-analysis` hoặc `fix/pe-header-analysis`.
- **Người phụ trách:** Bùi Ngọc Trường Giang; `team` + `direct`.
- **Shared contract:** chỉ T009 đổi `.sdd/shared_context.md` (thêm `analysis-history.json`, PLAN mục 7) qua `/sdd-sync`; owner Bùi Ngọc Trường Giang. Feature này là consumer của `dll-import-list` và `byte-source-port` (Producer `pe-dll-imports`); không task nào ở đây sửa hai contract đó.
- **Post-code review:** bắt buộc cho mọi task đổi `Sources/`, `Tests/`, trước `/git-validate`.
- **Không thuộc phạm vi:** mọi mục ở SPEC mục 8 và Deferred work của Feature Lock; không sửa file của `embed-wine`, `wine-run-exe` (trừ composition root ở T011, sau D-5).

## 2. Điều kiện trước khi `/add-execute`

1. `AGENTS.md` mục 2.1 đã cho phép `Sources/`, `Tests/`, `Package.swift` (`.sdd/reviews/agents-edit.md` được duyệt, có peer review).
2. `embed-wine`/T001 xong; Architecture Profile được Human duyệt lại.
3. `TASKS.md` này được duyệt.
4. Riêng T001: `pe-dll-imports`/T001 xong (`ByteSourcePort`, `PEImportInput`). Riêng T003: `pe-dll-imports`/T006 xong và contract `dll-import-list` FROZEN.
5. Riêng T011, T012: `wine-run-exe` đã sửa REQ-001 qua `/sdd-update` gồm ba điểm của PLAN Q4 (D-5) và được duyệt; `wine-run-exe`/T002, T004, T011 và `embed-wine`/T009a đã xong.

## 3. Tasks

### T001 — Domain và port mới (PLAN W01)
- Intent reference: SPEC mục 5 (Data Model); REQ-005 đến REQ-010, REQ-023, REQ-026, REQ-038 (kiểu dữ liệu).
- Input and expected outcome: Khung SPM của `embed-wine` sẵn sàng → có kiểu `PEStructure` (S1–S5), `PEFacts` (F1–F6, mục DLL có trạng thái “chưa đủ dữ liệu” kèm lý do), `Assessment` (bốn mức tin cậy, khóa câu chữ), `CompatibilityRules` (R1–R3, evidence 11.21), `AnalysisSession` (trạng thái và chuyển trạng thái hợp lệ), `Application`, `AnalysisHistoryResult`, tài liệu History có `schemaVersion: 1`, `FileIdentity`; các port mới `ByteSourceOpenerPort` (mở file, trả về `ByteSourcePort` của `pe-dll-imports`), `FileIdentityPort`, `SHA256AccumulatorPort`, `AnalysisHistoryStorePort`, `AnalysisLogPort`, `RuntimeVersionPort`, `RunHandoffPort`, `IDGeneratorPort` cùng bản giả để test. Test: chuyển trạng thái phiên không hợp lệ bị từ chối; mã hóa/giải mã JSON của tài liệu History giữ nguyên dữ liệu.
- Layer and file boundary: `Sources/WinNestDomain/PEAnalysis/{PEStructure,PEFacts,Assessment,CompatibilityRules,AnalysisSession,AnalysisHistory,FileIdentity}.swift`, `Sources/WinNestUsecase/Ports/PEAnalysis/*.swift`, `Tests/WinNestDomainTests/PEAnalysis/**`, `Tests/WinNestUsecaseTests/PEAnalysis/Fakes/**`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy `embed-wine`/T001, `embed-wine`/T003 (`ClockPort`), `pe-dll-imports`/T001 (`ByteSourcePort`) và profile duyệt lại.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: consumer `byte-source-port` (không sửa); `/sdd-trace --feature=pe-header-analysis --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; boundary trên.

### T002 — `PEHeaderParser`: S1–S5, F1–F3 (PLAN W02)
- Intent reference: REQ-005, REQ-006, REQ-007 (F1–F3, Data Directory); NFR-04; PLAN mục 6.1.
- Input and expected outcome: T001 xong → parser đọc vùng nhỏ qua `ByteSourcePort` (của `pe-dll-imports`), đánh giá S1–S5 theo thứ tự, mọi offset `UInt64` có kiểm tràn, đọc thiếu = ngoài file; trả F1–F3 và mảng Data Directory (chỉ số ≥ `NumberOfRvaAndSizes` → “không có”); khi S1–S5 đạt, dựng `PEImportInput` của `pe-dll-imports` (PLAN mục 2.1). `PESampleBuilder` sinh file PE32/PE32+ hợp lệ và từng biến thể hỏng. Test: AC-05 (mỗi kiểm tra một file hỏng, gồm `e_lfanew` gần `2^32`), phần S1–S5 và F1–F3 của AC-01; byte đã đọc không tăng theo kích thước file; `PEImportInput` dựng đúng loại PE, Data Directory 1, 13 và section table.
- Layer and file boundary: `Sources/WinNestUsecase/PEAnalysis/PEHeaderParser.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/PEHeaderParserTests.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/Fixtures/PESampleBuilder.swift`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T001.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=pe-header-analysis --diff`.
- High-risk review route: post-code review riêng cho parser (xử lý file không tin cậy, PLAN mục 10).
- Post-code review: required.
- Execution readiness: parallel-owned với T004, T008 (không trùng file); direct.

### T003 — `ImportFactsReader`: F4, F5 qua `pe-dll-imports`, F6 (PLAN W03)
- Intent reference: REQ-007 (F4–F6), REQ-008, REQ-016, REQ-017; NFR-03, NFR-04; PLAN mục 6.1 (D1-2, D1-3).
- Input and expected outcome: T002 và `pe-dll-imports`/T006 xong → `ImportFactsReader` gọi `DLLImportListReader` với `PEImportInput` và `ByteSourcePort` của phiên; ghép entry `import` → F4, `delay-import` → F5 theo thứ tự; mỗi DLL lấy tên, số hàm, cờ ordinal (A-1); bỏ `forwarderChainNonZero`; mã lý do của B2 → “chưa đủ dữ liệu” kèm lý do (`vuot-gioi-han` → “vượt giới hạn đọc”); `da-huy` → báo hủy cho `AnalysisSessionUseCase`. F6 (CLR, DD 14) tự đọc, đổi RVA qua `RVAMapper`, đọc qua `BoundedReader` của `pe-dll-imports`; lỗi F6 không làm mất F4, F5 và ngược lại. Test với `DLLImportListReader` thật và mảng byte giả (dùng lại `PEImportSampleBuilder` của `pe-dll-imports` cho bảng import): AC-07, AC-08, AC-09, AC-10, AC-37.
- Layer and file boundary: `Sources/WinNestUsecase/PEAnalysis/ImportFactsReader.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/ImportFactsReaderTests.swift`, thêm biến thể CLR vào `Tests/WinNestUsecaseTests/PEAnalysis/Fixtures/PESampleBuilder.swift`. Không sửa file của `pe-dll-imports`.
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T002, `pe-dll-imports`/T006 (contract `dll-import-list` FROZEN).
- Estimated effort: 2 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: consumer `dll-import-list`, `byte-source-port` (không sửa); dùng `RVAMapper`, `BoundedReader` ngoài contract (PLAN mục 7); `/sdd-trace --feature=pe-header-analysis --diff`.
- High-risk review route: post-code review riêng cho phần đọc F6 và phần ghép (như T002); phần đọc bảng import đã review ở `pe-dll-imports`.
- Post-code review: required.
- Execution readiness: sequential-handoff sau T002 (dùng chung `PESampleBuilder.swift`); direct.

### T004 — `AssessmentEngine`, `AnalysisMessages`, `PathMasker` (PLAN W04)
- Intent reference: REQ-009 đến REQ-015, REQ-018, REQ-019, REQ-020, REQ-040, REQ-043; NFR-06, NFR-08; PLAN mục 6.5.
- Input and expected outcome: T001 xong → nhận định R1, R2, R3, R-ARCH, R-IMP, R-DLL đủ trường; hạ xuống `thấp` khi phiên bản qua `RuntimeVersionPort` khác 11.21, “chưa đủ dữ liệu” khi không có phiên bản; `AnalysisMessages` chứa mọi câu chữ, không câu nào chứa “wine” (không phân biệt hoa thường), không có “an toàn”, không lộ thông tin kỹ thuật thô; `PathMasker` thay đúng tiền tố home bằng `~`. Test: AC-01 đến AC-04 (phần Assessment), AC-11, AC-12 (phần câu chữ), AC-13, AC-41, AC-45 (phần câu chữ), AC-31 (phần che path).
- Layer and file boundary: `Sources/WinNestUsecase/PEAnalysis/AssessmentEngine.swift`, `Sources/WinNestShared/PEAnalysis/{AnalysisMessages,PathMasker}.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/{AssessmentEngineTests,AnalysisMessagesTests,PathMaskerTests}.swift`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T001.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=pe-header-analysis --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T002, T003, T008 (không trùng file); direct.

### T005 — `AnalysisSessionUseCase`: phiên, SHA-256, tiến trình, hủy (PLAN W05)
- Intent reference: REQ-001 đến REQ-004, REQ-021, REQ-022, REQ-023 (trạng thái hoàn tất), REQ-028; NFR-01, NFR-02; PLAN mục 6.2.
- Input and expected outcome: T002, T003, T004 xong → phiên tạo Result ID và Application ID dự kiến qua `IDGeneratorPort`, mở file một lần qua `ByteSourceOpenerPort`, parse, đánh giá, hash khối 1 MiB qua cùng handle, kiểm hủy trước mỗi khối, phát tiến trình khi `ClockPort` báo ≥ 0,5 giây; quyết định Đã phân tích / PE không hợp lệ / Không phân tích được; phiên mới hủy phiên cũ; `ImportFactsReader` báo `da-huy` → xử lý như hủy; không ảnh hưởng phiên chạy. Test với port giả: AC-06, AC-14, AC-15, AC-38, AC-42, AC-48; không tạo tiến trình con, không gọi mạng (phần AC-01, AC-33).
- Layer and file boundary: `Sources/WinNestUsecase/PEAnalysis/AnalysisSessionUseCase.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/AnalysisSessionUseCaseTests.swift`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T002, T003, T004.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (chỉ đọc file).
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=pe-header-analysis --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T006 — `ApplicationLinkUseCase`, `AnalysisHistoryUseCase` (PLAN W06)
- Intent reference: REQ-023 (gợi ý), REQ-024 đến REQ-035, REQ-041; PLAN mục 6.3.
- Input and expected outcome: T005 xong → gợi ý theo File Path, người dùng vẫn phải xác nhận; Application mới cùng result đầu tiên trong một lần ghi; lưu idempotent theo Result ID, thử lại sau “đã ghi nhưng báo lỗi” không trùng; result lỗi tối thiểu; History hỏng chặn liên kết, lưu, chạy; chưa có History coi là rỗng; xóa một result không hỏi; xóa toàn bộ có xác nhận nêu số result, giữ Application ID; ghi audit qua `AnalysisLogPort`, lỗi log vẫn xóa và cảnh báo. Actor ghi tuần tự. Test với kho giả: AC-17 đến AC-26, AC-39, AC-43, AC-44.
- Layer and file boundary: `Sources/WinNestUsecase/PEAnalysis/{ApplicationLinkUseCase,AnalysisHistoryUseCase}.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/{ApplicationLinkUseCaseTests,AnalysisHistoryUseCaseTests}.swift`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T005.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: persistence schema/business-data mutation (logic quyết định ghi, xóa; ghi thật ở T009).
- Human checkpoint: required; schema tài liệu History (PLAN mục 6.3) duyệt cùng TASKS này; xóa dữ liệu kiểm bằng kho giả.
- Shared contract and sync-back: none ở task này; `/sdd-trace --feature=pe-header-analysis --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T007 — `TryRunUseCase`: Execution Preconditions và kiểm tra toàn vẹn (PLAN W07)
- Intent reference: REQ-036 đến REQ-039; C-4; O-1; PLAN mục 6.4.
- Input and expected outcome: T005, T006 xong → bảng EP-1 đến EP-5; “Thử chạy” hỏi `RunHandoffPort` thông báo truy cập file đã xác nhận chưa, chưa thì hiện trước bước 1 (“Hủy” → dừng, giữ result); bốn bước định danh và hash qua handle (mở lại qua `ByteSourceOpenerPort`); bước 4 sát lời gọi `start`, không có tương tác giao diện ở giữa; lệch → không gọi `start`, yêu cầu phân tích lại. Test với port giả: AC-03, AC-11 (phần EP), AC-27, AC-28, AC-29, AC-34, AC-35 (câu chữ), AC-46.
- Layer and file boundary: `Sources/WinNestUsecase/PEAnalysis/TryRunUseCase.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/TryRunUseCaseTests.swift`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T005, T006.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none ở task này (chỉ gọi port giả; giao file thật ở T011).
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=pe-header-analysis --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T008 — Adapter đọc file, định danh, SHA-256 (PLAN W08)
- Intent reference: REQ-004, REQ-021, REQ-038; NFR-04; Q7.
- Input and expected outcome: T001 xong → `FileHandleByteSource` triển khai `ByteSourceOpenerPort` (mở chỉ đọc, theo symlink, `fstat` của handle) và `ByteSourcePort` của `pe-dll-imports` (đọc theo offset, trả số byte đọc được thật); `PathFileIdentity` (`stat` theo đường dẫn); `CryptoKitSHA256Accumulator` (`SHA256` gia tăng). Test adapter trong thư mục tạm: symlink và alias thật (AC-16), file đổi tên cùng nội dung có inode khác (nền cho AC-34), hash khớp giá trị tính một lần trên cùng dữ liệu.
- Layer and file boundary: `Sources/WinNestInfrastructure/PEAnalysis/{FileHandleByteSource,PathFileIdentity,CryptoKitSHA256Accumulator}.swift`, `Tests/WinNestInfrastructureTests/PEAnalysis/{FileAccessTests,SHA256AccumulatorTests}.swift`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T001 (gián tiếp `pe-dll-imports`/T001).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Foundation, Darwin (`fstat`, `stat`; PLAN Q7), CryptoKit (profile mục 3); 3 lệnh swift.
- Scope category: none (chỉ đọc; test tạo file trong thư mục tạm).
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=pe-header-analysis --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T002, T003, T004 (không trùng file); direct.

### T009 — Adapter History, log, phiên bản runtime (PLAN W09)
- Intent reference: REQ-011, REQ-026, REQ-027, REQ-031 đến REQ-035, REQ-040, REQ-041; NFR-07; Q1, Q2, Q3.
- Input and expected outcome: T006 xong → `JSONAnalysisHistoryStore`: file `Application Support/WinNest/analysis-history.json`, không có file → rỗng, đọc hoặc giải mã lỗi hoặc `schemaVersion` lạ → hỏng kèm vị trí, ghi file tạm + `fsync` + thay thế nguyên tử theo cách của `JSONStateStore`, từ chối ghi khi lần đọc gần nhất là hỏng. `FileAnalysisLog`: `Application Support/WinNest/analysis.log`, quá 5 MiB đổi tên thành `analysis.log.1` (Q1). `RuntimeVersionReader`: lấy phiên bản qua `RuntimeEligibility` của `embed-wine`, chỉ đọc (Q3). Test adapter trong thư mục tạm: AC-25 (file hỏng giữ nguyên byte-for-byte), AC-26, ghi lỗi giữa chừng → file cũ còn nguyên, AC-31 (log không có tiền tố home), AC-40 (thay đổi `state.json`, `Runtimes/` giả không đụng History).
- Layer and file boundary: `Sources/WinNestInfrastructure/PEAnalysis/{JSONAnalysisHistoryStore,FileAnalysisLog,RuntimeVersionReader}.swift`, `Tests/WinNestInfrastructureTests/PEAnalysis/{AnalysisHistoryStoreTests,AnalysisLogTests,RuntimeVersionReaderTests}.swift`, `.sdd/shared_context.md` (qua `/sdd-sync`)
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T006; `embed-wine`/T003 (`RuntimeEligibility`, `WineRuntimeRecord`), `embed-wine`/T012 (`JSONStateStore`).
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: file JSON (`Codable`) ghi nguyên tử trong Application Support (profile mục 3, Tech Lead nang xác nhận cho History); 3 lệnh swift.
- Scope category: persistence schema/business-data mutation (file mới `analysis-history.json`, `analysis.log`).
- Human checkpoint: required; schema đã duyệt cùng TASKS; test chỉ ghi trong thư mục tạm, không ghi vào Application Support thật.
- Shared contract and sync-back: thêm `analysis-history.json` vào `.sdd/shared_context.md` qua `/sdd-sync --feature=pe-header-analysis`; owner Bùi Ngọc Trường Giang; `/sdd-trace --feature=pe-header-analysis --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff (đổi shared context); direct.

### T010 — Giao diện phân tích, liên kết, History (PLAN W10)
- Intent reference: REQ-002, REQ-006, REQ-020, REQ-023, REQ-025, REQ-030 đến REQ-033, REQ-037, REQ-043; Q5, Q6.
- Input and expected outcome: T005, T006, T007 xong → view và view model trong sheet: tiến trình và nút hủy; ba phần Facts / Assessment / Execution Preconditions; bước chọn “ứng dụng đã phân tích” (gợi ý, thêm mới, hủy/bỏ qua); “Thử chạy”/“Hủy”; màn “Lịch sử phân tích”: danh sách Application, result theo thời gian, xóa một, xóa toàn bộ có xác nhận; thông báo History hỏng kèm vị trí. Mọi câu chữ lấy từ `AnalysisMessages`. Kiểm: build và lint; post-code review rà không có câu chữ tự đặt, không có “Wine” (AC-12, AC-45 phần giao diện).
- Layer and file boundary: `Sources/WinNestInterface/Analysis/**`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T005, T006, T007.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: SwiftUI (profile mục 2); 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=pe-header-analysis --diff`.
- High-risk review route: N/A.
- Post-code review: required (giao diện không có test target; rà câu chữ và REQ-043 bằng mắt).
- Execution readiness: single-owned; direct.

### T011 — Ghép vào `wine-run-exe` và app (PLAN W11)
- Intent reference: REQ-001, REQ-038 (bước 4, giao file), REQ-042; C-1, C-2, C-5; D-5; PLAN Q4, Q5.
- Input and expected outcome: D-5 xong (`wine-run-exe` REQ-001 đã sửa, có ba điểm của PLAN Q4) → adapter `RunHandoffPort` ở composition root gọi `wine-run-exe` (thông báo truy cập file, bắt đầu phiên); file được `RunIntakeUseCase` chấp nhận đi vào `AnalysisSessionUseCase` thay vì chạy ngay; sheet gắn vào màn hình chọn file; mục menu “Lịch sử phân tích”; nối adapter T008, T009 vào port. Test: AC-30, AC-36, AC-47 với port giả ở mức Usecase; build app.
- Layer and file boundary: `Sources/WinNestApp/PEAnalysis/**`, phần nối trong composition root của `Sources/WinNestApp/` (file do `embed-wine`/T015 tạo; chỉ thêm đăng ký adapter), `Tests/WinNestUsecaseTests/PEAnalysis/IntegrationTests.swift`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T007, T008, T009, T010; D-5 được duyệt; `wine-run-exe`/T002, T004, T011; `embed-wine`/T009a, T015.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, SwiftUI; 3 lệnh swift.
- Scope category: external side effect (giao file cho `wine-run-exe` để chạy).
- Human checkpoint: required; phối hợp với nang (chủ `wine-run-exe` và composition root); không chạy chương trình thật trong task này.
- Shared contract and sync-back: dùng giao diện mới của `wine-run-exe` sau D-5; `/sdd-sync --feature=pe-header-analysis`; `/sdd-trace --feature=pe-header-analysis --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff (sửa file dùng chung của composition root); direct.

### T012 — Thử tay trên Mac (PLAN W12)
- Intent reference: AC-27, AC-28, AC-30, AC-32, AC-33, AC-45, AC-46, AC-47; NFR-01, NFR-02.
- Input and expected outcome: T011 xong, app build được → báo cáo `.sdd/reviews/manual-test-pe-header-analysis-<ngày>.md` ghi từng AC đạt hoặc không đạt, môi trường, bước thử. Gồm: sửa và xóa file sau khi phân tích rồi “Thử chạy”; luồng đủ EP giao file chạy (chương trình thử do Human chọn); benchmark file 1 GiB sinh tạm (xóa sau khi đo); tắt mạng; rà giao diện không có “Wine”; thứ tự thông báo truy cập file; ba lối vào.
- Layer and file boundary: `.sdd/reviews/manual-test-pe-header-analysis-*.md`; không sửa source.
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T011.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: không có lệnh tự động; build bằng 3 lệnh swift trước khi thử.
- Scope category: external side effect (chạy chương trình Windows trên máy dev).
- Human checkpoint: required; Human cho phép trước khi chạy chương trình thật; chỉ dùng History thử, không dùng dữ liệu thật.
- Shared contract and sync-back: `/sdd-sync --feature=pe-header-analysis` nếu kết quả thử đổi giới hạn đã biết.
- High-risk review route: N/A.
- Post-code review: N/A (không đổi source); báo cáo cần Human review.
- Execution readiness: single-owned; direct.

## 4. Thứ tự và phụ thuộc

```text
embed-wine/T001 (+ profile duyệt lại), pe-dll-imports/T001
  └─ T001
       ├─ T002 ─ T003 ┐   (T003 cần thêm pe-dll-imports/T006)
       ├─ T004 ───────┼─ T005 ─ T006 ─┬─ T007 ─┐
       └─ T008        │               └─ T009  ├─ T010 ─ T011 (cần D-5) ─ T012
                      │                         │
```

- Song song được: T002, T004, T008 sau T001 (không trùng file).
- T001–T010 không cần D-5. T011, T012 bị chặn tới khi `wine-run-exe` sửa REQ-001.
- T001 cần `pe-dll-imports`/T001; T003 cần `pe-dll-imports`/T006.
- Tổng ước tính 41 giờ (T003 giảm từ 4 xuống 2 giờ).

## 5. Độ phủ AC

| AC | Task |
| :--- | :--- |
| AC-01 | T002, T004, T005 |
| AC-02, AC-04, AC-13 | T004 |
| AC-03 | T004, T007 |
| AC-05 | T002 |
| AC-06, AC-14, AC-15, AC-38, AC-42, AC-48 | T005 |
| AC-07, AC-08, AC-09, AC-10, AC-37 | T003 |
| AC-11 | T004, T007 |
| AC-12 | T004, T010 |
| AC-16 | T008 |
| AC-17 đến AC-24, AC-39, AC-43, AC-44 | T006 |
| AC-25, AC-26 | T006, T009 |
| AC-27, AC-28 | T007, T012 |
| AC-29, AC-34, AC-35, AC-46 | T007 (AC-46 thêm T012) |
| AC-30, AC-47 | T011, T012 |
| AC-31 | T004, T009 |
| AC-32 | T002 (byte đã đọc), T012 (benchmark) |
| AC-33 | T005, T012 |
| AC-36 | T011 |
| AC-40 | T009 |
| AC-41 | T004 |
| AC-45 | T004, T010, T012 |

48/48 AC có task.

## 6. Rủi ro giao hàng

- D-5 chưa xong thì T011, T012 không làm được; feature chưa dùng được với người dùng dù T001–T010 xong.
- Chạy 3 lệnh swift cần máy Mac có Swift 6.3. Theo `wine-run-exe` TASKS, hiện chỉ nang có Mac; nếu Bùi Ngọc Trường Giang không có Mac thì mọi lần kiểm phải đi qua máy của nang.
- Parser xử lý file không tin cậy: T002, T003 cần post-code review kỹ.
- T001, T003 chờ `pe-dll-imports` (T001, T006); nếu B2 chưa code thì feature này cũng không đi qua được T003. Cả hai feature cùng owner, nhưng hiện cả hai chỉ làm tài liệu.
- `embed-wine`/T001 còn chờ `AGENTS.md` và XcodeGen; mọi task của feature này chờ theo.

---

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: v0.2.0 theo PLAN v0.2.0 (D-1, D1-5): T001 thay `ByteSourcePort` bằng `ByteSourceOpenerPort`, chờ `pe-dll-imports`/T001; T002 dựng `PEImportInput`; T003 thành `ImportFactsReader` (F4, F5 qua `DLLImportListReader`, F6 qua `RVAMapper`), chờ `pe-dll-imports`/T006, 2 giờ; T005, T007 mở file qua `ByteSourceOpenerPort`; T008 triển khai cả hai port. Tổng 41 giờ. Không đổi AC: vẫn phủ 48/48.
- Feature Lock boundary affected: no change.
- Material state-change classification: shared/public contract (consumer `dll-import-list`, `byte-source-port`); các mục khác không đổi (persistence T006, T009; external side effect T011, T012).
- Downstream artifacts invalidated: `.sdd/reviews/audit-pe-header-analysis.md`, `trace-pe-header-analysis.md` lập trên v0.1.0 (lập lại trước khi code). Chưa có code, test.
- Required trace, test, and sync actions: `/sdd-sync --feature=pe-dll-imports` đổi Compatibility của `byte-source-port` sau khi TASKS này được duyệt; `/sdd-trace --feature=pe-header-analysis --diff` khi có code; cập nhật `.sdd/README.md`.
- Review follow-up: Human review TASKS v0.2.0.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/pe-header-analysis/TASKS.md` v0.2.0 DRAFT — áp D-1 vào T001, T002, T003, T005, T007, T008; 12 task, 41 giờ, phủ 48/48 AC.
- Recommendation: Duyệt TASKS v0.2.0 bằng `/sdd-review --feature=pe-header-analysis --artifact=tasks --status=APPROVED --decision="..." --reviewer="..." --follow-up="/sdd-sync --feature=pe-dll-imports"`. Giữ quyết định cũ: chỉ làm tài liệu, chưa code.
- Evidence: PLAN v0.2.0 APPROVED (2026-12-14T13:31:56+07:00); `pe-dll-imports` TASKS v0.1.0 APPROVED (T001, T002, T006); `.sdd/shared_context.md` record `dll-import-list`, `byte-source-port`.
- Risks and assumptions: Như mục 6 (dòng mới về phụ thuộc B2). T003 test dùng lại `PEImportSampleBuilder` của B2 (cùng test target).
- Alternatives considered: Giữ T003 4 giờ tự đọc bảng import (trái PLAN v0.2.0); gộp T003 vào T002 (khác phụ thuộc: T003 chờ B2/T006).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED` TASKS v0.2.0.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt TASKS v0.2.0 (D-1): 12 task, 41 giờ, phủ 48/48 AC; T001 chờ pe-dll-imports/T001, T003 chờ pe-dll-imports/T006; vẫn chỉ làm tài liệu, chưa code
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-14T13:33:56+07:00
- Follow-up: /sdd-sync --feature=pe-dll-imports (Compatibility byte-source-port); chưa code, chỉ chạy /add-execute khi Human cho phép code
