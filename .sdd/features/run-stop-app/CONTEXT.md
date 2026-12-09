# CONTEXT — run-stop-app

# Version: 0.1.0 (DRAFT)
# Status: PENDING HUMAN REVIEW
# Feature: run-stop-app
# Owner: Người 3 (hyy04)
# Ngày tạo: 2026-12-05

---

## Intent Packet

- WHAT: Người dùng có thể bấm **Chạy** hoặc **Dừng** trực tiếp ngay trên từng mục ứng dụng trong danh sách ứng dụng đã cài của WinNest và quan sát rõ **trạng thái vận hành thời gian thực** của từng ứng dụng (`Idle`, `Preparing`, `Running`, `Stopping`, `Exited`, `LaunchFailed`, `StopFailed`). Mỗi mục ứng dụng trên danh sách D2 chạy tối đa **1 phiên đồng thời** (vẫn cho phép chạy nhiều ứng dụng khác nhau cùng lúc). Khi bấm Chạy, nếu vị trí ứng dụng trỏ thẳng tệp thực thi thì chạy trực tiếp; nếu là thư mục ứng dụng, D2 sử dụng tệp thực thi chính được D2 ghi nhớ riêng theo từng ứng dụng (không thay đổi cấu trúc dữ liệu danh sách ứng dụng đã khoá của D1/D5; nếu chưa ghi nhớ thì nhờ luồng quét và chọn tệp sẵn có để người dùng chọn một lần rồi ghi nhớ cho các lần sau, đồng thời sẵn sàng nhận từ siêu dữ liệu gói ứng dụng khi D3/D4 có mặt). Nút Chạy bị vô hiệu hoá kèm lý do rõ ràng khi mục không tồn tại/không truy cập được trên đĩa, đang bị D5 xoá hoặc khoá tác vụ nền quá hạn, hoặc môi trường chạy chưa sẵn sàng, và luôn kiểm tra lại toàn bộ điều kiện ngay trước khi khởi chạy. Trong trạng thái `Preparing`, không có nút hủy/dừng; nút Dừng chỉ bật khi ứng dụng đã ở trạng thái `Running`. Khi người dùng bấm Dừng, bắt buộc hiển thị hộp thoại xác nhận cảnh báo nguy cơ mất dữ liệu chưa lưu trước khi thực hiện **dừng êm** qua dịch vụ dừng tiến trình (A7); **dừng cưỡng bức** chỉ xuất hiện như bước dự phòng sau khi dừng êm thất bại hoặc ứng dụng không phản hồi quá thời hạn, chỉ khi dịch vụ dừng hỗ trợ và bắt buộc có hộp thoại xác nhận lần hai với cảnh báo rõ hơn. Trạng thái đang chạy được đồng bộ 1-1 với luồng xoá ứng dụng (D5) để chặn xoá đúng lúc.
- WHY: Người dùng cần thao tác mở, theo dõi và dừng từng ứng dụng Windows đã cài ngay tại danh sách trung tâm một cách trực quan, nhất quán và an toàn mà không cần chọn lại tệp thủ công mỗi lần hay dùng dòng lệnh, đồng thời giảm thiểu nguy cơ mất dữ liệu chưa lưu khi dừng và tránh xung đột trạng thái với thao tác xoá ứng dụng.
- Definition of Done:
  - Mỗi mục ứng dụng trên danh sách hiển thị nút thao tác Chạy / Dừng phù hợp cùng 7 trạng thái vòng đời tách biệt (`Idle`, `Preparing`, `Running`, `Stopping`, `Exited`, `LaunchFailed`, `StopFailed`), không gộp mã thoát khác 0 thành lỗi khởi chạy, và cho phép dẫn đường tới nhật ký phiên khi kết thúc nếu phiên có nhật ký.
  - Bấm Chạy thực thi đúng tệp thực thi chính (chạy trực tiếp nếu mục trỏ thẳng tệp thực thi, hoặc dùng tệp chính do D2 ghi nhớ riêng cho mục thư mục — mở luồng quét/chọn một lần nếu chưa ghi nhớ) mà không làm thay đổi cấu trúc dữ liệu danh sách ứng dụng đã khoá của D1/D5; tôn trọng thông báo truy cập tệp một lần, giới hạn tối đa 1 phiên đồng thời trên mỗi mục ứng dụng (nhiều ứng dụng khác nhau vẫn chạy song song) và chỉ theo dõi phiên thuộc lần mở WinNest hiện tại.
  - Nút Chạy bị vô hiệu hoá kèm lý do rõ ràng khi môi trường chạy chưa sẵn sàng, mục ở trạng thái `NotFoundOnDisk`/`Inaccessible`, hoặc đang bị D5 xoá/khoá tác vụ nền quá hạn, đồng thời kiểm tra lại toàn bộ điều kiện ngay trước khi khởi chạy; trạng thái đang chạy được đồng bộ 1-1 sang D5 để chặn xoá đúng lúc.
  - Không hiển thị nút hủy/dừng khi ứng dụng đang ở trạng thái `Preparing`; chỉ bật nút Dừng khi ứng dụng ở `Running`. Bấm Dừng luôn qua hộp thoại xác nhận cảnh báo mất dữ liệu chưa lưu trước khi gửi yêu cầu dừng êm tới dịch vụ dừng; chỉ khi dừng êm thất bại/quá hạn (`StopFailed`) và dịch vụ dừng hỗ trợ mới cho tuỳ chọn dừng cưỡng bức kèm hộp thoại xác nhận lần hai với cảnh báo rõ hơn.
  - Mọi nút bấm, trạng thái, hộp thoại và thông báo do WinNest hiển thị không chứa tên hay biểu tượng lớp tương thích, và không để lộ chi tiết kỹ thuật thô, stack trace, thông tin định danh cá nhân hay đường dẫn nhạy cảm.
