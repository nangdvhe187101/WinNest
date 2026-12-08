# CONTEXT — macos-release-packaging

# Version: 0.1.0 (DRAFT)
# Status: PENDING HUMAN REVIEW
# Feature: macos-release-packaging
# Owner: Người 3 (hyy04)
# Ngày tạo: 2026-12-08

---

## Intent Packet

- WHAT: Thiết lập quy trình và bộ tiêu chuẩn phát hành WinNest độc lập trên macOS Apple Silicon (`arm64`, từ macOS 26.0 trở lên) gồm 4 chặng liên hoàn `G1`–`G4`: build gói ứng dụng phát hành `WinNest.app` (`G1`, không nhúng sẵn runtime theo cơ chế tải lần đầu của `embed-wine`), ký ad-hoc toàn gói kèm xác minh chữ ký và tài liệu hướng dẫn mở lần đầu vượt Gatekeeper (`G2`), đóng gói ảnh đĩa cài đặt `.dmg` chỉ đọc sạch tệp rác kèm mã băm phát hành SHA-256 (`G3`), và kiểm thử cài đặt trên môi trường macOS sạch kèm biên bản (`G4`).
- WHY: Người dùng cuối trên macOS cần một gói cài đặt `.dmg` gọn sạch, dễ kéo vào `Applications` và mở được trên máy sạch không cần công cụ lập trình hay dòng lệnh; đồng thời đội phát triển cần các cổng chặn rõ ràng trước phát hành để không xuất bản gói thiếu khai báo `.wapp`, thiếu dữ liệu kiểm chứng của thành phần tương thích, hỏng chữ ký trên Apple Silicon, lộ chữ/biểu tượng của lớp tương thích hoặc làm hỏng tài sản của các bản phát hành cũ.
- Definition of Done:
  - **(a) Kết quả người dùng quan sát được:**
    - Tải và mở ảnh đĩa cài đặt `WinNest-<version>-arm64.dmg` gọn sạch (chỉ gồm `WinNest.app` và liên kết kéo vào `Applications`), kéo cài đặt vào `Applications` không cần công cụ phát triển hay dòng lệnh.
    - Mở thành công `WinNest.app` lần đầu theo đúng tài liệu hướng dẫn vượt cảnh báo Gatekeeper bằng tiếng Việt (0 chữ "Wine", đã kiểm chứng trực tiếp trên macOS 26.x thật).
    - 100% bề mặt hiển thị tới người dùng (tên `.app`, tên `.dmg`, tiêu đề ổ đĩa cài đặt, thông tin ứng dụng, mô tả loại tệp `.wapp`, giao diện mở đầu và hướng dẫn cài đặt) không chứa chữ "Wine" hay logo Wine.
    - Hệ điều hành nhận diện và mở được tệp `.wapp` với WinNest (`C4`), thực hiện được luồng tải lần đầu thành phần tương thích (`embed-wine`) và gỡ cài đặt sạch bằng kéo vào Thùng rác.
  - **(b) Cổng kiểm định trước phát hành:**
    - `G1`: `WinNest.app` đạt đủ tiêu chí định danh, phiên bản SemVer đồng bộ số build tăng dần, biểu tượng, khai báo `.wapp` (`C4`), danh mục thành phần tương thích đã ghim đủ SHA-256 và dung lượng (`embed-wine` W-15), sạch bề mặt người dùng 0 chữ "Wine" và không chứa nhị phân runtime bên trong.
    - `G2`: Chữ ký ad-hoc nhất quán toàn bộ cấu trúc `WinNest.app` vượt qua cổng xác minh chữ ký bắt buộc trước `G3`; nêu rõ giới hạn chưa có Apple Developer ID / notarization.
    - `G3`: Ảnh đĩa `WinNest-<version>-arm64.dmg` ở chế độ chỉ đọc, sạch tệp rác phát triển, vượt qua kiểm tra toàn vẹn và có tệp mã băm `WinNest-<version>-arm64.dmg.sha256` khớp chính xác; tài liệu hướng dẫn mở lần đầu vượt Gatekeeper (tiếng Việt, 0 chữ "Wine") do Owner (`hyy04`) chuẩn bị và bàn giao ở bước `ReleaseReady`.
    - `G4`: Đạt đủ 6 kịch bản kiểm thử trên môi trường macOS 26.x sạch (`Q4`, gồm kiểm Gatekeeper bắt đầu từ `.dmg` có cờ `com.apple.quarantine` và ghi rõ các giới hạn môi trường vào biên bản) trước khi chốt `ReleaseReady`.
    - Bảo toàn nguyên vẹn tài sản và mã băm SHA-256 của các bản phát hành trước đó (`embed-wine` `T018`), và giữ `embed-wine/T017` cùng điều kiện hoàn tất `embed-wine/PLAN.md` mục 8.1 là cổng trước khi mở phân phối rộng (`Q5`).
- Boundaries (bao gồm — chỉ phạm vi `G1`–`G4`):
  - Chuẩn đầu ra và cổng kiểm định cho gói `WinNest.app` bản phát hành (`G1`), ký ad-hoc toàn gói + xác minh chữ ký + tài liệu hướng dẫn vượt cảnh báo Gatekeeper bằng tiếng Việt do Owner (`hyy04`) chuẩn bị và bàn giao ở `ReleaseReady` (`G2`/`G3`), đóng gói ảnh đĩa cài đặt `.dmg` chỉ đọc sạch tệp rác + kiểm tra toàn vẹn + tệp `.sha256` (`G3`), và tiêu chí + 6 kịch bản + biên bản kiểm thử môi trường sạch (`G4`).
  - Tuân thủ tuyệt đối quy tắc 0 chữ "Wine" / 0 logo Wine trên 100% bề mặt hướng tới người dùng của gói phát hành và tài liệu cài đặt.
  - Bảo toàn tài sản phát hành cũ và phân tách rõ cổng `ReleaseReady` nội bộ với cổng trước phân phối rộng (`embed-wine/T017`, `embed-wine/PLAN.md` mục 8.1).
