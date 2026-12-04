# CONTEXT — app-list

# Version: 0.1.0 (DRAFT)
# Status: PENDING HUMAN REVIEW
# Feature: app-list
# Owner: Người 3 (hyy04)
# Ngày tạo: 2026-12-04

---

## Intent Packet

- WHAT: Khi người dùng mở WinNest, họ thấy ngay danh sách các ứng dụng Windows đã cài dưới dạng danh sách (List) sắp xếp cố định theo tên (A → Z), mỗi mục hiển thị biểu tượng (hoặc ảnh mặc định khi thiếu/không đọc được biểu tượng), tên, phiên bản (nếu có) và trạng thái khả dụng. Khi chưa có ứng dụng nào, WinNest hiển thị trạng thái rỗng rõ ràng. Danh sách ứng dụng được đọc và lưu bền vững giữa các lần đóng/mở WinNest. Tại thời điểm mở WinNest, hệ thống kiểm tra vị trí trên đĩa của từng mục và xử lý an toàn mọi tình huống biên: chưa có dữ liệu danh sách ở lần mở đầu, dữ liệu danh sách bị hỏng thực sự, dữ liệu danh sách có phiên bản định dạng mới hơn/không tương thích, mục không còn tồn tại trên đĩa, hoặc mục không thể truy cập.
- WHY: Người dùng cần một điểm vào trực quan, đáng tin cậy để biết mình đang có những ứng dụng Windows nào trong WinNest mà không phải tự tìm thư mục cài đặt hay tệp gói trên ổ đĩa, đồng thời không bị gián đoạn hay mất dữ liệu danh sách khi xảy ra sự cố tệp lưu trữ hoặc thay đổi trên đĩa.
- Definition of Done:
  - Mở WinNest khi chưa có ứng dụng nào (bao gồm lần mở đầu chưa có dữ liệu danh sách) hiển thị trạng thái rỗng rõ ràng, không báo lỗi.
  - Mở WinNest khi đã có ứng dụng trong danh sách hiển thị đầy đủ dạng danh sách (List) sắp xếp cố định theo tên (A → Z), với biểu tượng (tự dùng ảnh mặc định nếu thiếu/hỏng biểu tượng), tên, phiên bản (nếu có) và trạng thái khả dụng của từng mục.
  - Đóng và mở lại WinNest giữ nguyên danh sách ứng dụng đã lưu bền vững giữa các phiên làm việc (kiểm chứng độc lập bằng dữ liệu mẫu và kiểm thử tự động).
  - Khi dữ liệu danh sách bị hỏng thực sự, WinNest không sập, bảo toàn nguyên trạng dữ liệu gốc (không ghi đè im lặng), hiển thị cảnh báo rõ ràng/an toàn và đưa giao diện về trạng thái rỗng.
  - Khi dữ liệu danh sách có phiên bản định dạng mới hơn/không tương thích, WinNest không coi là dữ liệu hỏng, không tự sao lưu rồi đặt lại về rỗng, giữ nguyên dữ liệu gốc và thông báo rõ để người dùng cập nhật WinNest.
  - Khi mở WinNest gặp ứng dụng không còn tồn tại trên đĩa hoặc không thể truy cập, WinNest không sập, giữ nguyên bản ghi (không tự xóa), vẫn hiển thị bình thường các ứng dụng hợp lệ khác và hiển thị cảnh báo phân biệt rõ hai trạng thái đó.
- Boundaries (bao gồm — chỉ chức năng D1):
  - Hiển thị danh sách ứng dụng Windows đã cài dạng danh sách (List), sắp xếp cố định theo tên (A → Z), với thông tin mỗi mục gồm: biểu tượng (hoặc ảnh mặc định), tên, phiên bản (nếu có) và trạng thái khả dụng.
  - Hiển thị trạng thái rỗng khi chưa có ứng dụng nào.
  - Đọc và lưu bền vững danh sách ứng dụng giữa các lần đóng/mở WinNest, phục vụ kiểm chứng độc lập bằng dữ liệu mẫu/kiểm thử tự động và làm nền tảng lưu trữ nhất quán cho các chức năng thêm ứng dụng sau này (không tạo nút thêm ứng dụng tạm trên giao diện người dùng).
  - Kiểm tra tình trạng tồn tại và khả năng truy cập trên đĩa của từng mục tại thời điểm mở WinNest (chỉ kiểm tra lúc mở, không theo dõi thay đổi thư mục nền liên tục).
  - Xử lý an toàn các tình huống biên: chưa có dữ liệu danh sách ở lần mở đầu, dữ liệu danh sách bị hỏng thực sự, dữ liệu danh sách có phiên bản định dạng không tương thích, biểu tượng thiếu/hỏng, mục không còn tồn tại trên đĩa, và mục không thể truy cập.
