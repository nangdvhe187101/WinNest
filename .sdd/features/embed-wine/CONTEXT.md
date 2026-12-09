# CONTEXT — embed-wine

# Version: 0.2.0 (DRAFT)
# Status: PENDING HUMAN REVIEW
# Feature: embed-wine
# Ngày tạo: 2026-12-04
# Cập nhật: 2026-12-05 (ẩn tên và logo Wine với người dùng, D1a)

---

## Intent Packet

- WHAT: Người dùng macOS cài WinNest xong, lần đầu mở app thì WinNest tự tải và cài Wine — không phải tự tìm file, tự gõ lệnh. Từ lần sau dùng được không cần mạng. Trên máy thử, mở WinNest chạy được Notepad có sẵn trong Wine, sau đó Notepad++, và khi có lỗi thì xem được log.
- WHY: Người dùng Mac muốn dùng phần mềm Windows nhưng không biết cài và cấu hình Wine. Việc cài thủ công (tải archive, giải nén, đặt biến môi trường, tạo prefix) nằm ngoài khả năng của người dùng cuối.
- Definition of Done:
  - Trên máy thử (M1 Pro), cài WinNest xong, lần đầu mở app WinNest tự tải và cài Wine — không gõ lệnh terminal nào.
  - Hiển thị tiến trình tải; mất mạng hoặc lỗi thì báo rõ và cho thử lại.
  - Kiểm tra file tải về đúng và đủ trước khi cài.
  - Từ lần hai trở đi mở được Notepad (có trong Wine) không cần mạng.
  - Mở được Notepad++ sau Notepad.
  - Máy chip Apple thiếu Rosetta: WinNest hỗ trợ cài Rosetta hoặc hiện hướng dẫn nếu không tự cài được.
  - Khi Wine hoặc app lỗi, có log xem được (đường dẫn cụ thể do Spec xác định).
  - Giữ được bản Wine cũ để quay lại khi bản mới gây lỗi (cơ chế pin/hold version).
  - Trước khi tải, hiển thị dung lượng file và kiểm tra chỗ trống đủ; thiếu thì báo rõ.
  - Người dùng không thấy chữ "Wine" hay logo Wine trên màn hình, thông báo và hộp thoại của WinNest thuộc feature này; nội dung log là ngoại lệ.
- Boundaries (bao gồm):
  - Wine runtime do WinNest tải về lần đầu từ GitHub Releases của repo WinNest; địa chỉ tải phải thay đổi được sau này (không hardcode).
  - Bản Wine là bản Gcenx nhóm đã thử, ghim đúng một phiên bản cụ thể.
  - Hỗ trợ Mac chip Apple (M1 Pro, qua Rosetta 2 khi cần); Mac Intel chưa có máy thử trong giai đoạn này.
  - Thư viện ngoài Wine cần (GStreamer, Mono, Gecko…) được đóng gói kèm hoặc hướng dẫn tự cài.
  - macOS thấp nhất theo yêu cầu của bản Wine đang dùng; chỉ cam kết bản nhóm đã thử.
  - Tải một lần; từ lần sau dùng không cần mạng.
  - Ẩn tên và logo Wine với người dùng (D1a): áp dụng cho màn hình, thông báo và hộp thoại của WinNest thuộc feature này. Với người dùng, Wine được gọi là "thành phần tương thích", phiên bản chỉ hiện số. Nội dung log giữ nguyên văn; output của lệnh xem phiên bản cũng được coi là log, chỉ xem trong màn hình log, còn tiêu đề và nút của màn hình đó không có chữ "Wine".
