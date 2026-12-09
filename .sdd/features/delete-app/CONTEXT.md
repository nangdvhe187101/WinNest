# CONTEXT — delete-app

# Version: 0.1.0 (DRAFT)
# Status: PENDING HUMAN REVIEW
# Feature: delete-app
# Owner: Người 3 (hyy04)
# Ngày tạo: 2026-12-04

---

## Intent Packet

- WHAT: Người dùng có thể chọn xoá từng ứng dụng Windows khỏi danh sách ứng dụng đã cài trong WinNest. Trước khi thực hiện bất kỳ thay đổi nào, WinNest bắt buộc hiển thị hộp thoại xác nhận nêu tên ứng dụng, mức thao tác (chọn giữa "Chỉ gỡ khỏi danh sách" — mặc định an toàn — và "Xoá cả dữ liệu ứng dụng" khi ứng dụng đủ điều kiện trong vùng lưu trữ do WinNest quản lý), mô tả rõ phạm vi tác động (không tính dung lượng đệ quy gây treo hộp thoại và không lộ đường dẫn tuyệt đối chứa PII). Nếu người dùng huỷ hoặc đóng hộp thoại thì không có thay đổi nào xảy ra. Khi người dùng xác nhận, WinNest kiểm tra đầy đủ điều kiện an toàn, chuyển thư mục/gói riêng của ứng dụng trong vùng quản lý vào Thùng rác của hệ điều hành (nếu chọn xoá dữ liệu và không đi theo liên kết tượng trưng), rồi mới gỡ bản ghi khỏi danh sách bền vững; đồng thời xử lý an toàn mọi tình huống biên (ứng dụng đang chạy, ứng dụng ngoài vùng quản lý, mục `NotFoundOnDisk`/`Inaccessible`, không đưa được vào Thùng rác, lỗi quyền/I/O, hoặc dữ liệu danh sách đang bị chặn bảo vệ `DATA-01`).
- WHY: Người dùng cần gỡ bỏ các ứng dụng Windows không còn dùng để giữ danh sách gọn gàng và giải phóng dung lượng khi cần, đồng thời được bảo vệ tuyệt đối trước nguy cơ mất dữ liệu cá nhân, xoá nhầm dữ liệu ngoài vùng quản lý, xoá khi ứng dụng đang chạy hoặc làm hỏng danh sách ứng dụng.
- Definition of Done:
  - Người dùng khởi phát xoá cho đúng một ứng dụng luôn thấy hộp thoại xác nhận nêu rõ tên ứng dụng, mức thao tác ("Chỉ gỡ khỏi danh sách" mặc định an toàn; "Xoá cả dữ liệu ứng dụng" chỉ khả dụng khi nằm trong vùng quản lý và đủ điều kiện an toàn) và phạm vi bị ảnh hưởng mà không lộ đường dẫn tuyệt đối chứa PII hay tên/logo lớp tương thích.
  - Khi người dùng huỷ hoặc đóng hộp thoại xác nhận, cả danh sách ứng dụng lẫn dữ liệu trên đĩa đều giữ nguyên hoàn toàn không đổi.
  - Khi chọn "Chỉ gỡ khỏi danh sách", bản ghi được gỡ khỏi danh sách bền vững và toàn bộ dữ liệu trên đĩa được giữ nguyên; khi chọn "Xoá cả dữ liệu ứng dụng", WinNest kiểm tra an toàn trước, chuyển đúng thư mục/gói riêng của ứng dụng trong vùng quản lý vào Thùng rác (không xoá vĩnh viễn tự động, không đi theo symlink, không chạm môi trường dùng chung hay tài liệu cá nhân), rồi mới gỡ bản ghi khỏi danh sách.
  - Ứng dụng nằm ngoài vùng quản lý, ở trạng thái `NotFoundOnDisk` hoặc `Inaccessible` chỉ cho phép "Chỉ gỡ khỏi danh sách" kèm thông báo/cảnh báo tương ứng; ứng dụng đang chạy hoặc dữ liệu danh sách đang ở trạng thái chặn `DATA-01` sẽ bị chặn (`Blocked`) với 0 thay đổi trên đĩa và danh sách.
  - Khi đưa vào Thùng rác thất bại (không hỗ trợ Thùng rác, thiếu quyền, lỗi I/O), WinNest dừng xoá, giữ nguyên cả đĩa lẫn danh sách; nếu bước đĩa thành công nhưng ghi danh sách thất bại, WinNest chuyển sang trạng thái lỗi `Failed` thông báo rõ trạng thái thực tế của đĩa và danh sách (không báo thành công giả, không tạo rác mồ côi ẩn).