- Exclusions (ngoài phạm vi — ghi rõ để tránh trôi scope):
  - **D5 (Xoá app):** Tách thành feature riêng làm sau; D1 không gỡ cài đặt hay xóa bản ghi/tệp/bottle của ứng dụng.
  - **D2 (Chạy / dừng app):** Không khởi chạy hoặc dừng tiến trình ứng dụng Windows.
  - **D3 (Kéo thả `.wapp` / thư mục):** Không xử lý luồng kéo thả hoặc nhập gói từ giao diện người dùng.
  - **D4 (Màn hình tạo gói):** Không xây dựng luồng đóng gói ứng dụng thành `.wapp`.
  - **D6 (Cài đặt từng app):** Không có màn hình cấu hình riêng cho từng ứng dụng.
  - **D7 (Xem log / chẩn đoán):** Không hiển thị log chạy app hay công cụ chẩn đoán.
  - **D8 (Icon Dock / Launchpad):** Không tạo shortcut hay biểu tượng ngoài macOS Dock/Launchpad.
  - **D9 (Mở ổ `C:` trong Finder):** Không mở thư mục ổ đĩa ảo của app trong Finder.
  - **C4 (Đăng ký đuôi `.wapp`):** Không đăng ký file association `.wapp` với hệ điều hành.
  - **Dạng lưới (Grid), tìm kiếm và tùy chọn sắp xếp khác:** Hoãn sang giai đoạn sau; bản đầu D1 chỉ hiển thị List sắp xếp cố định A → Z.
  - **Theo dõi thay đổi thư mục nền liên tục:** D1 chỉ kiểm tra đĩa khi mở WinNest.
  - **Nút thêm ứng dụng tạm trên UI:** Không tạo giao diện nhập giả thay cho D3/D4.
- Decision owner: Người 3 (`hyy04`) phụ trách feature `app-list`; riêng đồng bộ hợp đồng dùng chung liên quan siêu dữ liệu gói của Người 2 (Q1) và bố cục chung của repository (Q6) cần đồng thuận thêm với Người 2 và Tech Lead (`@nangdvhe187101`) theo `Project Ownership: team`.

---

## Bối cảnh kỹ thuật đã được duyệt & Architecture Profile

> Các mục dưới đây là quyết định/ràng buộc đã được duyệt trong governance hiện có, không phải giả định tự thêm của Context.

- **Architecture Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, Reviewer: `nang`, 2026-12-04T04:10:57+07:00).
- **Constitution:** `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`).
- **Governance & Ownership:** `.sdd/shared_context.md` v2.0.0 (`Project Ownership: team`, `Agent Execution: direct`); `.sdd/constraints/{global,business,safety}.md`.
- **Baseline đã duyệt:**
  - Ngôn ngữ & UI: Swift 6 (`swift-tools-version: 6.0`) + SwiftUI, nền tảng macOS Apple Silicon (`arm64`), deployment target macOS 26.0 cho bản đầu (Mac Intel deferred).
  - Kiến trúc: Clean Architecture / Hexagonal (`ARCH-01`) với 6 SPM target (`WinNestDomain`, `WinNestShared`, `WinNestUsecase`, `WinNestInterface`, `WinNestInfrastructure`, `WinNestApp`); `WinNestInterface` không được truy cập trực tiếp filesystem hay persistence, mọi thao tác đi qua port ở `WinNestUsecase`.
  - Lưu trữ cục bộ đã duyệt: File JSON (`Codable`) trong thư mục `Application Support` với cơ chế ghi an toàn/nguyên tử (không làm hỏng dữ liệu khi app thoát đột ngột, tuân thủ `DATA-01`). Theo phạm vi D1, tệp danh sách ứng dụng dự kiến là `library.json` trong `Application Support` (tách biệt với `state.json` của `embed-wine`).
  - Không dùng database, ORM, HTTP server, cache, message broker và không thêm third-party package.