- Exclusions (ngoài phạm vi — ghi rõ để tránh trôi scope):
  - **Ký chứng chỉ Apple Developer ID, gửi notarization / stapling chính thức và phân phối qua Mac App Store:** Hoãn sang đợt phát hành sau khi có tài khoản/chứng chỉ Apple Developer chính thức.
  - **Hỗ trợ máy Mac chip Intel (`x86_64`) hoặc ảnh đĩa đa kiến trúc (Universal Binary):** Hoãn theo quyết định `embed-wine` (bản đầu chỉ hỗ trợ Apple Silicon `arm64`, macOS 26.0 trở lên).
  - **Nhúng trực tiếp runtime lớp tương thích vào bên trong `WinNest.app`:** Bị loại trừ; runtime được tải lần đầu ở thời điểm chạy theo cơ chế `embed-wine`.
  - **Cơ chế tự động cập nhật trong ứng dụng (auto-updater / Sparkle) hoặc tự động đẩy bản phát hành lên kênh phân phối công khai:** Ngoài phạm vi `G1`–`G4`; Human chịu trách nhiệm xuất bản/tải lên bản phát hành cuối cùng.
- Decision owner: Người 3 (`hyy04`) — Feature Owner, người quyết định trực tiếp toàn bộ `Q1`–`Q6` cho feature `macos-release-packaging`.

---

## Bối cảnh kỹ thuật đã được duyệt & Architecture Profile

> Các mục dưới đây phản ánh trạng thái đã duyệt và các mục `UNVERIFIED` trong repository hiện có, không phải giả định tự thêm của Context.

- **Architecture Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`).
  - Baseline đã chốt: Swift 6 (`swift-tools-version: 6.0`) + SwiftUI, macOS Apple Silicon (`arm64`, deployment target `macOS 26.0` — Mac Intel deferred theo `embed-wine`), Clean Architecture 6 target SPM (`WinNestDomain`, `WinNestShared`, `WinNestUsecase`, `WinNestInterface`, `WinNestInfrastructure`, `WinNestApp`) + 3 test target, 0 third-party package.
  - Exact approved verification commands (mới kiểm chứng trên package thử ngoài repo): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`.
  - **Các binding và lệnh đóng gói hiện đang `UNVERIFIED` / chưa có trong profile (mục 3 & 3.1):**
    - `XcodeGen` (`xcodegen generate`): `PENDING, UNVERIFIED` (chưa cài trên máy dev, chưa có `project.yml`).
    - `xcodebuild`: `UNVERIFIED` (phụ thuộc project do XcodeGen sinh ra).
    - `codesign`, `codesign --verify --deep --strict <app>`, `xcrun notarytool`: `UNVERIFIED` (chưa kiểm chứng; `CONSTITUTION.md` v2.1.0 `ENG-03` **loại trừ rõ ràng lệnh ký, notarize, deploy, publish** khỏi ngoại lệ khởi tạo).
    - Công cụ tạo `.dmg` (`hdiutil` / `create-dmg`): **chưa có binding trong Architecture Profile**.
    - CI GitHub Actions `macos-latest`: `PENDING, UNVERIFIED` (workflow hiện tại vẫn là `ubuntu-latest`).
  - **Căn cứ cổng tạo artifact (mục 4 `.sdd/architecture-profile.md`):** `CONTEXT.md` (`/sdd-context`) và `SPEC.md` (`/sdd-spec`, yêu cầu technology-neutral) **được phép tạo** trong trạng thái hiện tại; `PLAN.md` và `TASKS.md` **tạm dừng** cho tới khi `embed-wine/T001` hoàn tất tạo `project.yml`, các công cụ/lệnh đóng gói được kiểm chứng thật trên macOS và `.sdd/architecture-profile.md` được Human duyệt lại.
- **Constitution & Governance:** `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED` — `SEC-01`, `DATA-01`, `ARCH-01`, `ENG-01`–`ENG-03`); `AGENTS.md` v2.0.0 trên nhánh hiện tại (chờ merge PR `chore/approve-agents-edit` lên v2.1.0); `.sdd/shared_context.md` v2.0.0 (`Project Ownership: team`, `Agent Execution: direct`); `.sdd/constraints/{global,business,safety}.md`.
- **Feature liên quan đã khoá trong repo:**
  - `embed-wine` (`SPEC.md` v1.2.2 `APPROVED & LOCKED`, `PLAN.md` v1.1.0 `APPROVED`, `TASKS.md` v1.1.0 `APPROVED`):
    - Mô hình tải lần đầu: gói `WinNest.app` đóng kèm tài nguyên nội bộ danh mục phiên bản ghim (`Resources/wine-releases.json` chứa phiên bản, SHA-256, dung lượng tải/giải nén, macOS tối thiểu, đường dẫn gốc, tệp bắt buộc, danh sách thư viện kèm tên hiển thị 0 chữ "Wine") và tệp cấu hình địa chỉ tải (`download-config.json`), **không** nhúng trực tiếp Wine runtime vào `.app`.
    - Cổng chặn trước phát hành: **W-15** (thiếu hoặc sai SHA-256 / dung lượng ghim, hoặc tên hiển thị thư viện chứa chữ "wine" phải chặn phát hành), **`T017`** (đo lại V5 HEAD/Range/If-Range trên release thật của WinNest — cổng trước phân phối rộng), **`T018`** (quy trình phát hành không xoá asset/SHA-256 bản cũ để giữ khả năng rollback `REQ-019` và tải lại `REQ-024`), cùng các điều kiện hoàn tất ở `embed-wine/PLAN.md` mục 8.1 (`T016b` AC-13/AC-14, `AC-40`, rà soát mục "Giới hạn đã biết").
    - **`embed-wine#REQ-025`** & **`wine-run-exe#REQ-011`**: tuyệt đối cấm hiển thị chữ "Wine" hay logo Wine trên mọi bề mặt hướng tới người dùng (tên `.app`, tên `.dmg`, giao diện ổ đĩa `.dmg`, metadata hiển thị trong `Info.plist`, hướng dẫn cài đặt/Gatekeeper).
  - `wapp-file-association` (C4, `SPEC.md` v1.0.0 `APPROVED & LOCKED`): khai báo nhận diện đuôi `.wapp` trong gói ứng dụng (một tệp nén đơn không phải thư mục/bundle, không phân biệt hoa thường, biểu tượng WinNest mặc định ở v1, hiện WinNest trong "Open With").
