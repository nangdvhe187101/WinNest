# CONTEXT — log-viewer-diagnostics

# Version: 0.1.0 (DRAFT)
# Status: PENDING HUMAN REVIEW
# Feature: log-viewer-diagnostics
# Owner: Người 3 (hyy04)
# Ngày tạo: 2026-12-07

---

## Intent Packet

- WHAT: Cung cấp màn hình xem nhật ký phiên chạy ở chế độ chỉ đọc và hiển thị kết quả chẩn đoán lỗi thường gặp cục bộ (offline) cho người dùng WinNest. Người dùng có thể mở thẳng một phiên nhật ký cụ thể hoặc duyệt danh sách các phiên gần đây, đọc nội dung nguyên văn an toàn không tràn bộ nhớ (cắt đuôi ở ranh giới UTF-8/đầu dòng cho tệp lớn, làm mới thủ công cho phiên đang ghi, tìm kiếm trong phần đang hiển thị và sao chép có mặc định che thông tin cá nhân ra ngoài), đồng thời xem kết quả chẩn đoán lỗi qua ranh giới trừu tượng (`F3`) tách biệt hoàn toàn với việc đọc nhật ký.
- WHY: Khi ứng dụng Windows không khởi chạy được hoặc gặp sự cố trong lúc chạy, người dùng cần một nơi an toàn, dễ đọc để xem lại nhật ký phiên chạy mà không phải tự tìm tệp ẩn trong hệ thống, hiểu nhanh nguyên nhân lỗi thường gặp qua chẩn đoán cục bộ (`F3`) và sao chép chia sẻ hỗ trợ an toàn mà không làm hỏng tệp nhật ký hay đơ WinNest khi tệp rất lớn.
- Definition of Done:
  - Hỗ trợ cả hai điểm vào: mở thẳng một phiên nhật ký cụ thể (từ điểm liên kết của phiên chạy) và duyệt danh sách các phiên gần đây sắp mới nhất trước (`Q1`), có trạng thái rỗng rõ ràng khi chưa có nhật ký, báo rõ không sập ứng dụng khi phiên yêu cầu không có tệp nhật ký hoặc vừa bị xoay vòng xoá mất (vẫn cho chọn phiên khác), và tuyệt đối chỉ đọc tệp nhật ký gốc (`DATA-01`).
  - Hiển thị nguyên văn nội dung nhật ký theo ngoại lệ đã khoá; toàn bộ khung giao diện, tiêu đề, nút bấm, nhãn trạng thái, thông báo lỗi và mô tả chẩn đoán của WinNest tuyệt đối không chứa tên hay biểu tượng lớp tương thích, stack trace nội bộ hay thông tin cá nhân ngoài phạm vi nhật ký gốc.
  - Đọc tệp an toàn và chịu lỗi (tệp lớn chỉ đọc phần đuôi mới nhất tại ranh giới ký tự UTF-8 hợp lệ ưu tiên đầu dòng gần nhất kèm trạng thái `Truncated`; phiên đang ghi cập nhật bằng nút "Làm mới" thủ công theo `Q2`; xử lý an toàn byte không phải UTF-8, thiếu quyền đọc, tệp bị xoay vòng/xoá giữa chừng, chặn liên kết thoát kho nhật ký).
  - Hỗ trợ tìm kiếm từ khoá trong phần nội dung nhật ký đang hiển thị (ghi chú rõ khi `Truncated` chỉ tìm trên phần đã nạp) và nút "Sao chép" áp dụng lớp che thông tin cá nhân mặc định khi đưa ra ngoài mà không sửa tệp gốc hay thay đổi hiển thị nguyên văn trên màn hình (`Q3`, `Q4`).
  - Khu vực chẩn đoán lỗi cục bộ (`F3`, offline không gửi mạng) tách biệt hoàn toàn với việc đọc nhật ký: báo `DiagnosisUnavailable` khi `F3` chưa sẵn sàng và `DiagnosisFailed` kèm "Thử lại" khi lỗi/quá hạn mà vẫn cho xem đầy đủ nhật ký (`Q5`), hiển thị ghi chú rõ khi chẩn đoán trên phần nhật ký đã rút gọn (`Truncated`), và chỉ trình bày nguyên nhân + gợi ý bước kiểm tra thủ công (không tự sửa như `F4`).
