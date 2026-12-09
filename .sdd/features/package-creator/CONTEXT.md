# CONTEXT — package-creator

# Version: 0.1.0 (DRAFT)
# Status: PENDING HUMAN REVIEW
# Feature: package-creator
# Owner: Người 3 (hyy04)
# Ngày tạo: 2026-12-07

---

## Intent Packet

- WHAT: Cung cấp màn hình tạo gói cho phép người dùng tiếp nhận thư mục ứng dụng Windows hợp lệ bàn giao từ `D3`, theo dõi quá trình phân tích thư mục (có thể huỷ an toàn), xem lại và chỉnh sửa biểu mẫu thông tin phân tích (tên ứng dụng, tệp thực thi chính trong danh sách ứng viên, phiên bản, nhà phát triển, loại ứng dụng, thư viện đề xuất; hiển thị kiến trúc, cảnh báo phân tích và biểu tượng trích xuất), rồi xuất tệp gói `.wapp` ra vị trí người dùng chọn qua hộp thoại lưu hệ điều hành (có tiến trình, huỷ an toàn và ghi tệp tạm + thay thế nguyên tử bảo toàn tệp đích). D4 điều phối vòng đời 7 trạng thái qua các ranh giới trừu tượng tới nhóm `B` và `C2` và giữ trạng thái bận nhất quán với `D3` suốt lúc màn hình đang mở.
- WHY: Kết quả phân tích tự động một thư mục ứng dụng Windows không phải lúc nào cũng chính xác tuyệt đối; người dùng cần một bước kiểm tra và hiệu chỉnh rõ ràng trước khi đóng gói thành `.wapp`, đồng thời yên tâm rằng huỷ giữa chừng, đóng màn hình hay lỗi đĩa không để lại tệp hỏng hoặc làm hỏng tệp đích cũ.
- Definition of Done:
  - Tiếp nhận thư mục ứng dụng hợp lệ từ `D3`, giữ trạng thái bận nhất quán với `D3` trong suốt thời gian màn hình tạo gói đang mở (`Analyzing`, `Editing`, `Packaging`, `Completed`, `Failed`, `Unavailable`) và giải phóng ngay về `Idle` khi người dùng bấm "Xong" / "Đóng".
  - Kích hoạt phân tích thư mục qua ranh giới trừu tượng (nhóm `B`) với trạng thái đang phân tích, hỗ trợ huỷ an toàn; chuyển `Failed` khi không có `.exe`, phát hiện chắc chắn là bộ cài đặt (`B8` → hướng dẫn luồng `C5`) hoặc lỗi/quá hạn (kèm "Thử lại" / "Đóng"); hiện cảnh báo nhưng vẫn cho vào `Editing` nếu chỉ nghi ngờ bộ cài đặt; chuyển `Unavailable` nếu bộ phân tích chưa sẵn sàng (`Q3`, `Q5`).
  - Hiển thị biểu mẫu trực quan đúng quyền từng trường (`Q2`, `Q4`: bắt buộc tên ứng dụng & tệp thực thi chính thuộc danh sách ứng viên trong thư mục nguồn; tuỳ chọn sửa phiên bản, nhà phát triển/công ty, loại ứng dụng, thư viện đề xuất; chỉ đọc kiến trúc, cảnh báo phân tích và biểu tượng trích xuất rơi về mặc định khi thiếu/lỗi), kiểm tra hợp lệ dữ liệu biểu mẫu trước khi bật "Tạo gói".
  - Cho phép chọn vị trí lưu `.wapp` qua hộp thoại lưu hệ điều hành (`Q1`), gọi đóng gói qua ranh giới trừu tượng (`C2`) với tiến trình và huỷ an toàn, ghi tệp tạm + thay thế nguyên tử (chỉ ghi đè khi người dùng xác nhận qua hộp thoại lưu, dọn sạch tệp tạm khi huỷ/lỗi), và báo `Unavailable` khi bấm "Tạo gói" nếu chỉ `C2` chưa sẵn sàng (`Q5`).
  - Mọi nhãn, biểu mẫu, trạng thái và thông báo lỗi đều an toàn: không chứa tên/biểu tượng lớp tương thích và không lộ stack trace, PII hay đường dẫn tuyệt đối nhạy cảm.