- Boundaries (bao gồm — chỉ chức năng D5):
  - Xoá từng ứng dụng riêng lẻ (một ứng dụng mỗi lượt) từ danh sách ứng dụng đã cài.
  - Hộp thoại xác nhận bắt buộc với 2 mức lựa chọn ("Chỉ gỡ khỏi danh sách" mặc định an toàn; "Xoá cả dữ liệu ứng dụng" chỉ khả dụng khi ứng dụng nằm trong vùng quản lý và ở trạng thái khả dụng), mô tả phạm vi tác động an toàn (tên ứng dụng, mức thao tác, đường dẫn tương đối đã ẩn username nếu cần; không tính dung lượng đệ quy), kèm hành động huỷ không gây tác dụng phụ.
  - Bảo vệ an toàn dữ liệu theo `DATA-01`: chỉ xoá thư mục/gói riêng của ứng dụng trong vùng quản lý bằng cách đưa vào Thùng rác hệ điều hành (không xoá vĩnh viễn tự động khi Thùng rác lỗi); tuyệt đối không xoá ngoài vùng quản lý, không đi theo symlink, không chạm môi trường dùng chung hay tài liệu cá nhân; áp dụng thứ tự an toàn (kiểm tra an toàn → đưa vào Thùng rác → gỡ bản ghi khỏi danh sách).
  - Chặn xoá (`Blocked`) khi ứng dụng đang chạy (qua ranh giới kiểm tra phiên chạy hiện tại) hoặc khi dữ liệu danh sách đang ở trạng thái chặn `DATA-01`; xử lý mục `NotFoundOnDisk` và `Inaccessible` theo hướng chỉ cho gỡ khỏi danh sách kèm thông báo/cảnh báo rõ ràng; xử lý `Failed` rõ ràng khi lỗi xảy ra giữa chừng.
  - Bổ sung thao tác gỡ bản ghi mới mà không làm thay đổi hành vi đọc/lưu đã khoá của D1; mọi giao diện, hộp thoại và thông báo không hiển thị tên/logo lớp tương thích và không lộ stack trace, PII hay đường dẫn tuyệt đối nhạy cảm.
- Exclusions (ngoài phạm vi — ghi rõ để tránh trôi scope):
  - **D1 (`app-list`):** Hiển thị danh sách, trạng thái rỗng, sắp xếp, đọc, phục hồi và lưu/cập nhật mục đã khoá.
  - **D2 (Chạy / dừng app):** Không xây dựng luồng khởi chạy, dừng hay quản lý tiến trình ứng dụng Windows.
  - **D3 (Kéo thả `.wapp` / thư mục):** Không xử lý kéo thả hay nhập gói ứng dụng.
  - **D4 (Màn hình tạo gói):** Không xây dựng luồng đóng gói `.wapp`.
  - **D6 (Cài đặt từng app) & D8 (Icon Dock / Launchpad):** Không quản lý cấu hình từng app hay shortcut (dữ liệu của D6 và D8 sẽ được dọn qua hợp đồng riêng khi các feature đó được triển khai).
  - **D7 (Xem log / chẩn đoán), D9 (Mở ổ `C:` trong Finder), C4 (Đăng ký đuôi `.wapp`):** Hoàn toàn ngoài phạm vi D5.
  - **Xoá hàng loạt nhiều ứng dụng cùng lúc & xoá vĩnh viễn tự động:** Hoãn/ngoài bản đầu D5; bản đầu chỉ xoá từng ứng dụng một và chỉ dùng cơ chế đưa vào Thùng rác.
  - **Xoá thành phần tương thích dùng chung hoặc môi trường dùng chung của WinNest (`embed-wine`):** Tuyệt đối ngoài phạm vi D5.
- Decision owner: Người 3 (`hyy04`) — Feature Owner, người quyết định trực tiếp cho feature `delete-app` (`Q1`–`Q7`).

---

## Bối cảnh kỹ thuật đã được duyệt & Architecture Profile

> Các mục dưới đây là quyết định/ràng buộc đã được duyệt trong repository hiện có, không phải giả định tự thêm của Context.