- Boundaries (bao gồm — chỉ chức năng D2):
  - Gắn thao tác Chạy và Dừng trực tiếp cho từng mục trong danh sách ứng dụng đã cài với giới hạn tối đa 1 phiên chạy đồng thời cho mỗi mục ứng dụng (vẫn chạy nhiều ứng dụng khác nhau đồng thời).
  - Xác định và ghi nhớ tệp thực thi chính ở nơi lưu trữ riêng của D2 cho các mục dạng thư mục (không sửa đổi dữ liệu danh sách đã khoá của D1/D5; dùng lại luồng quét/chọn tệp một lần khi chưa ghi nhớ; sẵn sàng nhận từ siêu dữ liệu gói ứng dụng của D3/D4 sau này).
  - Hiển thị trạng thái vận hành thời gian thực cho từng mục (`Idle`, `Preparing`, `Running`, `Stopping`, `Exited`, `LaunchFailed`, `StopFailed`) và dẫn đường tới nhật ký phiên kết thúc nếu có.
  - Nối vào luồng khởi chạy ứng dụng sẵn có (môi trường chạy sẵn sàng, thông báo truy cập tệp một lần, không hủy khi `Preparing`, chỉ theo dõi phiên lần mở hiện tại, thoát WinNest không dừng ứng dụng) và giao tiếp với dịch vụ dừng tiến trình (A7) qua ranh giới trừu tượng (hộp thoại xác nhận dừng êm bắt buộc; dừng cưỡng bức chỉ là bước dự phòng sau `StopFailed` khi dịch vụ dừng hỗ trợ và có xác nhận lần hai).
  - Vô hiệu hoá nút Chạy kèm lý do khi mục không đủ điều kiện (`NotFoundOnDisk`, `Inaccessible`, đang bị D5 xoá/khoá nền, môi trường chạy chưa sẵn sàng), kiểm tra lại ngay trước khi khởi chạy, và đồng bộ 1-1 trạng thái đang chạy sang D5.
  - Tuân thủ tuyệt đối quy tắc không hiển thị tên/biểu tượng lớp tương thích và không lộ stack trace/PII/đường dẫn nhạy cảm trên toàn bộ giao diện WinNest thuộc phạm vi này.
- Exclusions (ngoài phạm vi — ghi rõ để tránh trôi scope):
  - **Cài đặt, kiểm tra toàn vẹn, tải, rollback môi trường chạy (`embed-wine`):** Không xây dựng lại lõi quản lý môi trường chạy hay cơ chế ghi nhật ký nền.
  - **Luồng chọn tệp / kéo thả quét thư mục và khởi chạy độc lập (`wine-run-exe` / A2):** Không viết lại bộ quét thư mục, danh sách gợi ý độc lập hay cơ chế tạo tiến trình ở tầng dưới.
  - **Dịch vụ dừng tiến trình, theo dõi và dọn tiến trình treo mức hệ điều hành (A7):** Không tự triển khai cơ chế dừng/dọn tiến trình ở mức hệ điều hành; D2 chỉ giao tiếp qua ranh giới trừu tượng với dịch vụ dừng A7.
  - **D1 (`app-list`) & D5 (`delete-app`):** Không viết lại màn hình hiển thị/sắp xếp/phục hồi danh sách hay sửa cấu trúc dữ liệu danh sách ứng dụng đã khoá của D1/D5; không viết lại luồng xoá dữ liệu đĩa của D5.
  - **D3 (kéo thả/nhập ứng dụng vào thư viện), D4 (tạo gói ứng dụng), D6 (cài đặt riêng từng ứng dụng), D7 (màn hình xem nhật ký đầy đủ và chẩn đoán lỗi — D2 chỉ dẫn đường tới nhật ký phiên kết thúc nếu có), D8 (biểu tượng Dock/Launchpad), D9 (mở ổ ảo trong Finder), C4 (đăng ký định dạng gói):** Hoàn toàn ngoài phạm vi D2.
  - **Chạy nhiều phiên đồng thời của cùng một mục ứng dụng trên dòng D2, hủy khi `Preparing`, khôi phục theo dõi phiên từ lần mở WinNest trước hoặc tự dừng ứng dụng khi thoát WinNest:** Ngoài phạm vi D2.
- Decision owner: Người 3 (`hyy04`) — Feature Owner, người quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `run-stop-app`.

---

## Bối cảnh kỹ thuật đã được duyệt & Architecture Profile

> Các mục dưới đây là quyết định/ràng buộc đã được duyệt trong repository hiện có, không phải giả định tự thêm của Context.

