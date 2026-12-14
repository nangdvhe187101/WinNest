# TASKS — pe-dll-imports

# Version: 0.1.0
# Status: APPROVED
# Plan: `.sdd/features/pe-dll-imports/PLAN.md` v0.1.0 APPROVED (Bùi Ngọc Trường Giang, 2026-12-14T00:59:36+07:00)
# Spec: `.sdd/features/pe-dll-imports/SPEC.md` v0.1.0 APPROVED & LOCKED
# Depth: DETAILED · Risk posture: elevated
# Ngày tạo: 2026-12-14

---

## 1. Quy ước chung

- **Lệnh kiểm tra đã duyệt** (profile mục 3.1): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`, gọi tắt **“3 lệnh swift”**, chạy đủ, đúng thứ tự, trên Mac có Swift 6.3.
- **`@ears` (`ENG-01`):** mọi business method trong `WinNestUsecase` mang `/// @ears .sdd/features/pe-dll-imports/SPEC.md#REQ-XXX`; test AC-01 ghi thêm REQ-001 (lint W-01). Task thêm business method chạy `/sdd-trace --feature=pe-dll-imports --diff`.
- **Ranh giới file:** code trong `Sources/WinNestDomain/PEAnalysis/DLLImports/`, `Sources/WinNestUsecase/PEAnalysis/DLLImports/`, `Sources/WinNestUsecase/Ports/ByteSourcePort.swift`; test trong `Tests/WinNestUsecaseTests/PEAnalysis/DLLImports/`. Source file ≤ 200 dòng, hàm ≤ 50 dòng (`.sdd/constraints/global.md` §3).
- **File mẫu:** test tự dựng mảng byte bằng `PEImportSampleBuilder` (T001); không commit file `.exe` hay binary.
- **Nhánh:** code chỉ trên `feature/pe-dll-imports` hoặc `fix/pe-dll-imports`.
- **Người phụ trách:** Bùi Ngọc Trường Giang; `team` + `direct`.
- **Shared contract:** record DRAFT `dll-import-list`, `byte-source-port` ghi qua `/sdd-sync` ngay sau khi PLAN duyệt (PLAN Q3); T006 chuyển sang FROZEN qua `/sdd-sync`. Owner Bùi Ngọc Trường Giang.
- **Post-code review:** bắt buộc cho mọi task đổi `Sources/`, `Tests/`, trước `/git-validate`.
- **Không thuộc phạm vi:** SPEC mục 8 và Deferred work của Feature Lock; không sửa file của `pe-header-analysis`, `package-creator`, `embed-wine`.

## 2. Điều kiện trước khi `/add-execute`

1. Human cho phép bắt đầu code feature này (CONTEXT Q7: Human chưa quyết có code hay chỉ làm tài liệu).
2. `AGENTS.md` mục 2.1 cho phép `Sources/`, `Tests/`, `Package.swift`.
3. `embed-wine`/T001 xong; Architecture Profile được Human duyệt lại.
4. `TASKS.md` này được duyệt.

## 3. Tasks

### T001 — Kiểu Domain, `ByteSourcePort`, bộ dựng file mẫu (PLAN W01)
- Intent reference: REQ-001; SPEC mục 5; REQ-019 (thứ tự trong kiểu kết quả).
- Input and expected outcome: Khung SPM của `embed-wine` sẵn sàng → có `PEImportInput`, `PESectionHeader`, `DLLImportList`, `DLLImportEntry`, trạng thái nguồn, `ReadIssueReason` (6 lý do), kết quả `daHuy`; `ByteSourcePort` (đọc `count` byte tại `offset`, trả byte thật đọc được, có thể báo lỗi); `PEImportSampleBuilder` dựng PE32/PE32+ có Import, Delay Import và nguồn byte giả (giả kích thước, đếm byte đọc, trả thiếu byte theo kịch bản). Test: kiểu dữ liệu so sánh bằng nhau; builder đặt trường đúng offset theo bố cục PE (PLAN mục 11).
- Layer and file boundary: `Sources/WinNestDomain/PEAnalysis/DLLImports/{PEImportInput,DLLImportList}.swift`, `Sources/WinNestUsecase/Ports/ByteSourcePort.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/DLLImports/Fixtures/PEImportSampleBuilder.swift`, `Tests/WinNestDomainTests/PEAnalysis/DLLImports/**`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy `embed-wine`/T001 và profile duyệt lại.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: shared/public contract (`ByteSourcePort`, `DLLImportList`).
- Human checkpoint: required; kiểm shape khớp record DRAFT trong `.sdd/shared_context.md` trước post-code review.
- Shared contract and sync-back: producer của `dll-import-list`, `byte-source-port`; không đổi shape so với record DRAFT; `/sdd-trace --feature=pe-dll-imports --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; boundary trên.

### T002 — `RVAMapper`, `BoundedReader` (PLAN W02)
- Intent reference: REQ-005, REQ-006, REQ-007, REQ-020, REQ-021; NFR-04.
- Input and expected outcome: T001 xong → chọn section đầu tiên chứa RVA (`K = VirtualSize`, hoặc `SizeOfRawData` khi `VirtualSize` = 0); vị trí `= PointerToRawData + (RVA − VirtualAddress)`; chỉ đọc khi trong dữ liệu thô và trong file; `UInt64` có kiểm tràn; port lỗi hoặc trả thiếu → `ngoai-du-lieu`; kiểm hủy trước mỗi lần gọi port. Test: AC-04, AC-05, AC-06, AC-07, AC-20, AC-21; `VirtualSize` = 0.
- Layer and file boundary: `Sources/WinNestUsecase/PEAnalysis/DLLImports/{RVAMapper,BoundedReader}.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/DLLImports/{RVAMapper,BoundedReader}Tests.swift`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T001.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=pe-dll-imports --diff`.
- High-risk review route: post-code review riêng cho phép tính vị trí và tràn số (file không tin cậy).
- Post-code review: required.
- Execution readiness: sequential-handoff sau T001; direct.