- **Architecture Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`).
- **Constitution:** `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`) — đặc biệt `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`, `ENG-02`, `ENG-03`.
- **Governance & Ownership:** `.sdd/shared_context.md` v2.0.0 (`Project Ownership: team`, `Agent Execution: direct`); `.sdd/constraints/{global,business,safety}.md`.
- **Feature liên quan đã khoá trong repo:**
  - `app-list` (D1): `SPEC.md` v1.0.0 (`APPROVED & LOCKED`), `PLAN.md` v1.0.0 (`APPROVED`), `TASKS.md` v1.0.0 (`APPROVED`) — quản lý `AppEntry`, 3 trạng thái khả dụng (`Available`, `NotFoundOnDisk`, `Inaccessible`), các trạng thái chặn `DATA-01` (`> 5 MiB`, `schemaVersion > 1`, lỗi đọc quyền/I/O, tệp hỏng chưa phục hồi) và tệp danh sách `~/Library/Application Support/WinNest/library.json`. D5 bổ sung thao tác gỡ bản ghi mới mà không thay đổi hành vi đọc/upsert đã khoá của D1; nếu cần mở rộng port/store chung sẽ ghi rõ ở `PLAN.md` (hoặc qua `/sdd-update` của `app-list` nếu chạm trực tiếp artifact D1).
  - `wine-run-exe`: `SPEC.md` v0.2.0 (`APPROVED & LOCKED`) — `REQ-011` cấm hiển thị chữ "Wine" hay logo Wine trên mọi màn hình, trạng thái, thông báo và hộp thoại WinNest (trừ màn hình xem log); `REQ-010` lưu ý chỉ theo dõi phiên chạy bắt đầu trong lần mở WinNest hiện tại.
  - `embed-wine`: `SPEC.md` v1.1.0 (`APPROVED & LOCKED`), `PLAN.md` v1.0.0 (`APPROVED`), `TASKS.md` v1.0.0 (`APPROVED`) — quản lý runtime dùng chung (`Runtimes/`) và môi trường/prefix mặc định dùng chung (`Prefixes/default/`), tuyệt đối không bị D5 xoá hay đi theo symlink (`z:` → `/`, thư mục home).
- **Baseline công nghệ đã duyệt:** Swift 6 (`swift-tools-version: 6.0`) + SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), 6 target SPM + 3 test target, lưu cục bộ file JSON (`Codable`) ghi nguyên tử trong `Application Support`, không dùng database/ORM/third-party package; exact approved commands: `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Repository evidence & unknown liên quan `delete-app`:**
  - Repository chưa có `Package.swift` và `Sources/WinNest*` (chờ `embed-wine/T001` và re-approval Architecture Profile theo `ENG-03` RFC-002).
  - Đường dẫn cụ thể của vùng lưu trữ do WinNest quản lý trong `Application Support/WinNest/` (cần đối chiếu để không trùng thư mục của `embed-wine` và gói `.wapp`) được giữ `DEFERRED` ở Q6 đến trước `/sdd-plan`.

---

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Yêu cầu xoá ứng dụng (Delete App Request) | Hành động người dùng chọn xoá đúng một mục ứng dụng từ danh sách ứng dụng đã cài. |
| Hộp thoại xác nhận xoá (Delete Confirmation) | Bước xác nhận bắt buộc trước mọi thay đổi, nêu tên ứng dụng, mức thao tác và mô tả phạm vi tác động an toàn (không tính dung lượng đệ quy, không lộ đường dẫn tuyệt đối chứa PII), kèm lựa chọn huỷ không gây tác dụng phụ. |
| Chỉ gỡ khỏi danh sách (Remove from List Only) | Mức xoá mặc định an toàn: chỉ gỡ bản ghi ứng dụng khỏi danh sách bền vững; toàn bộ tệp/thư mục trên đĩa được giữ nguyên. |
| Xoá cả dữ liệu ứng dụng (Delete App Data) | Mức xoá nâng cao (chỉ khả dụng khi ứng dụng nằm trong vùng quản lý và khả dụng): chuyển đúng thư mục/gói riêng của ứng dụng trong vùng quản lý vào Thùng rác của hệ điều hành (không đi theo symlink, không chạm môi trường dùng chung hay tài liệu cá nhân), sau đó gỡ bản ghi khỏi danh sách. |
| Dữ liệu thuộc riêng ứng dụng (App-Owned Data) | Duy nhất thư mục/gói riêng của ứng dụng nằm bên trong vùng lưu trữ do WinNest quản lý; tuyệt đối không bao gồm bất kỳ dữ liệu nào bên trong môi trường dùng chung của WinNest hay tài liệu cá nhân của người dùng. |
| Vùng lưu trữ do WinNest quản lý (Managed Storage Scope) | Không gian lưu trữ riêng do WinNest kiểm soát để chứa các gói/dữ liệu ứng dụng đã cài; mọi thư mục bên ngoài vùng này hoặc đích của symlink trỏ ra ngoài đều nằm ngoài phạm vi xoá đĩa. |
| Liên kết tượng trưng (Symlink) | Tệp liên kết trên hệ thống tệp trỏ tới tệp/thư mục khác; khi xoá phải không đi theo symlink để ngăn xoá nhầm dữ liệu ngoài vùng quản lý. |
| Ứng dụng đang chạy (Running App) | Ứng dụng Windows đang có phiên chạy hoạt động trong lần mở WinNest hiện tại theo nguồn kiểm tra phiên chạy (hỗ trợ phiên của `wine-run-exe` và D2 sau này). |
| Trạng thái chặn bảo vệ dữ liệu (`DATA-01` Guard State) | Trạng thái dữ liệu danh sách không được phép ghi đè hoặc sửa đổi (vượt giới hạn dung lượng, phiên bản định dạng mới hơn/không tương thích, lỗi đọc quyền/I/O, hoặc dữ liệu bị hỏng chưa phục hồi). |