- **Architecture Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`). Baseline công nghệ: Swift 6 (`swift-tools-version: 6.0`) + SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 target SPM (`WinNestDomain`, `WinNestShared`, `WinNestUsecase`, `WinNestInterface`, `WinNestInfrastructure`, `WinNestApp`) + 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), lưu cục bộ JSON (`Codable`) ghi nguyên tử trong `Application Support`, không dùng database/ORM/third-party package; exact approved commands: `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Constitution & Governance:** `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED` — `ARCH-01`, `DATA-01`, `SEC-01`, `ENG-01`–`ENG-03`); `AGENTS.md` v2.1.0; `.sdd/shared_context.md` v2.0.0 (`Project Ownership: team`, `Agent Execution: direct`); `.sdd/constraints/{global,business,safety}.md`.
- **Feature liên quan đã khoá trong repo:**
  - **D1 (`app-list`):** `SPEC.md` v1.0.0 (`APPROVED & LOCKED`), `PLAN.md` v1.0.0 (`APPROVED`), `TASKS.md` v1.0.0 (`APPROVED`) — quản lý `AppEntry` (`id`, `name`, `version?`, `bundlePath`, `iconPath?`, `addedAt`), tệp `~/Library/Application Support/WinNest/library.json` và trạng thái đĩa `Available` | `NotFoundOnDisk` | `Inaccessible`. Theo Q1 đã chốt, D2 **không sửa schema `library.json` hay `AppEntry` đã khoá của D1/D5**, mà lưu ánh xạ tệp thực thi `.exe` chính theo `appId` ở nơi lưu trữ riêng của D2 (sẵn sàng nhận thêm từ siêu dữ liệu gói `.wapp` khi D3/D4 triển khai).
  - **D5 (`delete-app`):** `SPEC.md` v1.0.0 (`APPROVED & LOCKED`), `PLAN.md` v1.0.0 (`APPROVED`), `TASKS.md` v1.0.0 (`APPROVED`) — chặn xoá khi ứng dụng đang chạy (`REQ-009`) qua ranh giới `RunningAppStatusPort` (`InMemoryRunningAppRegistry`), khớp trực tiếp 1-1 với quy tắc tối đa 1 phiên/mục ứng dụng (Q2); đồng thời có trạng thái `Deleting` (`REQ-006`) và tập khoá nền quá hạn `pendingTimedOutTrashIds` (`REQ-014`).
  - **A2 (`wine-run-exe`):** `SPEC.md` v0.2.1 (`APPROVED & LOCKED`), `PLAN.md` v0.2.0 (`APPROVED`), `TASKS.md` v1.1.1 (`APPROVED`) — cung cấp luồng quét/chọn file `.exe` và khởi chạy (`RunSessionUseCase`, `FolderScanUseCase`, `LaunchUseCase`), tắt khởi chạy khi runtime chưa sẵn sàng (`REQ-003`), thông báo truy cập file một lần (`REQ-004`), vòng đời phiên (`đang chuẩn bị` → `đã khởi chạy` → `đã kết thúc` / `khởi chạy thất bại`; `REQ-005` không có nút hủy khi `đang chuẩn bị`; `REQ-006` mã thoát khác 0 không phải lỗi khởi chạy; `REQ-008` hỗ trợ chạy nhiều ứng dụng đồng thời; `REQ-009` thoát WinNest không dừng ứng dụng đang chạy; `REQ-010` chỉ theo dõi phiên trong lần mở WinNest hiện tại; `REQ-011` cấm hiển thị chữ "Wine"/logo trên giao diện WinNest trừ màn hình xem log).
  - **A7 (Dừng app, theo dõi tiến trình, dọn tiến trình treo — Người 1):** Chưa có artifact SDD trong repository → D2 chỉ định nghĩa ranh giới trừu tượng tiêu thụ năng lực dừng êm và (tuỳ chọn dự phòng) dừng cưỡng bức từ A7.
- **Repository evidence & unknown liên quan `run-stop-app`:**
  - Repository chưa khởi tạo `Package.swift` và `Sources/WinNest*` (chờ `embed-wine/T001` + Human duyệt lại `.sdd/architecture-profile.md` theo `ENG-03` RFC-002).
  - Đường dẫn/tệp cụ thể lưu ánh xạ tệp thực thi chính riêng của D2 trong `Application Support/WinNest/`, hợp đồng kỹ thuật với A2/A7/D5 và thứ tự phụ thuộc sau `embed-wine/T001` được giữ `DEFERRED` ở `Q6` đến `/sdd-plan`.

