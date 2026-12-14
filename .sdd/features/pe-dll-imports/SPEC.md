# SPEC — pe-dll-imports

# Version: 0.1.0

# Status: APPROVED & LOCKED

# Feature: pe-dll-imports (B2 — Lấy danh sách DLL import)

# Depth: DETAILED · Risk posture: elevated · Decision owner: Bùi Ngọc Trường Giang

---

## 0. Nguồn và tham chiếu

- `CONTEXT.md` v0.1.0 APPROVED (Bùi Ngọc Trường Giang, 2026-12-11T08:27:37+07:00); Q1, Q2, Q3, Q6 đã xác nhận.
- Clarification-First C1–C8: Human đồng ý toàn bộ đề xuất (2026-12-11).
- `pe-header-analysis` SPEC v0.2.0 APPROVED & LOCKED: REQ-005 (S1–S5), REQ-007 (F4, F5), REQ-008, REQ-016, REQ-017, NFR-01, NFR-03, NFR-04, A-1. SPEC này giữ đúng các hành vi đó; không đổi SPEC B1.
- `.sdd/architecture-profile.md` v2.0.0 APPROVED; `CONSTITUTION.md` v2.1.0. SPEC không chọn binding mới.

## 1. Context & Goal

Nhiều chức năng của WinNest (B1 phân tích trước khi chạy, D4 tạo gói, B7 đoán thư viện) cần biết file `.exe` phụ thuộc DLL nào. B2 là một thành phần dùng chung: đọc Import Table và Delay Import của file PE, chuyển RVA sang vị trí trong file, trả về DLL Import List. Mọi bên gọi nhận cùng một kết quả cho cùng một file.

## 2. Actors & Roles

| Actor | Vai trò |
| :--- | :--- |
| Bên gọi (B1, D4, B7) | Gửi cấu trúc cốt lõi đã đạt S1–S5 và nguồn đọc byte của file; nhận DLL Import List; tự hiển thị, lưu hoặc suy luận. |
| B2 | Chỉ đọc và trả dữ kiện. Không có giao diện, không lưu, không suy luận tương thích. |

Không có phân quyền: B2 chạy trong tiến trình WinNest của người dùng hiện tại.

## 3. Functional Requirements

### 3.1 Đầu vào và nguyên tắc chung

#### REQ-001: Đầu vào

The B2 component SHALL nhận từ bên gọi: định dạng PE32 hoặc PE32+, `NumberOfRvaAndSizes`, Data Directory 1 và 13 (RVA, size), section table đã đọc (với mỗi section: `VirtualAddress`, `VirtualSize`, `PointerToRawData`, `SizeOfRawData`), kích thước file và nguồn đọc byte theo vị trí; SHALL không tự kiểm tra lại S1–S5 của `pe-header-analysis` REQ-005.

#### REQ-002: Chỉ đọc tĩnh

The B2 component SHALL chỉ đọc byte của file; SHALL không thực thi file, không nạp DLL, không tìm DLL trên đĩa, không gửi dữ liệu ra ngoài máy và không suy luận tương thích từ bất kỳ dữ kiện nào (gồm tên `api-ms-win-*`, `ext-ms-*`, import theo ordinal, forwarder chain).

#### REQ-003: Lấy danh sách

WHEN bên gọi yêu cầu DLL Import List, the B2 component SHALL đọc Import Table (Data Directory 1) và Delay Import (Data Directory 13) độc lập với nhau và trả DLL Import List theo mục 5; lỗi ở nguồn này SHALL không làm mất kết quả của nguồn kia.

#### REQ-004: Nguồn không có

WHEN Data Directory của một nguồn có RVA và size cùng bằng 0, hoặc chỉ số của nó lớn hơn hoặc bằng `NumberOfRvaAndSizes`, the B2 component SHALL báo nguồn đó là “không có” và SHALL không coi là lỗi.

### 3.2 Chuyển RVA sang vị trí trong file

#### REQ-005: Quy tắc chuyển