- **Repository evidence & unknown liên quan feature `app-list`:**
  - Repository chưa có `Package.swift` và cây thư mục `Sources/WinNest*` (đang chờ `embed-wine` T001 khởi tạo theo ngoại lệ `ENG-03` RFC-002 và duyệt lại Architecture Profile). Các thư mục `src/` và `tests/` là placeholder TypeScript cũ từ template, không phải evidence binding.
  - `.sdd/shared_context.md` hiện chưa có frozen shared-contract nào; repository chưa có artifact đặc tả `.wapp` / `manifest.json` của Người 2, nên bộ thông tin tối thiểu cho D1 được chốt theo diện `APPROVED ASSUMPTION` (xem Q1) và sẽ đồng bộ sang `.sdd/shared_context.md` qua `/sdd-sync` sau khi có đồng thuận của Người 2 và Tech Lead.

---

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Ứng dụng Windows đã cài (Installed App / App Entry) | Một mục ứng dụng Windows đã được ghi nhận trong danh sách của WinNest để hiển thị cho người dùng (gồm định danh duy nhất, tên hiển thị, phiên bản tùy chọn, vị trí ứng dụng trên đĩa, biểu tượng tùy chọn và thời điểm thêm theo UTC). |
| Danh sách ứng dụng / Thư viện ứng dụng (App Library) | Tập hợp bền vững các mục ứng dụng Windows đã cài được WinNest đọc và lưu cục bộ giữa các lần đóng/mở ứng dụng. |
| Trạng thái rỗng (Empty State) | Trạng thái hiển thị hợp lệ khi chưa có ứng dụng nào trong danh sách (bao gồm lần mở đầu chưa có dữ liệu danh sách, hoặc sau khi phục hồi an toàn từ dữ liệu bị hỏng thực sự). |
| Ảnh mặc định (Default / Fallback Icon) | Biểu tượng dự phòng hiển thị thay thế khi mục ứng dụng không có biểu tượng, biểu tượng bị thiếu hoặc không đọc được. |
| Gói ứng dụng WinNest (`.wapp`) & siêu dữ liệu gói | Định dạng gói ứng dụng Windows và tập siêu dữ liệu mô tả ứng dụng do Người 2 phụ trách; nguồn cần đồng bộ bộ thông tin tối thiểu với Danh sách ứng dụng. |
| Mục không còn tồn tại trên đĩa (Not Found on Disk) | Bản ghi ứng dụng vẫn có trong danh sách lưu trữ nhưng tệp/thư mục ứng dụng tương ứng đã bị xóa hoặc di chuyển khỏi vị trí đã ghi nhận. |
| Mục không thể truy cập (Inaccessible) | Bản ghi ứng dụng vẫn có trong danh sách lưu trữ nhưng WinNest không thể đọc hoặc kiểm tra vị trí trên đĩa do thiếu quyền truy cập của hệ điều hành hoặc ổ đĩa rời chưa được gắn. |
| Dữ liệu danh sách bị hỏng (Corrupted App List) | Dữ liệu lưu danh sách tồn tại nhưng bị lỗi cú pháp/cấu trúc (ví dụ bị cắt cụt, sai định dạng, thiếu trường bắt buộc) nên không thể đọc hoặc phân tích hợp lệ. Không bao gồm trường hợp phiên bản định dạng mới hơn/không tương thích. |
| Dữ liệu danh sách không tương thích phiên bản (Incompatible Format Version) | Dữ liệu lưu danh sách có cấu trúc hợp lệ nhưng thuộc phiên bản định dạng mới hơn hoặc không được phiên bản WinNest hiện tại hỗ trợ. |

---

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- **App Entry (Mục ứng dụng):**
  - Thông tin lưu trữ tối thiểu: định danh duy nhất, tên hiển thị, phiên bản (tùy chọn), vị trí ứng dụng trên đĩa, biểu tượng (tùy chọn), thời điểm thêm (UTC). Thông tin hiển thị tối thiểu (tên, phiên bản) được lưu sẵn trong danh sách để vẫn biết tên ứng dụng khi gói trên đĩa không truy cập được hoặc không còn tồn tại.
  - Trạng thái khả dụng (kiểm tra khi mở WinNest, gồm 3 trạng thái tách biệt):
    - `Khả dụng (Available)`: ứng dụng tồn tại và truy cập được tại vị trí đã ghi nhận.
    - `Không còn tồn tại trên đĩa (Not Found on Disk)`: ứng dụng đã bị xóa hoặc di chuyển khỏi vị trí đã ghi nhận.
    - `Không thể truy cập (Inaccessible)`: không đọc/kiểm tra được do thiếu quyền truy cập hệ điều hành hoặc ổ đĩa rời chưa được gắn.
