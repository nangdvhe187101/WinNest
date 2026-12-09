# CONTEXT — drag-drop-import

# Version: 0.1.0 (DRAFT)
# Status: PENDING HUMAN REVIEW
# Feature: drag-drop-import
# Owner: Người 3 (hyy04)
# Ngày tạo: 2026-12-06

---

## Intent Packet

- WHAT: Cho phép người dùng đưa đúng 1 gói ứng dụng `.wapp` hoặc 1 thư mục ứng dụng Windows vào cửa sổ chính (màn hình thư viện ứng dụng) của WinNest bằng thao tác kéo thả (có phản hồi trực quan vùng thả sẵn sàng/kéo qua/bị khoá) hoặc nút chọn tệp/thư mục thay thế qua hộp thoại hệ điều hành. D3 chỉ tiếp nhận, xác thực sơ bộ an toàn (đúng 1 mục, giải liên kết có giới hạn độ sâu chống vòng lặp, kiểm tra nông thư mục không rỗng, từ chối `.wapp` 0 byte, gói `.app`, `.exe` đơn lẻ và định dạng không hỗ trợ), phân loại đầu vào rồi bàn giao sang đúng luồng xử lý tiếp theo (`C3` cho `.wapp`, `D4` cho thư mục), dùng chung một nguồn sự thật duy nhất cho trạng thái bận với `C4` và khoá vùng thả/nút chọn không xếp hàng đợi khi hệ thống bận/chưa sẵn sàng.
- WHY: Người dùng cần một lối vào thống nhất, trực quan ngay trên cửa sổ thư viện ứng dụng để thêm ứng dụng Windows mới vào WinNest (dù đã có gói `.wapp` hay chỉ có thư mục ứng dụng), có phương án chọn bằng hộp thoại khi không tiện kéo thả, đồng thời được bảo vệ trước đầu vào sai loại, liên kết hỏng/vòng lặp và xung đột với các thao tác đang diễn ra (như mở tệp từ hệ điều hành ở `C4` hay xoá ứng dụng ở `D5`).
- Definition of Done:
  - Cửa sổ thư viện ứng dụng hỗ trợ kéo thả đúng 1 tệp `.wapp` hoặc 1 thư mục ứng dụng với phản hồi trực quan phân biệt rõ trạng thái sẵn sàng nhận thả, đang kéo qua và đang bị khoá/bận (kể cả trong lúc bên tiếp nhận `C3`/`D4` đang xử lý sau khi bàn giao).
  - Có nút chọn tệp/thư mục thay thế kéo thả qua hộp thoại hệ điều hành dẫn vào cùng quy trình xác thực sơ bộ và phân loại đầu vào.
  - Mọi đầu vào đều đi qua xác thực sơ bộ an toàn: đúng 1 mục cục bộ mỗi lượt (`Q2`), khoá/từ chối khi bận hoặc chưa sẵn sàng không xếp hàng đợi (`Q3`, dùng chung một nguồn trạng thái bận duy nhất với `C4`), giải liên kết có giới hạn độ sâu chống vòng lặp, kiểm tra nông thư mục có ít nhất 1 mục trực tiếp (không quét đệ quy sâu), từ chối `.wapp` 0 byte, thư mục đuôi `.wapp`, gói `.app`, tệp `.exe` đơn lẻ (kèm hướng dẫn sang màn hình chạy trực tiếp) và mọi định dạng không hỗ trợ (`Q1`, `Q4`), giới hạn thời gian chống treo và không xoá cờ quarantine, rồi bàn giao sang `C3` (`.wapp`) hoặc `D4` (thư mục).
  - Khi `C3`/`D4` chưa sẵn sàng trong bản dựng trung gian hoặc từ chối tiếp nhận, hiển thị thông báo an toàn rõ ràng và giữ nguyên vùng thả/nút chọn để kiểm chứng độc lập (`Q5`); mọi thông báo lỗi không chứa tên/biểu tượng lớp tương thích và không lộ stack trace, PII hay đường dẫn tuyệt đối nhạy cảm.