- Boundaries (bao gồm — chỉ chức năng D7):
  - Mở thẳng một phiên nhật ký cụ thể và duyệt danh sách các phiên gần đây (chỉ đọc), gồm trạng thái rỗng và xử lý phiên không có tệp nhật ký / bị xoay vòng xoá mất (`Q1`).
  - Hiển thị nguyên văn nội dung nhật ký với đọc phần đuôi an toàn theo ranh giới UTF-8/đầu dòng (`Truncated`), nút "Làm mới" thủ công (`Q2`), xử lý byte không phải UTF-8, lỗi quyền đọc, tệp xoay vòng giữa chừng và chặn liên kết thoát kho nhật ký.
  - Tìm kiếm từ khoá trong phần nhật ký đang hiển thị và nút "Sao chép" với lớp che thông tin cá nhân mặc định khi đưa ra ngoài (`Q3`, `Q4`).
  - Kết nối qua ranh giới trừu tượng tới dịch vụ chẩn đoán cục bộ ngoại tuyến (`F3`) để hiển thị mức độ, nguyên nhân dễ hiểu và gợi ý kiểm tra thủ công, tách bạch trục trạng thái chẩn đoán với trục đọc nhật ký và ghi chú rõ khi chỉ chẩn đoán trên phần đuôi đã nạp (`Q5`).
  - Giữ sạch hoàn toàn tên/biểu tượng lớp tương thích và thông báo lỗi an toàn trên mọi thành phần giao diện WinNest.
- Exclusions (ngoài phạm vi — ghi rõ để tránh trôi scope):
  - **Cơ chế ghi nhật ký phiên chạy, che bí mật khi ghi và xoay vòng giới hạn tổng dung lượng kho nhật ký (`A8`):** Thuộc chức năng nền tảng lớp tương thích đã khoá; D7 chỉ đọc và không thay đổi cơ chế ghi hay xoay vòng.
  - **Bộ luật phân tích lỗi (`F3`), tự sửa và tự thử lại (`F4`), gửi báo cáo lỗi lên máy chủ (`F5`) và phân tích nhật ký bằng AI (`F6`):** Thuộc nhóm `F` của Người 1; D7 chỉ tiêu thụ kết quả từ ranh giới chẩn đoán cục bộ `F3` và không tự sửa, không tự chạy lại ứng dụng, không gửi mạng và không gọi AI.
  - **Tự động theo dõi dòng nhật ký liên tục (auto-tail) và tìm kiếm toàn bộ tệp ngoài phần đã nạp ở bản đầu (`Q2`, `Q3`):** Hoãn sang giai đoạn sau để giữ thiết kế đơn giản và ổn định bộ nhớ.
  - **Danh sách ứng dụng (`D1`), chạy/dừng (`D2`), kéo thả/nhập (`D3`), tạo gói (`D4`), xoá ứng dụng (`D5`), đăng ký đuôi gói (`C4`), cài đặt từng ứng dụng (`D6`), `D8`/`D9`, đóng gói/phát hành (`G1`–`G4`):** Ngoài phạm vi D7 (D7 chỉ tiếp nhận yêu cầu mở nhật ký từ điểm liên kết sẵn có).
- Decision owner: Người 3 (`hyy04`) — Feature Owner, người quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `log-viewer-diagnostics`.

---

## Bối cảnh kỹ thuật đã được duyệt & Architecture Profile

> Các mục dưới đây là quyết định/ràng buộc đã được duyệt trong repository hiện có, không phải giả định tự thêm của Context.

- **Architecture Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`). Baseline công nghệ: Swift 6 (`swift-tools-version: 6.0`) + SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 target SPM (`WinNestDomain`, `WinNestShared`, `WinNestUsecase`, `WinNestInterface`, `WinNestInfrastructure`, `WinNestApp`) + 3 test target (`WinNestDomainTests`, `WinNestUsecaseTests`, `WinNestInfrastructureTests`), không dùng third-party package; exact approved commands: `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Constitution & Governance:** `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED` — `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0 mở 5 path Swift theo A-01); `.sdd/shared_context.md` v2.0.0 (`Project Ownership: team`, `Agent Execution: direct`); `.sdd/constraints/{global,business,safety}.md` (gồm `.sdd/constraints/business.md` §2 về PII masking).
- **Feature liên quan đã khoá trong repo:**
  - `embed-wine`: `SPEC.md` v1.2.2 (`APPROVED & LOCKED`), `PLAN.md` v1.1.0 (`APPROVED`) — `REQ-018` & `NFR-06` quản lý ghi log mỗi phiên (`LogSession`, `LogStorePort`, `FileLogStore`), xoay vòng khi thư mục `Logs/` vượt 50 MiB, giữ khoá `flock` và bỏ qua file log đang bị giữ; `REQ-025` cấm hiển thị chữ "Wine"/logo trên mọi giao diện trừ nội dung log trong màn hình xem log (tiêu đề và nút không có chữ "Wine").
  - `wine-run-exe` (A2): `SPEC.md` v0.2.1 (`APPROVED & LOCKED`) — `REQ-006` cung cấp đường tới log khi phiên kết thúc (trừ phiên bị bỏ output theo `embed-wine#REQ-018`); `REQ-011` cấm hiển thị chữ "Wine" hay logo Wine trên mọi màn hình, trạng thái, thông báo và hộp thoại, **trừ màn hình xem log phải ghi và hiện nội dung log nguyên văn, không che hay sửa tên** (việc che secret theo `embed-wine` mục 5 giữ nguyên).
  - `run-stop-app` (D2), `app-list` (D1), `delete-app` (D5), `wapp-file-association` (C4), `drag-drop-import` (D3), `package-creator` (D4): đều đã khoá SDD; D2 (`REQ-013`) hiển thị đường dẫn nhật ký phiên kết thúc tại trạng thái `Exited`.