- Boundaries (bao gồm — chỉ chức năng D4):
  - Tiếp nhận thư mục ứng dụng từ `D3` và duy trì trạng thái bận suốt thời gian màn hình tạo gói đang mở (7 trạng thái tách bạch, giải phóng về `Idle` khi bấm "Xong" / "Đóng").
  - Điều phối gọi bộ phân tích thư mục (nhóm `B`), hiển thị trạng thái phân tích, huỷ an toàn, xử lý ca không có `.exe` / chắc chắn vs nghi ngờ bộ cài đặt / lỗi / quá hạn / `Unavailable` (`Q3`, `Q5`).
  - Biểu mẫu xem lại và chỉnh sửa kết quả phân tích đúng phân loại trường (`Q2`) và hiển thị biểu tượng trích xuất rơi về mặc định (`Q4`), không tự quét thư mục và chỉ kiểm tra đường dẫn tệp chạy chính nằm trong thư mục nguồn.
  - Chọn vị trí lưu `.wapp` qua hộp thoại lưu hệ điều hành (`Q1`), điều phối gọi bộ tạo gói (`C2`), hiển thị tiến trình, huỷ/đóng cửa sổ an toàn và bảo toàn tệp đích bằng ghi tạm + thay thế nguyên tử (`Q5`, `DATA-01`).
  - Thông báo lỗi/kết quả an toàn, tuân thủ ẩn tên/biểu tượng lớp tương thích và bảo vệ PII/stack trace.
- Exclusions (ngoài phạm vi — ghi rõ để tránh trôi scope):
  - **Thuật toán đọc tệp thực thi Windows, phân tích thư viện phụ thuộc, trích xuất biểu tượng, đọc phiên bản, xếp hạng tệp chạy chính, nhận diện loại ứng dụng/bộ cài đặt (`B1`–`B8`):** Thuộc phân hệ phân tích của Người 2; D4 chỉ tiêu thụ kết quả qua ranh giới trừu tượng và không tự quét thư mục tìm `.exe`.
  - **Thiết kế định dạng siêu dữ liệu bên trong gói (`C1`), thuật toán nén tạo gói `.wapp` (`C2`), giải nén an toàn (`C3`) và đóng gói từ bộ cài đặt trong môi trường tạm (`C5`):** Ngoài phạm vi D4.
  - **Tuỳ chọn "thêm luôn vào thư viện ứng dụng sau khi tạo gói" và nút chọn ảnh biểu tượng thay thế từ đĩa ở bản đầu (`Q1`, `Q4`):** Hoãn hẳn sang giai đoạn sau (chỉ xem xét thêm vào thư viện khi `C3` có SDD để không phụ thuộc ngược `C3`).
  - **Kéo thả/chọn thư mục (`D3`), đăng ký đuôi `.wapp` (`C4`), danh sách ứng dụng (`D1`), chạy/dừng (`D2`), xoá ứng dụng (`D5`), cài đặt từng ứng dụng (`D6`), xem nhật ký (`D7`), `D8`/`D9`, đóng gói/ký mã/phát hành (`G1`–`G4`):** Ngoài phạm vi D4.
- Decision owner: Người 3 (`hyy04`) — Feature Owner, người quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `package-creator`.

---

## Bối cảnh kỹ thuật đã được duyệt & Architecture Profile

> Các mục dưới đây là quyết định/ràng buộc đã được duyệt trong repository hiện có, không phải giả định tự thêm của Context.

- **Architecture Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`). Baseline công nghệ: Swift 6 (`swift-tools-version: 6.0`) + SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 target SPM (`WinNestDomain`, `WinNestShared`, `WinNestUsecase`, `WinNestInterface`, `WinNestInfrastructure`, `WinNestApp`) + 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), không dùng third-party package; exact approved commands: `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Constitution & Governance:** `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED` — `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0 mở 5 path Swift theo A-01); `.sdd/shared_context.md` v2.0.0 (`Project Ownership: team`, `Agent Execution: direct`); `.sdd/constraints/{global,business,safety}.md`.
- **Feature liên quan đã khoá trong repo:**
  - `drag-drop-import` (D3): `SPEC.md` v1.0.0 (`APPROVED & LOCKED`), `PLAN.md` v1.0.0 (`APPROVED`), `TASKS.md` v1.0.0 (`APPROVED`) — định nghĩa hợp đồng mới `FolderPackageIntakePort` (`currentStatus()` + `acceptFolder` từ chối nguyên tử `.busy`) bàn giao thư mục ứng dụng đã xác thực sơ bộ sang D4 và giữ vùng thả ở trạng thái `Locked` trong suốt lúc D4 bận.
  - `app-list` (D1), `delete-app` (D5), `run-stop-app` (D2), `wapp-file-association` (C4): đều đã khoá `SPEC`/`PLAN`/`TASKS` v1.0.0; C4 & D3 dùng chung `PackageIntakePort` (`C3`) cho việc cài gói `.wapp` vào thư viện.
  - `wine-run-exe` (A2): `SPEC.md` v0.2.1 (`APPROVED & LOCKED`) — `REQ-011` cấm hiển thị chữ "Wine"/logo trên mọi giao diện, trạng thái, thông báo và hộp thoại do WinNest hiển thị.
- **Feature liên quan chưa có SDD trong repo:** `B1`–`B8` (phân tích PE, DLL import, trích icon, đọc version, tìm `.exe` chính, nhận diện loại app, đoán thư viện, nhận diện installer) và `C1`–`C3` (`manifest.json`, nén tạo gói `.wapp`, giải nén an toàn) của Người 2 chưa có artifact SDD → D4 giao tiếp với nhóm `B` và `C2` qua các port trừu tượng (kèm stub an toàn cho bản dựng trung gian), đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` khi Người 2 chốt SDD nhóm `B` và `C1`–`C3`.
- **Repository evidence & unknown liên quan `package-creator`:**
  - Repository chưa có `Package.swift` và `Sources/WinNest*` (chờ `embed-wine/T001` và re-approval `.sdd/architecture-profile.md`).
  - Chi tiết kỹ thuật thiết kế các port (`AppFolderAnalyzerPort`, `WappPackageBuilderPort`), adapter hiện thực `FolderPackageIntakePort` nối với D3, hộp thoại lưu tệp `NSSavePanel` và ánh xạ sang schema `manifest.json` (`C1`) được giữ `DEFERRED` ở `Q6` cho đến `/sdd-plan`.

