# embed-wine — danh sách cần sửa

- Ghi ngày: 2026-12-04
- 2026-12-05: mục 1 đã sửa ở SPEC v1.2.2; mục 2–7 đã đưa vào PLAN v1.1.0 và TASKS v1.1.0 (APPROVED). Mục 8, 10 đã sửa ở TASKS `wine-run-exe` v1.1.0 (APPROVED). Mục 9 còn mở.
- 2026-12-05: thêm mục 11 (tách gọn SPEC `wine-run-exe`).
- Đây là ghi chú theo dõi, không phải approval và chưa sửa artifact đã duyệt nào.
- Cách sửa (Human đã quyết, PLAN `wine-run-exe` mục 2.1 và 10): một lần qua `/sdd-update` `embed-wine` trên nhánh riêng; artifact đã sửa phải được duyệt lại.

| # | Nơi cần sửa | Việc cần sửa | Nguồn |
| :--- | :--- | :--- | :--- |
| 1 | SPEC REQ-020, AC-28 | Ẩn tên Wine (D1a); câu thay thế "WinNest chưa khởi chạy được phần mềm Windows" (D2a) | PLAN `wine-run-exe` mục 2.1 |
| 2 | PLAN, TASKS T009 (`LaunchUseCase`, `LogPolicy`) | Thêm `winedbg.exe=d` vào `WINEDLLOVERRIDES`; nhận thư mục làm việc; trả về phiên đang chạy; log ghi thẳng vào file; xoay vòng không xóa log còn bị khóa | PLAN `wine-run-exe` mục 2.1, 6 |
| 3 | PLAN, TASKS T013b (`ProcessRunner`) | Thêm kiểu chạy dài: không timeout, stdout/stderr trỏ vào file, không dừng tiến trình con khi app thoát | PLAN `wine-run-exe` mục 2.1 |
| 4 | PLAN, TASKS (`LogStorePort`, T003, T012) | `LogStorePort` tạo file phiên và trả file để gắn vào tiến trình | PLAN `wine-run-exe` mục 2.1 |
| 5 | TASKS T014b | Bỏ phần "chọn file `.exe`" để không làm hai lần | PLAN `wine-run-exe` mục 2.1 |
| 6 | PLAN mục 3, dòng App; TASKS T015 | `wine-releases.json` nên nằm trong `Sources/WinNestApp/Resources/`. PLAN đang ghi `Resources/wine-releases.json`, còn T015 chỉ cho sửa `Sources/WinNestApp/**` | Human yêu cầu ghi ngày 2026-12-04 |
| 7 | PLAN, TASKS: adapter của `LogStorePort`, `DiskSpacePort`, `ClockPort`, `ReleaseCatalogPort` | Không thấy task `embed-wine` nào viết adapter cho bốn port này. Giao task mới T013c (Infrastructure); quá 4 giờ thì tách thành nhiều task. Đây là thay đổi so với Q3 đã duyệt ở TASKS `wine-run-exe` ("thêm vào T009 hoặc T013b"), phải ghi rõ khi sửa TASKS | `LogStorePort`: TASKS `wine-run-exe` mục 6 Q3, duyệt (nang) ngày 2026-12-04; T007 `wine-run-exe` chờ mục này. `DiskSpacePort`, `ClockPort`: `audit-wine-run-exe-tasks.md` W-01. `ReleaseCatalogPort`: rà PLAN `embed-wine` mục 3 ngày 2026-12-05 (không liệt kê file adapter; boundary T015 chỉ có `Sources/WinNestApp/**` và một file test). T013c: CONTEXT `embed-wine` v0.2.0, duyệt (nang) ngày 2026-12-05 |
| 8 | TASKS `wine-run-exe` T005 (sửa cùng đợt) | Điều kiện chờ `embed-wine`/T006a (`DiskSpacePort`) đang ghi chưa đúng: boundary của T006a chỉ có file Usecase. Sửa bằng `/sdd-update --feature=wine-run-exe --artifact=tasks` khi sửa `embed-wine`; chưa sửa bây giờ | Human đồng ý ngày 2026-12-05 |
| 9 | SPEC `embed-wine` | Tách gọn cho đúng giới hạn 300 dòng (`.sdd/constraints/global.md` mục 3); bản v1.2.2 dài 444 dòng. Làm ở một lượt riêng, chỉ sửa trình bày, không đổi hành vi; SPEC phải duyệt lại | `lint-embed-wine.md` L5-04; Human chấp nhận ngoại lệ lần này ngày 2026-12-05 |
| 10 | TASKS `wine-run-exe` (sửa cùng đợt với mục 8) | Điều kiện chờ: T005 chờ thêm `embed-wine` T013d (`DiskSpacePort`); T007 chờ T013c (`FileLogStore`), thay cho Q3 đã duyệt; T012 chờ T016a. T005 thêm `@ears` tới `embed-wine` REQ-018 và kiểm AC-40. `RunMessages` dùng lại câu D2a từ `RuntimeMessages` (T002 chờ T003b) | PLAN `embed-wine` v1.1.0 mục 5, 7, 8 (APPROVED). Theo TASKS `embed-wine` v1.1.0: chỗ `wine-run-exe` ghi chờ `embed-wine` T009 đổi thành T009a, T009b |
| 11 | SPEC `wine-run-exe` | Tách gọn cho đúng giới hạn 300 dòng (`.sdd/constraints/global.md` mục 3). Làm ở một lượt riêng, chỉ sửa trình bày, không đổi hành vi; SPEC phải duyệt lại | `lint-wine-run-exe-r5.md` W-19; Human chấp nhận ngoại lệ cho v0.2.1 ngày 2026-12-05 |
