# CONTEXT — wapp-file-association

# Version: 0.1.0 (DRAFT)
# Status: PENDING HUMAN REVIEW
# Feature: wapp-file-association
# Owner: Người 3 (hyy04)
# Ngày tạo: 2026-12-06

---

## Intent Packet

- WHAT: Đăng ký phần mở rộng `.wapp` (tệp lưu trữ nén đơn lẻ, dùng biểu tượng mặc định của ứng dụng ở bản đầu) với hệ điều hành macOS để người dùng nhấp đúp hoặc chọn "Open With WinNest" trực tiếp từ hệ điều hành ở cả khởi động nguội lẫn khi đang chạy. C4 chỉ đưa WinNest ra trước (hoặc khởi động nếu chưa chạy), nhận đúng 1 tệp mỗi lượt, xác thực sơ bộ tệp đầu vào an toàn (kể cả giải liên kết có giới hạn độ sâu chống vòng lặp) rồi bàn giao tệp hợp lệ sang ranh giới tiếp nhận gói (`C3`/`D3`) — tuyệt đối không tự chạy mã thực thi và không xếp hàng đợi khi hệ thống đang bận/bị chặn.
- WHY: Người dùng macOS mong đợi có thể nhấp đúp trực tiếp một tệp gói ứng dụng `.wapp` để mở bằng WinNest như ứng dụng bản địa thay vì tìm tệp thủ công, đồng thời được bảo vệ trước tệp giả danh, liên kết hỏng/vòng lặp, mở chồng chéo lúc hệ thống đang bận hoặc thao tác tự chạy mã ngoài ý muốn.
- Definition of Done:
  - Hệ điều hành macOS nhận diện phần mở rộng `.wapp` (không phân biệt hoa/thường) là tệp lưu trữ nén đơn lẻ thuộc WinNest với mô tả loại tài liệu và biểu tượng mặc định của ứng dụng ở bản đầu, đồng thời hiển thị WinNest trong danh sách "Open With".
  - Nhấp đúp hoặc chọn "Open With WinNest" khi WinNest chưa chạy sẽ khởi động WinNest, giữ tạm 1 lượt yêu cầu khởi động nguội trong bộ nhớ tới khi giao diện sẵn sàng rồi xử lý; khi WinNest đang chạy sẽ đưa cửa sổ WinNest ra trước và tiếp nhận yêu cầu.
  - Hệ thống chỉ nhận đúng 1 tệp mỗi lượt (từ chối toàn bộ khi mở nhiều tệp cùng lúc), từ chối kèm lý do rõ khi WinNest đang bận/bị chặn (không xếp hàng đợi), giải liên kết (alias/symlink) an toàn có giới hạn độ sâu chống vòng lặp để xác nhận đích cuối là tệp thường đọc được có đuôi `.wapp`, rồi bàn giao tệp đích sang ranh giới tiếp nhận gói (`C3`/`D3`); C4 tuyệt đối không tự chạy mã thực thi.
  - Mọi trường hợp bị từ chối đều hiển thị thông báo rõ ràng, an toàn: không chứa tên/biểu tượng lớp tương thích, không để lộ stack trace, PII hay đường dẫn tuyệt đối nhạy cảm.
- Boundaries (bao gồm — chỉ chức năng C4):
  - Đăng ký định dạng tệp `.wapp` với hệ điều hành macOS như một tệp lưu trữ nén đơn lẻ dùng biểu tượng mặc định của ứng dụng ở bản đầu (`Q4 APPROVED ASSUMPTION`), xuất hiện trong "Open With WinNest".
  - Tiếp nhận yêu cầu mở tệp `.wapp` từ hệ điều hành ở cả khởi động nguội (giữ tạm 1 lượt trong bộ nhớ cho tới khi giao diện sẵn sàng) và đang mở sẵn (đưa cửa sổ ra trước).
  - Thực thi xác thực sơ bộ an toàn: đúng 1 tệp mỗi lượt (`Q2`), từ chối khi đang bận/bị chặn không xếp hàng đợi (`Q3`), giải alias/symlink an toàn có giới hạn độ sâu chống vòng lặp để kiểm tra đích cuối là tệp thường đọc được có đuôi `.wapp` không phân biệt hoa/thường (`Q5`), rồi bàn giao sang ranh giới tiếp nhận gói (`C3`/`D3`) mà không tự chạy mã thực thi (`Q1`).
  - Hiển thị thông báo lỗi an toàn, không chứa tên/biểu tượng lớp tương thích và không lộ PII/stack trace/đường dẫn nhạy cảm.