---

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Màn hình tạo gói (Package Creator) | Giao diện của WinNest mở ra khi tiếp nhận một thư mục ứng dụng Windows hợp lệ từ `D3`, cho phép xem và hiệu chỉnh thông tin phân tích trước khi tạo tệp gói `.wapp`. |
| Phiên tạo gói (Packaging Session) | Một chu kỳ xử lý duy nhất từ lúc tiếp nhận thư mục ứng dụng cho tới khi tạo gói xong hoặc người dùng đóng màn hình; tại mỗi thời điểm chỉ tồn tại tối đa một phiên tạo gói. |
| Kết quả phân tích ứng dụng (Analysis Draft) | Bộ thông tin gợi ý do bộ phân tích thư mục (nhóm `B`) trả về: tên ứng dụng, phiên bản, nhà phát triển, danh sách tệp thực thi tìm thấy và tệp chạy chính gợi ý, loại ứng dụng, kiến trúc, biểu tượng trích xuất, danh sách thư viện đề xuất và dấu hiệu bộ cài đặt. |
| Biểu mẫu tạo gói (Package Metadata Form) | Tập dữ liệu người dùng xem và chỉnh sửa dựa trên kết quả phân tích, được kiểm tra hợp lệ trước khi gửi sang bộ đóng gói (`C2`). |
| Bộ cài đặt (Installer) | Tệp thực thi có bản chất là trình cài đặt phần mềm (setup/wizard) thay vì ứng dụng chạy trực tiếp; nằm ngoài phạm vi đóng gói thư mục trực tiếp của D4 (thuộc luồng đóng gói từ bộ cài đặt tách riêng `C5`). |
| Ranh giới phân tích ứng dụng (nhóm `B`) | Điểm giao tiếp trừu tượng nhận đường dẫn thư mục ứng dụng và trả về kết quả phân tích ứng dụng, hỗ trợ huỷ ngang an toàn. |
| Ranh giới đóng gói `.wapp` (`C2`) | Điểm giao tiếp trừu tượng nhận thư mục nguồn, thông tin biểu mẫu đã kiểm tra hợp lệ và vị trí lưu đích để tạo tệp `.wapp`, phát tiến trình và hỗ trợ huỷ ngang an toàn. |

