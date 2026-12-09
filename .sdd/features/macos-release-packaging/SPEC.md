# SPEC — macos-release-packaging

# Version: 1.0.0
# Status: APPROVED & LOCKED
# Feature: macos-release-packaging
# Owner: Người 3 (hyy04)
# Depth: DETAILED
# Risk posture: elevated
# Architecture Profile: .sdd/architecture-profile.md v2.0.0 (APPROVED)
# Constitution: CONSTITUTION.md v2.1.0 (LOCKED & APPROVED)
# Ngày tạo: 2026-12-08

---

## 1. Context & Goal

Feature `macos-release-packaging` (`G1`–`G4`) đặc tả quy trình, tiêu chuẩn đầu ra và hệ thống cổng kiểm định để đóng gói, ký ad-hoc, tạo ảnh đĩa `.dmg` và kiểm thử trên môi trường macOS sạch cho bản phát hành độc lập của WinNest trên macOS Apple Silicon (`arm64`, từ macOS 26.0 trở lên), kế thừa từ [CONTEXT.md](./CONTEXT.md) v0.1.0 (`APPROVED`, `hyy04`, `2026-12-08T15:58:25+07:00`).

- **Methodology Profile:** `Depth: DETAILED` · `Risk posture: elevated` · `High-risk review route`: `Human Final Review` bắt buộc qua `/sdd-review` cho mọi artifact; dừng bắt buộc trước `/sdd-plan`/`/sdd-tasks` đến khi công cụ đóng gói được kiểm chứng/duyệt lại trong Architecture Profile; không áp dụng ngoại lệ `ENG-03` cho lệnh ký/notarize/publish; Human trực tiếp duyệt biên bản `G4` và giữ quyền phát hành · `Decision owner`: Người 3 (`hyy04`).
- **Ranh giới Architecture Profile & planning blockers:** Baseline Swift 6 + SwiftUI, macOS Apple Silicon (`arm64`, deployment target `macOS 26.0`, Mac Intel deferred theo `embed-wine`), Clean Architecture 6 SPM target + 3 test target (`ARCH-01`). **Planning blockers (dừng trước `/sdd-plan` và `/sdd-tasks`):** `embed-wine/T001` chưa tạo `project.yml`; các công cụ `XcodeGen`, `xcodebuild`, `codesign`, `xcrun notarytool` và CI `macos-latest` đang `UNVERIFIED`, còn công cụ tạo `.dmg` chưa có binding trong `.sdd/architecture-profile.md` v2.0.0 (`Q6` `DEFERRED`). Toàn bộ `REQ` dưới đây giữ 100% technology-neutral.

---

## 2. Actors & Roles

| Actor | Vai trò & giới hạn quyền |
| :--- | :--- |
| Người dùng cuối macOS | Tải ảnh đĩa `.dmg`, kéo `WinNest.app` vào `Applications`, mở lần đầu theo tài liệu hướng dẫn vượt cảnh báo Gatekeeper, mở tệp `.wapp` (`C4`), tải lần đầu thành phần tương thích (`embed-wine`) và gỡ ứng dụng bằng kéo vào Thùng rác. |
| Quy trình phát hành WinNest (`G1`–`G4`) | Điều phối vòng đời 7 trạng thái (`Drafting` → `Building` → `Signing` → `Packaging` → `VerifyingCleanMachine` → `ReleaseReady` / `Blocked`), áp cổng chặn cứng, bảo toàn tài sản bản phát hành cũ và dừng trước phân phối công khai. |
| Người đóng gói & kiểm thử macOS (`nang` / vận hành Mac) | Thực thi build (`G1`), ký ad-hoc (`G2`), đóng gói `.dmg` (`G3`) và chạy 6 kịch bản `G4` trên môi trường sạch macOS 26.x arm64; lập và ký xác nhận biên bản `G4`. |
| Feature Owner & Decision Maker (`Người 3 / hyy04`) | Quyết định phạm vi & khai báo phiên bản `G1`–`G4`, chuẩn bị bản nháp/cập nhật/bàn giao tài liệu hướng dẫn mở lần đầu vượt Gatekeeper (tiếng Việt, 0 chữ "Wine") và xác nhận duyệt biên bản `G4` trước `ReleaseReady`. |

---

## 3. Functional Requirements

### REQ-001: Quy ước phiên bản SemVer, số build tăng đơn điệu & đặt tên tệp phát hành
The WinNest release packaging process SHALL áp dụng phiên bản hiển thị theo SemVer (`MAJOR.MINOR.PATCH` cho bản chính thức; cho phép hậu tố pre-release như `0.1.0-rc.1` cho ứng viên nội bộ), đồng bộ với `buildNumber` là **số nguyên dương tăng đơn điệu** (lần phát hành đầu tiên khi chưa có bản trước khởi đầu từ `buildNumber = 1`; các bản sau bắt buộc lớn hơn `buildNumber` của bản phát hành trước đó trong lịch sử phát hành, khai báo tường minh tại `Drafting`, không phụ thuộc CI runner), và đặt tên chuẩn hoá: `WinNest.app`, `WinNest-<version>-arm64.dmg` và `WinNest-<version>-arm64.dmg.sha256` (`Q1`, `BL-02`).

### REQ-002: Tạo gói `WinNest.app` bản phát hành độc lập (`G1`)
WHEN quy trình bắt đầu `Building` từ đầu vào `Drafting` có phiên bản và `buildNumber` hợp lệ, the WinNest release packaging process SHALL tạo gói `WinNest.app` bản phát hành độc lập cho kiến trúc Apple Silicon (`arm64`) với phiên bản hệ điều hành tối thiểu `macOS 26.0`, chứa đầy đủ định danh ứng dụng, phiên bản SemVer + `buildNumber` khớp `REQ-001`, biểu tượng ứng dụng, khai báo nhận diện đuôi `.wapp` theo `wapp-file-association#REQ-001` (`C4`) và danh mục phiên bản thành phần tương thích đã ghim của `embed-wine` (không nhúng sẵn runtime tải lần đầu) (`Q1`).

### REQ-003: Chặn `G1` khi thiếu/sai phiên bản, định danh, `.wapp` hoặc dữ liệu ghim (`W-15`)
IF phiên bản SemVer sai định dạng hoặc `buildNumber` `< 1` / không lớn hơn bản trước trong lịch sử phát hành, HOẶC `WinNest.app` thiếu định danh ứng dụng, thiếu biểu tượng, thiếu khai báo `.wapp` (`C4`), HOẶC danh mục thành phần tương thích đã ghim bị thiếu hay có bất kỳ phiên bản đang hoạt động nào thiếu/sai mã băm SHA-256 hoặc có dung lượng tải/giải nén `<= 0` byte (`embed-wine` W-15), THEN the WinNest release packaging process SHALL chuyển ngay sang `Blocked` và không cho phép chuyển sang `Signing` (`Q1`, `NFR-03`).

### REQ-004: Chặn `G1` khi nhúng nhầm runtime, vượt trần 100 MiB hoặc lẫn tệp rác/secret
IF gói `WinNest.app` chứa bất kỳ thư mục runtime hay tệp thực thi/thư viện đặc trưng nào thuộc gói runtime tải lần đầu của `embed-wine` (đối chiếu danh mục tệp bắt buộc của `embed-wine`), HOẶC có tổng dung lượng vượt trần ban đầu **100 MiB** (`NFR-01`), HOẶC chứa tệp rác phát triển hay bí mật/chứng chỉ bị cấm theo `NFR-02` (`SEC-01`), THEN the WinNest release packaging process SHALL chuyển ngay sang `Blocked` và cách ly gói ứng dụng lỗi (`Q1`, `NFR-01`, `NFR-02`).