---

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Thao tác Chạy (Run Action) | Hành động người dùng khởi chạy tối đa một phiên đang hoạt động cho một ứng dụng Windows ngay từ dòng tương ứng trong danh sách ứng dụng đã cài. |
| Thao tác Dừng (Stop Action) | Hành động người dùng yêu cầu dừng phiên ứng dụng Windows đang ở trạng thái `Running`, bắt buộc qua hộp thoại xác nhận cảnh báo mất dữ liệu chưa lưu trước khi thực hiện dừng êm. |
| Dừng êm (Graceful Stop) | Yêu cầu ứng dụng Windows đóng bình thường qua dịch vụ dừng tiến trình để ứng dụng có cơ hội lưu trạng thái hoặc hỏi người dùng lưu công việc đang mở. |
| Dừng cưỡng bức (Force Stop) | Bước dự phòng buộc kết thúc ngay tiến trình ứng dụng — chỉ xuất hiện sau khi dừng êm thất bại hoặc quá thời hạn (`StopFailed`), chỉ khi dịch vụ dừng (A7) hỗ trợ và bắt buộc có hộp thoại xác nhận lần hai với cảnh báo rõ hơn về nguy cơ mất dữ liệu chưa lưu. |
| Phiên chạy ứng dụng (App Run Session) | Một lượt chạy cụ thể của một ứng dụng Windows được khởi tạo trong cửa sổ/phiên WinNest hiện tại, mang vòng đời trạng thái và nhật ký phiên riêng (nếu ghi được nhật ký). |
| Trạng thái vận hành (Run Lifecycle State) | Trạng thái thời gian thực hiển thị trên dòng ứng dụng (`Idle`, `Preparing`, `Running`, `Stopping`, `Exited`, `LaunchFailed`, `StopFailed`). |
| Tệp thực thi chính (Primary Executable) | Chương trình Windows chính được mở khi người dùng bấm Chạy trên một mục ứng dụng — là chính tệp mục trỏ tới hoặc tệp đã được D2 ghi nhớ riêng cho mục dạng thư mục. |
| Trạng thái khoá xoá (Delete Lock State) | Trạng thái một mục ứng dụng đang bị xoá (`Deleting`) hoặc đang bị khoá do tác vụ chuyển vào Thùng rác quá hạn chạy nền ở luồng xoá ứng dụng (D5). |
| Dịch vụ dừng tiến trình (Process Stop Service) | Năng lực dừng êm và (nếu hỗ trợ) dừng cưỡng bức mức hệ điều hành do phân hệ dừng ứng dụng (A7) cung cấp thông qua ranh giới trừu tượng mà D2 tiêu thụ. |

---

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- **App Run Control State (Trạng thái điều khiển trên mỗi mục ứng dụng):** Tham chiếu tới một mục ứng dụng trong danh sách (định danh duy nhất, tên hiển thị, trạng thái khả dụng trên đĩa `Available` | `NotFoundOnDisk` | `Inaccessible`, trạng thái khoá xoá từ D5), tệp thực thi chính đã ghi nhớ riêng của D2 (nếu mục là thư mục), trạng thái sẵn sàng của môi trường chạy, trạng thái vận hành hiện tại (tối đa 1 phiên đang hoạt động cho mỗi mục ứng dụng), kết quả phiên gần nhất (mã thoát hoặc không có mã thoát, đường tới nhật ký phiên nếu có), trạng thái hỗ trợ dừng cưỡng bức từ dịch vụ dừng và thông báo lỗi an toàn gần nhất (nếu có).
- **Run Lifecycle State (Vòng đời trạng thái — tách rõ từng bản chất):**
  - `Idle`: Sẵn sàng — không có phiên hoạt động nào thuộc phiên WinNest hiện tại; nút Chạy bật khi đủ điều kiện, nút Dừng không hiện/vô hiệu.
  - `Preparing`: Đang chuẩn bị — yêu cầu chạy đã được chấp nhận (sau khi kiểm tra lại điều kiện và thông báo truy cập tệp một lần nếu cần); **không có nút hủy/dừng**, nút Chạy trên chính mục đó bị khoá để không mở phiên thứ hai.
  - `Running`: Đang chạy — ứng dụng đã bắt đầu hoạt động trong phiên WinNest hiện tại; đồng bộ 1-1 sang D5 để chặn xoá, bật nút Dừng (có hộp thoại xác nhận dừng êm), nút Chạy trên chính mục đó bị khoá.
  - `Stopping`: Đang dừng — người dùng đã xác nhận dừng êm (hoặc dừng cưỡng bức dự phòng sau `StopFailed`) và hệ thống đang chờ kết quả từ dịch vụ dừng tiến trình; khoá thao tác Chạy/Dừng trùng lặp và giữ đồng bộ chặn xoá sang D5.
  - `Exited`: Đã kết thúc — phiên chạy đã dừng hoàn tất (tự đóng, kể cả tự thoát khi đang `Preparing` hoặc `Stopping`, hoặc kết thúc sau lệnh dừng), hiển thị kết quả trung tính kèm mã thoát (hoặc ghi nhận không có mã thoát) và đường tới nhật ký phiên nếu phiên có nhật ký; mã thoát khác 0 không bao giờ bị coi là `LaunchFailed`.
  - `LaunchFailed`: Khởi chạy thất bại — không khởi tạo được tiến trình ứng dụng; hiển thị thông báo sự cố và bước tiếp theo an toàn, không chứa tên/biểu tượng lớp tương thích.
  - `StopFailed`: Dừng thất bại / không phản hồi — dừng êm thất bại hoặc ứng dụng không phản hồi quá thời hạn theo kết quả dịch vụ dừng; tách biệt với `Running` và `Exited`, chỉ cung cấp tuỳ chọn dừng cưỡng bức khi dịch vụ dừng (A7) hỗ trợ và bắt buộc qua hộp thoại xác nhận lần hai.