- **Feature liên quan chưa có SDD trong repo:** Nhóm `F` của Người 1 (`F3` đọc log đoán lỗi thường gặp, `F4` gợi ý sửa và tự thử lại, `F5` gửi báo cáo khi người dùng đồng ý, `F6` phân tích log bằng AI) chưa có artifact SDD trong repo → D7 giao tiếp với `F3` cục bộ offline qua ranh giới trừu tượng (port kèm stub an toàn cho bản dựng trung gian), đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` khi Người 1 chốt SDD nhóm `F`.
- **Repository evidence & unknown liên quan `log-viewer-diagnostics`:**
  - Repository chưa có `Package.swift` và `Sources/WinNest*` (chờ `embed-wine/T001` và re-approval `.sdd/architecture-profile.md`).
  - Chi tiết thiết kế kỹ thuật port đọc nhật ký tương thích `LogStorePort`/`LogSession` của `embed-wine`, điểm mở từ D2/`wine-run-exe`, port chẩn đoán `F3`, đọc phần đuôi tệp lớn chống symlink (`O_NOFOLLOW`/`realpath`), giải mã UTF-8 thay thế byte lỗi và adapter sao chép `NSPasteboard` giữ `DEFERRED` ở `Q6` cho đến `/sdd-plan`.

---

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Phiên nhật ký (Run Log Session) | Bản ghi nhật ký tương ứng với một lần khởi chạy ứng dụng Windows trong WinNest, gồm siêu dữ liệu nhận diện phiên (thời điểm, tên/nguồn ứng dụng nếu có, trạng thái đang ghi hay đã kết thúc, dung lượng) và nội dung văn bản nhật ký. |
| Kho nhật ký (Log Storage) | Vùng lưu trữ cục bộ do nền tảng chạy quản lý để chứa các tệp nhật ký phiên chạy và xoay vòng theo giới hạn dung lượng; D7 chỉ có quyền đọc trong vùng này. |
| Nội dung nhật ký nguyên văn (Verbatim Log Content) | Toàn bộ chuỗi ký tự đầu ra của phiên chạy được giữ nguyên văn khi hiển thị trên màn hình xem nhật ký (không che hay đổi tên thành phần kỹ thuật bên trong nội dung nhật ký). |
| Lớp che thông tin cá nhân khi sao chép (Copy Redaction Layer) | Bước lọc áp dụng riêng cho bản sao văn bản khi người dùng bấm "Sao chép" đưa ra ngoài (che tên người dùng/đường dẫn cá nhân, email, chuỗi bí mật/mã truy cập), hoàn toàn không thay đổi nội dung hiển thị nguyên văn trên màn hình và không sửa tệp nhật ký gốc. |
| Khung giao diện WinNest (WinNest UI Chrome) | Mọi thành phần giao diện do WinNest tự hiển thị xung quanh nội dung nhật ký: tiêu đề cửa sổ, thanh công cụ, nút bấm, danh sách phiên, nhãn trạng thái, thông báo lỗi và phần trình bày kết quả chẩn đoán. |
| Kết quả chẩn đoán lỗi (Diagnostic Finding) | Thông tin tổng hợp do dịch vụ chẩn đoán cục bộ (`F3`) suy luận ngoại tuyến từ phần nội dung nhật ký đã đọc, gồm mức độ nghiêm trọng, tên/nguyên nhân lỗi dễ hiểu và gợi ý bước kiểm tra thủ công. |
| Ranh giới chẩn đoán lỗi (`F3`) | Điểm giao tiếp trừu tượng cục bộ (offline, không gửi mạng) nhận phần nội dung nhật ký đã đọc của phiên hiện tại và trả về kết quả chẩn đoán lỗi thường gặp (hoặc báo dịch vụ chưa sẵn sàng / lỗi), tách biệt hoàn toàn với quá trình đọc tệp nhật ký. |
| Rút gọn phần hiển thị (Truncated View) | Chế độ chỉ nạp và hiển thị phần đuôi mới nhất của tệp nhật ký vượt ngưỡng tại ranh giới ký tự UTF-8 hợp lệ (ưu tiên đầu dòng gần nhất, không cắt rách ký tự nhiều byte) kèm thông báo rõ đã rút gọn. |

---

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- **Log Session Item (Mục phiên nhật ký):** Định danh phiên, nhãn hiển thị thân thiện (tên ứng dụng hoặc tên tệp nếu xác định được), thời điểm tạo/cập nhật gần nhất, dung lượng hiện có và dấu hiệu phiên còn đang ghi hay đã kết thúc.
- **Log Document Snapshot (Ảnh chụp nội dung nhật ký đang xem):** Phiên đang mở, văn bản hiển thị nguyên văn, cờ đã rút gọn (`Truncated`) hay đầy đủ (`Loaded`), tổng dung lượng gốc và số byte lỗi mã hoá đã thay thế an toàn (nếu có).
- **Diagnostic Summary (Tóm tắt kết quả chẩn đoán):** Danh sách các phát hiện lỗi từ `F3` (mỗi phát hiện gồm mức độ, tiêu đề dễ hiểu, giải thích ngắn gọn và gợi ý bước kiểm tra thủ công chỉ để đọc hiểu), cờ cho biết kết quả có dựa trên phần nhật ký rút gọn (`Truncated`) hay không, thời điểm chẩn đoán và trạng thái dịch vụ.
- **Hai trục trạng thái tách biệt hoàn toàn (không gộp lỗi đọc nhật ký với trạng thái chẩn đoán):**
  - **Trục 1 — Trạng thái đọc nhật ký (Log Reading State):**
    - `Empty`: Chưa có phiên nhật ký nào trong kho nhật ký (hoặc phiên đang chọn có tệp hoàn toàn trống — hiển thị rõ từng trường hợp).
    - `Loading`: Đang mở và đọc nội dung nhật ký của phiên được chọn bất đồng bộ (không khoá giao diện, cho phép huỷ hoặc đổi sang phiên khác).
    - `Loaded`: Đã đọc trọn vẹn nội dung nhật ký của phiên và hiển thị nguyên văn.
    - `Truncated`: Tệp nhật ký vượt ngưỡng đọc trực tiếp nên chỉ hiển thị phần đuôi mới nhất cắt tại ranh giới ký tự UTF-8 hợp lệ (ưu tiên đầu dòng gần nhất), kèm thông báo rõ đã rút gọn và ghi chú phạm vi tìm kiếm/chẩn đoán.
    - `ReadFailed`: Không thể đọc tệp nhật ký (phiên từng bị bỏ đầu ra không có tệp nhật ký, tệp vừa bị xoay vòng/xoá giữa chừng, thiếu quyền đọc, liên kết trỏ ra ngoài kho nhật ký, lỗi I/O); hiển thị lý do an toàn và vẫn cho chọn phiên khác trong danh sách hoặc thử tải lại.
  - **Trục 2 — Trạng thái chẩn đoán lỗi (Diagnostics State — độc lập với Trục 1):**
    - `Idle`: Chưa chạy chẩn đoán (khi chưa có nội dung nhật ký hợp lệ để phân tích).
    - `Diagnosing`: Đang gửi phần nội dung nhật ký đã đọc qua ranh giới chẩn đoán cục bộ (`F3`) bất đồng bộ; nội dung nhật ký vẫn đọc, tìm kiếm và sao chép bình thường trong lúc chờ.
    - `Diagnosed`: Dịch vụ `F3` tìm thấy ít nhất một lỗi thường gặp và trả về danh sách phát hiện kèm gợi ý bước kiểm tra thủ công (hiển thị kèm ghi chú rõ nếu kết quả chỉ dựa trên phần đuôi đã nạp ở `Truncated`).
    - `NoIssueDetected`: Dịch vụ `F3` hoàn tất và không phát hiện mẫu lỗi thường gặp nào trong phần nhật ký đã nạp (hiển thị kèm ghi chú rõ nếu đang ở `Truncated`).
    - `DiagnosisUnavailable`: Dịch vụ chẩn đoán (`F3`) chưa sẵn sàng ở bản dựng trung gian; tách riêng khỏi `DiagnosisFailed` và không ảnh hưởng việc xem nhật ký.
    - `DiagnosisFailed`: Dịch vụ chẩn đoán (`F3`) gặp lỗi hoặc quá hạn; hiển thị thông báo an toàn kèm nút **"Thử lại"** và không ảnh hưởng nội dung nhật ký đang xem.
- **Quy tắc nghiệp vụ cốt lõi:**
  - **Chỉ đọc tuyệt đối (`DATA-01`):** D7 không bao giờ chỉnh sửa, cắt bớt hay xoá tệp nhật ký gốc và không can thiệp cơ chế ghi/xoay vòng của phiên đang chạy.
  - **Tách rõ hai lớp hiển thị nguyên văn vs che PII khi sao chép (`Q4`):** Màn hình xem nhật ký giữ nguyên văn nội dung nhật ký theo ngoại lệ đã khoá; lớp che thông tin cá nhân chỉ áp dụng cho bản sao đưa ra ngoài khi người dùng bấm "Sao chép" (không sửa tệp gốc); mọi khung giao diện WinNest và mô tả chẩn đoán tuyệt đối không chứa tên/biểu tượng lớp tương thích, stack trace nội bộ hay PII ngoài nhật ký gốc.
  - **Độc lập giữa xem nhật ký và chẩn đoán cục bộ (`F3`, `Q5`):** `F3` chạy cục bộ ngoại tuyến (không gửi mạng); khi nhật ký đang ở `Truncated`, D7 truyền phần nội dung đã đọc an toàn sang `F3` và hiển thị ghi chú rõ trên khu vực chẩn đoán rằng kết quả chỉ dựa trên phần nhật ký đã nạp (phần đuôi mới nhất, có thể chưa gồm dòng lỗi ở đầu tệp); mọi trạng thái `DiagnosisUnavailable`/`DiagnosisFailed` không bao giờ chặn việc đọc nhật ký.

---

## Stakeholder và decision maker

- **Người dùng cuối:** Muốn mở nhanh nhật ký phiên vừa chạy hoặc duyệt lại các phiên gần đây, đọc rõ ràng không đơ máy kể cả với tệp rất lớn, tìm kiếm nhanh từ khoá, sao chép chia sẻ hỗ trợ an toàn (đã che thông tin cá nhân mặc định) và hiểu nhanh nguyên nhân lỗi thường gặp qua chẩn đoán cục bộ (`F3`).
- **Người 3 (`hyy04`) — Feature Owner & Decision Maker (D7):** Chịu trách nhiệm phân tích, đặc tả, thiết kế, triển khai và quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `log-viewer-diagnostics`, bảo đảm khớp ranh giới đọc với nền tảng nhật ký (`embed-wine`), điểm mở từ `D2`/`wine-run-exe` và ranh giới trừu tượng sang `F3` của Người 1.

---

## Business, technical và time constraint

- **Ranh giới sạch với nhóm `F` (`F3`–`F6` chưa có SDD trong repo):** D7 chỉ gọi chẩn đoán cục bộ ngoại tuyến `F3` qua ranh giới trừu tượng kèm stub an toàn ở bản dựng trung gian; tuyệt đối không tự viết bộ luật `F3`, không tự sửa/chạy lại (`F4`), không gửi báo cáo mạng (`F5`) và không gọi AI (`F6`).
- **Tương thích kho nhật ký hiện có (`embed-wine`):** Chỉ đọc trên các phiên nhật ký do nền tảng tạo ra; tôn trọng cơ chế xoay vòng 50 MiB và khoá tệp đang ghi (tệp có thể đang được ghi tiếp hoặc bị xoay vòng xoá mất bất cứ lúc nào).
- **An toàn dữ liệu & kiến trúc (`CONSTITUTION.md` `DATA-01`, `ARCH-01`, `SEC-01`, `ENG-01`–`ENG-03`):** Không đi theo liên kết trỏ ra ngoài kho nhật ký; không cắt rách ký tự UTF-8 nhiều byte và không sập khi gặp byte không phải UTF-8 hợp lệ; phân tách rành mạch khung giao diện WinNest không chứa tên/biểu tượng lớp tương thích, hiển thị nguyên văn nội dung nhật ký và lớp che PII khi sao chép; tách rõ 6 target SPM.
- **Chuyển sang bước Clarification-First của `/sdd-spec` (không nhồi vào Context):**
  - **Số phiên tối đa trong danh sách phiên gần đây** (`Q1`, sắp mới nhất trước).
  - **Ngưỡng dung lượng đuôi đọc trực tiếp** cho chế độ `Truncated` (`Q2`) và giới hạn thời gian đọc tệp (`NFR`).
  - **Bộ mẫu che PII cụ thể khi bấm "Sao chép"** (`Q4`: tên người dùng/đường dẫn thư mục cá nhân, email, chuỗi bí mật/mã truy cập theo `.sdd/constraints/business.md` §2).
  - **Giới hạn thời gian chờ (timeout) cho chẩn đoán `F3`** (`Q5`) và hành vi huỷ kết quả về muộn khi đổi phiên hoặc bấm "Làm mới".
  - Xử lý byte không phải UTF-8 hợp lệ hoặc ký tự điều khiển gây vỡ giao diện trong tệp nhật ký; race khi tệp bị xoay vòng/xoá giữa lúc tải hoặc đổi phiên nhanh liên tiếp; hành vi tìm kiếm từ khoá (không phân biệt hoa/thường, từ khoá rỗng, nhiều kết quả) và đường dẫn/tên ứng dụng tiếng Việt có dấu, khoảng trắng.

---

## Open questions và disposition

| # | Câu hỏi nghiệp vụ | Quyết định đã chốt / Hướng xử lý | Disposition | Decision owner |
| :--- | :--- | :--- | :--- | :--- |
| Q1 | **Điểm vào và phạm vi duyệt phiên nhật ký** | Chọn **(A)**: hỗ trợ cả hai điểm vào — mở thẳng một phiên nhật ký cụ thể (nhận tham chiếu từ D2 / luồng chạy ứng dụng) **và** duyệt danh sách các phiên gần đây (sắp mới nhất trước, có giới hạn số phiên hiển thị chốt ở `SPEC.md`). Khi phiên yêu cầu không có tệp nhật ký (bị bỏ đầu ra theo `wine-run-exe#REQ-006`) hoặc vừa bị xoay vòng xoá mất: báo rõ ràng không sập ứng dụng và vẫn cho chọn phiên khác trong danh sách. | **RESOLVED** | Người 3 (`hyy04`) |
| Q2 | **Chiến lược hiển thị tệp nhật ký rất lớn và cập nhật phiên đang được ghi** | Chọn **(A)**: tệp vượt ngưỡng hiển thị trực tiếp thì chỉ đọc phần đuôi mới nhất tại **ranh giới ký tự UTF-8 hợp lệ (ưu tiên đầu dòng gần nhất, không cắt rách ký tự nhiều byte)** kèm nhãn `Truncated`; cập nhật phiên đang ghi bằng nút **"Làm mới"** thủ công (đọc lại phần đuôi mới nhất nhất quán). | **RESOLVED** | Người 3 (`hyy04`) |
| Q3 | **Tiện ích thao tác trên màn hình xem nhật ký bản đầu** | Chọn **(A)**: bản đầu hỗ trợ tìm kiếm từ khoá trong **phần nội dung nhật ký đang hiển thị** (ghi chú rõ khi `Truncated` chỉ tìm trên phần đã nạp) và nút **"Sao chép"** nội dung nhật ký. | **RESOLVED** | Người 3 (`hyy04`) |
| Q4 | **Ranh giới hiển thị nguyên văn và bảo vệ thông tin cá nhân (`SEC-01`) khi bấm "Sao chép"** | Chọn **(A)**: tách rõ hai lớp không mâu thuẫn `wine-run-exe#REQ-011` — nội dung hiển thị trên màn hình xem nhật ký giữ **nguyên văn**; lớp che thông tin cá nhân thứ hai **chỉ áp dụng khi người dùng bấm "Sao chép" đưa ra ngoài** (mặc định che tên người dùng/đường dẫn thư mục cá nhân, email, chuỗi bí mật/mã truy cập theo `.sdd/constraints/business.md` §2; chốt bộ mẫu che cụ thể ở `SPEC.md`, không sửa tệp nhật ký gốc). | **RESOLVED** | Người 3 (`hyy04`) |
| Q5 | **Hành vi khi dịch vụ chẩn đoán (`F3`) chưa sẵn sàng, gặp lỗi/quá hạn và khi tệp bị rút gọn (`Truncated`)** | Chốt: `F3` là dịch vụ cục bộ ngoại tuyến (không gửi mạng). Khi `F3` chưa sẵn sàng trong bản dựng trung gian → khu vực chẩn đoán hiện `DiagnosisUnavailable` và người dùng vẫn xem đầy đủ nhật ký; khi `F3` lỗi/quá hạn → `DiagnosisFailed` kèm nút **"Thử lại"**; khi `Diagnosed` → chỉ hiển thị nguyên nhân và gợi ý kiểm tra thủ công (không tự thực thi sửa lỗi `F4`). Khi nhật ký ở `Truncated`, D7 truyền phần nội dung đã đọc an toàn sang `F3` và hiển thị ghi chú rõ trên khu vực chẩn đoán rằng kết quả chỉ dựa trên phần nhật ký đã nạp (phần đuôi mới nhất, có thể chưa gồm dòng lỗi ở đầu tệp). | **RESOLVED** | Người 3 (`hyy04`) |
| Q6 | **Chi tiết kỹ thuật port đọc nhật ký, port chẩn đoán `F3`, đọc đuôi tệp lớn chống symlink & clipboard** | Chốt chữ ký các protocol trong `WinNestUsecase` tương thích `LogStorePort`/`LogSession` của `embed-wine` và điểm mở từ D2/`wine-run-exe`, thiết kế port chẩn đoán `F3` kèm stub an toàn, kỹ thuật đọc phần đuôi tệp lớn không đi theo symlink (`O_NOFOLLOW`/`realpath`), giải mã UTF-8 thay thế byte lỗi và adapter sao chép `NSPasteboard` tại `PLAN.md`. Không chặn viết `SPEC.md`. | **DEFERRED** — chốt ở `/sdd-plan` | Người 3 (`hyy04`) |