---

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- **Package Creation Session (Phiên tạo gói):** Đường dẫn thư mục ứng dụng nguồn đã tiếp nhận, thời điểm bắt đầu, kết quả phân tích thô từ nhóm `B` (nếu có, gồm danh sách ứng viên tệp thực thi, kiến trúc x86/x64, mức độ nhận diện bộ cài đặt, cảnh báo phân tích, biểu tượng trích xuất), dữ liệu biểu mẫu người dùng đã chỉnh sửa (tên ứng dụng, tệp thực thi chính chọn từ danh sách ứng viên bên trong thư mục nguồn, phiên bản, nhà phát triển/công ty, loại ứng dụng, danh sách thư viện đề xuất), đường dẫn tệp `.wapp` đích đã chọn qua hộp thoại lưu, tiến trình đóng gói và thông tin kết quả/lỗi.
- **Package Creator Lifecycle State (7 trạng thái tách bạch theo bản chất — `SPEC.md` phải có bảng chuyển trạng thái đầy đủ cho cả 7 trạng thái):**
  - `Idle`: Không có phiên tạo gói đang mở; báo không bận với `D3` và sẵn sàng nhận thư mục ứng dụng mới.
  - `Analyzing`: Đã tiếp nhận thư mục từ `D3`, đang gọi bộ phân tích (nhóm `B`); hiển thị trạng thái đang phân tích và cho phép Huỷ an toàn để đóng về `Idle`.
  - `Editing`: Bộ phân tích hoàn tất hợp lệ (kể cả khi chỉ có cảnh báo nghi ngờ bộ cài đặt theo `Q3`); hiển thị biểu mẫu cho người dùng xem/chỉnh sửa thông tin và kiểm tra hợp lệ biểu mẫu trước khi cho bấm "Tạo gói" (hoặc Huỷ để đóng về `Idle`).
  - `Packaging`: Người dùng đã xác nhận vị trí lưu tệp `.wapp` với biểu mẫu hợp lệ; đang gọi bộ đóng gói (`C2`), khoá chỉnh sửa biểu mẫu, hiển thị tiến trình và cho phép Huỷ an toàn.
  - `Completed`: Đóng gói `.wapp` thành công ra vị trí người dùng chọn (`Q1`); hiển thị kết quả an toàn cho tới khi người dùng bấm "Xong" / "Đóng" màn hình trở về `Idle`.
  - `Failed`: Phân tích hoặc đóng gói thất bại / bị chặn (không tìm thấy `.exe`, phát hiện chắc chắn là bộ cài đặt cần luồng `C5`, lỗi đĩa/thiếu dung lượng, quá hạn...); hiển thị lý do an toàn và cho phép "Thử lại" (khi phù hợp) hoặc bấm "Đóng" về `Idle`.
  - `Unavailable`: Năng lực phân tích (nhóm `B`) chưa sẵn sàng khi bắt đầu, hoặc bộ nén tạo gói (`C2`) chưa sẵn sàng khi bấm "Tạo gói" trong bản dựng trung gian (`Q5`) — tách riêng khỏi `Failed` để không nhầm lỗi dữ liệu người dùng; cho phép bấm "Đóng" sạch về `Idle`.
- **Quy tắc nghiệp vụ cốt lõi:**
  - **Trạng thái bận với `D3`:** Trạng thái bận của D4 với `D3` được giữ suốt lúc màn hình tạo gói đang mở (`Analyzing`, `Editing`, `Packaging`, `Completed`, `Failed`, `Unavailable`) để tránh mở 2 phiên D4 chồng nhau, và giải phóng ngay về `Idle` khi người dùng bấm "Xong" / "Đóng" màn hình tạo gói.
  - **Huỷ hoặc đóng màn hình / thoát WinNest khi đang `Analyzing` hoặc `Packaging`:** Hệ thống gửi huỷ tác vụ nền và yêu cầu dọn sạch tệp tạm (bảo đảm không để tệp `.wapp` cắt cụt ở vị trí đích; nếu thoát đột ngột chưa kịp dọn tệp tạm thì tệp đích gốc vẫn nguyên vẹn nhờ cơ chế ghi tạm + thay thế nguyên tử).
  - **Ranh giới tệp thực thi & không tự quét:** Tệp thực thi chính được chọn từ danh sách ứng viên do nhóm `B` trả về (D4 không tự quét thư mục và chỉ kiểm tra đường dẫn nằm trong thư mục nguồn).
  - **Bảo vệ tệp đích (`DATA-01`) & ẩn thương hiệu lớp tương thích:** Chỉ ghi đè tệp `.wapp` đích đã tồn tại khi người dùng đã xác nhận rõ qua hộp thoại lưu tệp; không bao giờ hiển thị tên/biểu tượng lớp tương thích trên màn hình, nhãn trường hay thông báo lỗi; không lộ stack trace, PII hay đường dẫn tuyệt đối nhạy cảm.

---

## Stakeholder và decision maker

- **Người dùng cuối:** Muốn xem rõ kết quả phân tích tự động trước khi đóng gói, sửa nhanh tên/phiên bản/tệp chạy chính hoặc thư viện đề xuất nếu cần, theo dõi tiến trình tạo gói, huỷ an toàn bất cứ lúc nào và nhận tệp `.wapp` sạch không bị lỗi nửa chừng.
- **Người 3 (`hyy04`) — Feature Owner & Decision Maker (D4):** Chịu trách nhiệm phân tích, đặc tả, thiết kế, triển khai và quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `package-creator`, bảo đảm khớp ranh giới với `D3`, `D1`, `C4` và ranh giới trừu tượng sang nhóm `B` và `C2`/`C3` của Người 2.