- **App Library View State (Trạng thái hiển thị danh sách):**
  - `Rỗng (Empty)`: chưa có ứng dụng nào (kể cả lần mở đầu chưa có dữ liệu danh sách).
  - `Có dữ liệu (Populated)`: có từ một mục ứng dụng trở lên, hiển thị dạng danh sách (List) sắp xếp cố định theo tên (A → Z); mỗi mục mang độc lập một trong ba trạng thái khả dụng ở trên.
  - `Dữ liệu bị hỏng / Đã phục hồi an toàn (Corrupted / Recovered)`: dữ liệu danh sách bị hỏng thực sự — bảo toàn nguyên trạng dữ liệu gốc (không ghi đè im lặng), hiển thị cảnh báo an toàn/rõ ràng và đưa giao diện về trạng thái rỗng.
  - `Phiên bản không tương thích (Incompatible Format Version)`: dữ liệu danh sách thuộc phiên bản định dạng mới hơn/không tương thích — giữ nguyên dữ liệu gốc, không tự sao lưu rồi đặt lại về rỗng, và thông báo người dùng cần cập nhật WinNest.
- **Quy tắc nghiệp vụ cốt lõi:**
  - Chưa có dữ liệu danh sách ở lần mở đầu là trạng thái rỗng hợp lệ, không báo lỗi.
  - Biểu tượng bị thiếu hoặc không đọc được chỉ khiến mục ứng dụng đó dùng ảnh mặc định, không làm lỗi cả danh sách.
  - Việc kiểm tra sự tồn tại và khả năng truy cập trên đĩa chỉ thực hiện khi mở WinNest (không theo dõi thay đổi thư mục nền liên tục trong D1).
  - Mục `Không còn tồn tại trên đĩa` và mục `Không thể truy cập` phải được phân biệt rõ ràng; cả hai đều giữ nguyên bản ghi, không tự xóa và không cản trở việc hiển thị các ứng dụng hợp lệ khác.
  - Dữ liệu danh sách có phiên bản định dạng mới hơn/không tương thích phải được tách khỏi trường hợp dữ liệu bị hỏng: giữ nguyên dữ liệu gốc (`DATA-01`) và hướng dẫn người dùng cập nhật WinNest.
  - Việc ghi/cập nhật dữ liệu danh sách phải an toàn khi app thoát đột ngột và không âm thầm tiêu hủy dữ liệu gốc (`DATA-01`).
  - Thông báo lỗi và cảnh báo người dùng không được lộ stack trace, thông tin nhạy cảm/PII hay chi tiết nội bộ hệ thống (`SEC-01`, `ENG-02`).

---

## Stakeholder và decision maker

- **Người dùng cuối:** Người dùng macOS mở WinNest muốn thấy ngay danh sách ứng dụng Windows đã cài, hiểu rõ khi chưa có app nào hoặc khi gặp sự cố dữ liệu danh sách / thiếu tệp / thiếu quyền truy cập trên đĩa.
- **Người 3 (`hyy04`) — Feature Owner (D1):** Phụ trách phân tích, thiết kế, triển khai `app-list` và chốt các quyết định nghiệp vụ/UX của D1 (Q1–Q5).
- **Người 2 — Owner định dạng `.wapp` / siêu dữ liệu gói:** Phối hợp xác nhận và đóng băng hợp đồng dữ liệu dùng chung cho Q1 trước khi tích hợp D3/D4 với D1.
- **Tech Lead / Code Owner (`@nangdvhe187101`):** Phê duyệt governance, đồng bộ hợp đồng dùng chung trong `.sdd/shared_context.md`, và thống nhất bố cục lưu trữ cùng task khởi tạo SPM T001 của `embed-wine` (Q1, Q6).

---

## Business, technical và time constraint