### T003 — `DLLNameReader`, `ReadBudget`, `ThunkCounter` (PLAN W03)
- Intent reference: REQ-010, REQ-012, REQ-013, REQ-014, REQ-018; NFR-03.
- Input and expected outcome: T002 xong → tên: đọc một lần tối đa 257 byte, hợp lệ khi 1–256 byte trong `0x20`–`0x7E`, giữ nguyên chữ; budget gộp 4.096 descriptor, 65.536 hàm; đếm mục 4/8 byte, ordinal theo bit cao, dừng ở 0, lỗi hoặc hết budget, giữ số đã đếm. Test: AC-02, AC-09, AC-11, AC-12, AC-17, AC-18, AC-19.
- Layer and file boundary: `Sources/WinNestUsecase/PEAnalysis/DLLImports/{DLLNameReader,ReadBudget,ThunkCounter}.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/DLLImports/{DLLNameReader,ReadBudget,ThunkCounter}Tests.swift`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T002.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=pe-dll-imports --diff`.
- High-risk review route: post-code review riêng cho giới hạn và vòng lặp (AC-17, AC-18).
- Post-code review: required.
- Execution readiness: sequential-handoff sau T002; direct.

### T004 — `ImportTableReader` (PLAN W04)
- Intent reference: REQ-008, REQ-009, REQ-011.
- Input and expected outcome: T003 xong → descriptor 20 byte, dừng ở descriptor 0, không dùng size của Data Directory; `OriginalFirstThunk` rồi `FirstThunk`; cờ forwarder khác 0 và khác `0xFFFFFFFF`; descriptor lỗi dừng nguồn, giữ phần trước. Test: AC-01, AC-08, AC-10, AC-13.
- Layer and file boundary: `Sources/WinNestUsecase/PEAnalysis/DLLImports/ImportTableReader.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/DLLImports/ImportTableReaderTests.swift`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T003.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=pe-dll-imports --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T005 (khác file, không đổi `PEImportSampleBuilder`; biến thể mới nằm trong file test của task); direct.

### T005 — `DelayImportTableReader` (PLAN W05)
- Intent reference: REQ-015, REQ-016, REQ-017.
- Input and expected outcome: T003 xong → descriptor 32 byte, dừng ở descriptor 0; bit 0 `Attributes` = 1 → tên từ `DllNameRVA`, đếm từ `ImportNameTableRVA` (không dùng dự phòng); bit 0 = 0 → entry `dinh-dang-cu`, đọc tiếp; descriptor lỗi dừng nguồn. Entry không có cờ forwarder. Test: AC-14, AC-15, AC-16.
- Layer and file boundary: `Sources/WinNestUsecase/PEAnalysis/DLLImports/DelayImportTableReader.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/DLLImports/DelayImportTableReaderTests.swift`
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T003.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=pe-dll-imports --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T004; direct.

### T006 — `DLLImportListReader`, NFR, đóng băng contract (PLAN W06)
- Intent reference: REQ-002, REQ-003, REQ-004, REQ-019, REQ-021; NFR-01, NFR-02, NFR-05, NFR-06.
- Input and expected outcome: T004, T005 xong → điểm vào `read(input:source:) async -> DLLImportListResult`; “không có” theo REQ-004 (gồm hai trường hợp lint I-01); Import rồi Delay, độc lập; hủy → `daHuy`; không có trường suy luận. Test: AC-03, AC-04, AC-16, AC-22 (chạy hai lần bằng nhau; target không import framework mạng), AC-23 (nguồn giả 1 GiB, đếm byte đọc không theo kích thước file; đo thời gian trên Mac dev, ghi vào post-code review).
- Layer and file boundary: `Sources/WinNestUsecase/PEAnalysis/DLLImports/DLLImportListReader.swift`, `Tests/WinNestUsecaseTests/PEAnalysis/DLLImports/DLLImportListReaderTests.swift`; `.sdd/shared_context.md` (chỉ hai record của feature này)
- Owner and dependencies: Bùi Ngọc Trường Giang; blockedBy T004, T005.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: shared/public contract (đổi record DRAFT → FROZEN).
- Human checkpoint: required; Human duyệt việc đóng băng contract trước `/sdd-sync`.
- Shared contract and sync-back: `/sdd-trace --feature=pe-dll-imports --diff`; `/sdd-sync --feature=pe-dll-imports` chuyển `dll-import-list`, `byte-source-port` sang FROZEN và báo `pe-header-analysis`, `package-creator`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff sau T004, T005; direct.

## 4. Thứ tự và phụ thuộc

```text
embed-wine/T001 + profile duyệt lại
  └─ T001 → T002 → T003 ─┬─ T004 ─┐
                         └─ T005 ─┴─ T006