---

## Business, technical và time constraint

- **Ranh giới sạch với `B1`–`B8`, `C1`–`C3` và `C5` (chưa có SDD trong repo):** D4 không tự viết bộ phân tích PE hay bộ nén ZIP; mọi trao đổi đi qua ranh giới trừu tượng có kiểm chứng độc lập bằng port giả và stub an toàn ở bản dựng trung gian.
- **Đồng bộ trạng thái bận với `D3` (`DATA-01`):** D4 triển khai ranh giới tiếp nhận thư mục đã định nghĩa ở D3, bảo đảm tại mỗi thời điểm tối đa chỉ có 1 phiên tạo gói và D3 luôn phản ánh đúng trạng thái `Locked` trong suốt lúc màn hình D4 mở.
- **An toàn dữ liệu & kiến trúc (`CONSTITUTION.md` `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`):** Không để lại tệp `.wapp` hỏng khi huỷ/lỗi; không ghi đè tệp cũ khi chưa xác nhận; không lộ tên/biểu tượng lớp tương thích (`wine-run-exe#REQ-011`); không lộ stack trace/PII/đường dẫn nhạy cảm; tách rõ 6 target SPM.
- **Chuyển sang bước Clarification-First của `/sdd-spec` (không nhồi vào Context):**
  - Rủi ro TOCTOU: thư mục nguồn bị xoá, di chuyển hoặc mất quyền đọc giữa lúc người dùng đang chỉnh sửa biểu mẫu (`Editing`) và lúc bấm "Tạo gói".
  - Không đủ dung lượng đĩa trống hoặc ổ đĩa đích bị rút/chỉ đọc giữa lúc đang đóng gói (`Packaging`).
  - Chuẩn hoá dữ liệu biểu mẫu: tên ứng dụng/phiên bản có khoảng trắng đầu-cuối, ký tự đặc biệt hoặc ký tự cấm trong tên tệp khi gợi ý tên tệp `.wapp` mặc định, giới hạn độ dài trường.
  - Bấm "Tạo gói" / "Huỷ" liên tiếp nhiều lần, hoặc người dùng đóng cửa sổ WinNest trong lúc đang phân tích/đóng gói.
  - Thư mục nguồn chứa nhiều tệp thực thi `.exe` (chọn tệp gợi ý mặc định, đổi tệp chạy chính, chặn đường dẫn thoát ra ngoài thư mục nguồn).
  - Đường dẫn thư mục nguồn và đường dẫn tệp `.wapp` đích chứa khoảng trắng và ký tự Unicode/tiếng Việt có dấu.
  - Yêu cầu bàn giao thư mục mới từ `D3` đến trong lúc D4 đang mở ở bất kỳ trạng thái nào khác `Idle`.

---

## Open questions và disposition