### REQ-005: Ký ad-hoc toàn gói từ trong ra ngoài & cổng xác minh cấu trúc chữ ký (`G2`)
WHEN gói `WinNest.app` đạt toàn bộ tiêu chí `G1`, the WinNest release packaging process SHALL chuyển sang `Signing`, thực hiện ký ad-hoc nhất quán toàn gói theo thứ tự **từ trong ra ngoài** (ký mọi thành phần thực thi/thư viện lồng nhau trước, gói `WinNest.app` ngoài cùng sau), chạy cổng xác minh tính toàn vẹn **cấu trúc chữ ký ad-hoc** của gói `.app` và tạo `SigningVerificationRecord` ghi rõ chế độ `adHoc` cùng giới hạn chưa có Apple Developer ID / notarization (khả năng khởi chạy thực tế sau Gatekeeper trên Apple Silicon được xác minh ở `G4`; nếu lộ lỗi tại `G4` thì quay lại đúng chặng theo `REQ-021`) (`Q2`, `EC-01`).

### REQ-006: Chặn `G2` khi ký hoặc xác minh cấu trúc chữ ký thất bại
IF bước ký ad-hoc hoặc cổng xác minh cấu trúc chữ ký toàn gói `WinNest.app` trả về `FAIL`, THEN the WinNest release packaging process SHALL chuyển ngay sang `Blocked` và tuyệt đối không cho phép chuyển sang `Packaging` (`G3`) (`Q2`).

### REQ-007: Bảo toàn chữ ký qua đóng gói/sao chép & bắt buộc ký lại toàn gói khi tệp thay đổi
IF bất kỳ tệp nào bên trong `WinNest.app` bị thêm, xoá, chỉnh sửa, hoặc thao tác đóng gói vào `.dmg` (`G3`) hay kéo/sao chép `WinNest.app` sang `Applications` (`G4`) làm đứt symlink, sai lệch tệp hoặc hỏng cấu trúc chữ ký ad-hoc sau bước `Signing`, THEN the WinNest release packaging process SHALL vô hiệu hoá `SigningVerificationRecord` trước đó, chuyển sang `Blocked` và bắt buộc khắc phục cùng thực hiện lại toàn bộ `Signing` (ký lại từ trong ra ngoài + xác minh lại) trước khi tiếp tục (`EC-01`).

### REQ-008: Đóng gói `.dmg` tối giản (≤ 80 MiB), bảo toàn chữ ký, kiểm toàn vẹn & xuất `.sha256` chuẩn 2 cột (`G3`)
WHEN gói `WinNest.app` có `SigningVerificationRecord` đạt `PASS` không bị thay đổi sau khi ký, the WinNest release packaging process SHALL chuyển sang `Packaging` để tạo ảnh đĩa chỉ đọc `WinNest-<version>-arm64.dmg` bảo toàn nguyên vẹn cấu trúc & chữ ký của `WinNest.app`, nội dung hiển thị **chỉ gồm** `WinNest.app` và liên kết kéo vào `Applications` (`Q3` phương án A), sạch tệp rác phát triển và bí mật (`NFR-02`), dung lượng không vượt trần ban đầu **80 MiB** (`NFR-01`), vượt qua kiểm tra toàn vẹn ảnh đĩa, xuất tệp `WinNest-<version>-arm64.dmg.sha256` đúng định dạng 2 cột chuẩn `<64-hex-lowercase><2 dấu cách>WinNest-<version>-arm64.dmg` (0 đường dẫn tuyệt đối), và chạy bước xác minh ngược khớp 100% giữa `.dmg` và `.sha256` (`Q3`, `NFR-03`).

### REQ-009: Chặn `G3` khi `.dmg` lỗi toàn vẹn, thừa mục, vượt trần 80 MiB hoặc sai `.sha256`
IF ảnh đĩa `.dmg` lỗi toàn vẹn, không ở chế độ chỉ đọc, làm hỏng cấu trúc/chữ ký của `WinNest.app`, chứa mục hiển thị nào ngoài `WinNest.app` và liên kết `Applications`, lẫn tệp rác/bí mật (`NFR-02`), vượt trần **80 MiB** (`NFR-01`), hoặc tệp `.sha256` không khớp 100% / sai định dạng 2 cột chuẩn / chứa đường dẫn máy dev (`/Users/<dev>/`), THEN the WinNest release packaging process SHALL chuyển ngay sang `Blocked` và không cho phép chuyển sang `VerifyingCleanMachine` (`Q3`, `NFR-01`–`NFR-03`).

### REQ-010: Chống ghi đè bản trùng phiên bản & bảo vệ cặp `.dmg`/`.sha256` sau khi băm
IF tệp `WinNest-<version>-arm64.dmg` hoặc `.sha256` trùng `<version>` đã tồn tại trong thư mục/kho phát hành, HOẶC tệp `.dmg` bị chỉnh sửa sau thời điểm xuất `.sha256`, THEN the WinNest release packaging process SHALL chuyển ngay sang `Blocked`, tuyệt đối không âm thầm ghi đè bản đã tồn tại và vô hiệu hoá tệp `.sha256` cũ cho tới khi đóng gói và tính băm lại toàn bộ `G3` (`EC-02`, `embed-wine` `T018`).

### REQ-011: Vòng đời tài liệu hướng dẫn mở lần đầu vượt Gatekeeper & dọn thủ công
The WinNest release packaging process SHALL yêu cầu Owner (`hyy04`) chuẩn bị bản nháp tài liệu hướng dẫn mở lần đầu vượt cảnh báo Gatekeeper bằng tiếng Việt (0 chữ "Wine", 0 đường dẫn máy dev, kèm mục ngắn chỉ rõ đường dẫn `Application Support` bằng ngôn ngữ 0 chữ "Wine" để người dùng chủ động dọn thủ công nếu muốn gỡ triệt để theo `REQ-014` kịch bản 6) trước khi bắt đầu `G4`; mọi bước vượt Gatekeeper trên macOS 26.x trong tài liệu SHALL được kiểm chứng trực tiếp trên macOS 26.x thật ở `G4` (không viết từ trí nhớ), được Owner sửa và xác minh lại nếu sai khác thực tế (`REQ-021`), và được Owner bàn giao hoàn chỉnh ở bước `ReleaseReady` (`Q2`, `Q3`, `EC-04`).

### REQ-012: Phạm vi 0 chữ "Wine"/logo trên 100% bề mặt người dùng & allow-list nội bộ `embed-wine`
The WinNest release packaging process SHALL bảo đảm **0 lần xuất hiện** chữ "Wine" (không phân biệt hoa thường) và **0 logo Wine** trên 100% bề mặt hướng tới người dùng với phạm vi quét tiêu chí gồm: tên gói `WinNest.app`, tên tệp `.dmg` và `.sha256`, tên ổ đĩa khi gắn `.dmg`, tên mọi mục hiển thị bên trong `.dmg`, các trường hiển thị của metadata gói (tên hiển thị, mô tả loại tệp `.wapp`, chuỗi bản quyền/Get Info), **trường tên hiển thị thư viện** trong danh mục ghim (`embed-wine` W-15/`REQ-025`), giao diện mở đầu lúc chạy (`G4`), cùng tên tệp và toàn bộ nội dung tài liệu hướng dẫn (không quét chuỗi thô toàn bộ nhị phân biên dịch). **Allow-list nội bộ đã khoá của `embed-wine` được loại trừ có kiểm soát** chỉ gồm: (1) tên tệp tài nguyên nội bộ `Resources/wine-releases.json` và `download-config.json`; (2) các trường kỹ thuật nội bộ không hiển thị tới người dùng bên trong danh mục đó (URL tải, đường dẫn gốc trong gói runtime, danh sách tên tệp bắt buộc kỹ thuật); và (3) định danh kỹ thuật nội bộ trong mã biên dịch không hiển thị lên UI (`BL-01`, `embed-wine#REQ-025`, `wine-run-exe#REQ-011`).