WHEN cần đọc `n` byte tại một RVA, the B2 component SHALL chọn section đầu tiên theo thứ tự trong section table thỏa `VirtualAddress ≤ RVA < VirtualAddress + K`, với `K = VirtualSize` nếu `VirtualSize > 0`, ngược lại `K = SizeOfRawData`; SHALL tính vị trí trong file `= PointerToRawData + (RVA − VirtualAddress)`; và SHALL chỉ đọc khi `(RVA − VirtualAddress) + n ≤ SizeOfRawData` và `vị trí + n ≤ kích thước file`. Mọi phép tính SHALL dùng số nguyên không dấu 64-bit có kiểm tra tràn số. Không làm tròn `PointerToRawData` theo `FileAlignment`.

#### REQ-006: RVA không thuộc section nào

IF RVA không thuộc section nào theo REQ-005 (gồm RVA nằm trong vùng header trước section đầu tiên), THEN the B2 component SHALL đánh dấu phần phụ thuộc là “chưa đủ dữ liệu” với lý do `khong-anh-xa`.

#### REQ-007: RVA vượt dữ liệu thô, ngoài file hoặc tràn số

IF RVA thuộc một section nhưng `n` byte cần đọc vượt `SizeOfRawData`, vượt kích thước file, hoặc phép tính tràn số, THEN the B2 component SHALL đánh dấu phần phụ thuộc là “chưa đủ dữ liệu” với lý do `ngoai-du-lieu` (vượt dữ liệu thô hoặc ngoài file) hoặc `tran-so`.

### 3.3 Import Table

#### REQ-008: Đọc descriptor Import

WHEN nguồn Import có, the B2 component SHALL đọc lần lượt các descriptor 20 byte từ RVA của Data Directory 1, SHALL dừng ở descriptor có 20 byte đều bằng 0, và SHALL không dùng size của Data Directory làm điểm dừng.

#### REQ-009: Mỗi DLL của Import

WHEN đọc được một descriptor Import khác 0, the B2 component SHALL tạo một DLL Import Entry gồm: tên (REQ-013), số hàm và cờ có import theo ordinal (REQ-010), và cờ forwarder chain khác 0 (giá trị trường `ForwarderChain` của descriptor khác 0 và khác `0xFFFFFFFF`).

#### REQ-010: Đếm hàm

WHEN đếm hàm của một DLL, the B2 component SHALL đọc danh sách từ `OriginalFirstThunk`; nếu `OriginalFirstThunk` bằng 0 thì đọc từ `FirstThunk`; mỗi mục dài 4 byte với PE32, 8 byte với PE32+; danh sách kết thúc ở mục bằng 0; mục có bit cao nhất bật được tính là import theo ordinal. Số hàm là số mục khác 0 đọc được.

#### REQ-011: Descriptor Import không đọc được

IF một descriptor Import không đọc được theo REQ-006 hoặc REQ-007, THEN the B2 component SHALL dừng đọc Import Table, SHALL giữ các DLL đã đọc trước đó, và SHALL đánh dấu nguồn Import “chưa đủ dữ liệu” kèm lý do.

#### REQ-012: Danh sách hàm đọc dở

IF danh sách hàm của một DLL không đọc được từ đầu hoặc bị lỗi giữa chừng, THEN the B2 component SHALL giữ số hàm và cờ ordinal đã đếm được, SHALL đánh dấu số hàm của DLL đó “chưa đủ dữ liệu” kèm lý do, và SHALL tiếp tục với DLL kế tiếp.

### 3.4 Tên DLL

#### REQ-013: Đọc tên

WHEN đọc tên DLL tại một RVA, the B2 component SHALL đọc tối đa 257 byte hoặc đến byte 0 đầu tiên; tên hợp lệ khi dài từ 1 đến 256 byte và mọi byte nằm trong `0x20`–`0x7E`; SHALL giữ nguyên chữ hoa, chữ thường.

#### REQ-014: Tên không hợp lệ

