# CONTEXT — per-app-settings

# Version: 0.1.0 (DRAFT)
# Status: PENDING HUMAN REVIEW
# Feature: per-app-settings
# Owner: Người 3 (hyy04)
# Ngày tạo: 2026-12-08

---

## Intent Packet

- WHAT: Cung cấp màn hình cài đặt riêng cho từng ứng dụng Windows đã cài (mở từ nút hoặc menu ngữ cảnh **"Cài đặt"** trên mỗi mục ứng dụng trong danh sách `D1`), cho phép người dùng xem, chỉnh sửa nháp, lưu bền vững và đặt lại về mặc định 3 nhóm cấu hình: phiên bản Windows mô phỏng, thiết lập đồ hoạ và tham số dòng lệnh khởi chạy (`Q1`, `Q3`). Cấu hình được lưu cô lập theo từng ứng dụng bằng khoá/giá trị nghiệp vụ trung lập (`DATA-01`), xuất ranh giới chỉ đọc để `D2` đọc một lần nhất quán khi khởi chạy (`Q5`) và hành xử an toàn khi ứng dụng đang chạy (`D2`), đang bị xoá (`D5`) hoặc gặp sự cố đĩa/lưu trữ (`Q2`, `Q4`).
- WHY: Mỗi ứng dụng Windows trên macOS có nhu cầu tương thích riêng (phiên bản Windows đích, màn hình ảo/độ phân giải, tỷ lệ hiển thị, chế độ kết xuất đồ hoạ hoặc tham số dòng lệnh). Người dùng cần một giao diện cài đặt rõ ràng, có xác nhận khi bỏ thay đổi hoặc đặt lại mặc định, không lộ thuật ngữ kỹ thuật lớp tương thích và không làm hỏng dữ liệu hay cản trở việc chạy ứng dụng.
- Definition of Done:
  - Mở màn hình cài đặt cho đúng một ứng dụng đã cài từ nút/menu ngữ cảnh **"Cài đặt"** trong danh sách `D1`, nạp cấu hình đã lưu (hoặc mặc định) và đọc trạng thái hiện hành từ `D1`, `D2`, `D5`.
  - Hỗ trợ xem, chỉnh sửa nháp, kiểm tra hợp lệ, **"Lưu"** (chỉ bật khi có thay đổi hợp lệ), **"Huỷ"/đóng** (hỏi xác nhận khi có thay đổi chưa lưu) và **"Đặt lại mặc định"** (có hộp thoại xác nhận) cho đủ 3 nhóm tuỳ chọn đã chốt (`Q1`, `Q3`): phiên bản Windows mô phỏng (tập cố định), thiết lập đồ hoạ 3 nhóm và tham số dòng lệnh khởi chạy (hoãn biến môi trường tuỳ chỉnh).
  - Lưu bền vững cấu hình riêng cô lập khỏi dữ liệu danh sách của `D1`/`D5` bằng cơ chế nguyên tử (`DATA-01`); phục hồi tệp hỏng cú pháp bằng đổi tên giữ bản gốc (trần tối đa **2 bản sao lưu**) rồi về mặc định, chuyển `Blocked` không ghi đè khi tệp vượt dung lượng/sai phiên bản mới hơn/lỗi đọc quyền-I/O/liên kết không an toàn, và tuyệt đối không làm sập WinNest hay chặn `D2` khởi chạy với cấu hình mặc định (`Q4`).
  - Xử lý an toàn theo `Q2`: khi đang chạy (`D2`) vẫn cho xem và lưu kèm thông báo **"Thay đổi sẽ có hiệu lực ở lần khởi chạy tiếp theo"**; khi đang bị xoá (`D5`) thì chặn (`Blocked`); khi mất tệp/không truy cập được trên đĩa (`D1`) thì mở chế độ chỉ đọc kèm cảnh báo và vô hiệu nút Lưu; bản ghi dư sau khi xoá app ở `D5` là vô hại.
  - Xuất ranh giới chỉ đọc cho `D2` / luồng khởi chạy (hiển thị ghi chú minh bạch ở bản dựng trung gian khi một số tuỳ chọn chờ nền tảng chạy áp dụng đầy đủ — `Q5`); 100% nhãn hiển thị, tuỳ chọn, tooltip, hộp thoại, thông báo lỗi và khoá/giá trị lưu trữ bền vững dùng tên nghiệp vụ trung lập, tuyệt đối không chứa tên hay biểu tượng lớp tương thích và không lộ stack trace hay PII.