### REQ-013: Chặn ngay khi phát hiện rò rỉ chữ "Wine"/logo, đường dẫn máy dev hoặc secret (`SEC-01`)
IF bất kỳ bề mặt hướng tới người dùng nào trong phạm vi quét của `REQ-012` chứa chữ "Wine" (không phân biệt hoa thường) hoặc logo Wine, HOẶC gói `.app`, ảnh đĩa `.dmg`, tệp `.sha256`, các trường hiển thị của metadata gói hay tài liệu hướng dẫn chứa đường dẫn máy dev (`/Users/<dev>/`) hoặc bí mật/chứng chỉ theo `NFR-02`, THEN the WinNest release packaging process SHALL chuyển ngay sang `Blocked` tại chặng phát hiện (`BL-01`, `SEC-01`).

### REQ-014: Thực thi trọn bộ 6 kịch bản kiểm thử trên môi trường macOS 26.x sạch (`G4`)
WHEN ảnh đĩa `.dmg` và `.sha256` đạt `G3` cùng bản nháp tài liệu hướng dẫn của Owner (`REQ-011`) đã sẵn sàng, the WinNest release packaging process SHALL chuyển sang `VerifyingCleanMachine` trên môi trường sạch macOS 26.x arm64 (tài khoản người dùng macOS mới hoàn toàn sạch hoặc máy ảo macOS sạch trên Apple Silicon; ưu tiên mượn máy vật lý thứ hai nếu có điều kiện) và thực thi đủ **6 kịch bản bắt buộc**: (1) kiểm khớp `.sha256`, mở `.dmg` và kéo `WinNest.app` vào `Applications` bằng Finder; (2) mở lần đầu vượt cảnh báo Gatekeeper theo đúng từng bước trong tài liệu hướng dẫn trên macOS 26.x thật (xác nhận gói đã ký chạy được thực tế); (3) rà soát 0 chữ "Wine"/logo trên mọi bề mặt người dùng; (4) kiểm nhận diện và mở tệp `.wapp` với WinNest (`C4`); (5) kiểm luồng tải lần đầu thành phần tương thích (`embed-wine`, có kết nối mạng); (6) gỡ cài đặt bằng kéo `WinNest.app` vào Thùng rác không để lại lỗi hay tiến trình treo, không xoá ngầm dữ liệu người dùng trong `Application Support` (`DATA-01`) và đối chiếu đúng mục hướng dẫn dọn thủ công 0 chữ "Wine" (`Q4`, `EC-04`).

### REQ-015: Ưu tiên tải trình duyệt cho `com.apple.quarantine` & kéo bằng Finder (`G4`)
WHEN chuẩn bị và thực thi kịch bản (2) của `G4`, the WinNest release packaging process SHALL ưu tiên **tải tệp `.dmg` qua trình duyệt web** để nhận đầy đủ metadata `com.apple.quarantine` thật của macOS (gắn cờ mô phỏng chỉ dùng làm phương án thay thế khi chưa có liên kết tải công khai và **bắt buộc ghi rõ vào biên bản `G4`**), kéo `WinNest.app` vào `Applications` **bằng Finder** (không dùng lệnh sao chép làm mất thuộc tính mở rộng), và xác minh thuộc tính `com.apple.quarantine` có mặt trên `.dmg` trước khi mở **và** vẫn tồn tại trên `WinNest.app` trong `Applications` trước lần mở đầu tiên (`Q4`, `BL-04`).

### REQ-016: Xử lý lỗi môi trường mạng ở kịch bản (5) & chặn `G4` khi thiếu cờ hoặc trượt kịch bản
IF tệp `.dmg` trước khi mở hoặc `WinNest.app` sau khi kéo vào `Applications` không mang cờ `com.apple.quarantine` trước kịch bản (2), HOẶC bất kỳ kịch bản nào trong 6 kịch bản của `REQ-014` thất bại do lỗi sản phẩm/chữ ký/hướng dẫn Gatekeeper sai khác thực tế macOS 26.x, THEN the WinNest release packaging process SHALL không đánh `PASS`, ghi nhận `blocker` trong biên bản `G4` và chuyển ngay sang `Blocked`. IF kịch bản (5) gián đoạn do **mất mạng cục bộ của môi trường kiểm thử**, THEN quy trình SHALL không đánh `PASS`, cho phép khôi phục kết nối mạng và chạy lại kịch bản (5) trong cùng `VerifyingCleanMachine`; chỉ ghi `blocker` và chuyển `Blocked` khi có mạng ổn định nhưng luồng tải của sản phẩm thất bại lặp lại hoặc dữ liệu ghim sai (`Q4`, `BL-04`, `EC-03`).

### REQ-017: Biên bản kiểm thử máy sạch `G4` bền vững & xác nhận hai bên
WHEN hoàn tất một lượt chạy `G4`, the WinNest release packaging process SHALL lưu biên bản bền vững tại `.sdd/reviews/clean-machine-test-<version>-<YYYY-MM-DD>.md` chứa đủ **6 mục bắt buộc**: (1) định danh bản kiểm thử (`version`, `buildNumber`, tên `.dmg`, SHA-256 đã khớp); (2) mô tả môi trường sạch (phiên bản macOS 26.x, **dòng chip Apple Silicon cụ thể**, loại môi trường); (3) bằng chứng cờ `com.apple.quarantine` trên cả `.dmg` lẫn `WinNest.app` cùng phương thức tạo cờ (tải trình duyệt hay mô phỏng); (4) bảng kết quả `PASS`/`FAIL` riêng cho từng kịch bản (1)–(6) kèm xác minh từng bước hướng dẫn Gatekeeper trên macOS 26.x; (5) mục giới hạn môi trường bắt buộc (chung máy vật lý & cache Gatekeeper/LaunchServices, giới hạn Virtualization framework nếu dùng VM macOS trên Apple Silicon, phụ thuộc mạng & nguồn tải ở kịch bản 5, giới hạn 1 máy Mac cho cả `G2` lẫn `G4`); (6) phân loại `blocker` vs `known issue` (chỉ các giới hạn đã được Human chấp nhận trước đó mới xếp `known issue`). Biên bản SHALL có xác nhận của cả người kiểm thử lẫn Human reviewer (`hyy04`) trước khi chốt `ReleaseReady` (`BL-04`, `EC-03`).

### REQ-018: Chốt trạng thái `ReleaseReady` nội bộ
WHEN toàn bộ cổng `G1`–`G4` đạt `PASS`, tài liệu hướng dẫn mở lần đầu đã xác minh trên macOS 26.x thật được Owner (`hyy04`) bàn giao và biên bản `G4` (`REQ-017`) có đủ xác nhận của người kiểm thử cùng Human reviewer (`hyy04`) với **0 `blocker`**, the WinNest release packaging process SHALL chuyển sang `ReleaseReady` để bàn giao cho Human thực hiện phân phối thủ công (`Q3`, `Q5`).