- Exclusions (ngoài phạm vi — ghi rõ để tránh trôi scope):
  - **Thiết kế cấu trúc siêu dữ liệu gói (`C1`), nén/tạo gói `.wapp` (`C2`, `D4`), hộp thoại xác nhận cài đặt, giải nén an toàn / chống giải nén vượt thư mục / kiểm tra nội dung bên trong gói (`C3`):** Thuộc trách nhiệm bên tiếp nhận gói (`C1`–`C3`, `D3`, `D4`); hoàn toàn ngoài phạm vi C4.
  - **Kéo thả thư mục hoặc tệp `.wapp` vào cửa sổ WinNest (`D3`):** Ngoài phạm vi C4.
  - **D1 (`app-list`), D2 (`run-stop-app`), D5 (`delete-app`), D6–D9:** Không viết lại hay thay đổi hành vi đã khoá của các feature này.
  - **Xếp hàng đợi nhiều tệp hoặc mở song song nhiều yêu cầu `.wapp`; biểu tượng tệp `.wapp` thiết kế riêng ở bản đầu; đóng gói phát hành, ký mã, công chứng hay kiểm thử Gatekeeper trên máy sạch (`G1`–`G4`):** Ngoài phạm vi C4 bản đầu.
- Decision owner: Người 3 (`hyy04`) — Feature Owner, người quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `wapp-file-association`.

---

## Bối cảnh kỹ thuật đã được duyệt & Architecture Profile

> Các mục dưới đây là quyết định/ràng buộc đã được duyệt trong repository hiện có, không phải giả định tự thêm của Context.

- **Architecture Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`). Baseline công nghệ: Swift 6 (`swift-tools-version: 6.0`) + SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 target SPM (`WinNestDomain`, `WinNestShared`, `WinNestUsecase`, `WinNestInterface`, `WinNestInfrastructure`, `WinNestApp`) + 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), app bundle `.app` sinh bằng XcodeGen từ `project.yml`, không dùng third-party package; exact approved commands: `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. Lưu ý: `xcodegen generate` và `xcodebuild` hiện vẫn `UNVERIFIED` cho tới khi `embed-wine/T001` chạy và Human duyệt lại `.sdd/architecture-profile.md` (`ENG-03` RFC-002).
- **Constitution & Governance:** `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED` — `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0 mở 5 path Swift gồm `project.yml`); `.sdd/shared_context.md` v2.0.0 (`Project Ownership: team`, `Agent Execution: direct`); `.sdd/constraints/{global,business,safety}.md`.
- **Feature liên quan đã khoá trong repo:**
  - `app-list` (D1), `delete-app` (D5), `run-stop-app` (D2): đều đã khoá `SPEC`/`PLAN`/`TASKS` v1.0.0; D1 định nghĩa trạng thái chặn `DATA-01` cho danh sách, D5 định nghĩa trạng thái `Deleting` và khoá nền quá hạn.
  - `wine-run-exe` (A2): `SPEC.md` v0.2.1 (`APPROVED & LOCKED`) — `REQ-011` cấm hiển thị chữ "Wine"/logo trên mọi giao diện và thông báo của WinNest (trừ màn hình xem log); `REQ-001` (xử lý alias), `REQ-002` (từ chối nhiều mục cùng lúc), `REQ-003` (runtime chưa sẵn sàng).
- **Feature liên quan chưa có SDD trong repo:** `C1` (thiết kế `manifest.json`), `C2` (tạo gói `.wapp` dạng nén ZIP theo bảng phân công), `C3` (mở gói, xác nhận cài đặt và giải nén an toàn) của Người 2 và `D3` (kéo thả vào cửa sổ) chưa có artifact SDD → C4 tạm chốt `Q4 APPROVED ASSUMPTION` (tệp nén đơn lẻ) và bàn giao tệp hợp lệ sang ranh giới tiếp nhận trừu tượng; đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` khi Người 2 chốt SDD C1/C2.
- **Repository evidence & unknown liên quan `wapp-file-association`:**
  - Repository chưa có `Package.swift`, `project.yml` và `Sources/WinNest*` (chờ `embed-wine/T001` và re-approval `.sdd/architecture-profile.md`).
  - Khai báo cụ thể trong cấu hình gói ứng dụng macOS (UTI, document types, cấu hình sinh từ `project.yml`/`Info.plist`, cơ chế nhận sự kiện mở tệp ở tầng ứng dụng) và hợp đồng bàn giao trừu tượng sang C3/D3 được giữ `DEFERRED` ở `Q6` cho đến `/sdd-plan`.