IF tên rỗng, có byte ngoài `0x20`–`0x7E`, hoặc không đọc được theo REQ-006, REQ-007, THEN the B2 component SHALL đánh dấu tên của DLL đó “chưa đủ dữ liệu” với lý do `ten-khong-hop-le` hoặc lý do của REQ-006, REQ-007, SHALL vẫn đếm hàm của DLL đó, và SHALL không đưa byte của tên lỗi vào kết quả.

### 3.5 Delay Import

#### REQ-015: Đọc descriptor Delay Import

WHEN nguồn Delay Import có, the B2 component SHALL đọc lần lượt các descriptor 32 byte từ RVA của Data Directory 13, SHALL dừng ở descriptor có 32 byte đều bằng 0, và với mỗi descriptor có bit 0 của `Attributes` bằng 1 SHALL tạo DLL Import Entry gồm tên (từ `DllNameRVA`, theo REQ-013) và số hàm, cờ ordinal (từ `ImportNameTableRVA`, theo REQ-010 bỏ phần dự phòng `FirstThunk`). Entry của Delay Import không có cờ forwarder chain.

#### REQ-016: Delay Import kiểu cũ

IF bit 0 của `Attributes` bằng 0, THEN the B2 component SHALL tạo DLL Import Entry có tên và số hàm “chưa đủ dữ liệu” với lý do `dinh-dang-cu`, SHALL không đổi địa chỉ, và SHALL tiếp tục với descriptor kế tiếp.

#### REQ-017: Descriptor Delay Import không đọc được

IF một descriptor Delay Import không đọc được theo REQ-006 hoặc REQ-007, THEN the B2 component SHALL dừng đọc Delay Import, SHALL giữ các DLL đã đọc, và SHALL đánh dấu nguồn Delay Import “chưa đủ dữ liệu” kèm lý do.

### 3.6 Giới hạn, thứ tự, hủy

#### REQ-018: Giới hạn đọc

IF số descriptor của Import và Delay Import cộng lại vượt 4.096, hoặc tổng số hàm đếm được vượt 65.536, THEN the B2 component SHALL dừng đọc tại điểm vượt, SHALL giữ phần đã đọc trong giới hạn, SHALL đánh dấu phần liên quan “chưa đủ dữ liệu” với lý do `vuot-gioi-han`, và SHALL không coi đây là lỗi cấu trúc. Tên dài hơn 256 byte xử lý theo REQ-013, REQ-014 với lý do `vuot-gioi-han`.

#### REQ-019: Thứ tự và trùng tên

The B2 component SHALL trả các entry của Import trước, Delay Import sau, mỗi nguồn theo thứ tự descriptor trong file, và SHALL không gộp hay bỏ entry trùng tên (kể cả khác chữ hoa, chữ thường).

#### REQ-020: Lỗi đọc từ nguồn byte

IF nguồn đọc byte báo lỗi hoặc trả ít byte hơn yêu cầu, THEN the B2 component SHALL xử lý như vùng ngoài file theo REQ-007 và SHALL không làm dừng bên gọi bằng lỗi không xử lý.

#### REQ-021: Hủy

WHEN bên gọi hủy yêu cầu, the B2 component SHALL dừng trước lần đọc kế tiếp và SHALL trả trạng thái “đã hủy”, không trả danh sách dở.

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo |
| :--- | :--- | :--- |
| NFR-01 | Thời gian | Nằm trong `pe-header-analysis` NFR-01: phần header, kể cả B2, ≤ 1 giây với file 1 GiB; không đặt ngưỡng riêng (C7). |
| NFR-02 | Bộ nhớ | Không tải cả file; bộ nhớ của B2 chỉ phụ thuộc số entry (≤ 4.096) và độ dài tên (≤ 257 byte), không phụ thuộc kích thước file. |
| NFR-03 | Giới hạn | ≤ 4.096 descriptor gộp, ≤ 65.536 hàm, tên ≤ 256 byte (khớp B1 NFR-03). |
| NFR-04 | Số học | Số nguyên không dấu 64-bit, kiểm tra tràn mọi phép cộng, nhân (khớp B1 NFR-04). |
| NFR-05 | Xác định | Cùng byte đầu vào → cùng DLL Import List (cùng thứ tự, cùng lý do). |
| NFR-06 | Offline, tĩnh | Không kết nối mạng, không tạo tiến trình con khi đọc. |