- **Quy tắc nghiệp vụ cốt lõi:**
  - Tối đa 1 phiên đang hoạt động trên mỗi mục ứng dụng ở danh sách D2 (nhiều ứng dụng khác nhau vẫn chạy song song); chỉ theo dõi phiên bắt đầu trong phiên WinNest hiện tại; thoát WinNest không dừng ứng dụng đang chạy.
  - Không thay đổi cấu trúc dữ liệu danh sách ứng dụng đã khoá của D1/D5; D2 tự ghi nhớ tệp thực thi chính cho mục dạng thư mục ở nơi lưu trữ riêng.
  - Mục đang ở `Preparing`, `Running`, `Stopping` (và `StopFailed` khi tiến trình chưa kết thúc) phải phản ánh trạng thái đang chạy sang D5 để chặn xoá; ngược lại, khi mục ở `NotFoundOnDisk`, `Inaccessible`, đang bị D5 xoá/khoá nền hoặc môi trường chạy chưa sẵn sàng thì nút Chạy bị vô hiệu hoá kèm lý do và kiểm tra lại ngay trước khi khởi chạy.
  - Không bao giờ hiển thị tên hay biểu tượng lớp tương thích trên bất kỳ nút bấm, trạng thái, hộp thoại hay thông báo nào do WinNest kiểm soát (trừ nội dung nhật ký tại màn hình xem nhật ký); không để lộ stack trace, thông tin cá nhân hay đường dẫn tuyệt đối nhạy cảm.

---

## Stakeholder và decision maker

- **Người dùng cuối:** Muốn bấm Chạy để mở ngay ứng dụng Windows từ danh sách đã cài (không phải chọn lại tệp mỗi lần sau lần đầu), thấy rõ trạng thái vận hành thời gian thực, bấm Dừng an toàn có cảnh báo dữ liệu chưa lưu và có lối thoát dừng cưỡng bức dự phòng có kiểm soát nếu ứng dụng treo.
- **Người 3 (`hyy04`) — Feature Owner & Decision Maker (D2):** Chịu trách nhiệm phân tích, đặc tả, thiết kế, triển khai và quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `run-stop-app`, bảo đảm đồng bộ với D1 (`app-list`) và D5 (`delete-app`).

---

## Business, technical và time constraint

- **Đồng bộ hành vi với các feature đã khoá:** Kế thừa nghiêm ngặt quy tắc của `wine-run-exe` (`REQ-003` tắt khởi chạy khi môi trường chưa sẵn sàng, `REQ-004` thông báo truy cập tệp một lần, `REQ-005` không có nút hủy khi `Preparing`, `REQ-006` kết thúc trung tính, `REQ-008` chạy nhiều ứng dụng khác nhau đồng thời, `REQ-009` thoát WinNest không dừng ứng dụng đang chạy, `REQ-010` chỉ theo dõi phiên trong lần mở hiện tại, `REQ-011` cấm hiển thị chữ "Wine"/logo) và đồng bộ hai chiều 1-1 với D1 (`app-list`) cùng D5 (`delete-app`).
- **Ranh giới dịch vụ dừng (A7 chưa có SDD):** Vì phân hệ A7 chưa có artifact SDD trong repository, D2 chỉ giao tiếp qua ranh giới trừu tượng (dừng êm và tuỳ chọn dừng cưỡng bức dự phòng khi A7 hỗ trợ) và không tự cài đặt cơ chế quản lý tiến trình mức hệ điều hành của A7.
- **An toàn dữ liệu & kiến trúc (`CONSTITUTION.md` `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`):** Bảo vệ dữ liệu chưa lưu khi dừng ứng dụng; không sửa cấu trúc dữ liệu danh sách ứng dụng đã khoá của D1/D5; tách rõ 6 target SPM (giao diện không chạm trực tiếp tiến trình hay hệ thống tệp); thông báo lỗi an toàn không lộ PII/stack trace.
- **Chuyển sang bước Clarification-First của `/sdd-spec` (không nhồi vào Context):**
  - Ứng dụng tự thoát trong lúc đang ở trạng thái `Stopping` (chuyển sạch sang `Exited`, không báo `StopFailed`).
  - Giới hạn đa cửa sổ / nhiều phiên bản WinNest theo `wine-run-exe` `REQ-010`: D2 chỉ theo dõi phiên được khởi chạy trong cửa sổ/phiên WinNest hiện tại (cửa sổ khác hoặc D5 ở cửa sổ khác không thấy phiên đó — ghi nhận rõ là giới hạn đã biết trong `SPEC.md`).
  - Chính sách dọn bản ghi nhớ tệp chạy chính riêng của D2 khi D5 gỡ ứng dụng (xử lý qua hợp đồng mở rộng sau hoặc coi là bản ghi dư vô hại cho bản đầu).
  - Yêu cầu `SPEC.md` có **bảng chuyển trạng thái đầy đủ cho cả 7 trạng thái vòng đời** (`Idle`, `Preparing`, `Running`, `Stopping`, `Exited`, `LaunchFailed`, `StopFailed`), đồng thời chốt thời hạn chờ dừng êm trước `StopFailed`, chính sách giữ/xoá hiển thị `Exited`/`LaunchFailed`/`StopFailed`, race D2↔D5 khi bấm Chạy gần như đồng thời với Xoá, hành vi khi tệp thực thi chính đã ghi nhớ bị xoá/đổi trên đĩa và chống nhấn trùng lặp.