- Boundaries (bao gồm — chỉ chức năng D6):
  - Điểm vào từ nút/menu ngữ cảnh **"Cài đặt"** trên từng mục trong `D1`; quản lý vòng đời 6 trạng thái (`Idle`, `Loading`, `Editing`, `Saving`, `Blocked`, `Failed`).
  - Xem, chỉnh sửa nháp, kiểm tra hợp lệ, lưu nguyên tử và đặt lại mặc định cho phiên bản Windows mô phỏng, thiết lập đồ hoạ 3 nhóm và tham số dòng lệnh khởi chạy (`Q1`, `Q3`).
  - Bảo toàn tệp cấu hình riêng (`DATA-01`, sao lưu tối đa 2 bản hỏng + chặn ghi đè khi vượt dung lượng/sai phiên bản/lỗi đọc/liên kết không hợp lệ), không chặn `D2` chạy với mặc định (`Q4`) và xuất ranh giới chỉ đọc kèm ghi chú minh bạch cho nền tảng chạy (`Q5`).
  - Phối hợp an toàn trạng thái với `D1` (chỉ đọc khi mất tệp/không truy cập được), `D2` (cho lưu kèm thông báo áp dụng ở lần chạy sau) và `D5` (chặn khi đang xoá/khoá nền) theo `Q2`.
  - Dùng tên nghiệp vụ trung lập ở cả UI lẫn lưu trữ bền vững, 0 tên/biểu tượng lớp tương thích và bảo vệ thông tin lỗi an toàn.
- Exclusions (ngoài phạm vi — ghi rõ để tránh trôi scope):
  - **Cài đặt toàn cục của WinNest, thiết lập mặc định toàn hệ thống, ngôn ngữ/giao diện chung:** Ngoài phạm vi D6 (D6 chỉ quản lý cài đặt riêng từng ứng dụng).
  - **Biến môi trường tuỳ chỉnh cho từng ứng dụng ở bản đầu (`Q1`):** Hoãn sang phiên bản sau để cắt bề mặt injection biến hệ thống và giữ `Depth: DETAILED`/`elevated` (nếu mở rộng ở phiên bản sau phải ưu tiên cơ chế **allowlist** thay vì chỉ denylist).
  - **Khởi chạy/dừng ứng dụng (`D2`, `A2`), tạo/quản lý môi trường cô lập từng ứng dụng ở tầng hệ thống (`A5`), tải/cài đặt thành phần tương thích (`A1`/`embed-wine`) hay áp dụng trực tiếp driver đồ hoạ ở tầng tiến trình:** Thuộc các phân hệ nền tảng khác; D6 chỉ lưu và cung cấp cấu hình đã xác thực qua ranh giới chỉ đọc.
  - **Thay đổi cấu trúc dữ liệu danh sách ứng dụng đã khoá của `D1`/`D5` hoặc thay đổi bản ghi nhớ tệp chạy chính riêng của `D2`:** Bị cấm để bảo toàn các artifact đã khoá.
  - **Cài đặt/nhập gói `.wapp` (`C1`–`C4`, `D3`), tạo gói (`D4`), xoá ứng dụng (`D5`), xem nhật ký/chẩn đoán (`D7`, `F3`–`F6`), biểu tượng Dock/Launchpad (`D8`), mở ổ đĩa ứng dụng trong Finder (`D9`), đóng gói/phát hành (`G1`–`G4`):** Ngoài phạm vi D6.
- Decision owner: Người 3 (`hyy04`) — Feature Owner, người quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `per-app-settings`.

---

## Bối cảnh kỹ thuật đã được duyệt & Architecture Profile

> Các mục dưới đây là quyết định/ràng buộc đã được duyệt trong repository hiện có, không phải giả định tự thêm của Context.