- Exclusions (chưa làm, ghi rõ để khỏi nhầm scope):
  - Tự build Wine từ mã nguồn (sau này nhóm tự build — mục tiêu tương lai, không phải feature này).
  - Chuyển app Windows thành app Mac riêng (feature khác).
  - Giao diện quản lý phức tạp (management UI).
  - Hộp thoại do lớp tương thích tự hiện khi chuẩn bị môi trường hoặc khi chương trình sập: thuộc `wine-run-exe` REQ-012, ở đây chỉ tham chiếu.
  - Tên và icon mà macOS hiện trên Dock, Cmd+Tab, menu trên cùng; icon của Notepad đi kèm Wine: giới hạn đã biết (mục dưới).
  - Trang Giấy phép (nơi được nêu tên Wine theo LGPL): feature riêng, làm trước phát hành.
- Decision owner: Human project owner (người ra lệnh /sdd-context này).

## Bối cảnh kỹ thuật đã được duyệt (không phải giả định của Context)

- Ngôn ngữ/stack: Swift + SwiftUI, RFC-001 đã APPROVED ngày 2026-12-04, CONSTITUTION.md v2.0.0.
- Kiến trúc: Clean Architecture theo ARCH-01 mới (module độc lập, không path cứng).
- Wine runtime: bản build sẵn của Gcenx, tải lần đầu từ GitHub Releases WinNest; dùng chung một bản cho các app sau này (quyết định từ phiên phân tích đã duyệt); giai đoạn thử dùng bản phát triển mới nhất Gcenx đã build, ghim đúng một phiên bản.
- Phát hành ngoài App Store (Developer ID).
- Không làm D3DMetal/GPTK ở giai đoạn này.

## Giới hạn đã biết về việc ẩn tên

Theo kiểm chứng ghi ở `wine-run-exe` SPEC, mục "Giới hạn đã biết":

- Tên "wine" trên Dock, Cmd+Tab và tên "Wine", `Hide Wine`, `Quit Wine` ở menu trên cùng: chưa đạt, chưa có feature nhận.
- Notepad đi kèm Wine hiện icon có ly rượu vang trên Dock.

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Wine | Lớp tương thích chạy chương trình Windows trên macOS; ở đây là bản binary build sẵn, dùng như chương trình riêng. |
| Thành phần tương thích | Tên dùng với người dùng để chỉ Wine runtime. |
| Wine runtime | Cây thư mục Wine hoàn chỉnh do Gcenx build, một bản duy nhất, dùng chung. |
| Gcenx | Nguồn phát hành bản build Wine cho macOS. |
| Rosetta 2 | Lớp dịch của macOS cho phép chạy binary x86_64 trên chip Apple. |
| Bottle (WINEPREFIX) | Thư mục cấu hình + "ổ đĩa ảo" riêng cho từng môi trường Windows. |
| Thư viện ngoài | GStreamer, Mono, Gecko… Wine cần khi chạy; đóng gói kèm hoặc hướng dẫn tự cài. |
| Log | Bản ghi stdout/stderr của Wine và app, xem được khi lỗi. |
| Runtime pin/hold | Cơ chế giữ bản Wine cũ để rollback khi bản mới gây lỗi. |

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- Wine Runtime: version, nguồn, trạng thái (đang dùng / giữ lại để rollback / bỏ).
- Bottle: danh sách app từng chạy, cấu hình từng app.
- Log session: gắn với một lần chạy, có rotation/giới hạn dung lượng.

## Stakeholder và decision maker

- Người dùng cuối: muốn chạy phần mềm Windows không biết kỹ thuật; không tự tải hay cài Wine.
- Nhóm 4 người: 1 người có Mac M1 Pro, xây khung Swift trước rồi hướng dẫn lại (rủi ro R6/R7 của RFC-001).
- Human project owner: quyết định các câu hỏi mở còn deferred (Q2, Q3).

## Business/technical constraint

- Hạn dự án dưới 1 tháng.
- Chỉ 1/4 người có Mac chạy Xcode → CI macOS là nơi build/test chính.
- Không chép mã nguồn Wine vào repo; Wine là chương trình ngoài được quản lý.

## Open questions và disposition