---

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- **Delete Target (Đối tượng xoá):** Tham chiếu tới một mục ứng dụng trong danh sách (định danh duy nhất, tên hiển thị, vị trí trên đĩa, trạng thái khả dụng `Available` | `NotFoundOnDisk` | `Inaccessible`), phân loại vị trí (`Trong vùng quản lý` | `Ngoài vùng quản lý`) và trạng thái vận hành (`Đang chạy` | `Không chạy`).
- **Delete Mode (Mức xoá):**
  - `Chỉ gỡ khỏi danh sách` (mặc định an toàn; khả dụng cho mọi mục đủ điều kiện không bị chặn).
  - `Xoá cả dữ liệu ứng dụng` (chỉ khả dụng khi mục ở trạng thái `Available` và thuộc `Trong vùng quản lý`).
- **Delete Flow State (Vòng đời thao tác xoá — tách rõ `Blocked` và `Failed`):**
  - `Idle`: Chưa có yêu cầu xoá.
  - `Confirming`: Đang hiển thị hộp thoại xác nhận nêu tên ứng dụng, mức thao tác và phạm vi tác động (huỷ/đóng → trở về `Idle`, 0 thay đổi).
  - `Deleting`: Đang kiểm tra điều kiện an toàn và thực thi thao tác xoá (chặn thao tác trùng lặp trên cùng mục trong khi đang xử lý).
  - `Completed`: Xoá hoàn tất, dữ liệu đĩa (nếu chọn) đã vào Thùng rác và danh sách bền vững đã cập nhật nhất quán.
  - `Blocked`: Bị chặn **trước khi thực hiện bất kỳ thay đổi nào** (ứng dụng đang chạy theo Q4, dữ liệu danh sách ở trạng thái chặn `DATA-01`, mục không đủ điều kiện xoá đĩa, hoặc lỗi khi đưa vào Thùng rác khiến bước đĩa bị dừng) — **0 thay đổi trên đĩa và danh sách**.
  - `Failed`: Lỗi xảy ra **giữa chừng sau khi bước đĩa đã thay đổi** (ví dụ đã chuyển dữ liệu vào Thùng rác thành công nhưng ghi cập nhật danh sách thất bại) — hiển thị thông báo an toàn nêu rõ dữ liệu trên đĩa đã chuyển vào Thùng rác còn bản ghi danh sách chưa gỡ được để người dùng xử lý, không báo thành công giả và không để rác mồ côi ẩn.
- **Quy tắc nghiệp vụ cốt lõi (`DATA-01`):**
  - Mọi thao tác xoá đều bắt buộc qua hộp thoại xác nhận với mặc định an toàn là "Chỉ gỡ khỏi danh sách"; huỷ không tạo bất kỳ thay đổi nào.
  - Thứ tự bắt buộc khi xoá cả dữ liệu lẫn bản ghi: kiểm tra đầy đủ điều kiện an toàn trước → chuyển dữ liệu riêng của ứng dụng trong vùng quản lý vào Thùng rác trước → chỉ gỡ bản ghi khỏi danh sách sau khi bước đĩa thành công.
  - Tuyệt đối không xoá vĩnh viễn tự động nếu đưa vào Thùng rác thất bại; không xoá ngoài vùng quản lý; không đi theo symlink; không chạm môi trường dùng chung của WinNest hay tài liệu cá nhân của người dùng.
  - Dữ liệu danh sách đang ở trạng thái chặn `DATA-01` → chặn (`Blocked`), không ghi đè mất dữ liệu gốc.
  - Không hiển thị tên/logo lớp tương thích; không lộ stack trace, username/PII hay đường dẫn tuyệt đối nhạy cảm (`SEC-01`, `ENG-02`).