---

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Đăng ký định dạng tệp (File Association) | Khai báo với hệ điều hành macOS để nhận diện phần mở rộng `.wapp` là tệp lưu trữ nén đơn lẻ thuộc WinNest, hiển thị mô tả/biểu tượng mặc định của ứng dụng và gắn WinNest vào "Open With". |
| Yêu cầu mở tệp từ hệ điều hành (OS Open-File Request) | Sự kiện hệ điều hành gửi tới WinNest khi người dùng nhấp đúp tệp `.wapp`, chọn "Open With WinNest", hoặc thả tệp `.wapp` lên biểu tượng ứng dụng WinNest. |
| Khởi động nguội (Cold Launch) | Người dùng mở tệp `.wapp` từ hệ điều hành khi WinNest đang đóng hoàn toàn — hệ điều hành khởi chạy WinNest và C4 giữ tạm 1 lượt sự kiện này trong bộ nhớ cho tới khi giao diện khởi tạo xong rồi xử lý (mất nếu thoát app trước khi kịp bàn giao). |
| Đang mở sẵn (Warm Launch) | Người dùng mở tệp `.wapp` từ hệ điều hành khi WinNest đang chạy — WinNest đưa cửa sổ ra phía trước và tiếp nhận yêu cầu mở tệp. |
| Xác thực sơ bộ tệp đầu vào (Preliminary File Validation) | Kiểm tra ở mức hệ thống tệp trước khi bàn giao sang bên tiếp nhận: đúng 1 tệp mỗi lượt, hệ thống không bận/bị chặn, giải liên kết an toàn có giới hạn độ sâu chống vòng lặp, đích cuối là tệp thường đọc được có đuôi `.wapp` (không phân biệt hoa/thường). |
| Ranh giới tiếp nhận gói (Package Intake Boundary) | Điểm bàn giao trừu tượng mà C4 chuyển tệp `.wapp` đã xác thực sơ bộ sang phân hệ tiếp nhận gói (`C3`/`D3`) để bên tiếp nhận đảm nhiệm hộp thoại xác nhận cài đặt, kiểm tra nội dung và giải nén. |
| Liên kết tệp (Alias / Symlink) | Tệp trỏ gián tiếp tới tệp hoặc thư mục khác trên hệ thống tệp macOS; C4 giải liên kết có giới hạn độ sâu chống vòng lặp và chỉ chấp nhận khi đích cuối là tệp thường đọc được có đuôi `.wapp`. |