- **Thời hạn & tổ chức nhóm:** Dự án nhóm 4 người, thời hạn dưới 1 tháng; tách chặt ranh giới D1 khỏi D2–D9 và C4 để các thành viên làm song song và giảm xung đột merge.
- **Môi trường phát triển:** Chỉ 1/4 thành viên có máy Mac chạy Xcode (`RFC-001` R6/R7); CI macOS đang `UNVERIFIED`; việc hiện thực code phụ thuộc khung SPM do `embed-wine` T001 tạo ra.
- **Ràng buộc Constitution (`CONSTITUTION.md` v2.1.0):**
  - `ARCH-01`: Tách biệt nghiêm ngặt 6 target SPM; `WinNestInterface` không chạm filesystem/persistence trực tiếp; không tạo adapter giả cho transport/DB.
  - `DATA-01`: `SPEC.md` phải quy định rõ chính sách retention và recovery cho dữ liệu danh sách (bao gồm bảo toàn bản gốc khi bị hỏng và giữ nguyên không đặt lại khi gặp phiên bản định dạng mới hơn/không tương thích).
  - `SEC-01` & `ENG-02`: Mask PII trong log; không leak stack trace hay chi tiết hệ thống nhạy cảm qua error boundary.
  - `ENG-01` & `ENG-03`: Business rule trong `WinNestUsecase` gắn `/// @ears`; chỉ chạy exact approved commands (`swift build`, `swift test`, `swift format lint`).
- **Chuyển sang bước Clarification-First của `/sdd-spec` (không nhồi vào Context):** Các NFR và edge case chi tiết gồm số lượng ứng dụng tối đa hỗ trợ, ngưỡng thời gian tải, hành vi trạng thái đang tải (loading), và xử lý khi hai phiên bản/cửa sổ WinNest mở đồng thời sẽ được làm rõ và đặc tả thành tiêu chí đo được ở bước Clarification-First của `/sdd-spec`.

---

## Open questions và disposition

| # | Câu hỏi | Quyết định / Hướng xử lý | Disposition | Decision owner |
| :--- | :--- | :--- | :--- | :--- |
| Q1 | **Bộ thông tin tối thiểu của mỗi mục app và độ khớp với siêu dữ liệu gói (`manifest.json`) của Người 2** | Chốt bộ thông tin tối thiểu của mỗi mục gồm: định danh duy nhất, tên hiển thị, phiên bản (tùy chọn), vị trí ứng dụng trên đĩa, biểu tượng (tùy chọn), thời điểm thêm (UTC). Lưu sẵn thông tin hiển thị tối thiểu (tên, phiên bản) trong danh sách để vẫn biết tên app khi gói trên đĩa không truy cập được hoặc không còn tồn tại. Ghi nhận là giả định đã chốt trong `CONTEXT.md` để D1 không bị kẹt chờ Người 2; sẽ đồng bộ sang `.sdd/shared_context.md` qua `/sdd-sync` sau khi có đồng thuận của Người 2 và Tech Lead. | **APPROVED ASSUMPTION** (chính thức có hiệu lực khi Human ký `APPROVED` trong `Human Final Review`; cần đồng bộ `.sdd/shared_context.md` sau khi Người 2 + Tech Lead đồng thuận) | Người 3 (`hyy04`) + Người 2 + Tech Lead |
| Q2 | **Kiểu hiển thị (List / Grid), tìm kiếm, sắp xếp và thông tin hiển thị mỗi mục trong D1** | Bản đầu D1 chỉ hiển thị dạng danh sách (List), sắp xếp cố định theo tên (A → Z); hoãn dạng lưới (Grid) và tìm kiếm sang giai đoạn sau. Thông tin hiển thị trên mỗi mục gồm: biểu tượng (hoặc ảnh mặc định), tên, phiên bản (nếu có) và trạng thái khả dụng. | **RESOLVED** | Người 3 (`hyy04`) |
| Q3 | **Nguyên tắc xử lý khi dữ liệu danh sách bị hỏng và khi gặp phiên bản định dạng không tương thích (`DATA-01`)** | Áp dụng nguyên tắc Phương án A cho dữ liệu bị hỏng thực sự: bảo toàn bản gốc an toàn (không ghi đè im lặng), hiển thị cảnh báo rõ ràng/an toàn và đưa giao diện về trạng thái rỗng. Tách riêng trường hợp dữ liệu có phiên bản định dạng mới hơn/không tương thích: không coi là bị hỏng, không tự sao lưu rồi đặt lại về rỗng; chỉ thông báo người dùng cần cập nhật WinNest và giữ nguyên dữ liệu gốc (`DATA-01`). | **RESOLVED** | Người 3 (`hyy04`) + Tech Lead |
| Q4 | **Cách xử lý mục không còn tồn tại trên đĩa / không thể truy cập và ranh giới với D5** | Áp dụng Phương án A: giữ nguyên bản ghi trong danh sách, không tự xóa, và hiển thị cảnh báo tương ứng phân biệt rõ hai trạng thái ("Không còn tồn tại trên đĩa" vs "Không thể truy cập") để giữ sạch ranh giới với D5. | **RESOLVED** | Người 3 (`hyy04`) |
| Q5 | **Phạm vi lưu bền vững và cách kiểm chứng độc lập D1 khi D3/D4 chưa tồn tại** | D1 bao gồm khả năng đọc và lưu bền vững danh sách ứng dụng để đảm bảo giữ dữ liệu giữa các lần đóng/mở WinNest và kiểm chứng độc lập bằng dữ liệu mẫu / kiểm thử tự động; không tạo nút thêm ứng dụng tạm trên giao diện người dùng. | **RESOLVED** | Người 3 (`hyy04`) + Tech Lead |
| Q6 | **Vị trí tệp `library.json` trong `Application Support/WinNest/` và thứ tự phụ thuộc `embed-wine` T001** | Dự kiến đặt tại `Application Support/WinNest/library.json` (cùng thư mục gốc với `state.json` của `embed-wine`) và dùng chung cơ chế ghi JSON nguyên tử sau khi `embed-wine` T001 khởi tạo SPM xong. Không chặn viết `SPEC.md` (technology-neutral). | **DEFERRED** — chốt trước `/sdd-plan` | Người 3 (`hyy04`) + Tech Lead |