---

## Stakeholder và decision maker

- **Người dùng cuối:** Muốn xoá ứng dụng Windows không còn dùng một cách dễ hiểu, an toàn, có lựa chọn mặc định không làm mất dữ liệu, khôi phục được qua Thùng rác khi xoá đĩa và không bao giờ bị mất nhầm tệp cá nhân.
- **Người 3 (`hyy04`) — Feature Owner & Decision Maker (D5):** Chịu trách nhiệm phân tích, đặc tả, thiết kế, triển khai và quyết định trực tiếp toàn bộ `Q1`–`Q7` cho feature `delete-app`, bảo đảm nhất quán với D1 (`app-list`).

---

## Business, technical và time constraint

- **An toàn dữ liệu (`CONSTITUTION.md` v2.1.0 `DATA-01` & `.sdd/constraints/safety.md`):** Xoá dữ liệu là hành động có rủi ro phá huỷ; `SPEC.md` mức `FORMAL` phải định nghĩa đầy đủ state/transition, safety invariants (vùng quản lý, không đi theo symlink, thứ tự đĩa-trước-danh-sách, không xoá vĩnh viễn tự động, bảo vệ môi trường dùng chung) và adversarial review.
- **Ranh giới kiến trúc & hợp đồng D1 (`ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`):** Tách biệt 6 target SPM; giao diện không chạm trực tiếp filesystem/persistence; tuân thủ `wine-run-exe` `REQ-011` (không hiển thị chữ "Wine"/logo); D5 mở rộng thao tác gỡ bản ghi mà không sửa đổi hành vi đọc/upsert đã khoá của D1 (mọi mở rộng port/store chung được khai báo tường minh ở `PLAN.md`, hoặc qua `/sdd-update` của `app-list` nếu chạm trực tiếp artifact D1).
- **Giới hạn theo dõi phiên chạy (`wine-run-exe` `REQ-010`):** Trong lần mở WinNest hiện tại, hệ thống chỉ nhận biết các phiên chạy khởi tạo từ lần mở hiện tại (phiên cũ còn chạy từ lần mở trước ngoài phạm vi theo dõi của `wine-run-exe` `REQ-010`); sẽ ghi nhận rõ là giới hạn đã biết trong `SPEC.md`.
- **Chuyển sang bước Clarification-First của `/sdd-spec` (không nhồi vào Context):**
  - Trường hợp 2 bản ghi trong danh sách trỏ cùng một đường dẫn hoặc đường dẫn của ứng dụng này nằm lồng trong đường dẫn của ứng dụng khác (cấm xoá đĩa nếu làm ảnh hưởng ứng dụng khác).
  - Rủi ro "hồi sinh" bản ghi do chính sách `last-write-wins` khi 2 cửa sổ WinNest cùng mở (cần rà soát lại `EC-01`/`NFR-05` của D1 khi tích hợp D5, không chỉ D3/D4).
  - Trạng thái hiển thị của mục trong lúc `Deleting`, chống nhấn xoá trùng lặp, ngưỡng thời gian phản hồi, hành vi nếu mục đã bị xoá trước đó giữa lúc mở hộp thoại xác nhận, và hành vi nếu người dùng đóng WinNest giữa chừng lúc đang `Deleting`.
  - Dữ liệu của D6 (cài đặt từng app) và D8 (shortcut) sẽ được dọn qua hợp đồng riêng khi các feature đó được triển khai.

---

## Open questions và disposition