| # | Câu hỏi nghiệp vụ | Quyết định đã chốt / Hướng xử lý | Disposition | Decision owner |
| :--- | :--- | :--- | :--- | :--- |
| Q1 | **Đầu ra sau khi tạo gói `.wapp` thành công** | Chọn (A): bản đầu D4 chỉ xuất tệp `.wapp` ra vị trí người dùng chọn qua hộp thoại lưu tệp hệ điều hành; **hoãn hẳn** tuỳ chọn "thêm luôn vào thư viện ứng dụng sau khi tạo gói" sang giai đoạn sau khi `C3` có SDD (ghi rõ trong `Exclusions` để không phụ thuộc ngược `C3`). | **RESOLVED** | Người 3 (`hyy04`) |
| Q2 | **Phân loại quyền các trường trong biểu mẫu kết quả phân tích (bắt buộc / cho chỉnh sửa / chỉ đọc)** | **Bắt buộc:** tên ứng dụng (cho sửa, không rỗng), tệp thực thi chính (chọn từ danh sách ứng viên do bộ phân tích nhóm `B` trả về; D4 không tự quét thư mục và chỉ kiểm tra đường dẫn nằm trong thư mục nguồn). **Tuỳ chọn cho sửa:** phiên bản, nhà phát triển/công ty, loại ứng dụng, danh sách thư viện đề xuất. **Chỉ đọc:** kiến trúc (x86/x64) và cảnh báo phân tích. | **RESOLVED** | Người 3 (`hyy04`) |
| Q3 | **Hành vi khi bộ phân tích báo thư mục không có `.exe`, phát hiện bộ cài đặt installer (`B8`), hoặc phân tích thất bại / quá hạn** | (a) Không tìm thấy tệp thực thi `.exe` nào → chuyển `Failed` kèm giải thích rõ; (b) Phát hiện bộ cài đặt installer (`B8`): nếu xác định **chắc chắn** là bộ cài đặt → chặn tạo gói (chuyển `Failed`, báo cần luồng tạo gói từ bộ cài đặt `C5` ngoài phạm vi D4), còn nếu chỉ ở mức **nghi ngờ / không chắc chắn** → hiện cảnh báo rõ nhưng vẫn cho tiếp tục vào `Editing` để người dùng tự quyết; (c) Phân tích lỗi hoặc quá hạn → chuyển `Failed` kèm nút "Thử lại" và nút "Đóng". | **RESOLVED** | Người 3 (`hyy04`) |
| Q4 | **Biểu tượng ứng dụng ở D4 bản đầu** | Chọn (A): bản đầu chỉ hiển thị biểu tượng trích xuất được từ bộ phân tích (rơi về ảnh mặc định nếu thiếu hoặc lỗi), chưa làm nút chọn ảnh thay thế từ đĩa (đưa vào `Exclusions`). | **RESOLVED** | Người 3 (`hyy04`) |
| Q5 | **Hành vi khi bộ phân tích (`B`) hoặc bộ tạo gói (`C2`) chưa triển khai trong bản dựng trung gian, và bảo vệ tệp `.wapp` đích (`DATA-01`)** | Chọn (A): khi bộ phân tích (`B`) chưa sẵn sàng → chuyển `Unavailable` kèm thông báo an toàn; khi bộ phân tích có sẵn nhưng bộ nén tạo gói (`C2`) chưa sẵn sàng → vẫn cho vào `Editing` xem/sửa biểu mẫu và khi bấm "Tạo gói" mới báo `Unavailable` (không im lặng, không sập). Về ghi tệp đích (`DATA-01`): tạo gói ghi ra tệp tạm rồi thay thế nguyên tử, chỉ ghi đè tệp đích đã tồn tại khi người dùng đã xác nhận rõ qua hộp thoại lưu tệp; huỷ hoặc lỗi phải dọn sạch tệp tạm. | **RESOLVED** | Người 3 (`hyy04`) |
| Q6 | **Chi tiết kỹ thuật các port nhóm `B`/`C2`, triển khai `FolderPackageIntakePort` nối D3, `NSSavePanel` và ánh xạ schema `manifest.json` (`C1`)** | Chốt chữ ký các protocol trong `WinNestUsecase` (`AppFolderAnalyzerPort`, `WappPackageBuilderPort`), adapter nối `FolderPackageIntakePort` thay stub D3, hộp thoại lưu `NSSavePanel` tại `WinNestApp`, cơ chế huỷ tác vụ & tiến trình bất đồng bộ, và ánh xạ dữ liệu biểu mẫu sang định dạng `C1` khi lập `PLAN.md`. Không chặn viết `SPEC.md`. | **DEFERRED** — chốt ở `/sdd-plan` | Người 3 (`hyy04`) |

Không có câu hỏi material nào bị bỏ trống disposition hoặc do Agent tự giả định.

---

## Methodology Profile

- Depth: DETAILED
- Rationale: D4 (`package-creator`) là màn hình điều phối chính kết nối 3 phân hệ (`D3` bàn giao đầu vào, nhóm `B` phân tích thư mục, `C2` tạo tệp gói `.wapp`), có 7 trạng thái vòng đời tách bạch (`Idle`, `Analyzing`, `Editing`, `Packaging`, `Completed`, `Failed`, `Unavailable`), tương tác ghi tệp đích đòi hỏi bảo toàn dữ liệu (`DATA-01`) và đồng bộ trạng thái bận chặt chẽ với `D3`. Mức `DETAILED` bảo đảm `SPEC.md` có đủ 8 thành phần, **bảng chuyển trạng thái đầy đủ cho cả 7 trạng thái vòng đời**, error contract và tiêu chí kiểm chứng đầy đủ, nhất quán với `app-list`, `run-stop-app`, `wapp-file-association` và `drag-drop-import`.
- Risk posture: elevated
- High-risk review route: `Human Final Review` bắt buộc qua `/sdd-review` cho mọi artifact, kiểm soát bảo toàn tệp đích khi huỷ/ghi đè (`DATA-01`) & an toàn biểu mẫu/đường dẫn (`SEC-01`), và Human checkpoint trước mọi kiểm thử tạo gói thật trên macOS.
- Unresolved-decision owner: Người 3 (`hyy04`) cho toàn bộ `Q1`–`Q6` (hiện không còn câu `BLOCKING`; chỉ còn `Q6` `DEFERRED` đến `/sdd-plan`).