```

Tổng 20 giờ. T004 và T005 có thể làm song song.

## 5. Độ phủ AC

| AC | Task |
| :--- | :--- |
| AC-01, AC-08, AC-10, AC-13 | T004 |
| AC-02, AC-09, AC-11, AC-12, AC-17, AC-18, AC-19 | T003 |
| AC-03, AC-22, AC-23 | T006 |
| AC-04 | T002 (`RVAMapper`), T006 (cả danh sách) |
| AC-05, AC-06, AC-07, AC-20, AC-21 | T002 (AC-21 cả danh sách ở T006) |
| AC-14, AC-15 | T005 |
| AC-16 | T005, T006 |

23/23 AC có task; 21/21 REQ và 6/6 NFR có task qua `Intent reference`.

## 6. Rủi ro giao hàng

- Human chưa quyết có code feature này (CONTEXT Q7); nếu chỉ làm tài liệu thì TASKS này là kế hoạch cho người nhận sau.
- Cần Mac có Swift 6.3 để chạy 3 lệnh swift; chưa xác định máy.
- `pe-header-analysis` T003 phải đổi sang gọi B2 (D-1) trước khi B1 bắt đầu code, nếu không hai bộ đọc sẽ lệch.
- Mọi task chờ `embed-wine`/T001.

---

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: Tạo TASKS lần đầu từ PLAN v0.1.0 APPROVED; W01–W06 thành T001–T006, giữ ranh giới và ước tính.
- Feature Lock boundary affected: no change.
- Material state-change classification: shared/public contract (T001, T006).
- Downstream artifacts invalidated: Không có (chưa có code, test).
- Required trace, test, and sync actions: `/sdd-sync` ghi record DRAFT ngay (PLAN Q3); `/sdd-trace --diff` mỗi task; `/sdd-sync` ở T006.
- Review follow-up: Human review TASKS v0.1.0; quyết CONTEXT Q7.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/pe-dll-imports/TASKS.md` v0.1.0 — 6 task, 20 giờ, 23/23 AC.
- Recommendation: Duyệt TASKS; quyết CONTEXT Q7 (code hay chỉ tài liệu). Tiếp theo `/sdd-sync --feature=pe-dll-imports` (record DRAFT) và `/sdd-update` PLAN, TASKS của `pe-header-analysis` (D-1).
- Evidence: PLAN v0.1.0 APPROVED (mục 3, 9, Q1–Q5); SPEC v0.1.0 APPROVED & LOCKED; profile v2.0.0.
- Risks and assumptions: Mục 6.
- Alternatives considered: Gộp T004 và T005 (6 giờ, vượt ngưỡng 4 giờ); tách T003 thành ba task (task quá nhỏ, ba lần chạy kiểm tra cho cùng một nhóm hàm phụ trợ).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED`; quyết Q7.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt TASKS v0.1.0 (T001–T006, 20 giờ, phủ 23/23 AC). CONTEXT Q7: chỉ làm tài liệu, chưa code; không chạy `/add-execute` cho tới khi Human cho phép code và đủ điều kiện trước khi code đã ghi trong TASKS
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-14T03:25:26+07:00
- Follow-up: /sdd-sync --feature=pe-dll-imports (PLAN Q3); /sdd-update PLAN, TASKS của pe-header-analysis (D-1); /sdd-audit và /sdd-trace --feature=pe-dll-imports trước PR