| # | Câu hỏi | Disposition |
| :--- | :--- | :--- |
| Q1 | Wine nằm sẵn trong bộ cài hay tải ở lần mở đầu? | RESOLVED — tải khi lần đầu mở app. Nguồn: GitHub Releases của repo WinNest (chưa dựng server riêng); địa chỉ tải phải thay đổi được sau này. Bản Wine ghim đúng một phiên bản Gcenx nhóm đã thử. Hiện tiến trình tải; lỗi/mất mạng thì báo rõ và cho thử lại; kiểm tra file đúng và đủ trước khi cài; tải một lần, các lần sau không cần mạng. |
| Q2 | Dung lượng cài đặt/tải chấp nhận được? | DEFERRED — chưa đặt ngưỡng. Đo dung lượng file tải và sau cài ở bản thử đầu, rồi quyết. Yêu cầu đã chốt: trước khi tải hiển thị dung lượng; thiếu chỗ trống thì báo rõ. |
| Q3 | Giấy phép phân phối Wine (LGPL-2.1), GStreamer, Mono, Gecko và thư viện đi kèm | DEFERRED — không chặn phát triển; chặn đăng công khai. Đã biết: Wine LGPL-2.1 cho phép phân phối lại kèm điều kiện (văn bản giấy phép, ghi nhận, mã nguồn đúng phiên bản, công bố sửa đổi nếu có). GStreamer/Mono/Gecko chưa rà. Phải hoàn thành trước khi phát hành. |
| Q4 | Nhóm có những máy nào để thử | RESOLVED — máy thử là M1 Pro (Apple Silicon). Mac Intel chưa có máy; scope kiểm chứng DoD giới hạn ở Apple Silicon giai đoạn này. |
| Q5 | V1/V4 RFC-001 (binary `wine` vs `wine64`, bố cục archive Gcenx) | DEFERRED đến trước khi duyệt PLAN.md (gate RFC-001 §5). |
| Q6 | V2 (notarization) | DEFERRED đến trước khi phát hành. |
| Q7 | Yêu cầu ẩn tên Wine có áp dụng cho `embed-wine` không? | RESOLVED — có (D1a, Human quyết ở `wine-run-exe`; xác nhận lại ngày 2026-12-05). Câu thay "Wine không khởi động được" là "WinNest chưa khởi chạy được phần mềm Windows" (D2a). |
| Q8 | Tên "wine" trên Dock, Cmd+Tab, menu trên cùng và icon của Notepad đi kèm Wine | DEFERRED — chưa đạt, chưa có feature nhận; phải quyết trước khi phát hành. |

Không có câu hỏi material nào được tự trả lời bằng giả định của Agent.

## Methodology Profile

- Depth: DETAILED
- Rationale: Feature tích hợp chương trình ngoài lớn (Wine), hai kiến trúc CPU, ràng buộc giấy phép, chạy process và filesystem — nhiều rủi ro thật nhưng chưa chạm public API hay dữ liệu nhạy cảm.
- Risk posture: elevated
- High-risk review route: Human Final Review qua /sdd-review; rủi ro giấy phép (Q3) cần review riêng trước phát hành.
- Unresolved-decision owner: Human project owner (Q1–Q4, Q8).

## Describe-back record