- **Ràng buộc phần cứng & giả định macOS 26.x chưa kiểm chứng:**
  - Theo `.sdd/architecture-profile.md` (RFC-001 R7), nhóm hiện chỉ có **1 máy Mac** (macOS 26.3 arm64) — ảnh hưởng tới cả `G2` (ký/xác minh trên đúng 1 máy), `G4` (môi trường sạch cùng máy vật lý, chỉ kiểm được 1 thế hệ chip Apple Silicon trong dải `M1`–`M4`).
  - **Giả định macOS 26.x cần kiểm chứng trực tiếp tại `G4`:** Hành vi ký ad-hoc, giao diện cảnh báo Gatekeeper và thao tác mở lần đầu trên macOS 26.x (nhấp chuột phải → Mở hay vào Cài đặt hệ thống → Quyền riêng tư & Bảo mật → "Vẫn mở") chưa được kiểm chứng thật trên hệ điều hành mục tiêu; mọi bước trong tài liệu hướng dẫn người dùng ở `Q2`/`Q3` **bắt buộc phải được xác minh trực tiếp trên macOS 26.x tại `G4`**, tuyệt đối không viết từ trí nhớ.

---

## Domain glossary

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| Gói ứng dụng phát hành (`WinNest.app`) | Gói phần mềm độc lập dành cho macOS Apple Silicon (`arm64`, từ macOS 26.0) chứa phần thực thi, tài nguyên giao diện, biểu tượng, khai báo nhận diện tệp `.wapp` và danh mục thành phần tương thích đã ghim; không chứa sẵn runtime tải lần đầu. |
| Ký ad-hoc (Ad-hoc Signing) | Hình thức ký cục bộ không gắn chứng chỉ Apple Developer ID, giúp hệ điều hành macOS Apple Silicon chấp nhận cấu trúc chữ ký toàn vẹn của gói ứng dụng khi người dùng chủ động cho phép mở; khác với ký Developer ID và notarization. |
| Cảnh báo Gatekeeper | Cơ chế bảo vệ của macOS khi mở ứng dụng tải từ bên ngoài (có cờ cách ly tải về từ Internet) chưa được chứng thực bằng Developer ID / notarization, yêu cầu người dùng thực hiện bước cho phép mở thủ công ở lần chạy đầu tiên. |
| Tài liệu hướng dẫn mở lần đầu | Tài liệu phát hành đi kèm bằng tiếng Việt (0 chữ "Wine") do Owner (`hyy04`) chuẩn bị và bàn giao ở bước `ReleaseReady`, chỉ rõ thao tác mở bản ký ad-hoc khi gặp cảnh báo Gatekeeper và bắt buộc được xác minh trực tiếp trên macOS 26.x thật tại `G4`. |
| Ảnh đĩa cài đặt (`.dmg`) | Tệp ảnh đĩa chỉ đọc `WinNest-<version>-arm64.dmg` dùng để phân phối WinNest cho người dùng cuối, bên trong chỉ hiển thị `WinNest.app` và liên kết kéo vào thư mục `Applications`, sạch hoàn toàn tệp rác phát triển. |
| Mã băm phát hành (Release SHA-256) | Tệp kiểm tra toàn vẹn `WinNest-<version>-arm64.dmg.sha256` tính trên ảnh đĩa `.dmg` phát hành cuối cùng để người dùng và quy trình kiểm định xác minh tệp không bị hỏng hay bị chỉnh sửa. |
| Danh mục thành phần tương thích đã ghim | Tập dữ liệu đóng kèm trong gói ứng dụng liệt kê phiên bản thành phần tương thích, mã băm SHA-256, dung lượng tải/giải nén, phiên bản macOS tối thiểu và tên hiển thị thư viện (0 chữ "Wine"). |
| Môi trường máy sạch (Clean Machine Environment) | Tài khoản người dùng macOS mới hoàn toàn sạch hoặc máy ảo macOS sạch trên macOS 26.x arm64 (ưu tiên máy vật lý thứ hai nếu mượn được), chưa từng cài WinNest hay có dữ liệu cấu hình cũ, dùng để chạy trọn bộ 6 kịch bản `G4` với `.dmg` mang cờ cách ly Internet. |
| Cổng kiểm định trước phát hành (Pre-release Gate) | Tập điều kiện bắt buộc đạt trước khi chốt `ReleaseReady` nội bộ (`G1`–`G4`, W-15, sạch chữ "Wine", chữ ký ad-hoc, toàn vẹn `.dmg`/`.sha256`, biên bản `G4`, bảo toàn bản cũ `T018`) và cổng bổ sung trước phân phối rộng (`embed-wine/T017`, `embed-wine/PLAN.md` mục 8.1). |

---

## Entity / trạng thái (mô tả nghiệp vụ, chưa thiết kế)