Không có câu hỏi material nào bị bỏ trống disposition hoặc do Agent tự giả định.

---

## Methodology Profile

- Depth: DETAILED
- Rationale: Feature `app-list` (D1) chạm ba vùng rủi ro thực tế: (1) lưu trữ bền vững cục bộ kèm phân tách rành mạch giữa dữ liệu bị hỏng và phiên bản định dạng không tương thích theo `DATA-01`, (2) giả định hợp đồng dữ liệu tối thiểu (`Q1 APPROVED ASSUMPTION`) cần đồng bộ sau với Người 2 để tránh lệch schema khi ghép D3/D4, và (3) giữ chặt ranh giới Clean Architecture (`ARCH-01`) cùng 9+ hạng mục loại trừ (D2–D9, C4, Grid/tìm kiếm, theo dõi thư mục nền). Không liên quan thanh toán, phân quyền đa người dùng hay xóa phá hủy (D5 đã tách riêng) nên chưa cần mức `FORMAL`.
- Risk posture: elevated
- High-risk review route: Human Final Review bắt buộc qua `/sdd-review` theo `Project Ownership: team`; sau khi Người 2 và Tech Lead đồng thuận về bộ trường tối thiểu (Q1), hợp đồng dùng chung phải được đồng bộ vào `.sdd/shared_context.md` qua `/sdd-sync`.
- Unresolved-decision owner: Người 3 (`hyy04`) phối hợp Người 2 và Tech Lead (`@nangdvhe187101`) cho việc đồng bộ chính thức Q1 và chốt Q6 trước `/sdd-plan`.

---

## Describe-back record