- WHAT understood: Sau khi cài, lần đầu mở app WinNest tự tải Wine (GitHub Releases, ghim đúng một phiên bản Gcenx nhóm đã thử) — người dùng không tự tìm file, không gõ lệnh. Có tiến trình tải, báo lỗi rõ và cho thử lại, kiểm tra file trước khi cài. Từ lần sau dùng không cần mạng.
- WHY understood: Người dùng cuối không đủ kỹ năng tự cài/config Wine; WinNest gánh phần đó.
- Definition of Done understood: lần đầu tải và cài Wine thành công; từ lần hai mở được Notepad (trong Wine) rồi Notepad++ không cần mạng; Rosetta thiếu thì được hỗ trợ cài hoặc hướng dẫn; log xem được; giữ được bản Wine cũ; trước khi tải hiện dung lượng và kiểm tra chỗ trống.
- Boundaries and exclusions understood: người dùng không thấy tên và logo Wine trên màn hình, thông báo, hộp thoại của WinNest thuộc feature này, trừ nội dung log; hộp thoại tự hiện thuộc `wine-run-exe`; Dock, Cmd+Tab, menu chưa đạt. Không tự build Wine, không tạo app Mac riêng, không làm management UI. Wine là chương trình ngoài dùng chung, không sao chép mã. Nguồn tải qua GitHub Releases WinNest, địa chỉ thay đổi được. Máy thử là M1 Pro; Mac Intel chưa có máy thử (deferred).
- Assumptions and unknowns: Q1/Q4 RESOLVED; Q2 (ngưỡng dung lượng) DEFERRED — đo ở bản thử đầu rồi quyết; Q3 (giấy phép) DEFERRED — chặn đăng công khai, không chặn phát triển; Q5 (V1/V4 RFC-001) DEFERRED đến trước PLAN; Q6 (V2 notarization) DEFERRED đến trước phát hành; Q7 (ẩn tên) RESOLVED; Q8 (Dock, menu, icon Notepad) DEFERRED, quyết trước phát hành.
- Material questions and disposition: Q1 RESOLVED, Q2 DEFERRED, Q3 DEFERRED (chặn phát hành), Q4 RESOLVED, Q5–Q6 DEFERRED theo gate RFC-001, Q7 RESOLVED, Q8 DEFERRED.
- Consistency check: Intent Packet không chứa solution kỹ thuật; các quyết định kỹ thuật duyệt trước (Swift, shared runtime, Gcenx, tải first-run) được ghi làm constraint đã duyệt, không phải requirement mặc định; khớp glossary; không mâu thuẫn CONSTITUTION.md v2.0.0 (tại thời điểm tạo v0.1.0); điểm chưa khớp từ v0.2.0: SPEC v1.1.0 còn trích câu "Wine không khởi động được" ở REQ-020, bảng Error Handling, AC-28 cho tới khi được cập nhật; câu "cài xong là có sẵn Wine" đã sửa thành "tải ở lần mở đầu" nhất quán toàn file.

---

## Quyết định chuyển cho SPEC, PLAN, TASKS

Human đồng ý ngày 2026-12-05. Ghi ở đây để các lượt `/sdd-update` sau thực hiện; chưa artifact nào trong số đó được sửa.