Không có câu hỏi material nào bị bỏ trống disposition hoặc do Agent tự giả định.

---

## Methodology Profile

- Depth: DETAILED
- Rationale: D7 (`log-viewer-diagnostics`) quản lý đồng thời hai trục trạng thái độc lập (đọc nhật ký `Empty`/`Loading`/`Loaded`/`Truncated`/`ReadFailed` và chẩn đoán lỗi `Idle`/`Diagnosing`/`Diagnosed`/`NoIssueDetected`/`DiagnosisUnavailable`/`DiagnosisFailed`), làm việc trực tiếp với tệp nhật ký cục bộ lớn/đang ghi/có thể bị xoay vòng, giữ ranh giới bảo mật hai lớp giữa ngoại lệ hiển thị nguyên văn trên màn hình xem nhật ký với cấm lộ tên lớp tương thích trên khung UI và che PII mặc định khi sao chép (`SEC-01`, `DATA-01`), đồng thời tích hợp qua ranh giới trừu tượng với `embed-wine`, `D2`/`wine-run-exe` và dịch vụ chẩn đoán cục bộ `F3`. Mức `DETAILED` bảo đảm `SPEC.md` có đủ 8 thành phần, bảng trạng thái đầy đủ cho cả hai trục, error contract và tiêu chí kiểm chứng chặt chẽ.
- Risk posture: elevated
- High-risk review route: `Human Final Review` bắt buộc qua `/sdd-review` cho mọi artifact, kiểm soát chặt chế độ chỉ đọc (`DATA-01`), chặn liên kết thoát kho nhật ký & ranh giới hai lớp hiển thị nguyên văn / che PII khi sao chép (`SEC-01`), và Human checkpoint trước khi chạy kiểm thử tay trên macOS.
- Unresolved-decision owner: Người 3 (`hyy04`) cho toàn bộ `Q1`–`Q6` (hiện không còn câu `BLOCKING`; chỉ còn `Q6` `DEFERRED` đến `/sdd-plan`).