## 5. Data Model (không gắn công nghệ)

- **DLL Import List**: `importStatus`, `delayImportStatus` (mỗi cái: `co` | `khong-co` | `chua-du-du-lieu` + lý do); `entries` (danh sách DLL Import Entry theo REQ-019); hoặc trạng thái `da-huy`.
- **DLL Import Entry**: `source` (`import` | `delay-import`); `order` (thứ tự trong nguồn, từ 0); `name` (chuỗi, hoặc `chua-du-du-lieu` + lý do); `functionCount` (số nguyên ≥ 0) cùng `functionCountStatus` (`day-du` | `chua-du-du-lieu` + lý do); `hasOrdinalImport` (có/không, trên phần đã đọc); `forwarderChainNonZero` (có/không; chỉ với `import`).
- **Lý do**: `khong-anh-xa`, `ngoai-du-lieu`, `tran-so`, `ten-khong-hop-le`, `dinh-dang-cu`, `vuot-gioi-han`.
- Ánh xạ sang B1: F4 = entry `import`, F5 = entry `delay-import`; B1 lưu theo A-1 của B1 (tên, số hàm, cờ ordinal).

## 6. Error Handling

| Tình huống | Kết quả | REQ |
| :--- | :--- | :--- |
| Data Directory rỗng / ngoài `NumberOfRvaAndSizes` | Nguồn “không có” | 004 |
| RVA không thuộc section (gồm vùng header) | Phần đó “chưa đủ dữ liệu — khong-anh-xa” | 006 |
| Vượt dữ liệu thô, ngoài file, tràn số, đọc lỗi | “chưa đủ dữ liệu — ngoai-du-lieu / tran-so” | 007, 020 |
| Descriptor lỗi | Dừng nguồn đó, giữ phần đã đọc | 011, 017 |
| Danh sách hàm lỗi | Giữ số đã đếm, đánh dấu số hàm | 012 |
| Tên lỗi | Đánh dấu tên, vẫn đếm hàm | 014 |
| Delay Import kiểu cũ | Entry “chưa đủ dữ liệu — dinh-dang-cu” | 016 |
| Vượt giới hạn | Dừng tại điểm vượt, giữ phần trước | 018 |
| Hủy | “đã hủy”, không trả danh sách dở | 021 |

Không tình huống nào là lỗi cấu trúc PE bắt buộc; B2 không chặn “Thử chạy”. Kết quả không chứa stack trace, byte thô của tên lỗi hay đường dẫn file.

## 7. Acceptance Criteria

File mẫu được tạo trong test, không dùng file `.exe` thật của bên thứ ba.