- **Release Candidate Bundle (Ứng viên gói phát hành `WinNest.app`):** Số phiên bản hiển thị (SemVer), số bản dựng tăng dần (build number), kiến trúc mục tiêu (`arm64`), phiên bản macOS tối thiểu (`26.0`), mã định danh ứng dụng, biểu tượng, khai báo loại tệp `.wapp`, danh mục thành phần tương thích đã ghim và trạng thái đạt/chặn trước đóng gói.
- **Signing Verification Record (Bản ghi xác minh chữ ký):** Chế độ ký (`ad-hoc`), kết quả kiểm tra tính nhất quán toàn gói (`PASS`/`FAIL`), thời điểm kiểm tra và lưu ý giới hạn Gatekeeper đi kèm (cần xác minh thực tế trên macOS 26.x tại `G4`).
- **Distribution Disk Image & Companion Guide (Ảnh đĩa phân phối `.dmg` & tài liệu đi kèm):** Tên tệp chuẩn hoá `WinNest-<version>-arm64.dmg`, cấu trúc tối giản bên trong (`WinNest.app` + liên kết `Applications`), trạng thái chỉ đọc & sạch tệp rác, kết quả kiểm tra toàn vẹn ảnh đĩa, tệp mã băm `WinNest-<version>-arm64.dmg.sha256` và tài liệu hướng dẫn mở lần đầu vượt Gatekeeper do Owner (`hyy04`) bàn giao ở `ReleaseReady`.
- **Clean-Machine Verification Report (Biên bản kiểm thử máy sạch `G4`):** Mô tả môi trường sạch đã dùng (phiên bản macOS 26.x, chip Apple Silicon cụ thể, loại môi trường sạch), bằng chứng `.dmg` có cờ `com.apple.quarantine` ở kịch bản (2), kết quả `PASS`/`FAIL` cho đủ 6 kịch bản bắt buộc, rà soát 0 chữ "Wine"/logo, ghi nhận rõ giới hạn môi trường (chung máy vật lý / cache Gatekeeper-LaunchServices / môi trường ảo hoá nếu dùng VM / phụ thuộc mạng & release thật ở kịch bản tải lần đầu) và kết luận chốt phát hành.
- **Release Packaging Lifecycle State (7 trạng thái chặng `G1`–`G4`):**
  - `Drafting`: Chuẩn bị phiên bản SemVer, số build tăng dần, rà soát điều kiện đầu vào và danh mục thành phần tương thích đã ghim.
  - `Building` (`G1`): Tạo gói `WinNest.app` bản phát hành độc lập và kiểm tra đủ tiêu chí chặn cứng (`Q1`).
  - `Signing` (`G2`): Thực hiện ký ad-hoc nhất quán toàn bộ gói `WinNest.app` và chạy cổng xác minh chữ ký bắt buộc.
  - `Packaging` (`G3`): Đóng gói ảnh đĩa cài đặt `.dmg` chỉ đọc sạch tệp rác (chỉ `WinNest.app` + liên kết `Applications`), kiểm tra toàn vẹn ảnh đĩa và xuất tệp `.sha256` riêng.
  - `VerifyingCleanMachine` (`G4`): Thực thi trọn bộ 6 kịch bản kiểm thử trên môi trường macOS 26.x sạch (có cờ cách ly tải về cho kịch bản Gatekeeper), xác minh trực tiếp hướng dẫn vượt Gatekeeper trên macOS 26.x thật và lập biên bản `G4`.
  - `ReleaseReady`: Toàn bộ cổng `G1`–`G4` đạt, kèm tài liệu hướng dẫn mở lần đầu do Owner (`hyy04`) bàn giao; sẵn sàng bàn giao nội bộ cho Human (phân phối rộng chờ thêm `embed-wine/T017` và `embed-wine/PLAN.md` mục 8.1).
  - `Blocked`: Dừng ngay khi bất kỳ cổng nào thất bại (thiếu/sai SHA-256 hoặc dung lượng ghim, lộ chữ "Wine"/logo trên bề mặt người dùng, thiếu biểu tượng hoặc khai báo `.wapp`, còn nhị phân runtime trong `.app`, chữ ký ad-hoc lỗi, ảnh đĩa hỏng/lẫn tệp rác, trượt kịch bản máy sạch, hoặc có nguy cơ xoá/ghi đè tài sản bản phát hành cũ).
- **Quy tắc nghiệp vụ cốt lõi:**
  - **Chặn sớm, không phát hành gói lỗi (`W-15`, `G1`–`G3`):** Bất kỳ thiếu sót nào ở danh mục ghim, định danh `.wapp`, biểu tượng, rò rỉ runtime, chữ ký ad-hoc hoặc toàn vẹn ảnh đĩa phải chuyển ngay sang `Blocked`.
  - **Không lộ thương hiệu lớp tương thích (`embed-wine#REQ-025`, `wine-run-exe#REQ-011`):** 100% bề mặt hướng tới người dùng của gói `.app`, ảnh đĩa `.dmg` và tài liệu hướng dẫn cài đặt/Gatekeeper không chứa chữ "Wine" hay logo Wine.
  - **Xác minh thực tế trên macOS 26.x & chống kiểm chứng giả (`G2`, `G4`):** Tài liệu hướng dẫn mở lần đầu phải xác minh trực tiếp trên macOS 26.x thật; kịch bản Gatekeeper bắt buộc chạy từ `.dmg` mang cờ `com.apple.quarantine` và biên bản `G4` phải trung thực mọi giới hạn môi trường.
  - **Bảo toàn bản phát hành cũ & ranh giới con người (`embed-wine` `T018`, `AGENTS.md` §3, `SEC-01`):** Tuyệt đối không xoá hay ghi đè tệp/SHA-256 của bản phát hành cũ; không tự động đẩy lên kênh phân phối công khai và không chứa secret/chứng chỉ mật trong gói phân phối.

---

## Stakeholder và decision maker