| Nơi áp dụng | Quyết định |
| :--- | :--- |
| SPEC | Bump `minor`, 1.1.0 → 1.2.0. Thêm REQ-025 và AC-38 cho yêu cầu ẩn tên; thay 3 chỗ trích "Wine không khởi động được" (REQ-020, bảng Error Handling, AC-28) bằng câu D2a; không viết lại từng REQ. |
| SPEC | REQ-017 khi khởi chạy thất bại dùng cùng câu D2a, khớp `wine-run-exe` REQ-007. |
| SPEC | Hộp thoại tự hiện chỉ tham chiếu `wine-run-exe` REQ-012; Dock, Cmd+Tab, menu ghi giới hạn đã biết, không thêm yêu cầu. Ghi chú giao diện chọn file `.exe` thuộc `wine-run-exe`. |
| TASKS | Tách T016: phần tải, cài, runtime hỏng thử ngay; AC-13, AC-14 chờ `wine-run-exe` T011. Ghi rõ `embed-wine` chưa được coi là hoàn tất khi AC-13, AC-14 chưa thử, và hai AC này phải thử trước phát hành. |
| PLAN, TASKS | Task mới T013c (Infrastructure) cho adapter của `LogStorePort`, `DiskSpacePort`, `ClockPort`, `ReleaseCatalogPort`; quá 4 giờ thì tách thành nhiều task. Ghi rõ đây là thay đổi so với Q3 đã duyệt ở TASKS `wine-run-exe` ("thêm vào T009 hoặc T013b"). |
| `.sdd/reviews/embed-wine-pending-changes.md` | Ghi thêm `ReleaseCatalogPort` vào mục thiếu adapter. |

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: thêm ràng buộc sản phẩm "người dùng không thấy tên và logo Wine" (D1a) vào Definition of Done, Boundaries, Exclusions; thêm giới hạn đã biết, thuật ngữ "thành phần tương thích", câu hỏi Q7, Q8. WHAT và WHY không đổi.
- Spec revision required: yes. Evidence: SPEC v1.1.0 trích "Wine không khởi động được" ở REQ-020, bảng Error Handling, AC-28; không có requirement nào buộc ẩn tên; `wine-run-exe` CONTEXT v0.2.0 ghi yêu cầu ẩn tên áp dụng cả cho `embed-wine`.
- Feature Lock boundary affected: Feature Lock nằm ở SPEC; sẽ xét khi cập nhật SPEC. Phạm vi chức năng của Context không thêm luồng mới.
- Material state-change classification: none. Không đổi shared contract, schema, quyền hay cấu hình runtime.
- Downstream artifacts invalidated: review của CONTEXT v0.1.0; SPEC v1.1.0, PLAN, TASKS phải cập nhật và duyệt lại. Chưa có code hay test.
- Required trace, test, and sync actions: `/sdd-trace` N/A (chưa có code); `/sdd-sync --feature=embed-wine` (registry chưa phản ánh Context v0.2.0).
- Review follow-up: Human review CONTEXT v0.2.0 bằng `/sdd-review --feature=embed-wine --artifact=context`, rồi `/sdd-update --artifact=spec --bump=minor`.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/embed-wine/CONTEXT.md` v0.2.0 (thêm ràng buộc ẩn tên và logo Wine)
- Recommendation: Duyệt CONTEXT v0.2.0, rồi cập nhật SPEC với bump `minor`.
- Evidence: quyết định D1a, D2a (`wine-run-exe` PLAN mục 2.1); Human đồng ý 8 đề xuất và hai bổ sung ngày 2026-12-05; rà SPEC v1.1.0 (3 chỗ trích "Wine không khởi động được"); `wine-run-exe` SPEC REQ-011, REQ-012 và mục "Giới hạn đã biết"; `.sdd/reviews/embed-wine-pending-changes.md`.
- Risks and assumptions: Yêu cầu ẩn tên chỉ đạt trong phạm vi giao diện của WinNest; Dock, Cmd+Tab, menu và icon Notepad vẫn lộ (Q8). Hộp thoại tự hiện phụ thuộc `wine-run-exe`; chạy chương trình trước khi có phần chuẩn bị của feature đó có thể hiện cửa sổ tên Wine. Chưa kiểm thông báo hệ thống của macOS và hướng dẫn cài thư viện có nhắc tên Wine hay không.
- Alternatives considered: Không sửa Context, chỉ truy vết qua `wine-run-exe` (không chọn: đây là ràng buộc mới của chính `embed-wine`).
- Required human decision: Approve hoặc REVISE CONTEXT v0.2.0.

## Human Final Review

- Status: APPROVED
- Decision: Duyet CONTEXT embed-wine v0.2.0: an ten va logo Wine voi nguoi dung, tru noi dung log; chap nhan cac quyet dinh chuyen cho SPEC, PLAN, TASKS
- Reviewer: nang
- Reviewed at: 2026-12-05T08:46:44+07:00
- Follow-up: Chay sdd-sync, roi sdd-update SPEC embed-wine bump minor

Lần duyệt trước (v0.1.0): APPROVED, nang, 2026-12-04, "Duyệt bối cảnh và phạm vi nhúng Wine: tải ở lần mở đầu, dùng bản Gcenx, hoàn thành nghĩa vụ giấy phép trước khi đăng công khai"; hết hiệu lực do cập nhật v0.2.0.
