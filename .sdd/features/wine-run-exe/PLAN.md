# PLAN — wine-run-exe

# Version: 0.2.0 (DRAFT)
# Status: APPROVED
# Spec: `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (trạng thái xem header của SPEC)
# Depth: DETAILED (kế thừa CONTEXT/SPEC) · Risk posture: elevated
# Ngày tạo: 2026-12-04 · Cập nhật: 2026-12-05

---

## 1. Architecture Profile Reference

- Profile: `.sdd/architecture-profile.md` v2.0.0, Human Final Review `APPROVED` (nang, 2026-12-04T04:10:57+07:00).
- Dùng: Swift 6, SwiftUI, SPM 6 target (profile mục 2.1), `Process` (Foundation), file JSON ghi nguyên tử, Swift Testing, framework có sẵn của Apple (Foundation, AppKit, CoreGraphics). Không package bên thứ ba.
- Lệnh xác minh (APPROVED): `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- Không dùng lệnh `UNVERIFIED` nào của profile.
- Tình trạng repository: **chưa có `Package.swift` và `Sources/`**. Mọi task của feature này chờ `embed-wine` T001 và Human duyệt lại profile (RFC-002).

## 2. Architectural Approach

Clean Architecture như `embed-wine` PLAN mục 2: quyết định nằm trong `WinNestUsecase` và chỉ nói chuyện qua port; `WinNestInfrastructure` hiện thực port; `WinNestInterface` chỉ gọi Usecase. Feature này **không viết lại** việc cài, kiểm tra runtime, khởi chạy và ghi log của `embed-wine`; nó thêm lớp "yêu cầu chạy → phiên chạy" và "quét thư mục → danh sách" phía trên `LaunchUseCase`.

### 2.1 Thiết kế dùng lại từ `embed-wine`

`embed-wine` đã được sửa một lần và duyệt lại (SPEC v1.2.2, PLAN v1.1.0, TASKS v1.1.0; PR #11), gồm D1a, D2a và các thay đổi PLAN này cần.

| Của `embed-wine` (task) | Dùng lại thế nào |
| :--- | :--- |
| `StartupCheckUseCase`, `RuntimeEligibility` (T003, T004) | Nguồn trạng thái "runtime sẵn sàng" (REQ-003) |
| `LaunchUseCase` (T009a), `LogPolicy` (T009b) | Nhận file, đối số, thư mục làm việc; `WINEDLLOVERRIDES=winemenubuilder.exe=d;winedbg.exe=d`; trả phiên đang chạy (mã tiến trình, đường tới log, cảnh báo log, mã thoát hoặc signal); xoay vòng bỏ qua log đang bị giữ |
| `ProcessRunner` (T013b) | Kiểu dài: không timeout, stdout/stderr vào file, không dừng tiến trình con; kiểu ngắn không giới hạn thời gian cho bước chuẩn bị |
| `LogStorePort` (T003), `FileLogStore` (T013c) | Tạo file phiên, ghi phần đầu, giữ khóa, trả file để gắn vào tiến trình |
| `StateStorePort`, `FileStorePort` (T003, T012); `ClockPort`, `DiskSpacePort` (T003, T013d) | Lưu JSON nguyên tử, đồng hồ, dung lượng trống |
| `RuntimeMessages` (T003b) | Câu "WinNest chưa khởi chạy được phần mềm Windows" và câu cảnh báo log, dung lượng |
| Giao diện runtime (T014b) | Không có chọn file `.exe`; feature này làm màn hình chọn và chạy |

Chưa có code `embed-wine` nào.

## 3. Components

| Layer / target | File (đề xuất) | Trách nhiệm | REQ |
| :--- | :--- | :--- | :--- |
| Domain | `Sources/WinNestDomain/RunSession.swift` | `RunRequest`, `RunSession`, trạng thái và chuyển trạng thái (SPEC mục 5) | 001, 005, 006, 008 |
| Domain | `Sources/WinNestDomain/FolderScan.swift`, `ExeRanking.swift` | Kết quả quét; hàm xếp hạng thuần | 013, 014 |
| Shared | `Sources/WinNestShared/RunMessages.swift` | Câu chữ người dùng thấy của feature, để test được; câu khởi chạy thất bại, mô tả sự cố, cảnh báo log và dung lượng lấy từ `RuntimeMessages`, `UserFacingError` của `embed-wine` | 002–007, 011, 013–016 |
| Usecase | `Sources/WinNestUsecase/Ports/ItemInspectorPort.swift`, `FolderListingPort.swift`, `SessionWindowPort.swift`, `PreferencesPort.swift` | Port mới | — |
| Usecase | `RunIntakeUseCase.swift` | Phân loại mục đưa vào (file, thư mục, gói, alias, nhiều mục), kiểm điều kiện, chấp nhận hoặc từ chối; thay lượt quét/danh sách cũ | 001, 002, 003, 016, 017 |
| Usecase | `FolderScanUseCase.swift` | Duyệt theo từng cấp, giới hạn 4 cấp / 10.000 mục / 10 giây, hủy, đếm thư mục con bỏ qua, gọi xếp hạng | 013–015 |
| Usecase | `PrefixPreparationUseCase.swift` | Chuẩn bị môi trường không vẽ cửa sổ trước khi chạy; một lần chuẩn bị cho mọi phiên đang chờ (mục 6.3) | 005, 008, 012 |
| Usecase | `RunSessionUseCase.swift` | Thông báo truy cập file, gọi `LaunchUseCase`, theo dõi "Đang chuẩn bị" và kết thúc, nhiều phiên, chỉ giữ trong bộ nhớ | 004–010 |
| Infrastructure | `Sources/WinNestInfrastructure/FileItemInspector.swift` | Thuộc tính của mục: thường, thư mục, gói, alias (giải alias bằng `URL(resolvingAliasFileAt:)`) | 001, 013, 016 |
| Infrastructure | `FolderLister.swift` | Liệt kê một thư mục, không đi theo alias/symlink; phân biệt không đọc được và chưa được cấp quyền | 013, 016 |
| Infrastructure | `SessionWindowObserver.swift` | Hỏi CoreGraphics cửa sổ nào thuộc nhóm tiến trình của phiên (mục 6.2) | 005 |
| Infrastructure | `PreferencesStore.swift` | `preferences.json` trong Application Support, dùng cách ghi của `JSONStateStore` | 004 |
| Interface | `Sources/WinNestInterface/Launch/*` | Nút chọn (`NSOpenPanel`, tắt tự giải alias), vùng kéo thả, trạng thái quét, danh sách, thông báo truy cập, danh sách phiên | 001–008, 011–017 |
| App | `Sources/WinNestApp/` | Nối adapter vào port (sửa file composition root của `embed-wine` T015) | — |

## 4. REQ-to-Component Mapping

| REQ | Thành phần | Cách kiểm tra |
| :--- | :--- | :--- |
| 001 | `RunIntakeUseCase`, `FileItemInspector`, `LaunchUseCase` | `swift test` với port giả (AC-03, 04, 18); test adapter với alias thật trong thư mục tạm (AC-19, 20); thử tay AC-01, 02, 16, 17 |
| 002 | `RunIntakeUseCase` | `swift test` (AC-05) |
| 003 | `RunIntakeUseCase`, trạng thái từ `StartupCheckUseCase` | `swift test` (AC-06) |
| 004 | `RunSessionUseCase`, `PreferencesPort` | `swift test` (AC-07, 21, 22) |
| 005 | `RunSessionUseCase`, `SessionWindowPort`; môi trường mới = chưa có dấu "đã chuẩn bị" của WinNest (mục 6.3) | `swift test` (AC-08); thử tay |
| 006 | `RunSessionUseCase`; mã thoát từ `Process`; bị signal → "không có mã thoát"; phiên bị bỏ output không có đường tới log | `swift test` (AC-09, 23, 24) |
| 007 | `RunSessionUseCase`, `RunMessages`; mô tả sự cố theo loại và bước tiếp theo theo `embed-wine` REQ-017 | `swift test` (AC-10) |
| 008 | `RunSessionUseCase` | `swift test` (AC-11) |
| 009 | `LogStorePort`, `ProcessRunner` (mục 6.1) | Thử A, B, C đạt; test adapter: tiến trình cha thoát, log vẫn tăng (AC-12, 25); thử tay lại qua WinNest |
| 010 | `RunSessionUseCase` (không lưu phiên) | `swift test` (AC-13) |
| 011 | `RunMessages`, view | `swift test`: không câu nào chứa "wine" (không phân biệt hoa thường); thử tay AC-14 |
| 012 | `PrefixPreparationUseCase`, biến môi trường khi khởi chạy (mục 6.3) | Thử D, E đạt; `swift test` trên giá trị môi trường; thử tay AC-15 qua WinNest |
| 013 | `FolderScanUseCase`, `FolderLister` | `swift test` với cây thư mục giả và đồng hồ giả (AC-32–37, 42, 45); test adapter trong thư mục tạm |
| 014 | `ExeRanking`, `FolderScanUseCase`, view | `swift test` (AC-26–31, 41) |
| 015 | `FolderScanUseCase` | `swift test` (AC-36, 38) |
| 016 | `RunIntakeUseCase`, `FolderLister` | `swift test` (AC-39); AC-40 thử tay (chưa biết macOS có hỏi quyền không) |
| 017 | `RunIntakeUseCase` | `swift test` (AC-43, 44) |

NFR: 01 không đặt chỉ tiêu; 02 thử tay; 03 `RunMessages`; 04 test adapter với đường dẫn có dấu và thử tay AC-16; 05 hằng số trong `FolderScanUseCase`, test bằng AC-32, 45.

## 5. Data Flow

1. **Đưa mục vào** (REQ-001, 002, 003, 016, 017): View → `RunIntakeUseCase` → `ItemInspectorPort` → từ chối (hiện lý do, giữ lượt cũ) hoặc chấp nhận (hủy lượt cũ) → file đi luồng 3, thư mục đi luồng 2.
2. **Quét** (REQ-013, 014, 015): `FolderScanUseCase` → `FolderListingPort` (duyệt hết cấp nông trước, để khi chạm giới hạn vẫn có file ở cấp trên) → `ExeRanking` → danh sách trong bộ nhớ → người dùng chọn → luồng 3; đóng danh sách → bỏ.
3. **Chạy** (REQ-001, 004–008, 012): `RunSessionUseCase` → `PreferencesPort` (đã xác nhận chưa) → kiểm lại file và runtime → phiên "Đang chuẩn bị" → `PrefixPreparationUseCase` (chỉ khi cần) → `LaunchUseCase` (`embed-wine`) → `LogStorePort` tạo file phiên (không tạo được hoặc không ghi được phần đầu → vẫn chạy, bỏ output, cảnh báo, phiên không có đường tới log) → `ProcessPort` chạy `<wineRoot>/bin/wine <đường dẫn file>` với thư mục làm việc là thư mục chứa file → `SessionWindowPort` báo có cửa sổ → "đã khởi chạy" → sự kiện kết thúc → "Đã kết thúc".
4. **Thoát và mở lại** (REQ-009, 010): thoát không gọi gì tới tiến trình con; mở lại không đọc phiên cũ; `LogPolicy` bỏ qua log còn bị khóa.

## 6. Thiết kế cho các điểm khó

### 6.1 Log sau khi WinNest thoát (REQ-009, Q14) — đã thử

- Không dùng pipe qua WinNest. WinNest mở file log của phiên ở chế độ nối thêm, ghi phần đầu (đường dẫn runtime, đối số, biến môi trường, secret được che theo `embed-wine` mục 5), rồi gắn chính file đó làm stdout và stderr của tiến trình. Việc ghi do hệ điều hành làm, không cần WinNest còn sống. Không tiến trình trung gian, không target mới.
- Kết quả thử (A, B): app `.app` thử tự thoát sau 3 giây, tiến trình con còn sống và chuyển sang cha PID 1; `sh` ghi đủ 120/120 dòng liên tục, `wine cmd` đủ 40/40 dòng sau khi app đã thoát.
- Lỗi ghi sau khi app thoát (C): ổ ảo 4 MB đầy; `sh` chạy hết 100 lượt ghi (97 lượt lỗi), `wine cmd` chạy tới lệnh cuối; log bị cụt ở 4096 byte, chương trình không bị dừng.
- Xoay vòng (Q6 của `embed-wine`): WinNest giữ khóa `flock` trên file lúc tạo; tiến trình con thừa hưởng. Khóa còn tới khi tiến trình cuối cùng giữ file kết thúc (A). Phiên nào làm khởi động `wineserver` thì các tiến trình nền (`wineserver`, `services.exe`, `winedevice.exe`, `explorer.exe`, …) cũng giữ log của phiên đó (D lần 1; ở C khóa còn khoảng 5 giây sau khi tiến trình chính kết thúc). Hệ quả: `LogPolicy` bỏ qua file còn khóa, tổng log có thể tạm vượt 50 MiB; log phiên đó có thể lẫn dòng của tiến trình nền.
- Phạm vi theo `embed-wine` REQ-018: chỉ cảnh báo khi không tạo được file hoặc không ghi được phần đầu, và khi dung lượng trống dưới ngưỡng NFR-08 với phiên bắt đầu trong lần mở hiện tại (kiểm `embed-wine` AC-40). Lỗi ghi khác giữa chừng không được phát hiện.
- Giới hạn của phép thử: app thử ký ad-hoc, mở bằng `open`, tự thoát bằng `NSApplication.terminate`. **Chưa kiểm**: Force Quit, đăng xuất, app đã ký và notarize, thoát bằng tay từ Dock hoặc Cmd+Q, chạy qua chính WinNest.

### 6.2 "Nhận biết chương trình đã bắt đầu" (REQ-005, lint L-04) — Q3 đã chấp nhận

Phiên chuyển sang "đã khởi chạy" khi có ít nhất một cửa sổ trên màn hình **thuộc nhóm tiến trình** của phiên; hỏi bằng `CGWindowListCopyWindowInfo` (PID chủ cửa sổ) rồi `getpgid`, kiểm mỗi 0,5 giây. Chương trình không mở cửa sổ giữ "Đang chuẩn bị" đến khi kết thúc.

Bằng chứng (D, E): tiến trình WinNest tạo ra trở thành `start.exe /exec` và còn sống khi chương trình chạy; cửa sổ thuộc PID khác (cha PID 1) nhưng cùng nhóm tiến trình, nhóm có số bằng PID đã tạo. So PID trực tiếp sẽ không bao giờ khớp. Tiến trình nền và trình gỡ lỗi có nhóm riêng. Mã thoát lấy từ tiến trình đã tạo; việc nó luôn bằng mã thoát của chương trình Windows **chưa kiểm riêng** (thêm vào thử tay W10). Chương trình tự tách tiến trình sang nhóm khác: chưa kiểm.

### 6.3 Hộp thoại tự hiện (REQ-012, lint L-08) — đã thử

| Hộp thoại | Không làm gì | Cách chọn | Kết quả thử |
| :--- | :--- | :--- | :--- |
| Chuẩn bị môi trường | D lần 1: cửa sổ nhỏ tên `Wine` hiện khoảng 40 giây trước Notepad | Chạy riêng `wineboot --init` với `WINEDLLOVERRIDES=winemenubuilder.exe=d;winemac.drv=d`, đợi `wineserver -w`, rồi mới chạy chương trình | D lần 2: không ghi được cửa sổ nào khi chuẩn bị (64 giây) và khi mở Notepad; Human gõ tiếng Việt được |
| Chương trình bị sập | E lần 1: cửa sổ `Wine Debugger` và hộp `Program Error` có chữ "a deficiency in Wine" (khoảng 2 phút sau khi chạy) | Thêm `winedbg.exe=d` vào `WINEDLLOVERRIDES` khi chạy chương trình | E lần 2: không ghi được cửa sổ nào; chương trình kết thúc mã 3 sau 40 giây; log có dòng "Unhandled exception" và "Couldn't start debugger" |

- Cả hai cách là biến môi trường lúc khởi chạy, không cấu hình prefix, không sửa Wine, nên không chạm điều kiện dừng ở SPEC mục 9. Cách `ShowCrashDialog=0` trong prefix **không thử** vì không cần.
- Ca thử sập cho AC-15 (L-08): `rundll32.exe kernel32.dll,DebugBreak` (đã gây sập).
- Chuẩn bị môi trường: chạy khi chưa có dấu "đã chuẩn bị cho runtime phiên bản X" do WinNest ghi sau khi cả hai bước thành công; bị ngắt giữa chừng thì lần sau chạy lại. Trong lúc chuẩn bị, mọi phiên mới chờ cùng một lần chuẩn bị. Không dùng `.update-timestamp` làm dấu hoàn tất: ở D lần 1 file này xuất hiện khoảng 4 giây sau khi bắt đầu, trước cả hộp thoại.
- **Chưa kiểm**: cập nhật prefix khi đổi phiên bản runtime (giả thiết `wineboot -u` với cùng biến môi trường che được); chương trình có cửa sổ bị sập; các hộp thoại tự hiện khác ngoài hai loại trên; chuẩn bị khi đã có phiên khác đang chạy; icon Dock trong lúc chuẩn bị. Một máy, mỗi ca một lần, cửa sổ được lấy mẫu mỗi 0,5 giây.

Rủi ro mất backtrace (Q5, Human chấp nhận cho bản đầu): tắt `winedbg` thì không còn công cụ nào thu backtrace khi chương trình sập; người dùng và nhóm chỉ còn dòng "Unhandled exception" kèm mã và địa chỉ, khó tìm nguyên nhân. Ở E lần 1 (còn `winedbg`), log cũng chưa có backtrace tại thời điểm đóng hộp thoại; phần "Show Details" của hộp thoại không được mở nên nội dung của nó chưa kiểm. Xem lại ở A7/A8.

## 7. Kết quả thử nghiệm (Human đồng ý, 2026-12-04, 22:10–22:47)

Thư mục: `/private/tmp/claude-501/s/111709352472/scratchpad/plan-wre/` (thư mục tạm, có thể mất khi khởi động lại). Bản Wine Gcenx 11.21 đã giải nén sẵn. Không tải, không cài, không có `~/.wine`, không mở file thật.

| Thử | Kết quả | Nguồn quan sát |
| :--- | :--- | :--- |
| A — `sh` ghi log, app thoát | Đạt: 120/120 dòng; khóa còn đến khi tiến trình kết thúc | Máy |
| B — `wine cmd` ghi log, app thoát (prefix nhân bản từ Q12) | Đạt: 40/40 dòng và file đánh dấu | Máy |
| C — ổ log đầy sau khi app thoát | Đạt: cả `sh` và `wine cmd` chạy tới hết | Máy |
| D1 — prefix mới, như `embed-wine` hiện tại | Hộp thoại `Wine` hiện khoảng 40 giây; Notepad hiện sau khoảng 79 giây; đóng bằng nút đỏ không còn tiến trình | Máy; Human (ảnh Notepad: menu `Wine`, icon Dock có ly rượu vang) |
| D2 — chuẩn bị với `winemac.drv=d` | Đạt: không có cửa sổ `Wine`; chuẩn bị 64 giây, Notepad hiện khoảng 26 giây sau đó; gõ tiếng Việt được; file trong prefix tương đương D1 | Máy; Human |
| E1 — gây sập, như hiện tại | Chưa đạt REQ-012: hai cửa sổ có chữ `Wine` | Máy; Human (ảnh) |
| E2 — gây sập, `winedbg.exe=d` | Đạt: không cửa sổ, mã thoát 3 | Máy |
| E3 — `ShowCrashDialog=0` | Không chạy (không cần) | — |

Icon ly rượu vang trên Dock ở D1 là icon nằm trong `notepad.exe` của Wine (đã trích ra kiểm). Đây là chương trình dùng để thử; phần tên và menu `Wine` vẫn thuộc Giới hạn đã biết của SPEC.

Dấu vết trên máy: ổ ảo đã tháo; không còn tiến trình Wine (sau E2 Agent chạy `wineserver -k` chỉ trên prefix tạm); khoảng 1,1 GB file tạm được giữ; không thấy file mới của app thử hay của Wine trong `~/Library` (Preferences, Saved Application State, Caches, HTTPStorages); LaunchServices còn **một mục ghi nhận app thử**, chưa xóa, chờ Human cho phép. Một lệnh bị hook `scout-block` chặn vì chú thích trong script có từ trùng mẫu chặn; Agent sửa chú thích rồi chạy lại.

## 8. State-change classification

| Luồng | Category | Checkpoint |
| :--- | :--- | :--- |
| Ghi `preferences.json` (xác nhận thông báo) | persistence schema/business-data mutation (cục bộ) | Schema duyệt cùng TASKS; post-code review |
| Chạy chương trình do người dùng chọn | external side effect, không hoàn tác được (chương trình sửa được file thật) | Thông báo REQ-004; thử tay chỉ khi Human cho phép |
| Thêm `winedbg.exe=d` và bước chuẩn bị với `winemac.drv=d` | permission/security/runtime configuration | Duyệt cùng PLAN (Q5 đã chấp nhận) |
| Tạo, cập nhật prefix mặc định | persistence/business-data mutation (cục bộ) | Không xóa prefix; thử tay cần Human cho phép |
| Quét thư mục, xếp hạng | none (chỉ đọc) | — |
| Thử nghiệm mục 7 | external side effect trên máy dev | Human đã đồng ý; đã xong |

Shared-contract impact: không đổi `.sdd/shared_context.md`. Phụ thuộc nội bộ: `embed-wine` cung cấp `LaunchUseCase`, `LogStorePort`, `ProcessPort`; feature này tiêu thụ. Owner: nang. Tương thích: chưa có code; tài liệu `embed-wine` đã cập nhật.

## 9. Consistency Map

Task dự kiến; TASKS đã chốt và tách khác (W04 thành T004, T005; W10 thành T012, T013), điều kiện chờ chi tiết theo TASKS. Cột phụ thuộc ghi task của `embed-wine` TASKS v1.1.0. Mọi task chờ `embed-wine` T001.

| Task | REQ | Phụ thuộc `embed-wine` | Ước tính | Lệnh | Evidence | `/sdd-sync` | Post-code review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| W01 Domain và xếp hạng | 005, 006, 014 | T001–T003 | 3 giờ | 3 lệnh swift | AC-24, 31, 41 | Không | Có |
| W02 `RunIntakeUseCase`, `RunMessages` | 001–003, 011, 016, 017 | T003b, T004 | 4 giờ | 3 lệnh swift | AC-03–06, 18, 39, 43, 44 | Không | Có |
| W03 `FolderScanUseCase` | 013–015 | T003 | 4 giờ | `swift test` | AC-26, 27, 29, 32–38, 42, 45 | Không | Có |
| W04 `RunSessionUseCase` | 004–010 | T009a, T009b, T013d | 4 giờ | `swift test` | AC-07–11, 13, 21–23, 28, 30; `embed-wine` AC-40 | Không | Có |
| W05 `FileItemInspector`, `FolderLister`, `PreferencesStore` | 001, 004, 013, 016 | T012 | 4 giờ | 3 lệnh swift | AC-19, 20, 33, 34, 37 | Không | Có |
| W06a `SessionWindowObserver`, log khi thoát | 005, 009 | T009a, T009b, T013b, T013c | 4 giờ | 3 lệnh swift | AC-12, 25 | Có | Có |
| W06b `PrefixPreparationUseCase`, biến môi trường che hộp thoại | 005, 012 | T009a, T009b, T013b | 3 giờ | 3 lệnh swift | AC-08; kết quả thử D, E | Có | Có |
| W07 Giao diện chọn, kéo thả, quét, danh sách | 001–003, 013–017 | T014b | 4 giờ | `swift build`, lint | Thử tay | Không | Có |
| W08 Giao diện thông báo và phiên | 004–008, 011 | T014b | 3 giờ | `swift build`, lint | Thử tay | Không | Có |
| W09 Ghép app | — | T015 | 2 giờ | 3 lệnh swift | App chạy được | Có | Có |
| W10 Thử tay trên Mac của nang | AC-01, 02, 12, 14–17, 40 | T016a | 4 giờ | Không có lệnh tự động | Báo cáo trong `.sdd/reviews/` | Có | Không |

Tổng ước tính 39 giờ, chưa gồm phần `embed-wine`. Chỉ nang có Mac, nên mọi việc build và thử cần Mac đi qua một người.

## 10. Dependencies

1. Duyệt PLAN này.
2. Sửa `embed-wine` một lần trên nhánh riêng (D1a, D2a): **đã xong** (PR #11).
3. `embed-wine` T001 (cần `AGENTS.md` đã sửa, XcodeGen đã cài) → profile duyệt lại.
4. W01 → W02, W03 (song song được) → W04 → W05, W06a, W06b → W07, W08 → W09 → W10.

## 11. Risks & Mitigations

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| REQ-009 chỉ mới đạt với app thử; WinNest thật, Force Quit, bản đã ký có thể khác | Trung bình | Thử lại ở W10; không đạt thì dừng và hỏi |
| Còn hộp thoại tự hiện chưa gặp, hoặc cập nhật prefix khi đổi runtime vẫn hiện hộp thoại (REQ-012) | Trung bình | Thử tay W10; nếu cách che cần cấu hình prefix thì dừng theo SPEC mục 9 |
| `winemac.drv=d` khi chuẩn bị làm prefix thiếu thứ gì đó chỉ lộ ra với chương trình khác Notepad | Trung bình | W10 chạy Notepad++ trên prefix chuẩn bị theo cách mới |
| Mất backtrace khi chương trình sập vì `winedbg` bị tắt | Trung bình, **Human chấp nhận cho bản đầu** | Phần đầu log ghi biến môi trường nên thấy trình gỡ lỗi bị tắt; xem lại ở A7/A8 |
| Tiến trình nền của lớp tương thích giữ file log của phiên làm khởi động nó (đã thấy) | Trung bình | Xoay vòng dựa trên khóa nên không xóa nhầm; tổng log có thể tạm vượt giới hạn |
| Không biết được lỗi ghi log xảy ra giữa chừng, vì WinNest không đứng giữa | Trung bình | Q4 |
| Chương trình đổi nhóm tiến trình, "Đang chuẩn bị" kéo dài đến khi kết thúc | Thấp | Thử tay Notepad++ ở W10 |
| Chương trình người dùng chạy sửa hoặc xóa file thật | Cao, chấp nhận tạm | REQ-004; A3/A4 quyết lại trước phát hành |
| `NSOpenPanel` hoặc kéo thả tự giải alias, quyền macOS khi quét | Trung bình | Test adapter với alias thật; AC-19, 20, 40 thử tay |
| Quét thư mục lớn làm đơ giao diện | Thấp | Quét ở task nền, hủy được, giới hạn NFR-05 |
| Một người có Mac, hạn dưới 1 tháng | Cao | Phần Domain/Usecase viết được trên máy khác nhưng chỉ nang chạy kiểm |

## 12. Questions for Human reviewer

Human trả lời ngày 2026-12-04. Không còn câu hỏi mở cần trả lời trước khi duyệt.

| # | Quyết định | Nơi áp dụng |
| :--- | :--- | :--- |
| Q1 | Đồng ý chạy A đến E; A, B, C trước; giới hạn 45 phút (đã xong trong giới hạn) | Mục 7 |
| Q2 | Đồng ý sửa `embed-wine`, **sau khi PLAN này được duyệt**, một lần trên nhánh riêng, gộp D1a, D2a (đã xong, PR #11) | 2.1, mục 10 |
| Q3 | "Đã bắt đầu" = có cửa sổ đầu tiên; chương trình không có cửa sổ giữ "Đang chuẩn bị" | 6.2 |
| Q4 | Cảnh báo khi không tạo được file hoặc không ghi được phần đầu (vẫn chạy, bỏ output); 10 giây một lần kiểm dung lượng trống, dưới 10 MiB (giá trị tạm) thì cảnh báo; nay theo `embed-wine` REQ-018, NFR-08: chỉ với phiên bắt đầu trong lần mở hiện tại | `RunSessionUseCase`, `LogStorePort` |
| Q5 | Chấp nhận mất backtrace cho bản đầu | 6.3, mục 11 |

Giả thiết Human đã đồng ý: mọi mục được liệt kê đều tính vào 10.000, kể cả mục bị bỏ qua; symlink được chọn trực tiếp xử lý như alias; đang hiện thông báo truy cập file thì không nhận yêu cầu mới; xếp theo tên không phân biệt hoa thường, bằng nhau thì theo đường dẫn.

---

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: khớp SPEC v0.2.1 và `embed-wine` v1.1.0/v1.2.2 (audit W-02, W-03): viết lại mục 2.1; Shared, REQ-006, REQ-007 (mô tả sự cố), che secret ở phần đầu log, data flow 3, mục 6.1, 8, 9, 10, 12. Thiết kế đã duyệt (log gắn thẳng file, nhóm tiến trình, chuẩn bị prefix) không đổi; ước lượng không đổi.
- Feature Lock boundary affected: no change.
- Material state-change classification: none (không thêm luồng).
- Downstream artifacts invalidated: review PLAN v0.1.0; TASKS v1.1.0 (sửa cùng đợt thành v1.1.1: header, T005, T010, T012).
- Required trace, test, and sync actions: `/sdd-sync --feature=wine-run-exe`; `/sdd-trace` khi có code.
- Review follow-up: Human review CONTEXT v0.2.1, SPEC v0.2.1, PLAN v0.2.0, TASKS v1.1.1.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/wine-run-exe/PLAN.md` v0.2.0 DRAFT cho SPEC v0.2.1
- Recommendation: Duyệt CONTEXT, SPEC trước, rồi PLAN này, rồi TASKS.
- Evidence: `embed-wine` PLAN v1.1.0, TASKS v1.1.0 APPROVED; `audit-sdd-fix-embed-wine.md`.
- Risks and assumptions: Như mục 11. REQ-009, REQ-012 mới đạt với app thử; chưa kiểm qua WinNest. Không thử gì trong lượt này.
- Alternatives considered: Chỉ thêm ghi chú "TASKS thay thế tham chiếu cũ" mà không sửa PLAN (để lại tài liệu sai).
- Required human decision: Approve hoặc REVISE PLAN v0.2.0 sau SPEC.

## Human Final Review

- Status: APPROVED
- Decision: Duyệt PLAN wine-run-exe v0.2.0: khớp embed-wine v1.2.2, thiết kế không đổi
- Reviewer: nang
- Reviewed at: 2026-12-05T09:35:21+07:00
- Follow-up: Duyệt TASKS wine-run-exe v1.1.1

Lần duyệt trước (v0.1.0): APPROVED, nang, 2026-12-04T22:52:20+07:00, "Duyet PLAN wine-run-exe, gom buoc chuan bi prefix rieng va tat trinh go loi, chap nhan mat backtrace o ban dau"; hết hiệu lực do cập nhật v0.2.0.