- **Architecture Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`). Baseline công nghệ: Swift 6 (`swift-tools-version: 6.0`) + SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 target SPM (`WinNestDomain`, `WinNestShared`, `WinNestUsecase`, `WinNestInterface`, `WinNestInfrastructure`, `WinNestApp`) + 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), lưu cục bộ bằng JSON (`Codable`) ghi nguyên tử trong `Application Support`, không dùng DB/ORM/third-party package; exact approved commands: `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Constitution & Governance:** `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED` — `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0 mở 5 path Swift theo A-01); `.sdd/shared_context.md` v2.0.0 (`Project Ownership: team`, `Agent Execution: direct`); `.sdd/constraints/{global,business,safety}.md`.
- **Feature liên quan đã khoá trong repo:**
  - `app-list` (D1): `SPEC.md` v1.0.0 (`APPROVED & LOCKED`) — khoá schema `library.json` (`AppEntry`: `id`, `name`, `bundlePath`, `iconPath?`, `version?`, `addedAt`) và trạng thái đĩa (`Available`, `NotFoundOnDisk`, `Inaccessible`); D6 mở từ nút/menu ngữ cảnh "Cài đặt" trên từng mục D1 và không sửa schema `library.json`.
  - `run-stop-app` (D2): `SPEC.md` v1.0.0 (`APPROVED & LOCKED`) — quản lý 7 trạng thái chạy (`isAppRunning = true` khi `Preparing`/`Running`/`Stopping`/`StopFailed`) và giữ tệp ghi nhớ `.exe` riêng theo `appId` không sửa `library.json`. D2 sẽ đọc cấu hình D6 một lần nhất quán tại thời điểm `Preparing`.
  - `delete-app` (D5): `SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `Depth: FORMAL`) — quản lý trạng thái `Deleting` và khoá tác vụ Thùng rác quá hạn theo `appId`; không sửa code D5.
  - `embed-wine` (`SPEC.md` v1.2.2, `PLAN.md` v1.1.0) & `wine-run-exe` (`SPEC.md` v0.2.1): `wine-run-exe#REQ-011` và `embed-wine#REQ-025` **tuyệt đối cấm hiển thị chữ "Wine" hay logo Wine trên mọi màn hình, nút bấm, nhãn, tooltip, hộp thoại và thông báo của WinNest**; theo quyết định `Q1`, cả nhãn UI lẫn khoá/giá trị lưu trữ bền vững JSON của D6 đều dùng tên nghiệp vụ trung lập do WinNest đặt (và hoãn biến môi trường tuỳ chỉnh để cắt bề mặt injection `DYLD_*`/`PATH`).
- **Feature liên quan chưa có SDD trong repo:** Môi trường cô lập riêng từng ứng dụng (`app-environment` / A5) và bộ ánh xạ cấu hình đồ hoạ/phiên bản Windows xuống lớp chạy chưa có artifact SDD trong repo → D6 tách sạch ranh giới lưu trữ + ranh giới chỉ đọc cấu hình để `D2` / `wine-run-exe` / `A5` tiêu thụ khi tích hợp.
- **Repository evidence & unknown liên quan `per-app-settings`:**
  - Repository chưa có `Package.swift` và `Sources/WinNest*` (chờ `embed-wine/T001` và re-approval `.sdd/architecture-profile.md`).
  - Chi tiết thiết kế kỹ thuật đường dẫn tệp lưu trữ JSON riêng trong `Application Support/WinNest/` (không chạm `library.json`), ghi nguyên tử chống symlink (`O_NOFOLLOW`), chữ ký `PerAppSettingsStorePort` / `PerAppSettingsReadPort` và đồng bộ trạng thái `D1`/`D2`/`D5` giữ `DEFERRED` ở `Q6` cho đến `/sdd-plan`.

---

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Cấu hình riêng từng ứng dụng (Per-App Settings Profile) | Bộ tuỳ chọn vận hành gắn với mã định danh của đúng một ứng dụng đã cài trong danh sách `D1`, gồm phiên bản Windows mô phỏng, thiết lập đồ hoạ và tham số dòng lệnh khởi chạy (lưu bằng khoá/giá trị nghiệp vụ trung lập kèm mốc thời gian/phiên bản cập nhật). |
| Cấu hình mặc định (Default Profile) | Tập giá trị chuẩn hệ thống áp dụng khi ứng dụng chưa từng được tuỳ chỉnh hoặc sau khi người dùng xác nhận "Đặt lại mặc định". |
| Phiên bản Windows mô phỏng (Simulated Windows Version) | Lựa chọn hệ điều hành Windows đích trong tập cố định (`Mặc định hệ thống`, `Windows 11`, `Windows 10`, `Windows 8.1`, `Windows 7`) mà ứng dụng nhìn thấy khi khởi chạy. |
| Thiết lập đồ hoạ (Graphics Settings) | 3 nhóm tuỳ chọn hiển thị trình bày và lưu trữ bằng tên nghiệp vụ trung lập: Chế độ hiển thị (`Cửa sổ thông thường` / `Màn hình ảo` kèm độ phân giải chuẩn), Tỷ lệ hiển thị HiDPI/Retina (`Mặc định` / `Bật` / `Tắt`) và Chế độ kết xuất đồ hoạ (`Mặc định` / `Tương thích cao` / `Hiệu năng cao`). |
| Tham số khởi chạy (Launch Arguments) | Chuỗi đối số dòng lệnh tuỳ chọn truyền thêm cho tệp thực thi chính của ứng dụng Windows khi người dùng khởi chạy từ `D2`. |
| Thay đổi chưa lưu (Unsaved Draft Changes) | Trạng thái bản nháp trên màn hình cài đặt khác với cấu hình bền vững hiện tại của ứng dụng và chưa được người dùng xác nhận lưu. |