- Boundaries (bao gồm — chỉ chức năng D3):
  - Vùng kéo thả trên cửa sổ thư viện ứng dụng kèm phản hồi trực quan khi sẵn sàng, đang kéo qua, hoặc bị khoá/bận (kể cả khi `C3`/`D4` đang xử lý sau `HandedOff`) và khôi phục sạch khi rời vùng thả.
  - Thao tác chọn tệp `.wapp` hoặc thư mục ứng dụng thay thế kéo thả qua hộp thoại hệ điều hành.
  - Xác thực sơ bộ đầu vào an toàn và phân loại: đúng 1 mục/lượt (`Q2`), khoá & từ chối không xếp hàng khi bận/chưa sẵn sàng (`Q3`), giải liên kết chống vòng lặp, kiểm tra nông thư mục không rỗng, từ chối `.wapp` 0 byte / thư mục đuôi `.wapp` / gói `.app` / `.exe` đơn lẻ (kèm hướng dẫn sang màn hình chạy trực tiếp) / định dạng không hỗ trợ (`Q1`, `Q4`), dùng chung một nguồn sự thật duy nhất cho trạng thái bận tiếp nhận gói với `C4` và đồng bộ khoá với `D5`/`D1`.
  - Bàn giao đầu vào hợp lệ sang đúng ranh giới tiếp nhận trừu tượng (`C3` cho `.wapp`, `D4` cho thư mục) và hiển thị thông báo an toàn giữ nguyên vùng thả/nút chọn khi bên tiếp nhận chưa sẵn sàng/từ chối (`Q5`).
  - Hiển thị thông báo lỗi/từ chối an toàn, tuân thủ ẩn tên/biểu tượng lớp tương thích và bảo vệ PII/stack trace.
- Exclusions (ngoài phạm vi — ghi rõ để tránh trôi scope):
  - **Thiết kế siêu dữ liệu gói (`C1`), nén/tạo gói `.wapp` (`C2`), giải nén gói `.wapp` / chống giải nén vượt thư mục / hộp thoại xác nhận cài gói (`C3`), phân tích cấu trúc tệp thực thi Windows (`B1`–`B8`) và màn hình chỉnh sửa/tạo gói (`D4`):** Thuộc trách nhiệm các feature chuyên biệt sau khi D3 bàn giao; hoàn toàn ngoài phạm vi D3.
  - **Luồng chạy trực tiếp tệp `.exe` hoặc thư mục không lưu vào thư viện (`wine-run-exe` / A2):** Không viết lại hay thay đổi hành vi đã khoá của A2.
  - **Đăng ký đuôi `.wapp` với hệ điều hành (`C4` / `wapp-file-association`), danh sách ứng dụng (`D1`), chạy/dừng ứng dụng (`D2`), xoá ứng dụng (`D5`), `D6`–`D9`, đóng gói/ký mã/phát hành (`G1`–`G4`):** Ngoài phạm vi D3.
- Decision owner: Người 3 (`hyy04`) — Feature Owner, người quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `drag-drop-import`.

---

## Bối cảnh kỹ thuật đã được duyệt & Architecture Profile

> Các mục dưới đây là quyết định/ràng buộc đã được duyệt trong repository hiện có, không phải giả định tự thêm của Context.