---

## Describe-back record

- WHAT understood: Xây dựng chức năng D7 (`log-viewer-diagnostics`) — màn hình xem nhật ký phiên chạy ở chế độ chỉ đọc hỗ trợ cả mở thẳng một phiên cụ thể lẫn duyệt danh sách các phiên gần đây (`Q1`), đọc phần đuôi mới nhất tại ranh giới UTF-8 hợp lệ ưu tiên đầu dòng cho tệp lớn (`Truncated`) và làm mới thủ công cho phiên đang ghi (`Q2`), tìm kiếm từ khoá trên phần đang hiển thị và sao chép có lớp che PII mặc định đưa ra ngoài mà vẫn giữ nguyên văn trên màn hình xem (`Q3`, `Q4`), đồng thời hiển thị kết quả chẩn đoán lỗi cục bộ ngoại tuyến qua ranh giới trừu tượng `F3` tách biệt hoàn toàn với đọc nhật ký và có ghi chú rõ khi chẩn đoán trên phần rút gọn (`Q5`).
- WHY understood: Giúp người dùng mở xem nhật ký sự cố nhanh chóng, không đơ máy hay làm hỏng tệp gốc, hiểu nhanh nguyên nhân lỗi thường gặp qua chẩn đoán cục bộ và sao chép gửi hỗ trợ an toàn.
- Definition of Done understood: (1) Hỗ trợ đủ 2 điểm vào (`Q1`), trạng thái rỗng, báo rõ không sập khi phiên không có tệp nhật ký hoặc bị xoay vòng xoá mất (vẫn cho chọn phiên khác), tuyệt đối chỉ đọc (`DATA-01`); (2) Nội dung nhật ký nguyên văn trên màn hình, khung UI WinNest và chẩn đoán không lộ tên/biểu tượng lớp tương thích, stack trace nội bộ hay PII ngoài nhật ký gốc; (3) Đọc chịu lỗi với phần đuôi UTF-8/đầu dòng (`Truncated`), nút "Làm mới" thủ công (`Q2`), byte lỗi UTF-8, thiếu quyền, xoay vòng giữa chừng, chặn liên kết thoát kho nhật ký; (4) Tìm kiếm trong phần đang hiển thị (ghi chú phạm vi khi `Truncated`) và nút "Sao chép" che PII mặc định không sửa tệp gốc (`Q3`, `Q4`); (5) Khu vực chẩn đoán cục bộ `F3` độc lập hoàn toàn (`DiagnosisUnavailable`/`DiagnosisFailed` + "Thử lại"), ghi chú rõ khi dựa trên phần rút gọn, chỉ gợi ý thủ công không tự sửa (`Q5`).
- Boundaries and exclusions understood: Chỉ làm D7 (duyệt/mở phiên chỉ đọc, hiển thị nguyên văn + đọc đuôi an toàn + làm mới thủ công, tìm kiếm phần đang nạp + sao chép che PII mặc định, hiển thị kết quả chẩn đoán cục bộ `F3` tách trục trạng thái, giữ sạch khung UI WinNest). Loại trừ hoàn toàn cơ chế ghi/xoay vòng nhật ký (`A8`), bộ luật chẩn đoán (`F3`), tự sửa và tự thử lại (`F4`), gửi báo cáo mạng (`F5`), phân tích AI (`F6`), auto-tail/tìm kiếm toàn tệp ngoài phần đã nạp, `D1`–`D6`, `C4`, `D8`/`D9` và `G1`–`G4`.
- Assumptions and unknowns:
  - Không còn câu hỏi `BLOCKING` nào trước `/sdd-spec` (`Q1`–`Q5` đều đã `RESOLVED`).
  - `Q6` (`DEFERRED` đến `/sdd-plan`): thiết kế kỹ thuật port đọc nhật ký tương thích `LogStorePort`/`LogSession`, điểm mở từ D2/`wine-run-exe`, port chẩn đoán `F3` + stub an toàn, đọc đuôi tệp lớn chống symlink và adapter `NSPasteboard`.
  - Các mốc định lượng cụ thể chuyển sang Clarification-First của `/sdd-spec`: số phiên tối đa trong danh sách, ngưỡng dung lượng đuôi đọc trực tiếp, bộ mẫu che PII cụ thể khi sao chép, timeout chẩn đoán `F3`, cùng các edge case byte lỗi UTF-8, xoay vòng/đổi phiên nhanh và tìm kiếm từ khoá/Unicode.