---

## Open questions và disposition

| # | Câu hỏi nghiệp vụ | Quyết định đã chốt / Hướng xử lý | Disposition | Decision owner |
| :--- | :--- | :--- | :--- | :--- |
| Q1 | **Cách D2 xác định tệp thực thi chính của một mục ứng dụng từ danh sách D1** | Nếu vị trí ứng dụng đã trỏ thẳng tệp thực thi thì chạy trực tiếp tệp đó; nếu là thư mục ứng dụng, D2 lưu ghi nhớ tệp thực thi chính theo từng ứng dụng ở nơi lưu trữ riêng của D2 (không thay đổi cấu trúc dữ liệu danh sách đã khoá của D1/D5). Nếu mục thư mục chưa có tệp chạy chính được ghi nhớ, D2 nhờ luồng quét và chọn tệp sẵn có để người dùng chọn một lần rồi ghi nhớ cho các lần sau (và sẵn sàng nhận từ siêu dữ liệu gói ứng dụng khi D3/D4 có mặt). | **RESOLVED** | Người 3 (`hyy04`) |
| Q2 | **Quy tắc số phiên chạy trên một dòng ứng dụng và phạm vi nút Dừng** | Tối đa **1 phiên chạy đồng thời cho mỗi mục ứng dụng** trên điều khiển của D2 (vẫn cho phép chạy nhiều ứng dụng khác nhau cùng lúc theo `wine-run-exe` `REQ-008`). Trạng thái chạy 1-1 này khớp trực tiếp với ranh giới kiểm tra ứng dụng đang chạy của D5 và giúp nút Chạy/Dừng rõ ràng. | **RESOLVED** | Người 3 (`hyy04`) |
| Q3 | **Chính sách xác nhận khi bấm Dừng (bảo vệ dữ liệu chưa lưu) và xử lý khi dừng êm thất bại / ứng dụng bị treo** | Khi người dùng bấm Dừng, bắt buộc hiển thị hộp thoại xác nhận trước khi thực hiện **dừng êm** (cảnh báo dữ liệu chưa lưu trong ứng dụng Windows có thể bị mất). Nếu dừng êm thất bại hoặc ứng dụng không phản hồi quá thời hạn (`StopFailed`), chỉ cung cấp tuỳ chọn **dừng cưỡng bức** khi dịch vụ dừng (A7) hỗ trợ và bắt buộc có **hộp thoại xác nhận lần hai** với cảnh báo rõ hơn. | **RESOLVED** | Người 3 (`hyy04`) |
| Q4 | **Hành vi nút Dừng khi ứng dụng đang ở trạng thái `Preparing` ("Đang chuẩn bị")** | Tuân thủ `wine-run-exe` `REQ-005`: **không có nút hủy/dừng trong lúc trạng thái `Preparing`** ("Đang chuẩn bị"); chỉ bật nút Dừng khi phiên đã chuyển sang `Running` ("Đang chạy"). | **RESOLVED** | Người 3 (`hyy04`) |
| Q5 | **Hành vi nút Chạy khi mục không đủ điều kiện khởi chạy** | Vô hiệu hoá nút Chạy kèm lý do rõ ràng khi mục ở trạng thái `NotFoundOnDisk`, `Inaccessible`, đang bị D5 xoá (`Deleting`) hoặc khoá tác vụ nền quá hạn, hoặc khi môi trường chạy chưa sẵn sàng (`wine-run-exe` `REQ-003`); luôn kiểm tra lại toàn bộ điều kiện ngay trước khi khởi chạy (chống lệch trạng thái TOCTOU). | **RESOLVED** | Người 3 (`hyy04`) |
| Q6 | **Chi tiết lưu trữ riêng của D2 và hợp đồng tích hợp kỹ thuật với A2 (`wine-run-exe`), A7 (dịch vụ dừng), D5 (`delete-app`) và D1 (`app-list`)** | Chốt đường dẫn/tệp lưu ánh xạ tệp chạy chính riêng của D2 trong `Application Support/WinNest/`, ranh giới kỹ thuật với A2/A7/D5 và thứ tự phụ thuộc sau `embed-wine/T001` khi lập `PLAN.md`. Không chặn viết `SPEC.md`. | **DEFERRED** — chốt ở `/sdd-plan` | Người 3 (`hyy04`) |

Không có câu hỏi material nào bị bỏ trống disposition hoặc do Agent tự giả định.

---

## Methodology Profile