- **Architecture Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`). Baseline công nghệ: Swift 6 (`swift-tools-version: 6.0`) + SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 target SPM (`WinNestDomain`, `WinNestShared`, `WinNestUsecase`, `WinNestInterface`, `WinNestInfrastructure`, `WinNestApp`) + 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), không dùng third-party package; exact approved commands: `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Constitution & Governance:** `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED` — `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0 mở 5 path Swift theo A-01); `.sdd/shared_context.md` v2.0.0 (`Project Ownership: team`, `Agent Execution: direct`); `.sdd/constraints/{global,business,safety}.md`.
- **Feature liên quan đã khoá trong repo:**
  - `app-list` (D1), `delete-app` (D5), `run-stop-app` (D2): đều đã khoá `SPEC`/`PLAN`/`TASKS` v1.0.0; D1 định nghĩa màn hình thư viện ứng dụng và trạng thái chặn bảo vệ `DATA-01`; D5 định nghĩa trạng thái `Deleting` và khoá nền quá hạn.
  - `wapp-file-association` (C4): `SPEC.md` v1.0.0 (`APPROVED & LOCKED`), `PLAN.md` v1.0.0 (`APPROVED`), `TASKS.md` v1.0.0 (`APPROVED`) — đã chuẩn hoá xác thực sơ bộ `.wapp` (> 0 byte, không phải thư mục/bundle, giải liên kết tối đa 8 cấp chống vòng lặp, timeout 3 giây, không xoá cờ quarantine) và định nghĩa `PackageIntakePort` có trạng thái bận `.busy` nguyên tử chống TOCTOU giữa C4 và D3.
  - `wine-run-exe` (A2): `SPEC.md` v0.2.1 (`APPROVED & LOCKED`) — đã làm kéo thả `.exe`/thư mục để **chạy trực tiếp** không lưu thư viện, kèm `REQ-001` (alias), `REQ-002` (mỗi lần chỉ nhận 1 mục), `REQ-003` (tắt kéo thả & chọn tệp khi runtime chưa sẵn sàng), `REQ-011` (cấm hiển thị chữ "Wine"/logo trên mọi giao diện/thông báo).
- **Feature liên quan chưa có SDD trong repo:** `B1`–`B8` (phân tích PE), `C1`–`C3` (`manifest.json`, tạo gói, mở/giải nén an toàn `.wapp`) của Người 2 và `D4` (màn hình chỉnh sửa/tạo gói từ thư mục) chưa có artifact SDD → D3 chỉ bàn giao qua ranh giới tiếp nhận trừu tượng cho `C3` và `D4`, đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` khi các feature đích chốt thiết kế.
- **Repository evidence & unknown liên quan `drag-drop-import`:**
  - Repository chưa có `Package.swift` và `Sources/WinNest*` (chờ `embed-wine/T001` và re-approval `.sdd/architecture-profile.md`).
  - Chi tiết kỹ thuật gắn sự kiện kéo thả SwiftUI (`onDrop`), hộp thoại chọn hệ điều hành (`NSOpenPanel`), tái sử dụng validator/normalizer của C4 và mở rộng/định nghĩa hợp đồng cổng `PackageIntakePort` (C3) + cổng tiếp nhận thư mục (D4) được giữ `DEFERRED` ở `Q6` cho đến `/sdd-plan`.

---

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Vùng thả thư viện (Library Drop Zone) | Khu vực trên cửa sổ chính (màn hình thư viện ứng dụng) tiếp nhận thao tác kéo thả một tệp `.wapp` hoặc một thư mục ứng dụng từ hệ điều hành, kèm phản hồi trực quan khi kéo qua hoặc khi bị khoá. |
| Chọn tệp/thư mục thay thế (File/Folder Picker) | Nút thao tác mở hộp thoại chọn của hệ điều hành cho phép người dùng chọn một tệp `.wapp` hoặc một thư mục ứng dụng mà không cần kéo thả. |
| Phân loại đầu vào (Input Classification) | Bước nhận diện mục cục bộ sau xác thực sơ bộ thuộc nhóm gói ứng dụng `.wapp` (đích `C3`), thư mục ứng dụng Windows thường (đích `D4`), hay mục không hợp lệ/ngoài phạm vi thư viện (từ chối an toàn). |
| Xác thực sơ bộ đầu vào (Preliminary Import Validation) | Kiểm tra ở mức hệ thống tệp trước khi bàn giao: nguồn tệp cục bộ hợp lệ, kiểm soát số lượng mục mỗi lượt, giải liên kết an toàn có giới hạn độ sâu chống vòng lặp, loại trừ gói ứng dụng hệ điều hành và định dạng không hỗ trợ, có giới hạn thời gian chống treo và giữ nguyên cờ quarantine. |
| Ranh giới tiếp nhận gói (`C3`) | Điểm bàn giao trừu tượng cho tệp `.wapp` hợp lệ (dùng chung với luồng mở tệp từ hệ điều hành `C4`) để phân hệ cài đặt gói đảm nhiệm xác nhận, kiểm tra cấu trúc và giải nén. |
| Ranh giới tiếp nhận thư mục (`D4`) | Điểm bàn giao trừu tượng cho thư mục ứng dụng Windows hợp lệ để phân hệ tạo gói/thêm ứng dụng đảm nhiệm phân tích và tạo gói vào thư viện. |
| Liên kết tệp (Alias / Symlink) | Mục trỏ gián tiếp tới tệp hoặc thư mục khác trên hệ thống tệp macOS; được giải có giới hạn độ sâu chống vòng lặp trước khi phân loại đích cuối. |