| # | Câu hỏi nghiệp vụ | Quyết định đã chốt / Hướng xử lý | Disposition | Decision owner |
| :--- | :--- | :--- | :--- | :--- |
| Q1 | **Phạm vi lựa chọn khi xoá ứng dụng** | Hộp thoại xác nhận cho người dùng chọn 2 mức: (A) **"Chỉ gỡ khỏi danh sách"** (giữ nguyên dữ liệu trên đĩa, **chọn mặc định an toàn**) và (B) **"Xoá cả dữ liệu ứng dụng"** (chỉ khả dụng khi ứng dụng nằm trong vùng quản lý và đáp ứng đủ điều kiện an toàn). Hộp thoại nêu tên ứng dụng, mức thao tác và chỉ dùng đường dẫn tương đối đã ẩn username nếu cần (không tính dung lượng đệ quy). | **RESOLVED** | Người 3 (`hyy04`) |
| Q2 | **Cơ chế khôi phục khi xoá dữ liệu đĩa (`DATA-01`)** | Chuyển dữ liệu đĩa vào **Thùng rác của hệ điều hành** để khôi phục được theo `DATA-01`. Nếu không thể đưa vào Thùng rác (ổ đĩa không hỗ trợ, thiếu quyền, lỗi I/O) → chọn (A): **dừng xoá**, giữ nguyên dữ liệu gốc và danh sách, báo lỗi an toàn (bản đầu không xoá vĩnh viễn tự động). | **RESOLVED** | Người 3 (`hyy04`) |
| Q3 | **Quy tắc với ứng dụng nằm ngoài vùng lưu trữ do WinNest quản lý** | Chọn (A): **cấm xoá dữ liệu đĩa** đối với ứng dụng nằm ngoài vùng quản lý; chỉ cho phép "Chỉ gỡ khỏi danh sách" kèm thông báo rõ rằng tệp trên đĩa sẽ được giữ nguyên. | **RESOLVED** | Người 3 (`hyy04`) |
| Q4 | **Hành vi khi ứng dụng đang chạy** | Chọn (A): **chặn xoá (`Blocked`)** khi ứng dụng đang chạy và yêu cầu người dùng đóng ứng dụng trước. Nguồn trạng thái đang chạy đi qua ranh giới kiểm tra trừu tượng hỗ trợ phiên chạy hiện tại của `wine-run-exe` và D2 sau này (lưu ý giới hạn `wine-run-exe` `REQ-010` chỉ theo dõi phiên trong lần mở WinNest hiện tại). | **RESOLVED** | Người 3 (`hyy04`) |
| Q5 | **Hành vi khi xoá mục ở trạng thái `NotFoundOnDisk` hoặc `Inaccessible`** | Với `NotFoundOnDisk`: chỉ cho phép "Chỉ gỡ khỏi danh sách" kèm thông báo dữ liệu trên đĩa không còn tồn tại. Với `Inaccessible`: chọn (B1) chỉ cho phép "Chỉ gỡ khỏi danh sách" kèm cảnh báo dữ liệu trên đĩa có thể vẫn còn và không bị xoá. | **RESOLVED** | Người 3 (`hyy04`) |
| Q7 | **Định nghĩa "dữ liệu thuộc riêng ứng dụng"** | "Xoá cả dữ liệu ứng dụng" **chỉ** áp dụng cho thư mục/gói riêng của ứng dụng nằm bên trong vùng lưu trữ do WinNest quản lý; tuyệt đối **không** xoá bất kỳ dữ liệu nào bên trong môi trường dùng chung của WinNest và **không** đụng tài liệu cá nhân của người dùng. | **RESOLVED** | Người 3 (`hyy04`) |
| Q6 | **Đường dẫn cụ thể của vùng lưu trữ do WinNest quản lý và thứ tự phụ thuộc tích hợp** | Chốt thư mục cụ thể trong `Application Support/WinNest/` khi lập `PLAN.md` (đối chiếu để không trùng thư mục của `embed-wine` và gói `.wapp`), phụ thuộc khung SPM từ `embed-wine/T001` và triển khai D1 (`app-list`). Không chặn viết `SPEC.md`. | **DEFERRED** — chốt trước `/sdd-plan` | Người 3 (`hyy04`) |

Không có câu hỏi material nào bị bỏ trống disposition hoặc do Agent tự giả định.

---

## Methodology Profile

- Depth: FORMAL
- Rationale: Theo `.claude/skills/_shared/ai-review-protocol.md` và `CONSTITUTION.md` `DATA-01`, D5 (`delete-app`) trực tiếp thực hiện hành động xoá dữ liệu trên hệ thống tệp và thay đổi core business state (danh sách ứng dụng). Mức `FORMAL` bắt buộc `SPEC.md` có mô hình trạng thái/chuyển trạng thái rõ ràng (`Idle`, `Confirming`, `Deleting`, `Completed`, `Blocked`, `Failed`), các bất biến an toàn xoá (safety invariants) và adversarial review kỹ lưỡng.
- Risk posture: high
- High-risk review route: `Human Final Review` bắt buộc qua `/sdd-review` theo quy trình chuẩn (kiểm soát an toàn dữ liệu `DATA-01`, `.sdd/constraints/safety.md` và Human checkpoint trước mọi kiểm thử xoá đĩa thật trên macOS), không gắn cứng tên cá nhân khác.
- Unresolved-decision owner: Người 3 (`hyy04`) cho toàn bộ `Q1`–`Q7` (hiện chỉ còn `Q6` `DEFERRED` đến trước `/sdd-plan`).

---

## Describe-back record