---

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- **Incoming Package Request (Yêu cầu mở tệp đến):** Danh sách đường dẫn mục được hệ điều hành gửi tới trong một lượt mở, nguồn sự kiện (`ColdLaunch` | `WarmLaunch`), thời điểm tiếp nhận, đường dẫn tệp đích sau khi giải liên kết an toàn (nếu có) và kết quả xác thực sơ bộ. Sự kiện nhận được trong lúc khởi động nguội khi giao diện chưa sẵn sàng được giữ tạm **1 lượt duy nhất** trong bộ nhớ cho tới khi giao diện khởi tạo xong (mất nếu thoát WinNest trước khi kịp bàn giao; không xếp hàng đợi).
- **File Open Intake State (Vòng đời xử lý yêu cầu mở tệp của C4):**
  - `Idle`: Sẵn sàng tiếp nhận yêu cầu mở tệp `.wapp` từ hệ điều hành.
  - `Validating`: Đang kiểm tra trạng thái sẵn sàng/bận của WinNest và xác thực sơ bộ tệp đầu vào (đúng 1 mục, giải liên kết có giới hạn độ sâu, đích cuối là tệp thường đọc được mang đuôi `.wapp`).
  - `HandedOff`: Tệp `.wapp` hợp lệ đã được bàn giao thành công sang ranh giới tiếp nhận gói (`C3`/`D3` chịu trách nhiệm bước xác nhận cài đặt, kiểm tra cấu trúc và giải nén).
  - `Rejected`: Yêu cầu bị từ chối trước khi bàn giao (mở nhiều tệp cùng lúc, WinNest đang bận/bị chặn `DATA-01`/runtime chưa sẵn sàng, sai đuôi, không tồn tại/không đọc được, thư mục/gói giả danh, hoặc liên kết hỏng/vòng lặp/trỏ sai loại), hiển thị thông báo lỗi an toàn rồi trở về `Idle`.
- **Quy tắc nghiệp vụ cốt lõi:**
  - Mỗi lượt chỉ nhận đúng 1 tệp `.wapp`; không xếp hàng đợi khi hệ thống đang bận/bị chặn; C4 tuyệt đối không tự chạy mã thực thi và không tự giải nén gói.
  - Chỉ giải liên kết (alias/symlink) với giới hạn độ sâu chống vòng lặp và chỉ nhận khi đích cuối là tệp thường đọc được mang đuôi `.wapp`.
  - Không bao giờ hiển thị tên/biểu tượng lớp tương thích trên hộp thoại, nhãn định dạng hay thông báo lỗi; không để lộ stack trace, PII hay đường dẫn tuyệt đối nhạy cảm.

---

## Stakeholder và decision maker

- **Người dùng cuối:** Muốn nhấp đúp tệp `.wapp` từ Finder là mở ngay vào WinNest như ứng dụng macOS bản địa, nhận thông báo rõ nếu tệp hỏng/sai loại hoặc WinNest đang bận, và yên tâm việc nhấp đúp không tự chạy mã thực thi ngoài ý muốn.
- **Người 3 (`hyy04`) — Feature Owner & Decision Maker (C4):** Chịu trách nhiệm phân tích, đặc tả, thiết kế, triển khai và quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `wapp-file-association`, bảo đảm đồng bộ với D1 (`app-list`), D2 (`run-stop-app`), D5 (`delete-app`) và ranh giới trừu tượng với C3/D3.

---

## Business, technical và time constraint