- WHAT understood: Xây dựng chức năng D1 của WinNest để người dùng mở app là thấy danh sách ứng dụng Windows đã cài dạng List sắp xếp cố định theo tên (A → Z), mỗi mục hiển thị biểu tượng (hoặc ảnh mặc định), tên, phiên bản (nếu có) và trạng thái khả dụng; hiển thị trạng thái rỗng rõ ràng khi chưa có ứng dụng nào; đọc và lưu bền vững danh sách giữa các lần đóng/mở WinNest; kiểm tra đĩa khi mở WinNest để phân biệt rõ mục "Không còn tồn tại trên đĩa" và "Không thể truy cập" (giữ bản ghi, không tự xóa); và tách bạch xử lý an toàn giữa dữ liệu bị hỏng thực sự (bảo toàn bản gốc, cảnh báo, về trạng thái rỗng) với dữ liệu phiên bản định dạng mới hơn/không tương thích (giữ nguyên bản gốc, không đặt lại, báo người dùng cập nhật WinNest).
- WHY understood: Cung cấp điểm vào trực quan, đáng tin cậy giúp người dùng cuối thấy các ứng dụng Windows đã cài mà không phải tự tìm trên hệ thống tệp, đồng thời bảo vệ dữ liệu danh sách an toàn trước sự cố tệp lưu trữ, nâng/hạ phiên bản định dạng hoặc thay đổi trên đĩa.
- Definition of Done understood: (1) Trạng thái rỗng hợp lệ khi chưa có app hoặc lần mở đầu chưa có dữ liệu danh sách; (2) Hiển thị đúng dạng List sắp xếp A → Z với biểu tượng/ảnh mặc định, tên, phiên bản (nếu có) và trạng thái khả dụng; (3) Danh sách bền vững qua các lần đóng/mở WinNest (kiểm chứng độc lập bằng dữ liệu mẫu và kiểm thử tự động); (4) Dữ liệu bị hỏng thực sự được bảo toàn bản gốc, báo cảnh báo rõ ràng/an toàn và chuyển giao diện về rỗng; (5) Dữ liệu có phiên bản định dạng không tương thích được giữ nguyên, không đặt lại và báo người dùng cập nhật WinNest; (6) Mục không còn tồn tại trên đĩa và mục không thể truy cập được cảnh báo phân biệt rõ ràng, không tự xóa và không ảnh hưởng các mục hợp lệ khác.
- Boundaries and exclusions understood: Chỉ làm D1 (hiển thị List A → Z, trạng thái rỗng, đọc/lưu bền vững danh sách, kiểm tra đĩa lúc mở WinNest, xử lý an toàn các trạng thái biên). Loại trừ hoàn toàn D5 (xoá app), D2 (chạy/dừng), D3 (kéo thả `.wapp`/thư mục), D4 (màn hình tạo gói), D6 (cài đặt từng app), D7 (xem log/chẩn đoán), D8 (icon Dock/Launchpad), D9 (mở ổ `C:` Finder), C4 (đăng ký đuôi `.wapp`), hiển thị Grid/tìm kiếm/tùy chọn sắp xếp khác, theo dõi thư mục nền liên tục, và nút thêm ứng dụng tạm trên UI. Các NFR và edge case chi tiết (số lượng app tối đa, thời gian tải, trạng thái đang tải, mở đồng thời 2 phiên bản WinNest) chuyển sang bước Clarification-First của `/sdd-spec`.
- Assumptions and unknowns:
  - Q1 (`APPROVED ASSUMPTION`): Bộ thông tin tối thiểu của mỗi mục app (định danh duy nhất, tên hiển thị, phiên bản tùy chọn, vị trí trên đĩa, biểu tượng tùy chọn, thời điểm thêm UTC; lưu sẵn tên và phiên bản trong danh sách) chưa có artifact đối chiếu từ Người 2 trong repo → rủi ro lệch trường khi ghép D3/D4 nếu không đồng thuận sớm và đồng bộ vào `.sdd/shared_context.md` qua `/sdd-sync`.
  - Q6 (`DEFERRED`): Vị trí cụ thể `Application Support/WinNest/library.json` và thứ tự phụ thuộc `embed-wine` T001 → không chặn `/sdd-spec`, cần chốt trước `/sdd-plan`.
  - Các NFR và edge case chi tiết (giới hạn số lượng app, ngưỡng thời gian tải, trạng thái loading, mở đồng thời 2 phiên bản WinNest) chưa đặt ngưỡng trong Context → sẽ chốt tại Clarification-First của `/sdd-spec`.