---

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- **Import Request (Yêu cầu nhập vào thư viện):** Nguồn kích hoạt (`DragAndDrop` | `FilePicker`), danh sách mục đầu vào từ người dùng, thời điểm tiếp nhận, loại đầu vào sau phân loại (`WappPackage` | `ApplicationFolder` | `Unsupported`), đường dẫn đích đã giải liên kết (nếu có) và kết quả xác thực sơ bộ.
- **Drop Zone Visual State (Trạng thái trực quan vùng thả):** `Ready` (sẵn sàng nhận thả), `Hovering` (người dùng đang kéo mục qua vùng thả), `Locked` (vùng thả và nút chọn bị khoá kèm lý do rõ khi hệ thống đang bận/chưa sẵn sàng, bao gồm cả thời gian ngay sau `HandedOff` trong khi bên tiếp nhận `C3`/`D4` đang mở/xử lý cho tới khi hoàn tất).
- **Import Intake State (Vòng đời xử lý yêu cầu nhập của D3):**
  - `Idle`: Sẵn sàng nhận thao tác kéo thả hoặc chọn tệp/thư mục mới.
  - `Validating`: Đang kiểm tra điều kiện hệ thống, giải liên kết an toàn, phân loại và xác thực sơ bộ mục đầu vào (chạy bất đồng bộ có giới hạn thời gian; chỉ kiểm tra nông thư mục không rỗng, không quét đệ quy sâu).
  - `HandedOff`: Mục hợp lệ đã được bàn giao sang đúng ranh giới tiếp nhận (`C3` cho `.wapp` hoặc `D4` cho thư mục) rồi chuyển về `Idle` trong khi vùng thả duy trì trạng thái `Locked` theo nguồn trạng thái bận chung cho tới khi bên tiếp nhận xong.
  - `Rejected`: Yêu cầu bị từ chối trước khi bàn giao (quá 1 mục, không phải tệp cục bộ, hệ thống đang bận/chặn, `.exe` đơn lẻ hoặc định dạng không hỗ trợ, `.wapp` 0 byte, thư mục rỗng, thư mục đuôi `.wapp`, gói `.app`/bundle, liên kết hỏng/vòng lặp, quá hạn kiểm tra, hoặc `C3`/`D4` chưa sẵn sàng/từ chối), hiển thị thông báo an toàn rồi trở về `Idle`.
- **Quy tắc nghiệp vụ cốt lõi:**
  - Mỗi lượt chỉ nhận đúng 1 mục (1 tệp `.wapp` hoặc 1 thư mục thường không rỗng); không xếp hàng đợi khi hệ thống đang bận/bị chặn; D3 tuyệt đối không tự giải nén `.wapp`, không tự tạo gói, không tự chạy mã thực thi và không tự xoá cờ quarantine của macOS.
  - D3 và `C4` dùng chung **một nguồn sự thật duy nhất** cho trạng thái bận tiếp nhận gói để không xảy ra hai luồng đồng thời từ kéo thả và nhấp đúp; đồng thời tôn trọng khoá xoá của `D5` và chặn bảo vệ `DATA-01` của `D1`.
  - Không bao giờ hiển thị tên/biểu tượng lớp tương thích trên vùng thả, hộp thoại hay thông báo lỗi; không lộ stack trace, PII hay đường dẫn tuyệt đối nhạy cảm.

---

## Stakeholder và decision maker

- **Người dùng cuối:** Muốn kéo thả trực tiếp gói `.wapp` hoặc thư mục ứng dụng vào cửa sổ thư viện WinNest (hoặc bấm nút chọn nếu không tiện kéo thả), thấy ngay vùng thả đang sẵn sàng hay bị khoá, và nhận hướng dẫn rõ nếu thả nhầm định dạng (như `.exe` đơn lẻ hay nhiều tệp cùng lúc).
- **Người 3 (`hyy04`) — Feature Owner & Decision Maker (D3):** Chịu trách nhiệm phân tích, đặc tả, thiết kế, triển khai và quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `drag-drop-import`, bảo đảm khớp ranh giới với `D1`, `D2`, `D5`, `C4`, `wine-run-exe` (A2) và ranh giới trừu tượng sang `C3`/`D4`.

---

## Business, technical và time constraint

