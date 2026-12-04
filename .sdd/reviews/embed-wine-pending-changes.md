# embed-wine — danh sách cần sửa

- Ghi ngày: 2026-12-04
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
| 7 | PLAN, TASKS: adapter của `LogStorePort`, `DiskSpacePort`, `ClockPort` | Không thấy task `embed-wine` nào viết adapter cho ba port này. `LogStorePort`: thêm vào T009 hoặc T013b. `DiskSpacePort`, `ClockPort`: task nhận chốt khi sửa | `LogStorePort`: TASKS `wine-run-exe` mục 6 Q3, duyệt (nang) ngày 2026-12-04; T007 `wine-run-exe` chờ mục này. `DiskSpacePort`, `ClockPort`: `audit-wine-run-exe-tasks.md` W-01, Human đồng ý ngày 2026-12-05 |
| 8 | TASKS `wine-run-exe` T005 (sửa cùng đợt) | Điều kiện chờ `embed-wine`/T006a (`DiskSpacePort`) đang ghi chưa đúng: boundary của T006a chỉ có file Usecase. Sửa bằng `/sdd-update --feature=wine-run-exe --artifact=tasks` khi sửa `embed-wine`; chưa sửa bây giờ | Human đồng ý ngày 2026-12-05 |