---

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- **Per-App Settings Profile (Hồ sơ cài đặt ứng dụng):** Mã định danh ứng dụng, phiên bản định dạng cấu hình, phiên bản Windows mô phỏng (tập cố định), nhóm thiết lập đồ hoạ 3 nhóm (dùng giá trị nghiệp vụ trung lập), tham số dòng lệnh khởi chạy, mốc thời gian/phiên bản cập nhật gần nhất (UTC) và cờ mặc định hay đã tuỳ chỉnh.
- **Per-App Settings Lifecycle State (6 trạng thái tách bạch theo bản chất):**
  - `Idle`: Không có màn hình cài đặt nào đang mở.
  - `Loading`: Đang nạp cấu hình bền vững (hoặc cấu hình mặc định) của ứng dụng được chọn và đọc trạng thái hiện hành từ `D1`, `D2`, `D5`.
  - `Editing`: Hiển thị biểu mẫu cài đặt dạng nháp (chỉ đọc kèm cảnh báo nếu ứng dụng đang mất tệp/không truy cập được trên đĩa theo `D1`, hoặc cho chỉnh sửa kèm thông báo áp dụng ở lần chạy tiếp theo nếu ứng dụng đang chạy theo `D2`), kiểm tra hợp lệ dữ liệu nhập và theo dõi thay đổi chưa lưu cho 3 nút "Lưu", "Huỷ" và "Đặt lại mặc định" (`Q2`, `Q3`).
  - `Saving`: Đang kiểm tra lại điều kiện an toàn (chống TOCTOU với `D5`/`D1`/`DATA-01`) và lưu nguyên tử cấu hình mới hoặc đặt lại mặc định; khoá thao tác bấm trùng.
  - `Blocked`: Không thể chỉnh sửa hoặc lưu vì ứng dụng đang bị xoá (`D5` đang `Deleting` / khoá nền), không còn trong danh sách, hoặc tệp cấu hình riêng bị chặn bảo vệ dữ liệu `DATA-01` (vượt dung lượng, phiên bản định dạng mới hơn, lỗi đọc quyền/I/O, liên kết không hợp lệ, hoặc đã đạt trần 2 bản sao lưu tệp hỏng); giữ nguyên vẹn tệp gốc không ghi đè.
  - `Failed`: Thao tác ghi lưu cấu hình thất bại (đầy đĩa, thiếu quyền ghi, lỗi I/O); giữ nguyên cấu hình bền vững hợp lệ trước đó và giữ bản nháp trên biểu mẫu để người dùng thử lưu lại hoặc huỷ.
- **Quy tắc nghiệp vụ cốt lõi:**
  - **Cô lập dữ liệu & an toàn khởi chạy (`DATA-01`, `Q4`):** Lưu cấu hình từng ứng dụng tách biệt khỏi dữ liệu danh sách của `D1`/`D5` và bản ghi nhớ tệp chạy chính của `D2`; mọi thao tác lưu phải nguyên tử; lỗi tệp cấu hình D6 tuyệt đối không làm sập WinNest và không chặn `D2` khởi chạy ứng dụng với cấu hình mặc định; bản ghi dư sau khi xoá app ở `D5` là vô hại.
  - **Không can thiệp tiến trình đang chạy hay thao tác xoá (`D2`, `D5`, `Q2`):** Khi ứng dụng đang chạy chỉ cho lưu áp dụng ở lần khởi chạy tiếp theo (không dừng/khởi động lại); khi ứng dụng đang bị xoá thì chặn (`Blocked`); khi ứng dụng mất tệp/không truy cập được trên đĩa thì mở chỉ đọc.
  - **Trung lập nghiệp vụ & ẩn tuyệt đối thương hiệu lớp tương thích (`SEC-01`, `Q1`):** 100% nhãn UI, tuỳ chọn, tooltip, hộp thoại, thông báo lỗi và khoá/giá trị lưu trữ bền vững dùng tên nghiệp vụ trung lập do WinNest đặt (0 chữ hay logo lớp tương thích, 0 stack trace/PII).

---

## Stakeholder và decision maker

- **Người dùng cuối:** Muốn mở nhanh "Cài đặt" ngay trên từng ứng dụng trong danh sách `D1`, tuỳ chỉnh an toàn phiên bản Windows, đồ hoạ và tham số khởi chạy bằng ngôn ngữ dễ hiểu, được hỏi xác nhận trước khi bỏ thay đổi hay đặt lại mặc định, và yên tâm không ảnh hưởng ứng dụng khác hay tiến trình đang chạy.
- **Người 3 (`hyy04`) — Feature Owner & Decision Maker (D6):** Chịu trách nhiệm phân tích, đặc tả, thiết kế, triển khai và quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `per-app-settings`, bảo đảm khớp ranh giới với `D1`, `D2`, `D5` và nền tảng chạy (`embed-wine`/`wine-run-exe`/`A5`).