### REQ-019: Bảo toàn 100% tài sản bản phát hành cũ & ranh giới phân phối của Human (`T018`, `AGENTS.md` §3)
The WinNest release packaging process SHALL bảo toàn nguyên vẹn 100% tệp và mã băm SHA-256 của mọi bản phát hành cũ (tuyệt đối không xoá hay chỉnh sửa tài sản cũ để duy trì rollback `embed-wine#REQ-019` và reload `embed-wine#REQ-024`), và SHALL dừng tại trạng thái `ReleaseReady` mà không tự động đẩy tệp lên kênh phân phối công khai (`Q5`, `NFR-03`).

### REQ-020: Cổng bổ sung bắt buộc trước phân phối rộng
WHERE bản phát hành đã đạt `ReleaseReady` nội bộ được đưa sang phân phối rộng cho người dùng bên ngoài, the WinNest release packaging process SHALL yêu cầu đạt thêm đủ 3 điều kiện cổng: (a) kịch bản (5) của `G4` đã kiểm chứng trực tiếp trên bản release thật của WinNest (không chỉ bản ghi đè địa chỉ tải nội bộ); (b) báo cáo đo lại V5 của `embed-wine/T017` đã `APPROVED`; và (c) toàn bộ điều kiện hoàn tất tại `embed-wine/PLAN.md` mục 8.1 (`T016b` AC-13/AC-14, `AC-40`, rà soát mục "Giới hạn đã biết") cùng mục giới hạn thử tay của `wine-run-exe` đã được Human xác nhận (`Q5`, `EC-03`).

### REQ-021: Luồng thoát trạng thái `Blocked` & cô lập tệp tạo dở
IF quy trình ở trạng thái `Blocked`, THEN the WinNest release packaging process SHALL cô lập hoặc loại bỏ toàn bộ tệp tạo dở của lượt lỗi khỏi thư mục bàn giao `ReleaseReady`, và sau khi khắc phục nguyên nhân, SHALL bắt buộc chạy lại tuần tự từ đúng chặng phát sinh lỗi mà không nhảy cóc cổng: lỗi thuộc `G1` → chạy lại từ `Building` (`G1` → `G4`); lỗi chỉ thuộc `G2` → chạy lại từ `Signing` (`G2` → `G4`); lỗi chỉ thuộc `G3` → chạy lại từ `Packaging` (`G3` → `G4`); lỗi chỉ thuộc nội dung tài liệu hướng dẫn ở `G4` (không thay đổi `.app` và `.dmg`) → Owner (`hyy04`) sửa tài liệu rồi chạy lại xác minh hướng dẫn & cập nhật biên bản tại `VerifyingCleanMachine` (`BL-03`).

### REQ-022: Tuần tự nghiêm ngặt giữa các chặng `G1`–`G4`
WHILE quy trình đang ở trạng thái `Building`, `Signing`, `Packaging` hoặc `VerifyingCleanMachine`, the WinNest release packaging process SHALL không tạo hoặc bàn giao đầu ra của chặng kế tiếp cho tới khi toàn bộ cổng kiểm định của chặng hiện tại trả kết quả `PASS` (`BL-03`).

---

## 4. Non-functional Requirements

| ID | Yêu cầu | Giá trị đo được |
| :--- | :--- | :--- |
| NFR-01 | Trần dung lượng bản phát hành (không nhúng runtime) | Tổng dung lượng `WinNest.app` **≤ 100 MiB** và ảnh đĩa `WinNest-<version>-arm64.dmg` **≤ 80 MiB** (2 ngưỡng ban đầu tách biệt theo tỷ lệ nén để chặn nhúng nhầm runtime ~225 MiB nén của `embed-wine`; đối chiếu lại khi build thật trên macOS và cập nhật qua `/sdd-update` nếu cần). |
| NFR-02 | Sạch runtime, tệp rác, đường dẫn máy dev & bí mật (`SEC-01`) | **0 thư mục runtime và 0 tệp thực thi/thư viện đặc trưng thuộc gói runtime tải lần đầu** (đối chiếu danh mục tệp bắt buộc `embed-wine`) trong `WinNest.app`; **0 tệp** phát triển/debug (`.git`, `.env*`, `.build`, `.swift`, `.dSYM` rời, log phát triển, tệp tạm) và bí mật/chứng chỉ (`*.pem`, `*.key`, `*.p12`, khóa/token/mật khẩu) trong `.app` và `.dmg`; **0 chuỗi đường dẫn máy dev** (`/Users/<dev>/`) trong `.sha256`, metadata hiển thị và tài liệu hướng dẫn. |
| NFR-03 | Toàn vẹn `.sha256` 2 cột, dữ liệu ghim & bảo toàn bản cũ | **100% khớp SHA-256** đúng định dạng 2 cột `<64-hex-lowercase><2 dấu cách>WinNest-<version>-arm64.dmg` giữa `.dmg` và `.sha256`; **100% phiên bản đang hoạt động** trong danh mục ghim `embed-wine` có SHA-256 hợp lệ & dung lượng tải/giải nén `> 0` byte; **100% bảo toàn** (0 xoá, 0 ghi đè) tệp và `.sha256` bản phát hành cũ (`T018`). |
| NFR-04 | Sạch thương hiệu lớp tương thích & độ phủ `G4` | **0 lần xuất hiện** chữ "Wine" (không phân biệt hoa thường) và **0 logo Wine** trên 100% bề mặt hướng tới người dùng trong phạm vi quét `REQ-012` (tuân thủ allow-list nội bộ `embed-wine`); **100%** (6/6) kịch bản `G4` đạt `PASS` trên macOS 26.x arm64 sạch với cờ `com.apple.quarantine` xác minh trên cả `.dmg` lẫn `WinNest.app`. |

---

## 5. Data Model & Bảng chuyển 7 trạng thái

*Mô tả nghiệp vụ technology-neutral; chi tiết công cụ/cờ lệnh, `project.yml`/`Info.plist` và vị trí script (`Q6`) chốt ở `PLAN.md` sau khi xác minh Architecture Profile.*

- **ReleaseCandidateBundle (`G1`):** `version` (SemVer), `buildNumber` (`Int >= 1`, tăng đơn điệu so với bản trước), `architecture` (`arm64`), `minMacOS` (`26.0`), `bundleIdentifier`, `hasAppIcon` (`Bool`), `hasWappAssociation` (`Bool`), `pinnedCatalogValid` (`Bool`), `containsRuntimeArtifacts` (`Bool`, bắt buộc `false`), `bundleSizeBytes` (`<= 100 MiB`).
- **SigningVerificationRecord (`G2`):** `signingMode` (`adHoc`), `innerToOuterApplied` (`Bool`), `structureVerified` (`PASS`|`FAIL`), `verifiedAt` (UTC), `invalidatedByMutationOrCopy` (`Bool`), `gatekeeperLimitationNote` (`String`).
- **DistributionDiskImage (`G3`):** `fileName` (`WinNest-<version>-arm64.dmg`), `volumeTitle` (0 chữ "Wine"), `readOnly` (`Bool`), `signaturePreservedInImage` (`Bool`), `visibleEntries` (`["WinNest.app", "Applications"]`), `integrityVerified` (`PASS`|`FAIL`), `sizeBytes` (`<= 80 MiB`), `sha256FileName` (`WinNest-<version>-arm64.dmg.sha256`), `sha256TwoColumnLine`, `reverseChecksumVerified` (`PASS`|`FAIL`), `companionGuideDraftReady` (`Bool`, do `hyy04` chuẩn bị trước `G4`).
- **CleanMachineVerificationReport (`G4`):** `reportPath` (`.sdd/reviews/clean-machine-test-<version>-<YYYY-MM-DD>.md`), `targetVersion`, `targetBuildNumber`, `dmgSha256Matched` (`Bool`), `environment` (`macOSVersion`, `appleSiliconChip`, `environmentType`: `cleanAccount`|`macOSVM`|`secondPhysicalMac`), `quarantineSource` (`browserDownload`|`simulatedFallback`), `quarantineOnDmg` (`Bool`), `quarantineOnCopiedApp` (`Bool`), `scenarioResults` (6 mục `PASS`|`FAIL`), `guideVerifiedOnMacOS26` (`Bool`), `recordedLimitations` (`[String]`), `blockers` (`[String]`), `knownIssues` (`[String]`), `testerConfirmedBy`, `humanReviewerConfirmedBy` (`hyy04`).
- **ReleasePackagingState (7 trạng thái):** `Drafting` | `Building` | `Signing` | `Packaging` | `VerifyingCleanMachine` | `ReleaseReady` | `Blocked`.