- **Ranh giới sạch với C1/C2/C3 và D3 (chưa có SDD trong repo):** C4 không tự định nghĩa nội dung bên trong gói `.wapp`, không hiển thị hộp thoại cài đặt thay C3/D3 và không tự giải nén tệp; mọi bàn giao đi qua ranh giới tiếp nhận trừu tượng (chuẩn bị stub thông báo an toàn khi C3/D3 chưa triển khai).
- **Ràng buộc kiểm chứng đăng ký hệ điều hành (`ENG-03`):** Việc macOS nhận diện `.wapp` chỉ kiểm chứng đầy đủ khi có app bundle `.app` thật trên máy macOS (`XcodeGen`/`xcodebuild` hiện còn `UNVERIFIED` trong `.sdd/architecture-profile.md` mục 3.1, chờ `embed-wine/T001` và duyệt lại profile); logic xác thực sơ bộ và bàn giao vẫn phải kiểm thử tự động 100% qua `swift test`.
- **An toàn dữ liệu & kiến trúc (`CONSTITUTION.md` `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`):** Không lộ tên/biểu tượng lớp tương thích (`wine-run-exe` `REQ-011`); không lộ stack trace/PII/đường dẫn nhạy cảm; tách rõ 6 target SPM (giao diện không chạm trực tiếp filesystem).
- **Chuyển sang bước Clarification-First của `/sdd-spec` (không nhồi vào Context):**
  - Tệp `.wapp` tải từ internet mang cờ quarantine của macOS hoặc nằm trên ổ đĩa rời / ổ mạng phản hồi chậm (cần giới hạn thời gian kiểm tra tệp sơ bộ).
  - Rủi ro TOCTOU: tệp bị xoá, di chuyển hoặc tráo đổi giữa lúc C4 xác thực sơ bộ và lúc bàn giao cho ranh giới tiếp nhận gói.
  - Đường dẫn/tên tệp có khoảng trắng và ký tự Unicode/tiếng Việt có dấu.
  - Người dùng nhấp đúp mở cùng một tệp `.wapp` hai lần liên tiếp trong lúc đang xử lý.
  - Giới hạn độ sâu giải liên kết, kiểm tra tệp rỗng (0 byte), hành vi khi chọn "Open With WinNest" trên tệp không phải `.wapp` / thư mục có đuôi `.wapp`, xử lý khi bộ phận tiếp nhận gói (C3/D3) chưa sẵn sàng ở bản tích hợp trung gian, và xử lý yêu cầu khởi động nguội nếu kiểm tra khởi động thất bại.

---

## Open questions và disposition

| # | Câu hỏi nghiệp vụ | Quyết định đã chốt / Hướng xử lý | Disposition | Decision owner |
| :--- | :--- | :--- | :--- | :--- |
| Q1 | **Hành vi khi người dùng nhấp đúp / mở tệp `.wapp` từ hệ điều hành** | Chọn (A): C4 chỉ đưa WinNest ra trước (hoặc khởi động nếu chưa chạy), xác thực sơ bộ an toàn rồi bàn giao tệp cho ranh giới tiếp nhận gói (`C3`/`D3`); mọi hộp thoại xác nhận cài đặt, giải nén hay kiểm tra nội dung gói thuộc trách nhiệm bên tiếp nhận (`C3`/`D3`), C4 tuyệt đối không tự chạy mã thực thi. | **RESOLVED** | Người 3 (`hyy04`) |
| Q2 | **Khi người dùng chọn mở cùng lúc nhiều tệp `.wapp` từ hệ điều hành** | Chọn (A): mỗi lượt chỉ nhận đúng 1 tệp `.wapp`; nếu người dùng chọn mở nhiều tệp cùng lúc từ hệ điều hành thì từ chối không nhận tệp nào và hiển thị thông báo rõ ràng (đồng bộ tinh thần `wine-run-exe` `REQ-002`). | **RESOLVED** | Người 3 (`hyy04`) |
| Q3 | **Khi nhận yêu cầu mở tệp `.wapp` lúc WinNest đang bận hoặc bị chặn** | Chọn (A): khi WinNest đang bận (đang xử lý một yêu cầu tiếp nhận `.wapp` khác, D5 đang `Deleting`, tệp danh sách đang bị chặn bảo vệ `DATA-01`, hoặc runtime `embed-wine` chưa sẵn sàng theo `wine-run-exe` `REQ-003`), từ chối yêu cầu mở mới kèm lý do rõ ràng, không xếp hàng đợi. | **RESOLVED** | Người 3 (`hyy04`) |
| Q4 | **Bản chất định dạng `.wapp` đăng ký với hệ điều hành và biểu tượng hiển thị ở bản đầu** | Dựa theo mô tả C2 trong bảng phân công (gói nén ZIP), tạm chốt `.wapp` là tệp lưu trữ nén đơn lẻ kế thừa định dạng lưu trữ nén (không phải thư mục gói/bundle) và dùng biểu tượng mặc định của ứng dụng ở bản đầu; đồng bộ lại và cập nhật `.sdd/shared_context.md` qua `/sdd-sync` khi Người 2 chốt SDD C1/C2. | **APPROVED ASSUMPTION** | Người 3 (`hyy04`) |
| Q5 | **Xử lý khi tệp `.wapp` mở từ hệ điều hành là liên kết (alias hoặc symlink)** | Chọn (A): giải liên kết (alias/symlink) một cách an toàn có giới hạn độ sâu chống vòng lặp (đồng bộ `wine-run-exe` `REQ-001`): nếu đích cuối là tệp thường đọc được có đuôi `.wapp` thì nhận tệp đích; nếu liên kết hỏng, vòng lặp hoặc trỏ tới thư mục/gói/tệp không đúng đuôi `.wapp` thì từ chối kèm lý do an toàn. | **RESOLVED** | Người 3 (`hyy04`) |
| Q6 | **Chi tiết khai báo kỹ thuật trong gói ứng dụng macOS và hợp đồng bàn giao trừu tượng sang C3/D3** | Chốt định danh loại tệp (UTI), khai báo trong cấu hình gói ứng dụng (`project.yml`/`Info.plist`), cơ chế nhận sự kiện mở tệp khi khởi động nguội/đang mở sẵn, hợp đồng bàn giao sang C3/D3 và phụ thuộc `embed-wine/T001` (`XcodeGen`) khi lập `PLAN.md`. Không chặn viết `SPEC.md`. | **DEFERRED** — chốt ở `/sdd-plan` | Người 3 (`hyy04`) |