---

## Business, technical và time constraint

- **Tách biệt dữ liệu đã khoá (`D1`, `D2`, `D5`):** Không sửa cấu trúc dữ liệu danh sách ứng dụng của `D1`/`D5` và không sửa mã nguồn các feature đã khoá.
- **Ranh giới sạch với `A5` (chưa có SDD) & hoãn biến môi trường (`Q1`, `Q5`):** D6 lưu bền vững bằng khoá/giá trị nghiệp vụ trung lập và xuất hợp đồng chỉ đọc cho `D2`/`wine-run-exe`/`A5`; không tự chạy lệnh hệ thống cấu hình lớp tương thích; bản đầu hoãn biến môi trường tuỳ chỉnh (nếu bổ sung ở bản sau phải ưu tiên **allowlist**).
- **An toàn dữ liệu & bảo mật (`CONSTITUTION.md` `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`):** Không đi theo liên kết không hợp lệ khi đọc/ghi tệp cấu hình; kiểm tra chặt chuỗi tham số khởi chạy (chặn ký tự điều khiển, giới hạn độ dài); 0 chữ "Wine"/logo ở 100% UI và khoá/giá trị lưu trữ; tách rõ 6 target SPM.
- **Chuyển sang bước Clarification-First của `/sdd-spec` (không nhồi vào Context):**
  - **Độ phân giải màn hình ảo chuẩn** (danh sách độ phân giải cố định cụ thể) và **giới hạn độ dài / quy tắc kiểm tra cú pháp chuỗi tham số dòng lệnh khởi chạy** (chặn `\0`/xuống dòng, dấu ngoặc kép chưa đóng, độ dài tối đa).
  - **Giới hạn dung lượng tệp cấu hình riêng của D6**, timeout đọc/ghi (`NFR`) và quy tắc phục hồi tối đa **2 bản sao lưu tệp hỏng** (`Q4`).
  - **Đồng thời & nhất quán đọc-ghi:** mỗi `appId` chỉ mở **1 phiên/cửa sổ cài đặt duy nhất** tại một thời điểm trong WinNest; quy tắc xử lý ghi đè ngoài dự kiến trên đĩa (`last-write-wins` hay kiểm tra mốc phiên bản); hồ sơ lưu kèm mốc thời gian/phiên bản cập nhật để `D2` đọc **một lần nhất quán tại thời điểm `Preparing`** không bao giờ nhận cấu hình nửa mới nửa cũ.
  - Các tình huống biên: ứng dụng bị xoá ở `D5` hoặc mất tệp trên đĩa ngay lúc đang ở `Editing` (TOCTOU trước lúc lưu), bấm Lưu/Đặt lại liên tiếp, tên ứng dụng & tham số có khoảng trắng/tiếng Việt Unicode (NFC/NFD).

---

## Open questions và disposition