- **Ranh giới sạch với `C1`–`C3`, `D4`, `B1`–`B8` và `wine-run-exe` (A2):** D3 không tự đọc nội dung bên trong gói `.wapp`, không quét sâu tệp thực thi Windows hay cấu trúc PE và không chạy trực tiếp `.exe` thay A2; mọi bàn giao sang `C3`/`D4` đi qua ranh giới trừu tượng.
- **Đồng bộ chống xung đột với C4 và D5 (`DATA-01`):** D3 và C4 dùng chung **một nguồn sự thật duy nhất** cho trạng thái bận tiếp nhận gói (để không xảy ra hai luồng đồng thời từ kéo thả và nhấp đúp), đồng thời tôn trọng trạng thái khoá xoá của D5 và trạng thái chặn bảo vệ danh sách của D1.
- **An toàn dữ liệu & kiến trúc (`CONSTITUTION.md` `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`):** Không lộ tên/biểu tượng lớp tương thích (`wine-run-exe` `REQ-011`); không lộ stack trace/PII/đường dẫn nhạy cảm; tách rõ 6 target SPM (giao diện không chạm trực tiếp filesystem).
- **Chuyển sang bước Clarification-First của `/sdd-spec` (không nhồi vào Context):**
  - Từ chối an toàn các thư mục nguy hiểm/nhầm lẫn: thư mục gốc ổ đĩa (`/`), thư mục hệ thống, thư mục cá nhân (`home`), và thư mục nằm bên trong vùng lưu trữ nội bộ của WinNest.
  - Quy tắc chống trùng lặp giữa D3 và C4 (cùng một tệp vừa kéo thả vừa nhấp đúp, khớp tinh thần C4 `REQ-008`).
  - Phản hồi trực quan của vùng thả ngay sau `HandedOff`: khi bên tiếp nhận (`C3`/`D4`) đang mở/xử lý thì vùng thả ở trạng thái khoá/bận (không hiện `Ready` gây hiểu nhầm) cho tới khi bên tiếp nhận xong.
  - Dữ liệu kéo thả không phải tệp cục bộ (liên kết web từ trình duyệt, đoạn văn bản, ảnh tạm chưa có tệp trên đĩa).
  - Người dùng kéo mục vào vùng thả rồi kéo ra ngoài hoặc bấm Huỷ trên hộp thoại chọn tệp (phải khôi phục sạch trạng thái trực quan, không kẹt `Hovering`/`Validating`).
  - Tệp `.wapp` hoặc thư mục nằm trên ổ đĩa rời / ổ mạng phản hồi chậm hoặc ổ chưa gắn (ngưỡng timeout chống treo giao diện) và tệp mang cờ quarantine của macOS.
  - Rủi ro TOCTOU: tệp/thư mục bị xoá, di chuyển, đổi quyền hoặc va chạm đồng thời với C4 ngay giữa lúc xác thực sơ bộ và lúc bàn giao.
  - Đường dẫn/tên tệp/thư mục chứa khoảng trắng và ký tự Unicode/tiếng Việt có dấu.
  - Người dùng bấm nút chọn hoặc kéo thả lặp nhanh liên tiếp trong lúc hộp thoại chọn đang mở hoặc đang xác thực.

---

## Open questions và disposition