- WHAT understood: Xây dựng chức năng D5 (`delete-app`) cho phép người dùng xoá từng ứng dụng Windows khỏi danh sách ứng dụng đã cài với hộp thoại xác nhận bắt buộc (2 mức lựa chọn: "Chỉ gỡ khỏi danh sách" mặc định an toàn và "Xoá cả dữ liệu ứng dụng" chỉ khả dụng khi ứng dụng nằm trong vùng quản lý và ở trạng thái `Available`; mô tả phạm vi không lộ đường dẫn tuyệt đối chứa PII và không tính dung lượng đệ quy; huỷ thì không đổi gì). Khi xoá cả dữ liệu, hệ thống kiểm tra an toàn trước, chuyển duy nhất thư mục/gói riêng của ứng dụng trong vùng quản lý vào Thùng rác hệ điều hành (không xoá vĩnh viễn tự động, không đi theo symlink, không chạm môi trường dùng chung hay tài liệu cá nhân), rồi mới gỡ bản ghi khỏi danh sách bền vững; tách rõ trạng thái `Blocked` (0 thay đổi) và `Failed` (lỗi giữa chừng sau bước đĩa).
- WHY understood: Giúp người dùng gỡ bỏ ứng dụng không còn sử dụng một cách minh bạch, khôi phục được qua Thùng rác khi xoá đĩa, và bảo vệ tuyệt đối trước nguy cơ xoá nhầm tệp cá nhân, dữ liệu dùng chung hoặc làm hỏng danh sách ứng dụng.
- Definition of Done understood: (1) Hộp thoại xác nhận luôn hiện tên ứng dụng, mức thao tác mặc định an toàn và phạm vi tác động không lộ PII hay tên/logo lớp tương thích; (2) Huỷ/đóng hộp thoại không tạo thay đổi nào; (3) "Chỉ gỡ khỏi danh sách" giữ nguyên đĩa; "Xoá cả dữ liệu ứng dụng" áp dụng đúng thứ tự kiểm tra an toàn → đưa thư mục/gói riêng trong vùng quản lý vào Thùng rác → gỡ bản ghi; (4) Mục ngoài vùng quản lý, `NotFoundOnDisk` và `Inaccessible` chỉ cho gỡ khỏi danh sách kèm thông báo/cảnh báo rõ; mục đang chạy và trạng thái chặn `DATA-01` bị `Blocked` với 0 thay đổi; (5) Lỗi Thùng rác dừng xoá giữ nguyên cả đĩa lẫn danh sách; lỗi ghi danh sách sau bước đĩa báo `Failed` rõ trạng thái thực tế.
- Boundaries and exclusions understood: Chỉ làm D5 (xoá từng ứng dụng một, hộp thoại xác nhận 2 mức, bảo vệ an toàn xoá, thứ tự đĩa-trước-danh-sách, bổ sung thao tác gỡ bản ghi không đổi hành vi đã khoá của D1). Loại trừ hoàn toàn D1 (`app-list`), D2 (chạy/dừng), D3, D4, D6, D7, D8, D9, C4, xoá hàng loạt, xoá vĩnh viễn tự động và xoá thành phần/môi trường dùng chung của `embed-wine`. Các edge case chi tiết (2 bản ghi trùng/lồng đường dẫn, rủi ro hồi sinh bản ghi `last-write-wins` khi mở 2 cửa sổ, hiển thị khi `Deleting` và đóng WinNest giữa chừng, hợp đồng dọn D6/D8 tương lai) chuyển sang Clarification-First của `/sdd-spec`.
- Assumptions and unknowns:
  - Không có câu hỏi `BLOCKING` nào còn mở trước `/sdd-spec`.
  - Giới hạn đã biết từ `wine-run-exe` `REQ-010`: kiểm tra ứng dụng đang chạy chỉ nhận biết phiên chạy bắt đầu trong lần mở WinNest hiện tại → cần ghi rõ trong `SPEC.md`.
  - Q6 (`DEFERRED` đến trước `/sdd-plan`): Đường dẫn cụ thể vùng quản lý trong `Application Support/WinNest/` (đối chiếu để không trùng `embed-wine` và `.wapp`) và phụ thuộc `embed-wine/T001` + D1 (`app-list`).
  - Các edge case/NFR chi tiết (trùng/lồng đường dẫn, `last-write-wins` 2 cửa sổ, trạng thái `Deleting`/đóng app giữa chừng, chống nhấn trùng, ngưỡng phản hồi) sẽ chốt tại Clarification-First của `/sdd-spec`.