| # | Câu hỏi nghiệp vụ | Quyết định đã chốt / Hướng xử lý | Disposition | Decision owner |
| :--- | :--- | :--- | :--- | :--- |
| Q1 | **Danh mục tuỳ chọn cụ thể trong D6 bản đầu (phiên bản Windows, đồ hoạ, tham số & biến môi trường)** | **Phiên bản Windows mô phỏng:** tập chọn cố định (`Mặc định hệ thống`, `Windows 11`, `Windows 10`, `Windows 8.1`, `Windows 7`). **Đồ hoạ:** chọn **(A)** 3 nhóm (`Cửa sổ thông thường`/`Màn hình ảo` kèm độ phân giải chuẩn; HiDPI/Retina `Mặc định`/`Bật`/`Tắt`; Chế độ kết xuất `Mặc định`/`Tương thích cao`/`Hiệu năng cao`) — **bắt buộc cả nhãn UI lẫn khoá/giá trị lưu trữ bền vững dùng tên nghiệp vụ trung lập** (0 tên kỹ thuật lớp tương thích; ánh xạ xuống lớp chạy thuộc tầng nền tảng). **Tham số & biến môi trường:** chọn **(B)** bản đầu **chỉ hỗ trợ tham số dòng lệnh khởi chạy**, hoãn biến môi trường tuỳ chỉnh sang bản sau (đưa vào `Exclusions`; nếu mở rộng sau phải ưu tiên **allowlist**). | **RESOLVED** | Người 3 (`hyy04`) |
| Q2 | **Hành vi khi ứng dụng đang chạy (`D2`), đang bị xoá (`D5`), hoặc mất/không truy cập được trên đĩa (`D1`)** | (a) Chọn **(A)**: đang chạy (`D2`) vẫn cho xem và lưu cài đặt kèm thông báo **"Thay đổi sẽ có hiệu lực ở lần khởi chạy tiếp theo"** (không tự dừng/khởi động lại; hồ sơ có mốc thời gian/phiên bản để `D2` đọc một lần nhất quán tại `Preparing`). (b) Chặn (`Blocked`) khi đang bị xoá (`D5` `Deleting` / khoá nền). (c) Chọn **(A)**: mất tệp/không truy cập được trên đĩa (`D1`) mở chế độ chỉ đọc kèm cảnh báo và vô hiệu nút Lưu. | **RESOLVED** | Người 3 (`hyy04`) |
| Q3 | **Cơ chế Lưu, Huỷ thay đổi chưa lưu và Đặt lại mặc định (`Reset`)** | Chọn **(A)**: chỉnh sửa dạng nháp trên biểu mẫu với 3 hành động rõ ràng — **"Lưu"** (chỉ bật khi có thay đổi và hợp lệ), **"Huỷ"/đóng màn hình** (hỏi xác nhận nếu có thay đổi chưa lưu), và **"Đặt lại mặc định"** (hỏi xác nhận trước khi đưa về mặc định). | **RESOLVED** | Người 3 (`hyy04`) |
| Q4 | **Bảo toàn dữ liệu khi tệp cài đặt riêng của D6 bị hỏng/sai phiên bản (`DATA-01`) & bản ghi dư sau khi xoá app ở `D5`** | (a) Giữ cơ chế phục hồi tệp hỏng cú pháp thật sự đơn giản: **đổi tên giữ bản gốc hỏng với trần tối đa 2 bản sao lưu** rồi phục hồi về mặc định; vẫn chuyển `Blocked` không ghi đè khi tệp vượt dung lượng, sai phiên bản mới hơn, thiếu quyền/I/O hoặc liên kết không an toàn. Khẳng định: **lỗi tệp cấu hình D6 tuyệt đối không làm sập WinNest và không chặn `D2` khởi chạy ứng dụng với cấu hình mặc định**. (b) Bản ghi dư sau khi xoá app ở `D5` được xem là vô hại. | **RESOLVED** | Người 3 (`hyy04`) |
| Q5 | **Hành vi ở bản dựng trung gian khi nền tảng chạy (`D2` / `wine-run-exe` / `A5`) chưa áp dụng đầy đủ mọi tuỳ chọn** | Chọn **(A)**: vẫn cho xem, chỉnh và lưu đầy đủ bộ tuỳ chọn hợp lệ kèm ghi chú minh bạch những tuỳ chọn chờ nền tảng chạy (`D2`/`wine-run-exe`/`A5`) áp dụng đầy đủ. | **RESOLVED** | Người 3 (`hyy04`) |
| Q6 | **Chi tiết kỹ thuật tệp lưu trữ JSON riêng, chống symlink (`O_NOFOLLOW`), chữ ký `PerAppSettingsStorePort` / `PerAppSettingsReadPort` & đồng bộ `D1`/`D2`/`D5`** | Chốt đường dẫn tệp JSON riêng trong `Application Support/WinNest/` (không chạm `library.json`), cơ chế ghi nguyên tử không theo symlink (`O_NOFOLLOW`), chữ ký protocol trong `WinNestUsecase` cho lưu trữ & đọc từ `D2`/`wine-run-exe`/`A5`, và adapter đọc trạng thái `D1`/`D2`/`D5` tại `PLAN.md`. Không chặn viết `SPEC.md`. | **DEFERRED** — chốt ở `/sdd-plan` | Người 3 (`hyy04`) |

Không có câu hỏi material nào bị bỏ trống disposition hoặc do Agent tự giả định.

---

## Methodology Profile