| # | Câu hỏi nghiệp vụ | Quyết định đã chốt / Hướng xử lý | Disposition | Decision owner |
| :--- | :--- | :--- | :--- | :--- |
| Q1 | **Phân tách ranh giới với `wine-run-exe` (A2) và đích bàn giao khi nhập vào cửa sổ thư viện ứng dụng (D3)** | (a) Kéo thả/chọn tệp `.wapp` → bàn giao sang luồng tiếp nhận/cài đặt gói (`C3`, dùng chung bên tiếp nhận với `C4`). (b) Kéo thả/chọn thư mục ứng dụng → bàn giao sang luồng tạo gói (`D4` — do Người 3 `hyy04` phụ trách), chấp nhận ở bản dựng trung gian trước khi `D4` triển khai thì phản hồi theo `Q5` (và đồng bộ hợp đồng với Người 2 khi có SDD B/C1–C3). (c) Tệp `.exe` đơn lẻ → chọn (A) từ chối kèm thông báo hướng dẫn sang màn hình chạy trực tiếp (`wine-run-exe`); mọi loại tệp khác không phải `.wapp` hay thư mục thường hợp lệ (`.zip`, `.dmg`, `.app`, văn bản, ảnh...) đều bị từ chối rõ lý do. | **RESOLVED** | Người 3 (`hyy04`) |
| Q2 | **Quy tắc khi người dùng kéo thả hoặc chọn nhiều mục cùng lúc** | Chọn (A): mỗi lượt chỉ nhận đúng 1 mục (1 tệp `.wapp` hoặc 1 thư mục); kéo thả hoặc chọn nhiều hơn 1 mục cùng lúc thì từ chối toàn bộ kèm thông báo rõ ràng (nhất quán `C4` và `wine-run-exe` `REQ-002`). | **RESOLVED** | Người 3 (`hyy04`) |
| Q3 | **Hành vi khi WinNest đang bận hoặc chưa sẵn sàng** | Chọn (A): khi WinNest đang bận (đang xác thực/tiếp nhận ở D3 hoặc C4 theo nguồn trạng thái bận thống nhất, D5 đang `Deleting`, danh sách D1 bị chặn bảo vệ `DATA-01`, hoặc runtime chưa sẵn sàng), vô hiệu hoá/khoá vùng thả và nút chọn kèm lý do rõ ràng, không xếp hàng đợi. | **RESOLVED** | Người 3 (`hyy04`) |
| Q4 | **Quy tắc phân loại và xác thực sơ bộ đầu vào (biên tệp `.wapp`, thư mục, gói hệ điều hành và liên kết)** | Tệp `.wapp` rỗng (0 byte), thư mục rỗng (chọn A — chỉ kiểm tra nông có ít nhất 1 mục trực tiếp, tuyệt đối không quét đệ quy sâu nội dung thư mục), thư mục mang tên đuôi `.wapp` giả danh, và gói ứng dụng `.app`/bundle đều bị từ chối ngay kèm lý do rõ ràng; giải liên kết (alias/symlink) an toàn có giới hạn độ sâu chống vòng lặp như `C4`. | **RESOLVED** | Người 3 (`hyy04`) |
| Q5 | **Phản hồi khi ranh giới tiếp nhận gói (`C3`) hoặc tạo gói từ thư mục (`D4`) chưa triển khai trong bản dựng trung gian (hoặc từ chối tiếp nhận)** | Chọn (A): khi bên tiếp nhận gói (`C3`) hoặc màn hình tạo gói (`D4`) chưa sẵn sàng trong bản dựng trung gian hoặc từ chối tiếp nhận, hiển thị thông báo rõ ràng "tính năng chưa sẵn sàng / chưa thể tiếp nhận" và giữ nguyên nút/vùng thả để kiểm chứng được D3 độc lập (không ẩn thao tác, không im lặng, không sập). | **RESOLVED** | Người 3 (`hyy04`) |
| Q6 | **Chi tiết kỹ thuật kéo thả, hộp thoại hệ điều hành, tái sử dụng validator C4 và hợp đồng cổng `C3`/`D4`** | Chốt cơ chế bắt sự kiện kéo thả (`onDrop`), hộp thoại chọn tệp/thư mục (`NSOpenPanel`), tái sử dụng chuẩn hoá đường dẫn & xác thực liên kết từ `wapp-file-association` (C4), dùng chung một nguồn trạng thái bận duy nhất qua `PackageIntakePort` (chống TOCTOU nguyên tử `.busy` với C4) và định nghĩa cổng bàn giao thư mục trừu tượng sang `D4` khi lập `PLAN.md`. Không chặn viết `SPEC.md`. | **DEFERRED** — chốt ở `/sdd-plan` | Người 3 (`hyy04`) |

Không có câu hỏi material nào bị bỏ trống disposition hoặc do Agent tự giả định.

---

## Methodology Profile

- Depth: DETAILED
- Rationale: D3 (`drag-drop-import`) là cổng tiếp nhận đầu vào tệp và thư mục trực tiếp từ người dùng ngay trên màn hình thư viện ứng dụng, đòi hỏi xác thực an toàn tệp/thư mục/liên kết (`SEC-01`, `DATA-01`), phân tách rạch ròi với luồng chạy trực tiếp `wine-run-exe` (A2) và đồng bộ trạng thái bận thống nhất với `C4`/`D5`. Mức `DETAILED` bảo đảm `SPEC.md` có đủ 8 thành phần, bảng chuyển trạng thái tiếp nhận và vùng thả, error contract và tiêu chí kiểm chứng đầy đủ, nhất quán với `app-list`, `run-stop-app`, `wapp-file-association` và `wine-run-exe`.
- Risk posture: elevated
- High-risk review route: `Human Final Review` bắt buộc qua `/sdd-review` cho mọi artifact, kiểm soát an toàn xác thực tệp/thư mục/liên kết đầu vào (`SEC-01`, `DATA-01`), và Human checkpoint trước mọi kiểm thử kéo thả/chọn tệp thật trên macOS.
- Unresolved-decision owner: Người 3 (`hyy04`) cho toàn bộ `Q1`–`Q6` (hiện không còn câu `BLOCKING`; chỉ còn `Q6` `DEFERRED` đến `/sdd-plan`).

---

## Describe-back record