- Material questions and disposition: Q1 `APPROVED ASSUMPTION`, Q2 `RESOLVED`, Q3 `RESOLVED`, Q4 `RESOLVED`, Q5 `RESOLVED`, Q6 `DEFERRED` (đến trước `/sdd-plan`). Không còn câu hỏi `BLOCKING` nào trước `/sdd-spec`.
- Consistency check: Đã kiểm tra nhất quán toàn tài liệu giữa Intent Packet, Domain glossary, Entity/trạng thái, Constraints, Open questions, `CONSTITUTION.md` v2.1.0 và `.sdd/architecture-profile.md` v2.0.0. Intent Packet, Domain glossary, Entity và Q2–Q5 hoàn toàn technology-neutral: không chứa tên tệp/thư mục cụ thể (`library.json`, `Application Support`, `.corrupt-*`, `.bak`) hay thuật ngữ thiết kế (`usecase`, `port`); các chi tiết `library.json` và `Application Support` chỉ nằm ở `Bối cảnh kỹ thuật đã được duyệt & Architecture Profile` và `Q6 (DEFERRED)`. `Boundaries` nhất quán hoàn toàn với `Q5`. `Definition of Done` chỉ chứa tiêu chí sản phẩm quan sát được. Đã tách bạch hai trạng thái đĩa (`Không còn tồn tại trên đĩa` vs `Không thể truy cập`) và tách riêng `Phiên bản không tương thích` khỏi `Dữ liệu danh sách bị hỏng`. Không phát hiện mâu thuẫn với repository evidence.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/app-list/CONTEXT.md` v0.1.0 (cập nhật bản nháp trước duyệt — chốt Q1–Q5, giữ `Human Final Review: PENDING`)
- Recommendation: Phê duyệt `.sdd/features/app-list/CONTEXT.md` (chính thức xác nhận Q1 `APPROVED ASSUMPTION`, Q2–Q5 `RESOLVED` và Q6 `DEFERRED` đến trước `/sdd-plan`) để mở khóa chuyển sang `/sdd-spec --feature=app-list`.
- Evidence: Chỉ đạo cập nhật bản nháp `/sdd-context --feature=app-list` ngày 2026-12-04; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED` bởi `nang`, 2026-12-04T04:10:57+07:00); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `.sdd/shared_context.md` (`Project Ownership: team`, `Agent Execution: direct`, chưa có frozen shared contract); `.sdd/features/embed-wine/PLAN.md` (bố cục `Application Support/WinNest/` và T001); `.sdd/constraints/{global,business,safety}.md`.
- Risks and assumptions: (1) Q1 đang là `APPROVED ASSUMPTION` vì repo chưa có đặc tả `manifest.json` của Người 2 — cần sớm lấy đồng thuận của Người 2 và Tech Lead rồi đồng bộ vào `.sdd/shared_context.md` qua `/sdd-sync` để tránh lệch trường khi ghép D3/D4; (2) Các NFR/edge case chi tiết (số lượng app tối đa, ngưỡng thời gian tải, trạng thái đang tải, mở đồng thời 2 phiên bản WinNest) cần được làm rõ ở bước Clarification-First của `/sdd-spec`; (3) Giai đoạn hiện thực code vẫn phụ thuộc `embed-wine` T001 hoàn tất tạo khung SPM và duyệt lại Architecture Profile.
- Alternatives considered: (1) Giữ Q1 ở trạng thái `BLOCKING` chờ Người 2 viết xong Spec `.wapp` — bị loại vì chặn tiến độ song song của Người 3 trong hạn dự án ngắn, trong khi `APPROVED ASSUMPTION` kèm cam kết đồng bộ `/sdd-sync` giữ đủ tính minh bạch và kiểm soát; (2) Gộp "Không còn tồn tại trên đĩa" với "Không thể truy cập", hoặc gộp "Phiên bản không tương thích" vào "Dữ liệu bị hỏng" — bị loại vì dễ dẫn đến thông báo sai nguyên nhân hoặc vô tình đặt lại dữ liệu hợp lệ của phiên bản WinNest mới hơn (trái `DATA-01`).
- Required human decision: Human reviewer có thẩm quyền xem xét và ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/app-list/CONTEXT.md` qua `/sdd-review`, đồng thời xác nhận việc chốt Q1 (`APPROVED ASSUMPTION`), Q2–Q5 (`RESOLVED`) và Q6 (`DEFERRED`) để chuyển sang `/sdd-spec --feature=app-list`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet CONTEXT.md app-list (D1): da sua mau thuan Boundaries/Q5, tach trang thai mat tep va mat quyen truy cap, tach phien ban tep khong tuong thich, chot Q1 (APPROVED ASSUMPTION) va Q2-Q5 (RESOLVED), giu Q6 DEFERRED den truoc PLAN
- Reviewer: hyy04
- Reviewed at: 2026-12-04T20:33:57+07:00
- Follow-up: /sdd-spec --feature=app-list