Không có câu hỏi material nào bị bỏ trống disposition hoặc do Agent tự giả định.

---

## Methodology Profile

- Depth: DETAILED
- Rationale: C4 (`wapp-file-association`) tiếp nhận đầu vào tệp trực tiếp từ bên ngoài qua hệ điều hành ở cả trạng thái khởi động nguội lẫn đang chạy, đòi hỏi xác thực an toàn tệp/liên kết có giới hạn độ sâu chống vòng lặp (`SEC-01`, `DATA-01`), xử lý đồng bộ với trạng thái bận/chặn của D1/D5/runtime và kiểm chứng thực tế trên gói ứng dụng macOS. Mức `DETAILED` bảo đảm `SPEC.md` có đủ 8 thành phần, bảng chuyển trạng thái tiếp nhận, error contract và tiêu chí kiểm chứng đầy đủ, nhất quán với `app-list`, `run-stop-app` và `wine-run-exe`.
- Risk posture: elevated
- High-risk review route: `Human Final Review` bắt buộc qua `/sdd-review` cho mọi artifact, kiểm soát an toàn xác thực tệp/liên kết đầu vào (`SEC-01`, `DATA-01`), và Human checkpoint trước mọi kiểm thử đăng ký/nhấp đúp tệp thật trên macOS.
- Unresolved-decision owner: Người 3 (`hyy04`) cho toàn bộ `Q1`–`Q6` (hiện không còn câu `BLOCKING`; chỉ còn `Q6` `DEFERRED` đến `/sdd-plan` và `Q4` là `APPROVED ASSUMPTION` đồng bộ khi Người 2 chốt C1/C2).

---

## Describe-back record