- WHAT understood: Xây dựng chức năng D3 (`drag-drop-import`) bổ sung vùng kéo thả (kèm phản hồi trực quan sẵn sàng/kéo qua/bị khoá, duy trì trạng thái khoá trong suốt thời gian `C3`/`D4` đang xử lý sau `HandedOff`) và nút chọn tệp/thư mục thay thế trên cửa sổ thư viện ứng dụng WinNest. D3 chỉ nhận đúng 1 mục cục bộ mỗi lượt (`Q2`), vô hiệu hoá/khoá vùng thả & nút chọn không xếp hàng đợi khi hệ thống đang bận/chưa sẵn sàng theo một nguồn sự thật trạng thái bận duy nhất dùng chung với `C4` (`Q3`), giải liên kết an toàn có giới hạn độ sâu chống vòng lặp, kiểm tra nông thư mục không rỗng (không quét đệ quy sâu), từ chối `.wapp` 0 byte, thư mục đuôi `.wapp`, gói `.app`/bundle, tệp `.exe` đơn lẻ (kèm hướng dẫn sang `wine-run-exe`) và định dạng không hỗ trợ (`Q1`, `Q4`), rồi bàn giao sang `C3` (`.wapp`) hoặc `D4` (thư mục) — khi `C3`/`D4` chưa sẵn sàng/từ chối thì báo rõ và giữ nguyên vùng thả/nút chọn để kiểm chứng độc lập (`Q5`).
- WHY understood: Cung cấp lối vào trực quan, an toàn và thống nhất ngay tại thư viện ứng dụng cho cả thao tác kéo thả lẫn chọn qua hộp thoại, giảm nhầm lẫn với luồng chạy trực tiếp A2 và ngăn rủi ro tệp giả danh, liên kết vòng lặp hoặc thao tác chồng chéo giữa kéo thả (D3) và nhấp đúp (C4).
- Definition of Done understood: (1) Vùng thả trên màn hình thư viện phản hồi trực quan đúng trạng thái sẵn sàng/kéo qua/bị khoá (kể cả khi `C3`/`D4` đang xử lý sau `HandedOff`); (2) Có nút chọn tệp/thư mục thay thế đi chung quy trình xác thực sơ bộ; (3) Xác thực sơ bộ an toàn (1 mục cục bộ, dùng chung 1 nguồn trạng thái bận với `C4` không xếp hàng, giải liên kết có giới hạn độ sâu, kiểm tra nông thư mục không rỗng, từ chối `.wapp` 0 byte / thư mục `.wapp` / gói `.app` / `.exe` đơn lẻ kèm hướng dẫn / sai loại, timeout chống treo, không xoá quarantine) và bàn giao sạch sang `C3`/`D4`; (4) Khi `C3`/`D4` chưa sẵn sàng/từ chối vẫn giữ nguyên vùng thả/nút chọn kèm thông báo an toàn, không lộ tên/biểu tượng lớp tương thích hay PII/stack trace.
- Boundaries and exclusions understood: Chỉ làm D3 (vùng kéo thả + phản hồi trực quan, nút chọn tệp/thư mục thay thế, xác thực sơ bộ + phân loại + bàn giao trừu tượng sang `C3`/`D4`, đồng bộ 1 nguồn trạng thái bận với `C4` & khoá `D5`/`D1`, báo lỗi an toàn). Loại trừ hoàn toàn `C1`–`C3` (manifest, nén/giải nén, chống zip slip, hộp thoại xác nhận cài gói), `B1`–`B8` (phân tích PE), `D4` (màn hình tạo/chỉnh sửa gói), quét đệ quy sâu thư mục, luồng chạy trực tiếp A2 (`wine-run-exe`), `D1`, `D2`, `D5`, `C4`, `D6`–`D9` và `G1`–`G4`.
- Assumptions and unknowns:
  - Không còn câu hỏi `BLOCKING` nào trước `/sdd-spec` (`Q1`–`Q5` đều đã `RESOLVED`).
  - `Q6` (`DEFERRED` đến `/sdd-plan`): chi tiết kỹ thuật kéo thả, hộp thoại hệ điều hành, tái sử dụng validator của C4, dùng chung một nguồn trạng thái bận qua `PackageIntakePort` và hợp đồng cổng trừu tượng sang `D4`.
  - 9 nhóm tình huống biên đã ghi nhận chuyển tiếp sang Clarification-First của `/sdd-spec` (thư mục gốc/hệ thống/home/nội bộ WinNest, chống trùng lặp giữa D3 và C4 khớp C4 `REQ-008`, trạng thái khoá vùng thả sau `HandedOff` khi `C3`/`D4` đang mở, dữ liệu thả không phải tệp cục bộ, huỷ kéo thả/huỷ hộp thoại chọn, ổ đĩa rời/ổ mạng chậm/chưa gắn & quarantine, TOCTOU đĩa & va chạm C4/D3, đường dẫn khoảng trắng/tiếng Việt, thao tác lặp nhanh).