| AC | Kịch bản → Kết quả | REQ |
| :--- | :--- | :--- |
| AC-01 | PE32+ có Import 3 DLL (`KERNEL32.dll` 5 hàm, `USER32.dll` 2 hàm trong đó 1 ordinal, `api-ms-win-core-file-l1-1-0.dll` 1 hàm) → 3 entry đúng thứ tự, tên, số hàm, cờ ordinal; không có nhận định tương thích | 002, 003, 008–010, 013, 019 |
| AC-02 | Cùng AC-01 nhưng PE32 (mục 4 byte) → kết quả giống AC-01 | 010 |
| AC-03 | Data Directory 1 có RVA và size bằng 0; và trường hợp `NumberOfRvaAndSizes` = 1 → Import “không có”, Delay Import “không có” | 004 |
| AC-04 | RVA của Import trỏ vào vùng header trước section đầu → Import “chưa đủ dữ liệu — khong-anh-xa”; Delay Import hợp lệ vẫn đủ | 003, 006 |
| AC-05 | Tên DLL nằm trong phần `VirtualSize` vượt `SizeOfRawData` → tên “chưa đủ dữ liệu — ngoai-du-lieu”, số hàm vẫn đúng | 007, 014 |
| AC-06 | RVA gần `2^32`, `PointerToRawData` gần `2^32` → “chưa đủ dữ liệu — tran-so”, không crash | 007, NFR-04 |
| AC-07 | Hai section chồng nhau cùng chứa RVA → dùng section đứng trước | 005 |
| AC-08 | Size của Data Directory 1 nhỏ hơn thật (chỉ đủ 1 descriptor) nhưng bảng có 3 DLL rồi descriptor 0 → đủ 3 entry | 008 |
| AC-09 | `OriginalFirstThunk` = 0, `FirstThunk` có 4 mục → số hàm 4 | 010 |
| AC-10 | `ForwarderChain` = 5 ở một DLL, = `0xFFFFFFFF` ở DLL khác → cờ lần lượt có, không | 009 |
| AC-11 | DLL thứ 2 trong 3 DLL có tên chứa byte `0x07` → entry 2 tên “chưa đủ dữ liệu — ten-khong-hop-le”, entry 1 và 3 đúng | 014 |
| AC-12 | Danh sách hàm của DLL 1 lỗi sau 2 mục → số hàm 2, “chưa đủ dữ liệu”; DLL 2 đúng | 012 |
| AC-13 | Descriptor thứ 3 ngoài file → giữ 2 entry đầu, Import “chưa đủ dữ liệu — ngoai-du-lieu” | 011 |
| AC-14 | Delay Import 2 descriptor, bit 0 `Attributes` = 1 → 2 entry `delay-import` sau entry Import; không có cờ forwarder | 015, 019 |
| AC-15 | Delay Import có descriptor bit 0 = 0 giữa hai descriptor hợp lệ → entry giữa “chưa đủ dữ liệu — dinh-dang-cu”, hai entry kia đúng | 016 |
| AC-16 | Descriptor Delay Import ngoài file → Delay Import “chưa đủ dữ liệu”, entry Import giữ nguyên | 003, 017 |
| AC-17 | 4.097 descriptor; 65.537 hàm; tên 257 byte → giữ phần trong giới hạn, “chưa đủ dữ liệu — vuot-gioi-han” | 018, NFR-03 |
| AC-18 | Hai DLL cùng trỏ một danh sách hàm vòng lại chính nó → dừng ở 65.536 hàm, “vuot-gioi-han”, không treo | 018 |
| AC-19 | `kernel32.dll` và `KERNEL32.DLL` cùng có → 2 entry, giữ nguyên chữ | 013, 019 |
| AC-20 | Nguồn đọc byte trả thiếu byte ở lần đọc tên → tên “chưa đủ dữ liệu — ngoai-du-lieu”, không lỗi lan ra bên gọi | 020 |
| AC-21 | Hủy giữa chừng → trạng thái “đã hủy”, không có entry | 021 |
| AC-22 | Chạy 2 lần cùng file → kết quả giống hệt; trong lúc đọc không có kết nối mạng hay tiến trình con | NFR-05, NFR-06, 002 |
| AC-23 | File 1 GiB có Import ở cuối file → bộ nhớ của B2 không tăng theo kích thước file; thời gian nằm trong B1 NFR-01 | NFR-01, NFR-02 |

## 8. Out of Scope

Suy luận tương thích; giao diện; lưu kết quả; danh sách tên từng hàm (DEFERRED, Q1); Bound Import, Export, Resource, IAT lúc chạy; phân giải API set hoặc forwarder sang DLL thật; tìm DLL trên đĩa; đổi địa chỉ Delay Import kiểu cũ; đọc vùng header theo cách Windows nạp; làm tròn theo `FileAlignment`; phát hiện malware; tự kiểm tra S1–S5.

## 9. Phụ thuộc