- WHAT understood: Xây dựng chức năng C4 (`wapp-file-association`) đăng ký phần mở rộng `.wapp` với hệ điều hành macOS là tệp lưu trữ nén đơn lẻ dùng biểu tượng mặc định của ứng dụng ở bản đầu (`Q4 APPROVED ASSUMPTION`), tiếp nhận yêu cầu mở tệp `.wapp` ở cả khởi động nguội (giữ tạm 1 lượt trong bộ nhớ cho tới khi giao diện sẵn sàng, mất nếu thoát app trước khi kịp bàn giao) lẫn khi WinNest đang mở sẵn (đưa cửa sổ ra trước). C4 nhận đúng 1 tệp mỗi lượt (`Q2`), từ chối kèm lý do rõ khi WinNest đang bận/bị chặn mà không xếp hàng đợi (`Q3`), giải alias/symlink an toàn có giới hạn độ sâu chống vòng lặp để kiểm tra đích cuối là tệp thường đọc được mang đuôi `.wapp` (`Q5`), rồi bàn giao tệp hợp lệ sang ranh giới tiếp nhận gói (`C3`/`D3`) — không tự chạy mã thực thi, không đảm nhiệm xác nhận cài đặt/giải nén thay `C3`/`D3` (`Q1`) và không để lộ tên/biểu tượng lớp tương thích hay PII/stack trace.
- WHY understood: Mang lại trải nghiệm nhấp đúp mở tệp `.wapp` tự nhiên như ứng dụng macOS bản địa đồng thời giữ rào bảo vệ an toàn trước tệp giả danh, liên kết hỏng/vòng lặp, mở chồng chéo lúc hệ thống đang bận và thao tác tự chạy mã ngoài ý muốn.
- Definition of Done understood: (1) macOS nhận diện `.wapp` là tệp nén đơn lẻ của WinNest dùng biểu tượng mặc định của ứng dụng ở bản đầu và hiển thị WinNest trong "Open With"; (2) Cold launch giữ tạm 1 lượt sự kiện tới khi giao diện sẵn sàng rồi xử lý, warm launch đưa cửa sổ ra trước và tiếp nhận; (3) Xác thực sơ bộ chặt chẽ (đúng 1 tệp, không bận/bị chặn và không xếp hàng, giải liên kết có giới hạn độ sâu, đích cuối là tệp thường đọc được đuôi `.wapp`) rồi bàn giao sang `C3`/`D3` mà không tự chạy mã; (4) Mọi thông báo từ chối/lỗi an toàn, không lộ "Wine"/logo hay PII/stack trace.
- Boundaries and exclusions understood: Chỉ làm C4 (đăng ký định dạng `.wapp` với macOS, tiếp nhận sự kiện mở tệp cold/warm launch, xác thực sơ bộ tệp/liên kết và bàn giao sang `C3`/`D3`, báo lỗi an toàn). Loại trừ hoàn toàn `C1` (`manifest.json`), `C2`/`D4` (tạo gói), `C3` (xác nhận cài đặt, giải nén, chống zip slip, đọc nội dung gói), `D3` (kéo thả vào cửa sổ), `D1`, `D2`, `D5`, `D6`–`D9`, xếp hàng đợi nhiều tệp, biểu tượng `.wapp` riêng ở bản đầu và `G1`–`G4`.
- Assumptions and unknowns:
  - Không còn câu hỏi `BLOCKING` nào trước `/sdd-spec` (`Q1`, `Q2`, `Q3`, `Q5` đã `RESOLVED`; `Q4` là `APPROVED ASSUMPTION` đồng bộ lại qua `/sdd-sync` khi Người 2 chốt SDD C1/C2).
  - `Q6` (`DEFERRED` đến `/sdd-plan`): khai báo kỹ thuật trong gói ứng dụng macOS, hợp đồng bàn giao trừu tượng sang C3/D3 và phụ thuộc `embed-wine/T001` (`XcodeGen` đang `UNVERIFIED`).
  - Các tình huống chuyển sang Clarification-First của `/sdd-spec`: cờ quarantine macOS & ổ rời/ổ mạng phản hồi chậm (timeout kiểm tra sơ bộ), rủi ro TOCTOU giữa lúc xác thực và bàn giao, đường dẫn có khoảng trắng/Unicode/tiếng Việt, nhấp đúp cùng 1 tệp 2 lần liên tiếp lúc đang xử lý, giới hạn độ sâu giải liên kết, tệp rỗng (0 byte), "Open With" trên tệp sai loại/thư mục đuôi `.wapp`, và phản hồi khi C3/D3 chưa sẵn sàng ở bản tích hợp trung gian.