- **Người dùng cuối macOS (không chuyên kỹ thuật):** Muốn tải một tệp `.dmg` gọn sạch, kéo `WinNest.app` vào `Applications`, làm theo tài liệu hướng dẫn ngắn bằng tiếng Việt đã kiểm chứng trên macOS 26.x để mở bản ký ad-hoc, mở được tệp `.wapp`, tải lần đầu thành phần tương thích trơn tru và gỡ sạch khi không dùng nữa.
- **Người 3 (`hyy04`) — Feature Owner & Decision Maker (`G1`–`G4`):** Chịu trách nhiệm phân tích, đặc tả, quyết định trực tiếp toàn bộ `Q1`–`Q6` và chuẩn bị/bàn giao tài liệu hướng dẫn mở lần đầu vượt Gatekeeper ở bước `ReleaseReady`.
- **Thành viên vận hành máy Mac (`nang` / người chạy đóng gói & kiểm thử thực tế trên macOS):** Thực thi kiểm chứng công cụ đóng gói trên macOS 26.x arm64, cập nhật Architecture Profile và phối hợp chạy kịch bản `G4` trên môi trường sạch.

---

## Business, technical và time constraint

- **Ranh giới đợt SDD hiện tại (dừng có chủ đích sau Pha 1):** Các công cụ build gói `.app`, ký và đóng gói `.dmg` hiện ở trạng thái `UNVERIFIED` hoặc chưa có binding trong `.sdd/architecture-profile.md` v2.0.0 và `embed-wine/T001` chưa tạo `project.yml` → đợt này chỉ hoàn tất Pha 0 (`CONTEXT.md`) và Pha 1 (`SPEC.md` `APPROVED & LOCKED` + `/sdd-lint`), **tạm dừng trước `/sdd-plan` và `/sdd-tasks`** cho tới khi `embed-wine/T001` hoàn tất và các công cụ đóng gói được xác minh/duyệt lại trong Architecture Profile.
- **Giới hạn phần cứng nhóm (1 máy Mac duy nhất, macOS 26.3 arm64):** Ảnh hưởng đồng thời tới `G2` (ký và xác minh chỉ chạy trên 1 máy), `G4` (kiểm thử môi trường sạch trên cùng máy vật lý hoặc VM nên có thể bị ảnh hưởng bởi cache hệ thống/ảo hoá, chỉ kiểm được 1 thế hệ chip Apple Silicon trong dải `M1`–`M4`) và giới hạn chỉ hỗ trợ Apple Silicon (`arm64`, macOS 26.0+) ở bản đầu.
- **Giả định macOS 26.x chưa kiểm chứng (`G2`/`G4`):** Hành vi ký ad-hoc, cảnh báo Gatekeeper và thao tác mở lần đầu cụ thể trên macOS 26.x phải được xác minh trực tiếp trên máy thật ở `G4` trước khi chốt nội dung tài liệu hướng dẫn người dùng.
- **Bảo mật & an toàn dữ liệu (`CONSTITUTION.md` `SEC-01`, `DATA-01`, `ENG-03`):** Không nhúng secret, chứng chỉ riêng, tệp môi trường hay dữ liệu máy dev vào `.app`/`.dmg`; mọi lệnh ký/notarize/publish nằm ngoài ngoại lệ khởi tạo `ENG-03` và cần Human trực tiếp duyệt/thực thi.
- **Chuyển sang bước Clarification-First của `/sdd-spec` (không nhồi vào Context):**
  1. **Phân biệt phạm vi kiểm "0 chữ Wine":** tách rõ **bề mặt hướng tới người dùng** (tên `.app`, tên `.dmg`, tiêu đề ổ đĩa, thông tin hiển thị ứng dụng, mô tả loại tệp `.wapp`, tên hiển thị thư viện, giao diện & tài liệu hướng dẫn) với tệp nội bộ đã khoá của `embed-wine` (như `Resources/wine-releases.json` không lộ ra người dùng).
  2. **Quy tắc ký lại toàn gói & thứ tự ký thành phần lồng nhau (`G2`):** bắt buộc ký lại toàn bộ gói nếu bất kỳ tệp nào trong `WinNest.app` bị chỉnh sửa sau khi ký, và ký từ thành phần bên trong ra gói `.app` bên ngoài để không làm vỡ chữ ký.
  3. **Bảo vệ toàn vẹn `.dmg`/`.sha256` & chống ghi đè bản trùng phiên bản (`G3`):** quy tắc không sửa ảnh đĩa sau khi băm, kiểm khớp SHA-256 trước bàn giao và chặn ghi đè bản phát hành đã tồn tại trùng phiên bản/tên tệp.
  4. **Luồng thoát trạng thái `Blocked`:** quy tắc sau khi khắc phục nguyên nhân chặn ở chặng nào thì quay về chạy lại từ chặng tương ứng (không nhảy cóc cổng xác minh).
  5. **Nguồn cấp số build tăng dần (`Q1`):** xác định nguồn sinh và quy tắc tăng đơn điệu của số build đồng bộ với SemVer.
  6. **Phạm vi ảnh hưởng của giới hạn 1 máy Mac (`G2`/`G4`):** ghi nhận rõ giới hạn ký/xác minh trên 1 máy và chỉ kiểm chứng được 1 thế hệ chip Apple Silicon (`M1`–`M4`), cùng ngưỡng dung lượng/thời gian tối đa của `.app` (không runtime) và `.dmg`, bước Gatekeeper xác minh trên macOS 26.x, cấu trúc chuẩn biên bản `G4` và tiêu chí phân loại lỗi chặn (`blocker`) so với lưu ý đã biết (`known issue`).

---

## Open questions và disposition