- Material questions and disposition: `Q1`–`Q5` `RESOLVED`; `Q6` `DEFERRED` (chốt ở `/sdd-plan`).
- Consistency check: Đã đối chiếu toàn tệp với `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0, `.sdd/constraints/business.md` §2, `embed-wine` v1.2.2/v1.1.0, `wine-run-exe` v0.2.1 và `run-stop-app`/`app-list`/`delete-app` v1.0.0. `Intent Packet`, `Domain glossary`, `Entity / trạng thái` và `Q1`–`Q5` hoàn toàn nhất quán với các quyết định đã chốt và giữ thuần mức nghiệp vụ (không đưa tên thư mục, class, port hay API kỹ thuật), tách bạch rõ hai trục trạng thái độc lập (5 trạng thái đọc nhật ký và 6 trạng thái chẩn đoán lỗi), và `Definition of Done` không chứa tiêu chí quy trình SDD.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/log-viewer-diagnostics/CONTEXT.md` v0.1.0 (`DRAFT`, cập nhật chốt toàn bộ `Q1`–`Q5` thành `RESOLVED`, giữ `Q6` `DEFERRED`, làm rõ `F3` cục bộ offline & ghi chú chẩn đoán khi `Truncated`, `Depth: DETAILED`, `Risk posture: elevated`)
- Recommendation: Người 3 (`hyy04`) phê duyệt `.sdd/features/log-viewer-diagnostics/CONTEXT.md` v0.1.0 bằng `/sdd-review --feature=log-viewer-diagnostics --artifact=context --status=APPROVED ...` để mở khoá chuyển sang `/sdd-spec --feature=log-viewer-diagnostics` (bắt đầu bằng Clarification-First chốt 4 nhóm mốc định lượng & các edge case).
- Evidence: Chỉ đạo chốt `Q1`–`Q5`, làm rõ `F3` cục bộ offline và ghi chú chẩn đoán khi `Truncated` ngày 2026-12-07; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`); `CONSTITUTION.md` v2.1.0; `.sdd/constraints/business.md` §2; `.sdd/features/embed-wine/{SPEC,PLAN}.md` (`REQ-018`, `REQ-025`, `NFR-06`); `.sdd/features/wine-run-exe/SPEC.md` v0.2.1 (`REQ-006`, `REQ-011`); `.sdd/features/{run-stop-app,app-list,delete-app}/SPEC.md` v1.0.0.
- Risks and assumptions: (1) Nhóm `F` (`F3`–`F6`) chưa có SDD trong repo nên D7 dùng ranh giới trừu tượng cục bộ kèm `DiagnosisUnavailable` ở bản dựng trung gian; (2) Khi tệp ở `Truncated`, kết quả chẩn đoán chỉ dựa trên phần đuôi đã nạp và có ghi chú rõ để tránh hiểu nhầm là đã phân tích toàn tệp; (3) Số phiên tối đa, ngưỡng dung lượng đuôi đọc trực tiếp, bộ mẫu che PII khi sao chép và timeout `F3` sẽ được chốt ở Clarification-First của `/sdd-spec`.
- Alternatives considered: (1) Che PII ngay trên màn hình xem nhật ký — bị loại theo Q4 để không mâu thuẫn ngoại lệ hiển thị nguyên văn của `wine-run-exe#REQ-011`; (2) Auto-tail liên tục cho phiên đang ghi — bị loại theo Q2 để giữ đơn giản KISS và tránh nhảy cuộn khi đọc; (3) Gộp trạng thái `DiagnosisUnavailable` vào lỗi đọc nhật ký — bị loại để đảm bảo luôn xem được nhật ký khi `F3` chưa có.
- Required human decision: Người 3 (`hyy04`) kiểm tra lại `CONTEXT.md` v0.1.0 sau khi chốt `Q1`–`Q5` và ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet CONTEXT.md v0.1.0 cho log-viewer-diagnostics (D7): Depth DETAILED, Risk posture elevated; chot Q1-Q5 RESOLVED (mo thang 1 phien + danh sach phien gan day, doc duoi hop le UTF-8 + lam moi thu cong, tim kiem tren phan da nap + sao chep che PII mac dinh chi cho clipboard, tach DiagnosisUnavailable khoi xem log va ghi chu chan doan tren phan Truncated)
- Reviewer: hyy04
- Reviewed at: 2026-12-07T15:15:27+07:00
- Follow-up: /sdd-spec --feature=log-viewer-diagnostics