---

## Describe-back record

- WHAT understood: Xây dựng chức năng D4 (`package-creator`) — màn hình tạo gói nhận thư mục ứng dụng hợp lệ từ `D3`, giữ trạng thái bận nhất quán với `D3` suốt thời gian màn hình mở (`Analyzing`, `Editing`, `Packaging`, `Completed`, `Failed`, `Unavailable`) và giải phóng ngay về `Idle` khi bấm "Xong" / "Đóng". D4 gọi phân tích thư mục qua ranh giới trừu tượng nhóm `B` (huỷ an toàn; không có `.exe` hoặc chắc chắn là bộ cài đặt → `Failed`, nghi ngờ bộ cài đặt → cảnh báo vào `Editing`, lỗi/quá hạn → `Failed` kèm "Thử lại"/"Đóng", thiếu bộ phân tích → `Unavailable`), hiển thị biểu mẫu đúng quyền trường (`Q2`, `Q4`, không tự quét thư mục và chỉ kiểm tra tệp chạy chính nằm trong thư mục nguồn), rồi xuất tệp `.wapp` ra vị trí người dùng chọn qua hộp thoại lưu hệ điều hành (`Q1`, gọi `C2` có tiến trình, huỷ/đóng cửa sổ gửi huỷ nền & dọn tệp tạm, ghi tạm + thay thế nguyên tử bảo toàn tệp đích, báo `Unavailable` lúc bấm "Tạo gói" nếu chỉ `C2` chưa sẵn sàng).
- WHY understood: Cho phép người dùng kiểm tra và hiệu chỉnh thông tin nhận diện tự động trước khi đóng gói `.wapp`, bảo đảm trải nghiệm minh bạch, huỷ an toàn và giữ nguyên vẹn tệp đích gốc kể cả khi thoát đột ngột.
- Definition of Done understood: (1) Tiếp nhận từ `D3`, giữ trạng thái bận suốt lúc màn hình mở và giải phóng ngay khi bấm "Xong"/"Đóng"; (2) Gọi phân tích nhóm `B` hỗ trợ huỷ, phân biệt rõ không có `.exe` / chắc chắn vs nghi ngờ installer / lỗi-quá hạn / `Unavailable`; (3) Biểu mẫu đúng quyền trường (`Q2`, `Q4`) và kiểm tra hợp lệ trước khi bật "Tạo gói"; (4) Xuất tệp `.wapp` ra vị trí người dùng chọn qua hộp thoại lưu (`Q1`), tiến trình + huỷ/đóng an toàn + ghi tạm/thay thế nguyên tử + dọn tệp tạm (`Q5`); (5) Không lộ tên/biểu tượng lớp tương thích hay stack trace/PII/đường dẫn nhạy cảm.
- Boundaries and exclusions understood: Chỉ làm D4 (vòng đời 7 trạng thái màn hình tạo gói, tiếp nhận từ `D3` & giữ trạng thái bận, điều phối gọi nhóm `B` và `C2` qua ranh giới trừu tượng, biểu mẫu xem/sửa & kiểm tra hợp lệ, xuất tệp `.wapp` ra vị trí chọn, tiến trình/huỷ/bảo toàn tệp đích, thông báo an toàn). Loại trừ hoàn toàn `B1`–`B8` (không tự quét thư mục/đọc PE), `C1`–`C3` (schema siêu dữ liệu, nén ZIP, giải nén), `C5` (đóng gói từ installer), tuỳ chọn thêm luôn vào thư viện sau khi tạo (`Q1`), chọn ảnh biểu tượng thay thế từ đĩa (`Q4`), `D3`, `C4`, `D1`, `D2`, `D5`, `D6`–`D9` và `G1`–`G4`.
- Assumptions and unknowns:
  - Không còn câu hỏi `BLOCKING` nào trước `/sdd-spec` (`Q1`–`Q5` đều đã `RESOLVED`).
  - `Q6` (`DEFERRED` đến `/sdd-plan`): thiết kế các port nhóm `B`/`C2`, adapter nối `FolderPackageIntakePort` với D3, hộp thoại lưu `NSSavePanel` và ánh xạ schema `C1`.
  - 7 nhóm tình huống biên đã ghi nhận chuyển tiếp sang Clarification-First của `/sdd-spec` (TOCTOU thư mục nguồn lúc `Editing`, thiếu dung lượng/ổ đích bị rút lúc `Packaging`, chuẩn hoá tên tệp & giới hạn độ dài trường biểu mẫu, bấm lặp/đóng cửa sổ/thoát WinNest giữa chừng, nhiều tệp `.exe` & kiểm tra đường dẫn nằm trong thư mục nguồn, đường dẫn tiếng Việt/khoảng trắng, bàn giao mới từ D3 khi D4 đang mở).