| # | Câu hỏi nghiệp vụ | Quyết định đã chốt / Hướng xử lý | Disposition | Decision owner |
| :--- | :--- | :--- | :--- | :--- |
| Q1 | **Quy ước định danh, phiên bản, đặt tên tệp phát hành & điều kiện chặn cứng (`G1`)** | **(a) Quy ước định danh/phiên bản/tên tệp:** `WinNest.app`, `WinNest-<version>-arm64.dmg`, `WinNest-<version>-arm64.dmg.sha256` (0 chữ "Wine"); phiên bản theo SemVer (ví dụ `0.1.0`) đồng bộ với số build tăng dần (nguồn cấp số build chốt ở Clarification-First của `SPEC.md`). **(b) Điều kiện chặn cứng `G1` (theo tiêu chí):** chuyển `Blocked` ngay nếu thiếu/sai SHA-256 hoặc dung lượng trong danh mục ghim (`embed-wine` W-15), thiếu biểu tượng, thiếu khai báo `.wapp` (`C4`), lộ chữ "Wine"/logo trên bề mặt người dùng, hoặc còn nhị phân runtime bên trong gói `.app`. | **RESOLVED** | Người 3 (`hyy04`) |
| Q2 | **Phạm vi ký ad-hoc (`G2`) & hướng dẫn vượt cảnh báo Gatekeeper cho người dùng** | Ký ad-hoc nhất quán toàn bộ cấu trúc `WinNest.app` + cổng xác minh chữ ký bắt buộc trước khi sang `G3`; nêu rõ giới hạn chưa có Apple Developer ID / notarization; kèm hướng dẫn ngắn bằng tiếng Việt (0 chữ "Wine") **bắt buộc được kiểm chứng trực tiếp trên macOS 26.x thật ở `G4`** (không viết từ trí nhớ). | **RESOLVED** | Người 3 (`hyy04`) |
| Q3 | **Nội dung bên trong ảnh đĩa cài đặt `.dmg` (`G3`) & tệp mã băm phát hành** | Chọn **(A)**: bên trong `.dmg` chỉ gồm `WinNest.app` + liên kết kéo vào `Applications` (chỉ đọc, sạch tệp rác phát triển, qua kiểm toàn vẹn và luôn xuất kèm tệp `.sha256` riêng). Chốt rõ: **tài liệu hướng dẫn mở lần đầu vượt Gatekeeper (tiếng Việt, 0 chữ "Wine") là tài liệu phát hành đi kèm do Owner (`hyy04`) chuẩn bị và bàn giao ở bước `ReleaseReady`** (thuộc phạm vi `G2`/`G3`). | **RESOLVED** | Người 3 (`hyy04`) |
| Q4 | **Định nghĩa "môi trường máy sạch" & bộ kịch bản tối thiểu bắt buộc đạt cho `G4`** | Chọn **(A)**: chấp nhận tài khoản người dùng macOS mới hoàn toàn sạch hoặc máy ảo macOS sạch trên macOS 26.x arm64 (ưu tiên mượn máy vật lý thứ hai nếu có điều kiện), chạy đủ 6 kịch bản bắt buộc (cài từ `.dmg` vào `Applications`, mở qua Gatekeeper, rà 0 chữ "Wine"/logo, nhận diện mở `.wapp` `C4`, tải lần đầu `embed-wine`, gỡ sạch bằng kéo vào Thùng rác) cùng **4 điều kiện chống kiểm chứng giả**: (1) kịch bản Gatekeeper bắt buộc bắt đầu từ `.dmg` có cờ `com.apple.quarantine` (tải qua trình duyệt hoặc gắn cờ mô phỏng tải từ Internet); (2) biên bản `G4` ghi rõ giới hạn "chung máy vật lý với máy phát triển" (cache Gatekeeper/LaunchServices có thể ảnh hưởng kịch bản (2) và (4)); (3) nếu dùng VM trên Apple Silicon, ghi rõ giới hạn Virtualization framework; (4) ghi rõ kịch bản (5) tải lần đầu phụ thuộc có mạng và bản release thật của WinNest (`embed-wine/T017`). | **RESOLVED** | Người 3 (`hyy04`) |
| Q5 | **Bảo toàn bản phát hành cũ (`embed-wine` `T018`/`T017`) & ranh giới đợt SDD hiện tại** | Chốt cả 2 ý: (1) Bảo toàn nguyên vẹn tài sản & mã băm SHA-256 của các bản phát hành cũ (`embed-wine` `T018`), đồng thời chốt `embed-wine/T017` (và các điều kiện hoàn tất `embed-wine/PLAN.md` mục 8.1) là điều kiện cổng trước **phân phối rộng** (không chặn đạt `ReleaseReady` nội bộ); (2) Đợt SDD hiện tại dừng sau `CONTEXT.md` + `SPEC.md` (`APPROVED & LOCKED` + `/sdd-lint`), chỉ mở `/sdd-plan` và `/sdd-tasks` sau khi `embed-wine/T001` hoàn tất và các công cụ đóng gói được kiểm chứng/duyệt lại trong `.sdd/architecture-profile.md`. | **RESOLVED** | Người 3 (`hyy04`) |
| Q6 | **Chi tiết kỹ thuật công cụ build, ký, tạo `.dmg`, `project.yml`/`Info.plist` & CI macOS** | Chốt lệnh cụ thể cho `xcodegen`/`xcodebuild`, cờ `codesign` ad-hoc & `codesign --verify`, lựa chọn công cụ tạo ảnh đĩa (`hdiutil` hay `create-dmg`), vị trí script đóng gói trong `scripts/`, cấu trúc `project.yml`/`Info.plist` và cấu hình CI `macos-latest` tại `PLAN.md` sau khi kiểm chứng trên máy Mac và cập nhật `.sdd/architecture-profile.md`. | **DEFERRED** — chốt ở `/sdd-plan` sau khi duyệt lại Architecture Profile | Người 3 (`hyy04`) |