- Depth: DETAILED
- Rationale: D2 (`run-stop-app`) điều phối vòng đời phiên chạy ứng dụng 7 trạng thái (`Idle`, `Preparing`, `Running`, `Stopping`, `Exited`, `LaunchFailed`, `StopFailed`), có tác động ngoài (khởi chạy ứng dụng có quyền đọc/ghi tệp thật và dừng ứng dụng có nguy cơ mất dữ liệu chưa lưu) và đồng bộ 1-1 với D5 (`delete-app`). Mức `DETAILED` nhất quán với `wine-run-exe` và `app-list`, đồng thời bắt buộc `SPEC.md` có bảng chuyển trạng thái đầy đủ cho cả 7 trạng thái, xử lý đầy đủ race condition D2↔D5, tự thoát khi `Stopping` và tiêu chí kiểm chứng chi tiết.
- Risk posture: elevated
- High-risk review route: `Human Final Review` bắt buộc qua `/sdd-review` cho mọi artifact, kiểm soát an toàn dữ liệu chưa lưu khi dừng êm/dừng cưỡng bức, kiểm chứng tương tác D2↔D5 và Human checkpoint trước mọi kiểm thử chạy/dừng ứng dụng thật trên macOS.
- Unresolved-decision owner: Người 3 (`hyy04`) cho toàn bộ `Q1`–`Q6` (hiện chỉ còn `Q6` `DEFERRED` đến `/sdd-plan`).

---

## Describe-back record

- WHAT understood: Xây dựng chức năng D2 (`run-stop-app`) gắn trực tiếp nút Chạy, nút Dừng và hiển thị trạng thái vận hành thời gian thực 7 trạng thái (`Idle`, `Preparing`, `Running`, `Stopping`, `Exited`, `LaunchFailed`, `StopFailed`) trên từng mục ứng dụng trong danh sách đã cài, với tối đa 1 phiên đang hoạt động cho mỗi mục ứng dụng (vẫn chạy nhiều ứng dụng khác nhau đồng thời). Với mục trỏ thẳng tệp thực thi thì chạy trực tiếp; với mục thư mục thì D2 ghi nhớ tệp thực thi chính ở nơi lưu trữ riêng (không sửa dữ liệu danh sách đã khoá của D1/D5; mở luồng quét/chọn một lần nếu chưa ghi nhớ; sẵn sàng nhận từ siêu dữ liệu gói ứng dụng của D3/D4). Nút Chạy vô hiệu kèm lý do khi mục không khả dụng trên đĩa, đang bị D5 xoá/khoá nền hoặc môi trường chạy chưa sẵn sàng, và kiểm tra lại ngay trước khi khởi chạy. Không có nút hủy/dừng khi `Preparing`; chỉ bật nút Dừng khi `Running` với hộp thoại xác nhận dừng êm bắt buộc, và dừng cưỡng bức chỉ là bước dự phòng sau `StopFailed` khi A7 hỗ trợ kèm hộp thoại xác nhận lần hai. Trạng thái đang chạy đồng bộ 1-1 sang D5; giao diện tuyệt đối không hiển thị tên/biểu tượng lớp tương thích hay stack trace/PII.
- WHY understood: Cho phép người dùng khởi chạy, theo dõi và dừng từng ứng dụng Windows ngay trên danh sách ứng dụng một cách thuận tiện, minh bạch và an toàn (bảo vệ dữ liệu chưa lưu khi dừng và tránh xung đột với thao tác xoá).
- Definition of Done understood: (1) Mỗi mục hiển thị nút Chạy/Dừng phù hợp và 7 trạng thái vòng đời tách bạch rõ ràng, kết thúc trung tính không gộp mã thoát khác 0 thành lỗi khởi chạy, có đường tới nhật ký phiên nếu có; (2) Chạy đúng tệp thực thi chính (trực tiếp hoặc từ bộ nhớ riêng của D2, quét/chọn 1 lần nếu chưa có) không sửa cấu trúc danh sách D1/D5, tối đa 1 phiên/mục, tôn trọng thông báo truy cập tệp một lần và chỉ theo dõi phiên lần mở hiện tại; (3) Nút Chạy vô hiệu kèm lý do và kiểm tra lại trước khởi chạy khi không đủ điều kiện, đồng bộ 1-1 sang D5; (4) Không hủy khi `Preparing`, bật Dừng khi `Running` kèm hộp thoại xác nhận dừng êm bắt buộc, dừng cưỡng bức dự phòng chỉ sau `StopFailed` khi A7 hỗ trợ và có xác nhận lần hai; (5) Toàn bộ giao diện không lộ tên/biểu tượng lớp tương thích, stack trace hay PII.
- Boundaries and exclusions understood: Chỉ làm D2 (nút Chạy/Dừng và 7 trạng thái trên dòng danh sách, ghi nhớ tệp chạy chính riêng của D2, đồng bộ 1-1 D2↔D5, nối luồng khởi chạy A2 và ranh giới dừng A7). Loại trừ hoàn toàn viết lại `embed-wine`, lõi quét/khởi chạy độc lập A2, lõi dừng/dọn tiến trình mức hệ điều hành A7, D1, D5 (và không sửa dữ liệu danh sách đã khoá D1/D5), D3, D4, D6, D7 (màn hình log đầy đủ), D8, D9, C4, nhiều phiên trên cùng 1 mục ở D2, hủy khi `Preparing`, theo dõi phiên cũ và tự dừng ứng dụng khi thoát WinNest.
- Assumptions and unknowns:
  - Không còn câu hỏi `BLOCKING` nào trước `/sdd-spec` (`Q1`–`Q5` đã `RESOLVED`).
  - `Q6` (`DEFERRED` đến `/sdd-plan`): đường dẫn/tệp lưu ánh xạ tệp chạy chính riêng của D2, chi tiết kết nối kỹ thuật A2/A7/D5/D1 và thứ tự phụ thuộc sau `embed-wine/T001`.
  - Các tình huống chuyển sang Clarification-First của `/sdd-spec`: ứng dụng tự thoát khi đang `Stopping` (chuyển sạch `Exited`), giới hạn đa cửa sổ/nhiều phiên bản WinNest theo `wine-run-exe` `REQ-010`, chính sách dọn bản ghi nhớ tệp chạy chính của D2 khi D5 gỡ ứng dụng, bảng chuyển trạng thái đầy đủ 7 trạng thái, timeout dừng êm, hành vi giữ/reset trạng thái kết thúc/lỗi, race D2↔D5 và chống nhấn trùng lặp.