- Material questions and disposition: `Q1`, `Q2`, `Q3`, `Q5` `RESOLVED`; `Q4` `APPROVED ASSUMPTION`; `Q6` `DEFERRED` (chốt ở `/sdd-plan`).
- Consistency check: Đã đối chiếu toàn tệp với `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0, `app-list`/`delete-app`/`run-stop-app` v1.0.0 và `wine-run-exe` v0.2.1. `Intent Packet`, `Domain glossary`, `Entity / trạng thái` và `Q1`–`Q5` hoàn toàn nhất quán với các quyết định đã chốt (đã bỏ `PendingHandoff`, ghi rõ giữ tạm 1 lượt cold launch trong bộ nhớ) và giữ thuần mức nghiệp vụ không lẫn tên khoá kỹ thuật (`UTExportedTypeDeclarations`, `CFBundleDocumentTypes`, `Info.plist`, `project.yml`, `onOpenURL`, tên class/port). `Definition of Done` không chứa tiêu chí quy trình SDD.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/wapp-file-association/CONTEXT.md` v0.1.0 (`DRAFT`, cập nhật chốt `Q1`/`Q2`/`Q3`/`Q5` thành `RESOLVED`, `Q4` thành `APPROVED ASSUMPTION`, giữ `Q6` `DEFERRED`, bỏ `PendingHandoff`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Người 3 (`hyy04`) phê duyệt `.sdd/features/wapp-file-association/CONTEXT.md` v0.1.0 bằng `/sdd-review --feature=wapp-file-association --artifact=context --status=APPROVED ...` để mở khoá chuyển sang `/sdd-spec --feature=wapp-file-association` (bắt đầu bằng bước Clarification-First cho các tình huống biên đã chuyển tiếp).
- Evidence: Chỉ đạo chốt `Q1`–`Q5`, đồng bộ `Entity` và bổ sung 4 tình huống Clarification-First ngày 2026-12-06; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0; `.sdd/features/{app-list,delete-app,run-stop-app}/SPEC.md` v1.0.0 (`APPROVED & LOCKED`); `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (`APPROVED & LOCKED`).
- Risks and assumptions: (1) `Q4` (`APPROVED ASSUMPTION` — tệp lưu trữ nén đơn lẻ) cần đối chiếu và đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` khi Người 2 chốt SDD C1/C2; (2) C3/D3 chưa có SDD nên C4 giữ ranh giới bàn giao trừu tượng; (3) Kiểm chứng đăng ký `.wapp` thực tế với macOS phụ thuộc app bundle `.app` từ `XcodeGen` (`UNVERIFIED` tới sau `embed-wine/T001` và re-approval Architecture Profile).
- Alternatives considered: (1) Giữ hàng đợi `PendingHandoff` khi WinNest đang bận — bị loại theo Q3 để tránh xử lý chậm bất ngờ sau khi người dùng đã quên thao tác nhấp đúp; (2) Đưa xác nhận cài đặt vào C4 — bị loại theo Q1 để giữ ranh giới sạch với C3/D3.
- Required human decision: Người 3 (`hyy04`) kiểm tra lại `CONTEXT.md` v0.1.0 sau khi chốt `Q1`–`Q5` và ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet CONTEXT.md v0.1.0 cho wapp-file-association (C4): Depth DETAILED, Risk posture elevated; chot Q1-Q3 & Q5 RESOLVED (chi ban giao cho C3/D3, 1 tep/luot, tu choi khi ban, giai lien ket an toan chong vong lap), Q4 APPROVED ASSUMPTION (tep nen don le + bieu tuong mac dinh, dong bo khi Nguoi 2 chot C1/C2); da bo PendingHandoff va bo sung 4 edge cases Clarification-First
- Reviewer: hyy04
- Reviewed at: 2026-12-06T22:08:16+07:00
- Follow-up: /sdd-spec --feature=wapp-file-association