- Material questions and disposition: `Q1`–`Q5` và `Q7` `RESOLVED`; `Q6` `DEFERRED` (đến trước `/sdd-plan`).
- Consistency check: Đã đối chiếu toàn tệp với `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0, `app-list` SPEC v1.0.0, `wine-run-exe` SPEC v0.2.0 (`REQ-010`, `REQ-011`) và `embed-wine` SPEC v1.1.0. `Intent Packet`, `Domain glossary`, `Entity / trạng thái` và `Q1`–`Q5`, `Q7` không chứa tên tệp, thư mục hay thuật ngữ thiết kế cụ thể (các chi tiết đã duyệt như `library.json`, `Application Support`, `Prefixes/default/`, `Runtimes/`, `port/store` chỉ nằm ở `Bối cảnh kỹ thuật đã được duyệt & Architecture Profile`, ràng buộc hợp đồng D1 và `Q6`). `Definition of Done` không chứa tiêu chí quy trình SDD. `Boundaries` nhất quán hoàn toàn với `Q1`–`Q5`, `Q7`. `Delete Flow State` đã tách rõ `Blocked` và `Failed`. `Methodology Profile` giữ mức `FORMAL` / `high` trung thực theo `DATA-01`.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/delete-app/CONTEXT.md` v0.1.0 (`DRAFT` — cập nhật chốt toàn bộ `Q1`–`Q5`, `Q7`, giữ `Q6` `DEFERRED` và `Human Final Review: PENDING`, `Depth: FORMAL`, `Risk posture: high`)
- Recommendation: Phê duyệt `.sdd/features/delete-app/CONTEXT.md` v0.1.0 (chính thức xác nhận `Depth: FORMAL`, `Risk posture: high`, `Q1`–`Q5` & `Q7` `RESOLVED`, `Q6` `DEFERRED` đến trước `/sdd-plan`) để mở khóa chuyển sang `/sdd-spec --feature=delete-app`.
- Evidence: Chỉ đạo cập nhật bản nháp `/sdd-context --feature=delete-app` ngày 2026-12-04; `.sdd/features/app-list/SPEC.md` v1.0.0 (`APPROVED & LOCKED`); `.sdd/features/wine-run-exe/SPEC.md` v0.2.0 (`APPROVED & LOCKED`, `REQ-010`, `REQ-011`); `.sdd/features/embed-wine/SPEC.md` v1.1.0 (`APPROVED & LOCKED`); `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0 (`DATA-01`, `ARCH-01`, `SEC-01`, `ENG-02`).
- Risks and assumptions: (1) Theo `wine-run-exe` `REQ-010`, nguồn kiểm tra trạng thái đang chạy chỉ nhận biết phiên từ lần mở WinNest hiện tại (cần nêu rõ giới hạn này ở `SPEC.md`); (2) Rủi ro trùng/lồng đường dẫn giữa 2 bản ghi và rủi ro "hồi sinh" bản ghi do `last-write-wins` khi mở 2 cửa sổ WinNest phải được chốt kỹ ở Clarification-First của `/sdd-spec`; (3) Triển khai code phụ thuộc `embed-wine/T001` và D1 (`app-list`), đồng thời mọi mở rộng port/store chung với D1 phải ghi rõ ở `PLAN.md` (hoặc `/sdd-update` nếu chạm artifact D1).
- Alternatives considered: (1) Gộp `Blocked` và `Failed` thành một trạng thái — bị loại vì che mờ ranh giới giữa "0 thay đổi" và "lỗi nửa chừng sau bước đĩa" (`DATA-01`); (2) Xoá bản ghi danh sách trước rồi mới xoá đĩa — bị loại vì nếu bước đĩa thất bại sẽ để lại thư mục rác mồ côi ẩn mà người dùng không thấy trong danh sách; (3) Cho phép xoá vĩnh viễn tự động khi không đưa được vào Thùng rác — bị loại để bảo vệ khả năng khôi phục theo `DATA-01`.
- Required human decision: Người 3 (`hyy04`) xem xét và ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/delete-app/CONTEXT.md` v0.1.0 qua `/sdd-review` để mở khoá sang `/sdd-spec --feature=delete-app`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet CONTEXT.md v0.1.0 cho delete-app (D5): Depth FORMAL, Risk posture high; chot Q1-Q5 va Q7 (RESOLVED), giu Q6 DEFERRED den truoc PLAN; da tach Blocked/Failed, chot nguyen tac thu tu dia-truoc-danh-sach (DATA-01) va thong nhat hyy04 la Decision owner
- Reviewer: hyy04
- Reviewed at: 2026-12-04T23:54:04+07:00
- Follow-up: /sdd-spec --feature=delete-app