- Depth: DETAILED
- Rationale: D6 (`per-app-settings`) trực tiếp ghi bền vững cấu hình từng ứng dụng (`DATA-01`), xử lý chuỗi tham số khởi chạy đầu vào người dùng (`SEC-01`), phối hợp chặt chẽ trạng thái với 3 feature đã khoá (`D1` trạng thái đĩa, `D2` trạng thái đang chạy & đọc nhất quán tại `Preparing`, `D5` trạng thái đang xoá), có 6 trạng thái vòng đời tách bạch và cung cấp hợp đồng chỉ đọc cho luồng khởi chạy tương lai (`D2`/`A2`/`A5`). Việc hoãn biến môi trường tuỳ chỉnh sang bản sau giữ bề mặt rủi ro gọn trong mức `DETAILED` / `elevated` với đủ 8 thành phần Spec, bảng chuyển 6 trạng thái, error contract và tiêu chí kiểm chứng chặt chẽ.
- Risk posture: elevated
- High-risk review route: `Human Final Review` bắt buộc qua `/sdd-review` cho mọi artifact, kiểm soát bảo toàn tệp cấu hình nguyên tử (`DATA-01`), kiểm tra cú pháp/độ dài tham số khởi chạy (`SEC-01`), 0 chữ "Wine"/logo ở cả UI lẫn lưu trữ bền vững, và Human checkpoint trước khi chạy kiểm thử tay trên macOS.
- Unresolved-decision owner: Người 3 (`hyy04`) cho toàn bộ `Q1`–`Q6` (hiện không còn câu `BLOCKING`; chỉ còn `Q6` `DEFERRED` đến `/sdd-plan`).

---

## Describe-back record

- WHAT understood: Xây dựng chức năng D6 (`per-app-settings`) — màn hình cài đặt riêng cho từng ứng dụng Windows đã cài mở từ nút/menu ngữ cảnh **"Cài đặt"** trên mỗi mục ứng dụng trong danh sách `D1`, cho phép xem, chỉnh sửa nháp, lưu bền vững nguyên tử và đặt lại mặc định 3 nhóm tuỳ chọn đã chốt (`Q1`, `Q3`: phiên bản Windows mô phỏng tập cố định, thiết lập đồ hoạ 3 nhóm, tham số dòng lệnh khởi chạy — hoãn biến môi trường tuỳ chỉnh). Toàn bộ nhãn UI và khoá/giá trị lưu trữ bền vững dùng tên nghiệp vụ trung lập (0 chữ "Wine"/logo); xuất ranh giới chỉ đọc để `D2` đọc một lần nhất quán tại `Preparing` (`Q5`) và xử lý an toàn trạng thái `D1`/`D2`/`D5` cùng phục hồi tệp hỏng tối đa 2 bản sao lưu không chặn `D2` chạy mặc định (`Q2`, `Q4`).
- WHY understood: Cho phép người dùng tinh chỉnh cấu hình tương thích riêng cho từng ứng dụng một cách trực quan, an toàn, dễ đặt lại mặc định và không ảnh hưởng ứng dụng khác hay tiến trình đang chạy.
- Definition of Done understood: (1) Mở từ nút/menu ngữ cảnh "Cài đặt" trên mỗi mục trong `D1`, nạp cấu hình đã lưu/mặc định và đồng bộ `D1`/`D2`/`D5`; (2) Chỉnh sửa nháp với 3 nút "Lưu"/"Huỷ" (xác nhận bỏ thay đổi)/"Đặt lại mặc định" (xác nhận) cho đủ 3 nhóm tuỳ chọn chốt ở `Q1`/`Q3`; (3) Lưu nguyên tử cô lập khỏi `D1`/`D5`, phục hồi tệp hỏng tối đa 2 bản sao lưu + `Blocked` khi vượt dung lượng/sai phiên bản/lỗi đọc/liên kết không an toàn, không làm sập WinNest hay chặn `D2` chạy với mặc định (`Q4`); (4) Đang chạy cho lưu áp dụng lần chạy sau, đang xoá thì `Blocked`, mất tệp/không truy cập được thì chỉ đọc (`Q2`); (5) Ranh giới chỉ đọc cho `D2`/luồng khởi chạy kèm ghi chú minh bạch (`Q5`) và 100% UI + khoá/giá trị lưu trữ trung lập 0 "Wine"/logo/stack trace/PII.
- Boundaries and exclusions understood: Chỉ làm D6 (điểm vào "Cài đặt" từ `D1`, 6 trạng thái vòng đời, 3 nhóm cài đặt chốt ở `Q1`, lưu bền vững cô lập & phục hồi theo `Q4`, ranh giới đọc cho `D2`/`A2`/`A5`, phối hợp an toàn `D1`/`D2`/`D5`). Loại trừ hoàn toàn cài đặt toàn cục WinNest, biến môi trường tuỳ chỉnh ở bản đầu (nếu thêm sau ưu tiên allowlist), khởi chạy/dừng (`D2`/`A2`), quản lý môi trường hệ thống (`A5`), sửa dữ liệu đã khoá của `D1`/`D5`/`D2`, `C1`–`C4`, `D3`–`D5`, `D7`–`D9`, `F3`–`F6` và `G1`–`G4`.
- Assumptions and unknowns:
  - Không còn câu hỏi `BLOCKING` nào trước `/sdd-spec` (`Q1`–`Q5` đều đã `RESOLVED`).
  - `Q6` (`DEFERRED` đến `/sdd-plan`): đường dẫn tệp JSON riêng, ghi nguyên tử chống symlink (`O_NOFOLLOW`), chữ ký `PerAppSettingsStorePort`/`PerAppSettingsReadPort` và adapter đọc trạng thái `D1`/`D2`/`D5`.
  - Các mốc định lượng & edge case chuyển sang Clarification-First của `/sdd-spec`: độ phân giải màn hình ảo chuẩn, giới hạn/quy tắc chuỗi tham số khởi chạy, giới hạn dung lượng tệp cấu hình & timeout đọc/ghi, quy tắc mỗi `appId` chỉ mở 1 phiên cài đặt + xử lý ghi đè ngoài dự kiến trên đĩa + `D2` đọc một lần nhất quán tại `Preparing`, TOCTOU với `D5`/`D1` và tiếng Việt Unicode.