Không có câu hỏi material nào bị bỏ trống disposition hoặc do Agent tự giả định.

---

## Methodology Profile

- Depth: DETAILED
- Rationale: `macos-release-packaging` (`G1`–`G4`) là cổng phát hành trực tiếp tới máy người dùng cuối trên macOS Apple Silicon, chịu các ràng buộc nghiêm ngặt về toàn vẹn dữ liệu ghim (`embed-wine` W-15, `T018`), chữ ký ứng dụng ad-hoc và trải nghiệm Gatekeeper cần kiểm chứng thực tế trên macOS 26.x (`G2`), sạch tệp rác/secret (`SEC-01`), ẩn tuyệt đối thương hiệu lớp tương thích (`embed-wine#REQ-025`, `wine-run-exe#REQ-011`) và kiểm thử chống kiểm chứng giả trên môi trường sạch (`G4`, `C4`, `embed-wine`). Mức `DETAILED` bảo đảm đủ yêu cầu EARS, vòng đời trạng thái 7 bước, cổng chặn lỗi rõ ràng và tiêu chí nghiệm thu kiểm chứng được.
- Scope phasing (theo `Q5` và `.sdd/architecture-profile.md` mục 4): Đợt SDD hiện tại chỉ hoàn tất Pha 0 (`CONTEXT.md`) và Pha 1 (`SPEC.md` `APPROVED & LOCKED` + `/sdd-lint`); tạm dừng trước `/sdd-plan` và `/sdd-tasks` đến khi `embed-wine/T001` hoàn tất và các công cụ đóng gói được xác minh/duyệt lại trong `.sdd/architecture-profile.md`.
- Risk posture: elevated
- High-risk review route: `Human Final Review` bắt buộc qua `/sdd-review` cho mọi artifact; dừng bắt buộc trước `/sdd-plan`/`/sdd-tasks` đến khi công cụ đóng gói được xác minh và duyệt lại trong `.sdd/architecture-profile.md`; không áp dụng ngoại lệ `ENG-03` cho lệnh ký/notarize/publish; Human trực tiếp giữ quyền phát hành và ký xác nhận biên bản `G4`.
- Unresolved-decision owner: Người 3 (`hyy04`) cho toàn bộ `Q1`–`Q6` (hiện còn **0** câu `BLOCKING`; `Q1`–`Q5` đã `RESOLVED`, chỉ còn `Q6` `DEFERRED` đến `/sdd-plan`).

---

## Describe-back record

- WHAT understood: Đặc tả quy trình và cổng kiểm định phát hành WinNest độc lập trên macOS Apple Silicon (`arm64`, macOS 26.0+) gồm 4 chặng `G1`–`G4`: build `WinNest.app` độc lập (đủ định danh, SemVer + số build tăng dần, biểu tượng, `.wapp`, danh mục ghim đủ SHA-256/dung lượng, không nhúng runtime), ký ad-hoc toàn gói kèm xác minh chữ ký và tài liệu hướng dẫn vượt Gatekeeper kiểm chứng trực tiếp trên macOS 26.x thật, đóng gói `.dmg` chỉ đọc sạch tệp rác (chỉ `WinNest.app` + liên kết `Applications`) kèm tệp `.sha256` riêng, và kiểm thử máy sạch 6 kịch bản (`G4`) với 4 điều kiện chống kiểm chứng giả.
- WHY understood: Cung cấp cho người dùng cuối bản cài đặt `.dmg` gọn sạch, mở được trên máy sạch bằng hướng dẫn tiếng Việt đáng tin cậy (0 chữ "Wine"), đồng thời khóa chặt các cổng chặn trước phát hành về toàn vẹn dữ liệu ghim, chữ ký Apple Silicon, sạch thương hiệu lớp tương thích và bảo toàn tài sản bản phát hành cũ.
- Definition of Done understood: Tách rõ 2 nhóm: (a) Kết quả người dùng quan sát được (cài từ `.dmg` gọn sạch, mở qua hướng dẫn Gatekeeper đã kiểm chứng trên macOS 26.x thật, 0 chữ "Wine"/logo trên bề mặt người dùng, mở `.wapp`, tải lần đầu `embed-wine`, gỡ sạch); và (b) Cổng kiểm định trước phát hành (`G1` đủ dữ liệu ghim W-15 & không nhúng runtime, `G2` xác minh chữ ký ad-hoc, `G3` toàn vẹn `.dmg` + `.sha256` + tài liệu hướng dẫn mở lần đầu do `hyy04` bàn giao ở `ReleaseReady`, `G4` đạt đủ 6 kịch bản có cờ `com.apple.quarantine` và biên bản ghi rõ giới hạn môi trường, bảo toàn bản cũ `T018`, tách rõ cổng phân phối rộng `T017`).
- Boundaries and exclusions understood: Phạm vi bao gồm chuẩn đầu ra, tài liệu hướng dẫn mở lần đầu do Owner bàn giao và cổng kiểm định `G1`–`G4`. Loại trừ Apple Developer ID / notarization / App Store, Mac Intel / Universal, nhúng runtime vào `.app`, auto-updater và tự động publish. Ranh giới dừng sau Pha 1 (chưa lập `PLAN`/`TASKS`) được đặt rõ tại `Business, technical và time constraint` và `Methodology Profile`.
- Assumptions and unknowns:
  - Không còn câu hỏi `BLOCKING` nào trước `/sdd-spec` (`Q1`–`Q5` đều đã `RESOLVED`).
  - Hành vi ký ad-hoc, cảnh báo Gatekeeper và thao tác mở lần đầu trên macOS 26.x được ghi rõ là giả định chưa kiểm chứng, bắt buộc xác minh trực tiếp trên macOS 26.x tại `G4`.
  - `Q6` (`DEFERRED` đến `/sdd-plan` sau khi duyệt lại Architecture Profile): lệnh `xcodegen`/`xcodebuild`, cờ `codesign`, lựa chọn `hdiutil`/`create-dmg`, `project.yml`/`Info.plist`, script đóng gói trong `scripts/` và CI `macos-latest`.
  - 6 nhóm chi tiết & ngưỡng cụ thể chuyển sang bước Clarification-First của `/sdd-spec` (phạm vi kiểm 0 chữ "Wine" bề mặt người dùng vs tệp nội bộ `embed-wine`, ký lại toàn gói & thứ tự ký lồng nhau, bảo vệ `.dmg`/`.sha256` & chống ghi đè bản trùng phiên bản, luồng thoát `Blocked`, nguồn cấp số build tăng dần, giới hạn 1 máy Mac cho `G2`/`G4` và cấu trúc biên bản `G4`).