| ID | Phụ thuộc | Trạng thái |
| :--- | :--- | :--- |
| D-1 | `pe-header-analysis` PLAN, TASKS (T003 `ImportReader`) chuyển sang gọi B2 | Sau khi SPEC này APPROVED: `/sdd-update --feature=pe-header-analysis --artifact=plan` rồi `tasks`. SPEC B1 không đổi. |
| D-2 | `package-creator` (D4) nối vào B2 | Chủ D4 (hyy04) quyết; `/sdd-sync` khi có PLAN. |
| D-3 | Code chờ `embed-wine`/T001 và profile duyệt lại | Như B1. |

## 10. Adversarial quality pass

| Kịch bản | Tác động | Disposition |
| :--- | :--- | :--- |
| RVA, offset đặt gần `2^32`/`2^64` để tràn số | Đọc sai vùng, crash | Clarified rule: REQ-005, REQ-007, NFR-04, AC-06 |
| Bảng import không có descriptor 0, chạy mãi | Treo | Clarified rule: REQ-018, AC-17 |
| Danh sách hàm vòng lặp / hai DLL chung một danh sách | Treo | Clarified rule: REQ-018 (C8), AC-18 |
| Tên chứa ký tự điều khiển để phá giao diện bên gọi | Hiển thị rác | Clarified rule: REQ-013, REQ-014 (C5), AC-11 |
| Size Data Directory ghi sai | Bỏ sót DLL | Clarified rule: REQ-008 (C2), AC-08 |
| Import đặt trong vùng header (file đóng gói) | “chưa đủ dữ liệu” dù Windows đọc được | Approved assumption (C1a); đổi cần `/sdd-update` SPEC B1 |
| Delay Import kiểu VC6 | Thiếu DLL | Approved assumption (C4): REQ-016, AC-15 |
| Bên gọi hủy phiên giữa chừng | Kết quả dở bị dùng | Clarified rule: REQ-021, AC-21 |
| B1 và B2 lệch hành vi | Hai kết quả khác nhau | Clarified rule: mục 0, mục 5; D-1 |

Domain walkthrough: luồng chính (AC-01, AC-14); lỗi (AC-04–06, AC-11–13, AC-16, AC-20); biên (AC-03, AC-17, AC-18); trùng (AC-19); hủy (AC-21). Không có actor/phân quyền hay vòng đời dữ liệu lưu trữ.

## Feature Lock

- Locked scope: REQ-001 đến REQ-021, NFR-01 đến NFR-06, Data Model mục 5, AC-01 đến AC-23.
- Deferred work: danh sách tên hàm; đọc vùng header kiểu Windows; Delay Import kiểu cũ; Bound Import và các Data Directory khác.
- Change path: /sdd-update --feature=pe-dll-imports --artifact=spec --bump=<patch|minor|major> --reason="..."
- Lock boundary: chỉ feature `pe-dll-imports`; không khóa `pe-header-analysis` hay `package-creator`.

## Changelog

- 0.1.0 (2026-12-11): Bản đầu từ CONTEXT v0.1.0 và Clarification-First C1–C8.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/pe-dll-imports/SPEC.md` v0.1.0 — 21 REQ, 6 NFR, 23 AC, Depth DETAILED.
- Recommendation: Chạy `/sdd-lint --feature=pe-dll-imports`, sau đó duyệt và khóa SPEC.
- Evidence: CONTEXT v0.1.0 APPROVED; C1–C8 Human đồng ý 2026-12-11; `pe-header-analysis` SPEC v0.2.0 REQ-005, 007, 008, 016, 017, NFR-01, 03, 04.
- Risks and assumptions: C1a và C4 làm một số file hiếm ra “chưa đủ dữ liệu”; D-1 bắt buộc để B1 dùng B2; PR #22 chưa merge.
- Alternatives considered: Đọc vùng header kiểu Windows (cần sửa SPEC B1); dừng theo size Data Directory (bỏ sót DLL); đổi địa chỉ Delay Import kiểu cũ (thêm quy tắc, lợi ích nhỏ).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED`.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt SPEC v0.1.0 (21 REQ, 6 NFR, 23 AC) theo C1–C8 đã đồng ý và lint PASS
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-14T00:56:17+07:00
- Follow-up: /sdd-plan --feature=pe-dll-imports