- Material questions and disposition: `Q1`–`Q5` `RESOLVED`; `Q6` `DEFERRED` (chốt ở `/sdd-plan`).
- Consistency check: Đã đối chiếu toàn tệp với `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0, `drag-drop-import` (D3) v1.0.0, `wapp-file-association` (C4) v1.0.0, `app-list`/`delete-app`/`run-stop-app` v1.0.0 và `wine-run-exe` v0.2.1. `Intent Packet`, `Domain glossary`, `Entity / trạng thái` và `Q1`–`Q5` hoàn toàn nhất quán với các quyết định đã chốt và giữ thuần mức nghiệp vụ không lẫn tên class/port/API hay tệp kỹ thuật, tách bạch 7 trạng thái vòng đời (`Idle`, `Analyzing`, `Editing`, `Packaging`, `Completed`, `Failed`, `Unavailable`). `Definition of Done` không chứa tiêu chí quy trình SDD.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/package-creator/CONTEXT.md` v0.1.0 (`DRAFT`, cập nhật chốt toàn bộ `Q1`–`Q5` thành `RESOLVED`, giữ `Q6` `DEFERRED`, bổ sung quy tắc huỷ/thoát WinNest và giữ trạng thái bận suốt lúc màn hình mở, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Người 3 (`hyy04`) phê duyệt `.sdd/features/package-creator/CONTEXT.md` v0.1.0 bằng `/sdd-review --feature=package-creator --artifact=context --status=APPROVED ...` để mở khoá chuyển sang `/sdd-spec --feature=package-creator` (bắt đầu bằng bước Clarification-First và lập đủ bảng chuyển 7 trạng thái).
- Evidence: Chỉ đạo chốt `Q1`–`Q5`, quy tắc đóng cửa sổ/thoát WinNest và thời điểm giải phóng trạng thái bận với D3 ngày 2026-12-07; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0; `.sdd/features/drag-drop-import/{SPEC,PLAN,TASKS}.md` v1.0.0 (`APPROVED`); `.sdd/features/{wapp-file-association,app-list,delete-app,run-stop-app}/SPEC.md` v1.0.0; `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (`APPROVED & LOCKED`).
- Risks and assumptions: (1) Nhóm `B` (`B1`–`B8`) và `C1`–`C2` chưa có SDD trong repo nên D4 dùng ranh giới trừu tượng kèm `Unavailable` an toàn ở bản dựng trung gian, đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` khi Người 2 chốt thiết kế; (2) Nếu thoát đột ngột chưa kịp dọn tệp tạm thì tệp đích gốc vẫn nguyên vẹn nhờ cơ chế ghi tạm + thay thế nguyên tử; (3) Đã hoãn hẳn tuỳ chọn "thêm vào thư viện sau khi tạo" để không phụ thuộc ngược `C3`.
- Alternatives considered: (1) Giữ tuỳ chọn thêm vào thư viện ngay bản đầu — bị loại theo Q1 để tránh phụ thuộc ngược `C3`; (2) Chặn luôn cả trường hợp nghi ngờ bộ cài đặt — bị loại theo Q3 để tránh false-positive chặn nhầm ứng dụng thường, thay bằng hiện cảnh báo rõ trong `Editing`; (3) Giải phóng trạng thái bận với D3 ngay khi sang `Completed`/`Failed` — bị loại để tránh mở 2 màn hình D4 chồng nhau khi người dùng chưa bấm "Xong"/"Đóng".
- Required human decision: Người 3 (`hyy04`) kiểm tra lại `CONTEXT.md` v0.1.0 sau khi chốt `Q1`–`Q5` và ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet CONTEXT.md v0.1.0 cho package-creator (D4): Depth DETAILED, Risk posture elevated; chot Q1-Q5 RESOLVED (chi luu .wapp ra dia va hoan them vao thu vien sau C3, danh sach .exe tu nhom B, chan installer chi khi chac chan va canh bao khi nghi ngo, chi bieu tuong trich xuat, ghi tep tam + thay the nguyen tu va don khi huy/dong); chot thoi diem giai phong trang thai ban voi D3 khi dong man hinh
- Reviewer: hyy04
- Reviewed at: 2026-12-07T14:07:42+07:00
- Follow-up: /sdd-spec --feature=package-creator