### Bảng chuyển 7 trạng thái vòng đời phát hành

| Từ | Sự kiện | Vai trò thực hiện | Điều kiện | Tới | Hành vi |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Drafting` | Bắt đầu đóng gói `G1` | Owner (`hyy04`) khai báo phiên bản; Người đóng gói macOS (`nang`) chạy build | `version` SemVer + `buildNumber` tăng đơn điệu (`REQ-001`, `002`) | `Building` | Tạo `WinNest.app` độc lập và chạy kiểm định `G1` |
| `Building` | Cổng `G1` đạt `PASS` | Người đóng gói macOS (`nang`) | Đủ định danh/biểu tượng/`.wapp`/W-15, 0 runtime, `<= 100 MiB`, sạch rác & 0 "Wine" (`REQ-002`, `012`) | `Signing` | Ký ad-hoc từ trong ra ngoài & kiểm cấu trúc chữ ký (`REQ-005`) |
| `Signing` | Cổng `G2` đạt `PASS` | Người đóng gói macOS (`nang`) | `structureVerified == PASS`, 0 chỉnh sửa sau ký (`REQ-005`, `007`) | `Packaging` | Đóng gói `.dmg` chỉ đọc ≤ 80 MiB bảo toàn chữ ký & xuất `.sha256` 2 cột (`REQ-008`) |
| `Packaging` | Cổng `G3` đạt `PASS` | Người đóng gói macOS (`nang`) + bản nháp hướng dẫn từ Owner (`hyy04`) | `.dmg` chỉ `WinNest.app` + `Applications`, ≤ 80 MiB, `.sha256` khớp ngược 100%, không trùng bản cũ (`REQ-008`, `010`, `011`) | `VerifyingCleanMachine` | Chạy 6 kịch bản `G4` trên môi trường sạch (ưu tiên tải trình duyệt + kéo Finder, `REQ-014`, `015`) |
| `VerifyingCleanMachine` | Cổng `G4` đạt `PASS` & đủ xác nhận | Người kiểm thử macOS (`nang`) + Owner (`hyy04`) duyệt biên bản & bàn giao hướng dẫn | 6/6 kịch bản `PASS`, 0 `blocker`, hướng dẫn macOS 26.x kiểm thật, biên bản đủ xác nhận 2 bên (`REQ-017`, `018`) | `ReleaseReady` | Sẵn sàng bàn giao Human phân phối thủ công; phân phối rộng chờ thêm cổng `REQ-020` |
| `Drafting` / `Building` / `Signing` / `Packaging` / `VerifyingCleanMachine` | Vi phạm cổng chặn (không tính mất mạng tạm ở kịch bản 5) | Vai trò phát hiện tại chặng tương ứng | `REQ-003`, `004`, `006`, `007`, `009`, `010`, `013`, `016` | `Blocked` | Dừng ngay, cô lập tệp tạo dở khỏi thư mục bàn giao (`REQ-021`, `022`) |
| `Blocked` | Khắc phục lỗi & chạy lại đúng chặng (`REQ-021`) | Người đóng gói macOS (`nang`) cho `G1`–`G3`; Owner (`hyy04`) + Người kiểm thử cho nhánh chỉ sửa hướng dẫn `G4` | Lỗi thuộc `G1` / `G2` / `G3` / chỉ tài liệu hướng dẫn `G4` | `Building` / `Signing` / `Packaging` / `VerifyingCleanMachine` | Chạy lại tuần tự không nhảy cóc cổng xác minh |

---

## 6. Error Handling

| Điều kiện lỗi / vi phạm | Trạng thái | Hành vi & bảo toàn | REQ |
| :--- | :--- | :--- | :--- |
| Sai SemVer / `buildNumber` không tăng / thiếu định danh, biểu tượng, `.wapp` hoặc W-15 lỗi | `Blocked` | Dừng tại `G1`, không sang `G2`, ghi rõ hạng mục thiếu/sai | REQ-001, REQ-003 |
| Nhúng nhầm tệp/thư mục runtime, `.app` > 100 MiB, `.dmg` > 80 MiB, lẫn rác/bí mật hoặc lộ `/Users/<dev>/` | `Blocked` | Dừng & cô lập sản phẩm lỗi; bảo vệ `SEC-01` | REQ-004, REQ-009, REQ-013 |
| Lỗi ký ad-hoc, xác minh cấu trúc chữ ký `FAIL`, sửa tệp hoặc đóng gói/sao chép làm hỏng chữ ký | `Blocked` | Vô hiệu `SigningVerificationRecord`; buộc khắc phục và ký lại toàn gói từ trong ra ngoài | REQ-006, REQ-007 |
| `.dmg` hỏng/không chỉ đọc/thừa mục, lệch hoặc sai định dạng `.sha256` 2 cột, sửa `.dmg` sau băm hoặc trùng phiên bản cũ | `Blocked` | Không âm thầm ghi đè bản cũ (`T018`), vô hiệu `.sha256` cũ, buộc chạy lại `G3` | REQ-009, REQ-010, REQ-019 |
| Rò rỉ chữ "Wine"/logo trên bề mặt người dùng (`REQ-012`, ngoài allow-list nội bộ `embed-wine`) | `Blocked` | Dừng ngay tại chặng phát hiện, yêu cầu sửa và kiểm lại | REQ-012, REQ-013 |
| Mất mạng cục bộ ở kịch bản (5) của `G4` | Giữ `VerifyingCleanMachine` | Không đánh `PASS`; khôi phục mạng và chạy lại kịch bản (5); chỉ chuyển `Blocked` nếu có mạng ổn định nhưng lỗi lặp lại do sản phẩm/dữ liệu ghim | REQ-016 |
| Thiếu cờ `com.apple.quarantine` (trên `.dmg` hoặc `.app`), trượt kịch bản sản phẩm ở `G4`, hoặc hướng dẫn Gatekeeper sai thực tế macOS 26.x | `Blocked` | Không đánh `PASS`, ghi `blocker` vào biên bản `G4`, không chốt `ReleaseReady` | REQ-015, REQ-016, REQ-017 |

---

## 7. Acceptance Criteria

| ID | Tiêu chí kiểm chứng | Liên kết |
| :--- | :--- | :--- |
| AC-01 | SemVer hợp lệ đồng bộ `buildNumber` tăng đơn điệu (bản đầu tiên `= 1`, bản sau `>` bản trước trong lịch sử phát hành, không phụ thuộc CI); tên tệp đúng chuẩn `WinNest.app`, `WinNest-<version>-arm64.dmg`, `WinNest-<version>-arm64.dmg.sha256`. | REQ-001 |
| AC-02 | Gói `WinNest.app` độc lập đúng `arm64`/`macOS 26.0`, đủ định danh, biểu tượng, `.wapp` (`C4`) và danh mục ghim `embed-wine` hợp lệ; 0 tệp/thư mục runtime, tổng dung lượng ≤ 100 MiB. | REQ-002, NFR-01, NFR-02 |
| AC-03 | Thiếu/sai SemVer, `buildNumber` không tăng, thiếu biểu tượng/`.wapp`, hoặc danh mục ghim thiếu/sai SHA-256 hay dung lượng `<= 0` byte (W-15) → `Blocked`, không sang `G2`. | REQ-003, NFR-03 |
| AC-04 | Phát hiện tệp/thư mục đặc trưng của gói runtime tải lần đầu (`embed-wine`), `.app` > 100 MiB, hoặc lẫn tệp rác/bí mật (`NFR-02`) → `Blocked` và cách ly gói lỗi. | REQ-004, NFR-01, NFR-02 |
| AC-05 | Ký ad-hoc từ trong ra ngoài (thành phần lồng nhau trước, `.app` ngoài cùng sau), xác minh cấu trúc chữ ký `PASS`, ghi `SigningVerificationRecord` nêu rõ giới hạn chưa có Developer ID / notarization (khởi chạy thực tế kiểm ở `G4`). | REQ-005 |
| AC-06 | Ký ad-hoc lỗi hoặc xác minh cấu trúc chữ ký `FAIL` → `Blocked`, chặn sang `G3`. | REQ-006 |
| AC-07 | Sửa tệp trong `WinNest.app` sau `Signing`, hoặc thao tác đóng `.dmg`/sao chép làm đứt symlink/hỏng chữ ký → vô hiệu `SigningVerificationRecord`, `Blocked`, buộc ký lại toàn gói & xác minh lại `PASS`. | REQ-007 |
| AC-08 | `.dmg` chỉ đọc bảo toàn cấu trúc & chữ ký `.app`, bên trong chỉ có `WinNest.app` + liên kết `Applications`, sạch rác/bí mật, ≤ 80 MiB, toàn vẹn `PASS`; `.sha256` đúng 2 cột `<64-hex-lowercase><2 dấu cách>WinNest-<version>-arm64.dmg` (0 `/Users/<dev>/`) và xác minh ngược khớp 100%. | REQ-008, NFR-01, NFR-02, NFR-03 |
| AC-09 | `.dmg` lỗi toàn vẹn, không chỉ đọc, hỏng chữ ký `.app`, thừa mục, lẫn rác/bí mật, > 80 MiB, hoặc `.sha256` lệch/sai định dạng 2 cột/lộ `/Users/<dev>/` → `Blocked`, chặn sang `G4`. | REQ-009, NFR-01, NFR-02, NFR-03 |
| AC-10 | Trùng `<version>` với `.dmg`/`.sha256` đã tồn tại hoặc `.dmg` bị sửa sau băm → `Blocked`, 0 ghi đè âm thầm, vô hiệu `.sha256` cũ cho tới khi đóng gói & băm lại `G3`. | REQ-010, NFR-03 |
| AC-11 | Bản nháp tài liệu hướng dẫn mở lần đầu (tiếng Việt, 0 chữ "Wine", 0 `/Users/<dev>/`, kèm mục đường dẫn dọn thủ công `Application Support` 0 chữ "Wine") do Owner (`hyy04`) chuẩn bị trước `G4`, kiểm chứng từng bước trên macOS 26.x thật ở `G4` và bàn giao ở `ReleaseReady`. | REQ-011, NFR-02 |
| AC-12 | Quét đúng phạm vi bề mặt người dùng (`REQ-012`: tên `.app`/`.dmg`/`.sha256`/ổ đĩa `.dmg`/mục trong `.dmg`, trường hiển thị metadata, tên hiển thị thư viện W-15, UI mở đầu, tên & nội dung hướng dẫn) đạt 0 chữ "Wine"/logo; không chặn oan allow-list nội bộ `embed-wine` (`Resources/wine-releases.json`, `download-config.json`, trường kỹ thuật ẩn, định danh biên dịch); rò rỉ hoặc secret/`/Users/<dev>/` → `Blocked`. | REQ-012, REQ-013, NFR-02, NFR-04 |
| AC-13a | `G4` kịch bản (1): kiểm khớp `.sha256`, mở `.dmg` và kéo `WinNest.app` vào `Applications` bằng Finder thành công trên môi trường sạch macOS 26.x arm64. | REQ-014, NFR-04 |
| AC-13b | `G4` kịch bản (2): mở lần đầu vượt cảnh báo Gatekeeper đúng từng bước trong tài liệu hướng dẫn trên macOS 26.x thật, xác nhận gói ký ad-hoc khởi chạy thực tế được trên Apple Silicon. | REQ-014, REQ-005, NFR-04 |
| AC-13c | `G4` kịch bản (3): rà soát 0 chữ "Wine"/logo trên mọi bề mặt người dùng của bản cài đặt thực tế (Finder/Get Info/giao diện mở đầu/tài liệu hướng dẫn). | REQ-014, REQ-012, NFR-04 |
| AC-13d | `G4` kịch bản (4): hệ điều hành nhận diện và mở được tệp `.wapp` với WinNest theo `C4`. | REQ-014, NFR-04 |
| AC-13e | `G4` kịch bản (5): thực hiện được luồng tải lần đầu thành phần tương thích (`embed-wine`) khi có kết nối mạng. | REQ-014, NFR-04 |
| AC-13f | `G4` kịch bản (6): kéo `WinNest.app` vào Thùng rác gỡ sạch gói ứng dụng không lỗi/tiến trình treo, không xoá ngầm `Application Support` (`DATA-01`) và đối chiếu khớp mục dọn thủ công 0 chữ "Wine" trong hướng dẫn. | REQ-014, REQ-011, NFR-04 |
| AC-14 | Tải `.dmg` qua trình duyệt là phương án ưu tiên (mô phỏng chỉ thay thế khi chưa có link công khai và phải ghi rõ vào biên bản); kéo bằng Finder; xác minh `com.apple.quarantine` có trên `.dmg` trước mở **và** trên `WinNest.app` sau kéo; thiếu cờ hoặc trượt kịch bản sản phẩm → `Blocked` với `blocker`; mất mạng cục bộ ở kịch bản (5) không đánh `PASS`, cho chạy lại khi có mạng và chỉ `Blocked` khi lỗi lặp lại do sản phẩm/dữ liệu ghim. | REQ-015, REQ-016, NFR-04 |
| AC-15 | Biên bản `G4` lưu bền vững đủ 6 mục bắt buộc (gồm dòng chip Apple Silicon cụ thể, phương thức & bằng chứng `com.apple.quarantine` trên cả `.dmg` & `.app`, kết quả riêng 6 kịch bản, giới hạn chung máy vật lý/cache Gatekeeper-LaunchServices, giới hạn Virtualization framework nếu dùng VM, phụ thuộc mạng/nguồn tải ở kịch bản 5, giới hạn 1 máy Mac cho `G2`/`G4`, phân loại `blocker` vs `known issue`) và có xác nhận của người kiểm thử cùng `hyy04` trước `ReleaseReady`. | REQ-017, REQ-018 |
| AC-16 | Bảo toàn 100% tệp và `.sha256` của mọi bản phát hành cũ (`T018`); dừng tại `ReleaseReady`, không tự đẩy lên kênh công khai. | REQ-019, NFR-03 |
| AC-17 | Trước phân phối rộng: kịch bản (5) `G4` xác minh lại trên release thật của WinNest, báo cáo `embed-wine/T017` (V5) `APPROVED`, và điều kiện hoàn tất `embed-wine/PLAN.md` mục 8.1 cùng giới hạn `wine-run-exe` đã được Human xác nhận. | REQ-020 |
| AC-18 | Khi `Blocked`, cô lập tệp tạo dở khỏi thư mục bàn giao, không nhảy cóc cổng (chạy lại từ đúng chặng phát sinh lỗi) và không tạo đầu ra chặng kế tiếp khi cổng hiện tại chưa `PASS`; riêng lỗi chỉ ở nội dung hướng dẫn Gatekeeper ở `G4` (không đổi `.app`/`.dmg`) cho phép Owner (`hyy04`) sửa tài liệu rồi chạy lại xác minh hướng dẫn & cập nhật biên bản `G4` mà không chạy lại `G1`–`G3`. | REQ-021, REQ-022 |

---

## 8. Out of Scope & Giới hạn đã biết

- **Out of Scope:** Ký Apple Developer ID, notarization/stapling, phân phối Mac App Store; hỗ trợ Mac Intel (`x86_64`) hoặc Universal Binary; nhúng trực tiếp runtime vào `WinNest.app`; auto-updater (Sparkle) hoặc tự động publish lên kênh công khai; **thu hồi/hoàn tác bản phát hành lỗi đã xuất bản công khai** (xử lý vận hành bởi Human); chi tiết công cụ/cờ lệnh (`xcodegen`, `xcodebuild`, `codesign`, `hdiutil`/`create-dmg`, `project.yml`, `Info.plist`, script đóng gói, CI `macos-latest` — `Q6` `DEFERRED` đến `PLAN.md` sau khi xác minh Architecture Profile).
- **Giới hạn đã biết (bản đầu):**
  1. **1 máy Mac duy nhất (macOS 26.3 arm64):** Cả `G2` (ký/xác minh) lẫn `G4` (kiểm thử sạch) chỉ thực hiện trên 1 máy vật lý với 1 dòng chip Apple Silicon cụ thể; môi trường sạch cùng máy có thể chịu ảnh hưởng cache Gatekeeper/LaunchServices (hoặc giới hạn Virtualization framework nếu dùng VM) — phải ghi rõ vào biên bản `G4`.
  2. **Chưa có Developer ID / notarization & tài liệu hướng dẫn nằm ngoài `.dmg`:** Theo `Q3` phương án A, tài liệu hướng dẫn vượt Gatekeeper nằm ngoài `.dmg` (đăng tải tại trang phát hành/ghi chú đi kèm do Human xuất bản thủ công); người dùng nhận tệp `.dmg` rời thiếu hướng dẫn có thể gặp khó khi mở lần đầu.
  3. **Ngưỡng dung lượng ban đầu (`≤ 100 MiB` cho `.app`, `≤ 80 MiB` cho `.dmg`):** Sẽ đối chiếu lại khi build thật trên macOS và cập nhật qua `/sdd-update` nếu cần.

---

## Feature Lock

- Locked scope: Quy trình & tiêu chuẩn đầu ra `G1`–`G4` (7 trạng thái kèm vai trò thực hiện, 22 `REQ`, 4 `NFR`, 23 `AC` gồm `AC-01`–`AC-12`, `AC-13a`–`AC-13f`, `AC-14`–`AC-18`): SemVer + `buildNumber` tăng đơn điệu (bản đầu `= 1`) và tên tệp chuẩn; gói `.app` độc lập `arm64`/`macOS 26.0` (≤ 100 MiB, 0 tệp/thư mục runtime đối chiếu danh mục `embed-wine`, đủ `.wapp` `C4` & W-15); ký ad-hoc từ trong ra ngoài, xác minh cấu trúc chữ ký (`G2`), bảo toàn chữ ký qua đóng gói/sao chép & khởi chạy thật ở `G4`; `.dmg` chỉ đọc tối giản (`WinNest.app` + `Applications`, ≤ 80 MiB, sạch rác/secret/`/Users/<dev>/`, `.sha256` 2 cột chuẩn, chống ghi đè bản trùng phiên bản); 0 chữ "Wine"/logo đúng phạm vi quét bề mặt người dùng kèm allow-list nội bộ `embed-wine`; vòng đời tài liệu hướng dẫn vượt Gatekeeper + dọn thủ công `Application Support` do `hyy04` chuẩn bị trước `G4` và bàn giao ở `ReleaseReady`; kiểm thử sạch `G4` 6 kịch bản tách riêng `AC-13a`–`AC-13f`, ưu tiên tải trình duyệt cho `com.apple.quarantine` (lan truyền từ `.dmg` sang `.app` khi kéo bằng Finder), phân tách lỗi mất mạng môi trường ở kịch bản (5), biên bản 6 mục xác nhận 2 bên (`nang` + `hyy04`); bảo toàn bản cũ `T018`, cổng phân phối rộng `T017`/`embed-wine/PLAN.md` mục 8.1 và luồng thoát `Blocked` (gồm nhánh chỉ sửa hướng dẫn ở `G4`).
- Deferred work: Apple Developer ID / notarization / App Store, Mac Intel / Universal Binary, auto-updater, thu hồi bản phát hành công khai, chốt `Q6` và lập `PLAN.md`/`TASKS.md` (chờ `embed-wine/T001` và xác minh/duyệt lại công cụ đóng gói trong `.sdd/architecture-profile.md`).
- Change path: `/sdd-update --feature=macos-release-packaging --artifact=spec --bump=<patch|minor|major> --reason="..."`
- Lock boundary: Feature `macos-release-packaging` only; this does not lock unrelated project work.

---

## Adversarial Quality Pass

| # | Kịch bản Pre-mortem / Domain walkthrough | Tác động | Disposition |
| :--- | :--- | :--- | :--- |
| 1 | `G4` gắn cờ mô phỏng thiếu metadata tải trình duyệt, hoặc kéo `.app` bằng lệnh làm mất `com.apple.quarantine`. | Đánh `PASS` ảo cho Gatekeeper; người dùng thật gặp hộp thoại macOS 26.x khác hướng dẫn. | **Clarified rule:** `REQ-011`, `REQ-015`, `REQ-016`, `AC-13b`, `AC-14` (ưu tiên tải trình duyệt, kéo Finder, kiểm `com.apple.quarantine` trên cả `.dmg` & `.app`, ghi rõ phương thức tạo cờ). |
| 2 | Sửa tệp trong `WinNest.app` sau `Signing`, ký sai thứ tự, hoặc thao tác đóng `.dmg`/sao chép làm đứt symlink hỏng chữ ký. | macOS Apple Silicon báo gói bị hỏng không chạy được ở `G4`. | **Clarified rule:** `REQ-005`, `REQ-007`, `REQ-008`, `AC-05`, `AC-07`, `AC-08`, `AC-13b`. |
| 3 | Nhúng nhầm tệp/thư mục runtime nhỏ hơn 100 MiB, hoặc lộ `.dSYM`/`.env`/`/Users/<dev>/` trong `.app`/`.dmg`/`.sha256`. | Lọt runtime/bí mật hoặc đường dẫn máy dev (`SEC-01`). | **Clarified rule:** `REQ-004`, `REQ-009`, `REQ-013`, `NFR-01` (`.app ≤ 100 MiB`, `.dmg ≤ 80 MiB`), `NFR-02` (0 tệp/thư mục runtime `embed-wine`), `AC-04`, `AC-08`, `AC-12`. |
| 4 | Quét "Wine" quá rộng chặn oan trường kỹ thuật ẩn của `wine-releases.json`, hoặc quét hẹp làm lọt chữ "Wine" ở ổ đĩa `.dmg`/tên tệp hướng dẫn/mục dọn dữ liệu. | Chặn oan build hợp lệ hoặc vi phạm `embed-wine#REQ-025` / `wine-run-exe#REQ-011`. | **Clarified rule:** `REQ-011`, `REQ-012`, `REQ-013`, `NFR-04`, `AC-11`, `AC-12`, `AC-13c`, `AC-13f`. |
| 5 | Chạy lại đóng gói trùng `<version>` làm ghi đè `.dmg`/`.sha256` cũ, hoặc xoá tài sản cũ khi ra bản mới. | Hỏng rollback (`REQ-019`) và reload (`REQ-024`) của `embed-wine`, sai lệch SHA-256. | **Clarified rule:** `REQ-010`, `REQ-019`, `NFR-03`, `AC-10`, `AC-16`. |
| 6 | Mất mạng cục bộ ở kịch bản (5) bị đánh `PASS` ảo hoặc chặn oan thành lỗi sản phẩm; hoặc mở phân phối rộng khi chưa đo V5 (`T017`). | Lệch phân loại lỗi hoặc lỗi tải trên release thật. | **Clarified rule:** `REQ-016`, `REQ-020`, `AC-14`, `AC-17`. |
| 7 | Hướng dẫn Gatekeeper sai thực tế macOS 26.x cần sửa lại, hoặc sửa lỗi `G1` nhưng nhảy cóc qua `G2`. | Phải đóng gói lại không cần thiết hoặc phát hành gói chưa ký lại. | **Clarified rule:** `REQ-021`, `REQ-022`, `AC-18` (nhánh chỉ sửa hướng dẫn chạy lại xác minh `G4`; lỗi `G1`–`G3` chạy lại tuần tự). |