- Material questions and disposition: `Q1`–`Q5` `RESOLVED`; `Q6` `DEFERRED` (chốt ở `/sdd-plan` sau khi duyệt lại Architecture Profile).
- Consistency check: Đã đối chiếu với `CONSTITUTION.md` v2.1.0, `.sdd/architecture-profile.md` v2.0.0 (mục 2, 3, 3.1, 4), `embed-wine` (`SPEC.md` v1.2.2, `PLAN.md` v1.1.0, `TASKS.md` v1.1.0), `wine-run-exe` (`SPEC.md` v0.2.1 `REQ-011`) và `wapp-file-association` (`SPEC.md` v1.0.0). `Intent Packet`, `Domain glossary`, `Entity / trạng thái` và `Q1`–`Q5` nhất quán với toàn bộ quyết định đã chốt, không chứa lệnh hay binding công cụ chưa duyệt (chỉ ghi nhận trạng thái `UNVERIFIED` từ Architecture Profile), và `Definition of Done` tách bạch kết quả người dùng với cổng kiểm định mà không chứa tiêu chí quy trình SDD.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/macos-release-packaging/CONTEXT.md` v0.1.0 (`DRAFT`, cập nhật chốt toàn bộ `Q1`–`Q5` thành `RESOLVED`, còn **0** câu `BLOCKING`, giữ `Q6` `DEFERRED`, tách 2 nhóm `DoD`, ghi rõ giả định macOS 26.x và 4 ràng buộc chống kiểm chứng giả `G4`, bổ sung danh mục Clarification-First cho `/sdd-spec`)
- Recommendation: Người 3 (`hyy04`) phê duyệt `.sdd/features/macos-release-packaging/CONTEXT.md` v0.1.0 qua `/sdd-review --feature=macos-release-packaging --artifact=context --status=APPROVED ...` để mở khoá chuyển sang `/sdd-spec --feature=macos-release-packaging` (bắt đầu bằng Clarification-First).
- Evidence: Chỉ đạo chốt `Q1`–`Q5` và 6 bổ sung ngày 2026-12-08; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`, mục 2, 3, 3.1, 4); `CONSTITUTION.md` v2.1.0 (`SEC-01`, `DATA-01`, `ENG-03`); `embed-wine` (`SPEC.md` v1.2.2 `REQ-019`/`024`/`025`, `PLAN.md` v1.1.0 mục 8.1, `TASKS.md` v1.1.0 `W-15`/`T017`/`T018`); `wine-run-exe` (`SPEC.md` v0.2.1 `REQ-011`); `wapp-file-association` (`SPEC.md` v1.0.0 `REQ-001`).
- Risks and assumptions: (1) Hành vi ký ad-hoc, cảnh báo Gatekeeper và thao tác mở lần đầu trên macOS 26.x là giả định chưa kiểm chứng, bắt buộc xác minh trực tiếp trên macOS 26.x tại `G4` trước khi chốt hướng dẫn người dùng; (2) Nhóm chỉ có 1 máy Mac (macOS 26.3 arm64) nên `G2` chỉ ký/xác minh trên 1 máy và `G4` có rủi ro cache Gatekeeper/LaunchServices hoặc giới hạn Virtualization framework (đã chặn bằng cờ `com.apple.quarantine` và ghi nhận minh bạch trong biên bản `G4`); (3) Các công cụ đóng gói còn `UNVERIFIED` nên dừng cứng trước `/sdd-plan`/`/sdd-tasks`.
- Alternatives considered: (1) Đính kèm tệp hướng dẫn cài đặt vào ngay bên trong `.dmg` (`Q3` phương án B) — không chọn để giữ ảnh đĩa tối giản chỉ gồm `WinNest.app` + liên kết `Applications`, thay bằng tài liệu hướng dẫn phát hành đi kèm do Owner (`hyy04`) bàn giao ở `ReleaseReady`; (2) Bắt buộc máy Mac vật lý thứ hai cho `G4` (`Q4` phương án B) — không chọn vì nhóm hiện chỉ có 1 máy Mac, thay bằng môi trường sạch có cờ `com.apple.quarantine` + ghi rõ giới hạn và ưu tiên mượn máy thứ hai nếu có điều kiện.
- Required human decision: Người 3 (`hyy04`) kiểm tra lại `CONTEXT.md` v0.1.0 sau khi chốt `Q1`–`Q5` và ghi `APPROVED`, `REVISE` hoặc `REJECTED` trong `Human Final Review` qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet CONTEXT.md v0.1.0 cho G1-G4 (da chot Q1-Q5, tach 2 nhom DoD, ghi ro gia dinh macOS 26.x va 4 dieu kien chong kiem chung gia G4, dung sau Pha 1 cho den khi Architecture Profile verify cong cu dong goi)
- Reviewer: hyy04
- Reviewed at: 2026-12-08T15:58:25+07:00
- Follow-up: Chay /sdd-spec --feature=macos-release-packaging