- Material questions and disposition: `Q1`–`Q5` `RESOLVED`; `Q6` `DEFERRED` (chốt ở `/sdd-plan`).
- Consistency check: Đã đối chiếu toàn tệp với `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0, `app-list` SPEC v1.0.0, `delete-app` SPEC v1.0.0 và `wine-run-exe` SPEC v0.2.1 / PLAN v0.2.0. `Intent Packet`, `Domain glossary`, `Entity / trạng thái` và `Q1`–`Q5` hoàn toàn nhất quán với các quyết định đã chốt và giữ ở mức nghiệp vụ không lẫn tên tệp/thư mục/class/port/API (các chi tiết đã duyệt như `library.json`, `AppEntry`, `appId`, `RunningAppStatusPort`, `.exe`, `.wapp` chỉ nằm ở mục `Bối cảnh kỹ thuật đã được duyệt & Architecture Profile` và `Q6`). `Definition of Done` không chứa tiêu chí quy trình SDD. 7 trạng thái vòng đời tách bạch rõ bản chất.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/run-stop-app/CONTEXT.md` v0.1.0 (`DRAFT`, cập nhật chốt toàn bộ `Q1`–`Q5` thành `RESOLVED`, giữ `Q6` `DEFERRED`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Người 3 (`hyy04`) phê duyệt `.sdd/features/run-stop-app/CONTEXT.md` v0.1.0 bằng `/sdd-review --feature=run-stop-app --artifact=context --status=APPROVED ...` để mở khoá chuyển sang `/sdd-spec --feature=run-stop-app` (bắt đầu bằng bước Clarification-First cho các tình huống biên đã chuyển tiếp).
- Evidence: Chỉ đạo chốt `Q1`–`Q5` và bổ sung Clarification-First ngày 2026-12-05; `.sdd/features/app-list/SPEC.md` v1.0.0 (`APPROVED & LOCKED`); `.sdd/features/delete-app/SPEC.md` v1.0.0 (`APPROVED & LOCKED`); `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (`APPROVED & LOCKED`) & `PLAN.md` v0.2.0 (`APPROVED`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.1.0.
- Risks and assumptions: (1) A7 chưa có artifact SDD trong repo nên ranh giới dừng êm / dừng cưỡng bức dự phòng phải giữ trừu tượng và có thể cần cập nhật adapter khi A7 chốt thiết kế; (2) Theo `wine-run-exe` `REQ-010`, theo dõi phiên chỉ có hiệu lực trong cửa sổ/phiên WinNest hiện tại (giới hạn đa cửa sổ cần ghi rõ ở `SPEC.md`); (3) Bản ghi nhớ tệp chạy chính riêng của D2 bảo toàn schema `library.json` đã khoá của D1/D5 nhưng cần chốt cách xử lý bản ghi dư khi D5 gỡ ứng dụng trong Clarification-First của `/sdd-spec`.
- Alternatives considered: (1) Sửa trực tiếp schema `library.json`/`AppEntry` của D1 để lưu tệp chạy chính — bị loại ở Q1 để không phá vỡ artifact đã khoá của D1/D5; (2) Cho phép nhiều phiên trên cùng một mục ở danh sách D2 hoặc cho hủy khi `Preparing` — bị loại ở Q2 và Q4 để khớp 1-1 với D5 và tuân thủ `wine-run-exe` `REQ-005`.
- Required human decision: Người 3 (`hyy04`) kiểm tra lại `CONTEXT.md` v0.1.0 sau khi chốt `Q1`–`Q5` và ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet CONTEXT.md v0.1.0 cho run-stop-app (D2): Depth DETAILED, Risk posture elevated; Q1-Q5 da RESOLVED (khong sua schema D1/D5, toi da 1 phien/muc, xac nhan 2 lop dung em/cuong buc, khong huy khi Preparing, kiem lai TOCTOU); ghi nhan mang quy tac StopFailed luon coi la dang chay voi D5 cho toi khi co bang chung tien trinh da ket thuc vao Clarification-First cua SPEC
- Reviewer: hyy04
- Reviewed at: 2026-12-05T18:57:48+07:00
- Follow-up: /sdd-spec --feature=run-stop-app