- Material questions and disposition: `Q1`–`Q5` `RESOLVED`; `Q6` `DEFERRED` (chốt ở `/sdd-plan`).
- Consistency check: Đã đối chiếu toàn tệp với `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0, `wapp-file-association` (C4) v1.0.0, `app-list`/`delete-app`/`run-stop-app` v1.0.0 và `wine-run-exe` v0.2.1. `Intent Packet`, `Domain glossary`, `Entity / trạng thái` và `Q1`–`Q5` hoàn toàn nhất quán với các quyết định đã chốt và giữ thuần mức nghiệp vụ không lẫn tên API/kỹ thuật (`onDrop`, `NSOpenPanel`, `PackageIntakePort`, `UTType`, `library.json`, `Application Support`). `Definition of Done` không chứa tiêu chí quy trình SDD.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/drag-drop-import/CONTEXT.md` v0.1.0 (`DRAFT`, cập nhật chốt toàn bộ `Q1`–`Q5` thành `RESOLVED`, giữ `Q6` `DEFERRED`, chốt nguồn trạng thái bận duy nhất dùng chung C4/D3 và bổ sung 3 nhóm tình huống Clarification-First, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Người 3 (`hyy04`) phê duyệt `.sdd/features/drag-drop-import/CONTEXT.md` v0.1.0 bằng `/sdd-review --feature=drag-drop-import --artifact=context --status=APPROVED ...` để mở khoá chuyển sang `/sdd-spec --feature=drag-drop-import` (bắt đầu bằng bước Clarification-First cho 9 nhóm tình huống biên đã chuyển tiếp).
- Evidence: Chỉ đạo chốt `Q1`–`Q5`, nguyên tắc nguồn trạng thái bận thống nhất và 3 bổ sung Clarification-First ngày 2026-12-06; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `AGENTS.md` v2.0.0; `.sdd/features/wapp-file-association/{SPEC,PLAN,TASKS}.md` v1.0.0 (`APPROVED`); `.sdd/features/{app-list,delete-app,run-stop-app}/SPEC.md` v1.0.0; `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (`APPROVED & LOCKED`).
- Risks and assumptions: (1) `C3` và `D4` chưa có SDD trong repo nên D3 giữ ranh giới bàn giao trừu tượng và hiển thị thông báo an toàn theo `Q5` ở bản dựng trung gian, đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` khi `D4` và Người 2 (B/C1–C3) chốt SDD; (2) D3 và C4 chia sẻ chung một nguồn trạng thái bận duy nhất cần được thiết kế chặt chẽ chống TOCTOU ở `PLAN.md` (`Q6`).
- Alternatives considered: (1) Cho D3 quét đệ quy tìm `.exe` trong thư mục — bị loại theo Q4 để tránh treo trên thư mục lớn và giữ ranh giới sạch với D4/B1–B8; (2) Ẩn vùng thả/nút chọn khi `C3`/`D4` chưa triển khai — bị loại theo Q5 để kiểm chứng độc lập được D3; (3) Chuyển hướng tự động `.exe` đơn lẻ sang `wine-run-exe` — bị loại theo Q1 để tránh chạy mã ngoài ý muốn khi người dùng tưởng đang thêm app vào thư viện.
- Required human decision: Người 3 (`hyy04`) kiểm tra lại `CONTEXT.md` v0.1.0 sau khi chốt `Q1`–`Q5` và ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet CONTEXT.md v0.1.0 cho drag-drop-import (D3): Depth DETAILED, Risk posture elevated; chot Q1-Q5 RESOLVED (.wapp->C3, thu muc->D4, .exe->huong dan sang wine-run-exe, 1 muc/luot, khoa khi ban, kiem tra nong thu muc rong, bao chua san sang theo Q5); thong nhat 1 nguon trang thai ban voi C4 va bo sung edge cases thu muc he thong/home/vung WinNest vao Clarification-First
- Reviewer: hyy04
- Reviewed at: 2026-12-06T23:12:07+07:00
- Follow-up: /sdd-spec --feature=drag-drop-import