---

## Changelog

### v1.0.0 (2026-12-08) — DRAFT
- Khởi tạo và tinh chỉnh đặc tả technology-neutral mức `DETAILED` (`Risk posture: elevated`) cho `macos-release-packaging` (`G1`–`G4`) từ `CONTEXT.md` v0.1.0 (`APPROVED`), 11 quyết định Clarification-First (`BL-01`–`BL-04`, `NFR-G1`–`NFR-G3`, `EC-01`–`EC-04`), 4 bổ sung và vòng vá 6 điểm (allow-list nội bộ `embed-wine` + phạm vi quét bề mặt người dùng + tiêu chí nhận diện tệp/thư mục runtime; phân tách xác minh cấu trúc `G2` vs chạy thật `G4` + bảo toàn chữ ký qua `.dmg`/sao chép; vòng đời bản nháp→bàn giao hướng dẫn Gatekeeper kèm mục dọn `Application Support` & giới hạn ngoài `.dmg`; ưu tiên tải trình duyệt cho `com.apple.quarantine` + kéo Finder; tách ngưỡng `.app ≤ 100 MiB` vs `.dmg ≤ 80 MiB`, bỏ dải chip cứng, chốt `buildNumber = 1` bản đầu & `.sha256` 2 cột chuẩn; tách `AC-13a`–`AC-13f`, phân tách mất mạng môi trường ở kịch bản 5, thêm cột vai trò vào bảng 7 trạng thái & đưa thu hồi bản phát hành công khai vào Out of Scope): 22 `REQ` theo các mẫu EARS (Ubiquitous, State-driven, Optional, Event-driven, Unwanted), 4 `NFR` đo được, bảng chuyển 7 trạng thái, 23 `AC`, Giới hạn đã biết, Feature Lock và Adversarial Quality Pass (7 kịch bản).

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/macos-release-packaging/SPEC.md` v1.0.0 (`DRAFT`, `Depth: DETAILED`, `Risk posture: elevated`, 22 `REQ`, 4 `NFR`, 7 trạng thái, 23 `AC` gồm `AC-01`–`AC-12`, `AC-13a`–`AC-13f`, `AC-14`–`AC-18`, 100% technology-neutral)
- Recommendation: Người 3 (`hyy04`) xem báo cáo `/sdd-lint --feature=macos-release-packaging` (`.sdd/reviews/lint-macos-release-packaging.md`), duyệt báo cáo lint và ghi `APPROVED` qua `/sdd-review --feature=macos-release-packaging --artifact=spec --status=APPROVED ...` để khoá `SPEC.md` v1.0.0 thành `APPROVED & LOCKED`; **dừng tại đây trước `/sdd-plan` và `/sdd-tasks`** cho tới khi `embed-wine/T001` hoàn tất và công cụ đóng gói được xác minh/duyệt lại trong `.sdd/architecture-profile.md`.
- Evidence: `.sdd/features/macos-release-packaging/CONTEXT.md` v0.1.0 (`APPROVED`, `hyy04`, `2026-12-08T15:58:25+07:00`); 11 điểm Clarification-First + 4 bổ sung + vòng vá 6 điểm ngày 2026-12-08; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`, mục 2, 3, 3.1, 4); `CONSTITUTION.md` v2.1.0; `embed-wine` (`SPEC.md` v1.2.2, `PLAN.md` v1.1.0 mục 8.1, `TASKS.md` v1.1.0 `W-15`/`T017`/`T018`); `wine-run-exe` (`SPEC.md` v0.2.1 `REQ-011`); `wapp-file-association` (`SPEC.md` v1.0.0 `REQ-001`).
- Risks and assumptions: (1) Hành vi Gatekeeper và thao tác mở bản ký ad-hoc trên macOS 26.x là giả định chưa kiểm chứng thật — đã khoá bắt buộc kiểm chứng trực tiếp tại `G4` với cờ `com.apple.quarantine` (ưu tiên tải trình duyệt, kéo Finder); (2) Nhóm chỉ có 1 máy Mac (macOS 26.3 arm64) nên `G2`/`G4` chỉ phủ 1 dòng chip Apple Silicon cụ thể và có rủi ro cache hệ thống/VM — buộc ghi rõ trong biên bản `G4`; (3) Ngưỡng `.app ≤ 100 MiB` và `.dmg ≤ 80 MiB` là mốc ban đầu sẽ đối chiếu lại khi build thật; (4) `Q6` (`xcodegen`, `xcodebuild`, `codesign`, `hdiutil`/`create-dmg`, CI `macos-latest`) đang `UNVERIFIED` nên giữ planning blocker dừng trước `/sdd-plan`.
- Alternatives considered: (1) Quét chuỗi thô toàn binary để chặn "Wine" — loại bỏ vì sẽ chặn oan các tệp/trường nội bộ đã khoá của `embed-wine`, thay bằng phạm vi quét bề mặt người dùng + allow-list tường minh (`REQ-012`); (2) Chặn `Blocked` ngay khi mất mạng cục bộ ở kịch bản (5) — tách thành lỗi môi trường kiểm thử được phép chạy lại khi có mạng (`REQ-016`).
- Required human decision: Người 3 (`hyy04`) duyệt báo cáo `.sdd/reviews/lint-macos-release-packaging.md` và ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` của `.sdd/features/macos-release-packaging/SPEC.md`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet khoa SPEC.md v1.0.0 cho G1-G4 (22 REQ, 4 NFR, 23 AC, 100% technology-neutral); dung truoc /sdd-plan cho embed-wine/T001 va xac minh cong cu dong goi trong Architecture Profile
- Reviewer: hyy04
- Reviewed at: 2026-12-08T16:13:06+07:00
- Follow-up: Stage 4 tep tren feature/macos-release-packaging va chay /git-validate --scope=commit --feature=macos-release-packaging