- Material questions and disposition: `Q1`–`Q5` `RESOLVED`; `Q6` `DEFERRED` (chốt ở `/sdd-plan`).
- Consistency check: Đã đối chiếu toàn tệp với `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0, `app-list` (D1), `run-stop-app` (D2), `delete-app` (D5), `embed-wine` và `wine-run-exe` (`REQ-011`). `Intent Packet`, `Domain glossary`, `Entity / trạng thái` và `Q1`–`Q5` hoàn toàn nhất quán với các quyết định đã chốt (đã loại bỏ biến môi trường khỏi phạm vi v1 và tách riêng cài đặt toàn cục khỏi `D8`/`D9`), giữ thuần mức nghiệp vụ và `Definition of Done` không chứa tiêu chí quy trình SDD.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/per-app-settings/CONTEXT.md` v0.1.0 (`DRAFT`, cập nhật chốt toàn bộ `Q1`–`Q5` thành `RESOLVED`, giữ `Q6` `DEFERRED`, hoãn biến môi trường tuỳ chỉnh sang bản sau, khoá nguyên tắc tên nghiệp vụ trung lập ở cả UI lẫn lưu trữ, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Người 3 (`hyy04`) phê duyệt `.sdd/features/per-app-settings/CONTEXT.md` v0.1.0 bằng `/sdd-review --feature=per-app-settings --artifact=context --status=APPROVED ...` để mở khoá chuyển sang `/sdd-spec --feature=per-app-settings` (bắt đầu bằng Clarification-First chốt các mốc định lượng & quy tắc đồng thời).
- Evidence: Chỉ đạo chốt `Q1`–`Q5` và 6 bổ sung ngày 2026-12-08; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0; `.sdd/features/{app-list,run-stop-app,delete-app}/SPEC.md` v1.0.0; `.sdd/features/embed-wine/{SPEC,PLAN}.md`; `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (`REQ-011`).
- Risks and assumptions: (1) Môi trường cô lập từng ứng dụng (`A5`) chưa có SDD nên bản dựng trung gian lưu đủ bộ tuỳ chọn hợp lệ kèm ghi chú minh bạch theo `Q5`; (2) Hoãn biến môi trường tuỳ chỉnh sang bản sau giúp cắt bề mặt injection `DYLD_*`/`PATH` ở bản đầu (nếu mở rộng sau ưu tiên allowlist); (3) Độ phân giải chuẩn, giới hạn chuỗi tham số, giới hạn dung lượng tệp, quy tắc ghi đè ngoài dự kiến và mốc phiên bản đọc nhất quán tại `Preparing` sẽ chốt ở Clarification-First của `/sdd-spec`.
- Alternatives considered: (1) Đưa biến môi trường tuỳ chỉnh kèm denylist ngay bản đầu — bị loại theo Q1 để giảm rủi ro injection và ưu tiên allowlist ở phiên bản sau; (2) Sao lưu tối đa 5 bản tệp hỏng như `D1` — thu gọn còn tối đa 2 bản theo Q4 để đơn giản và nhẹ ổ đĩa vì tệp cài đặt khôi phục về mặc định không làm mất danh sách ứng dụng.
- Required human decision: Người 3 (`hyy04`) kiểm tra lại `CONTEXT.md` v0.1.0 sau khi chốt `Q1`–`Q5` và ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet CONTEXT.md v0.1.0 (da chot Q1-Q5: hoan bien moi truong ban dau, ten trung lap ca UI lan JSON, tran 2 ban sao tep hong khong chan D2, doc nhat quan tai Preparing)
- Reviewer: hyy04
- Reviewed at: 2026-12-08T14:44:37+07:00
- Follow-up: Chay /sdd-spec --feature=per-app-settings
