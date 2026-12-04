# PLAN — app-list

# Version: 1.0.0
# Status: DRAFT
# Spec: `.sdd/features/app-list/SPEC.md` v1.0.0 APPROVED & LOCKED
# Feature: app-list
# Owner: Người 3 (hyy04)
# Depth: DETAILED (kế thừa CONTEXT/SPEC) · Risk posture: elevated
# Ngày tạo: 2026-12-04

---

## 1. Architecture Profile Reference

- **Profile:** `.sdd/architecture-profile.md` v2.0.0 (`Status: APPROVED`, `nang`, `2026-12-04T04:10:57+07:00`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `.sdd/reviews/lint-app-list.md` (`APPROVED`, `hyy04`, `2026-12-04T21:39:09+07:00`).
- **Binding sử dụng:** Swift 6 (`swift-tools-version: 6.0`), SwiftUI, macOS Apple Silicon (`arm64`, deployment target macOS 26.0), Clean Architecture 6 SPM target (profile mục 2.1), lưu cục bộ file JSON (`Codable`) ghi nguyên tử trong `Application Support`, validation bằng Swift thuần trong Usecase, Swift Testing (`import Testing`).
- **Exact approved commands:** `swift build` · `swift test` · `swift format lint --strict --recursive Sources Tests Package.swift`.
- **Không dùng / chưa kiểm chứng:** Không dùng HTTP server, DB, ORM, cache, message broker hay third-party package; không dựa vào công cụ `UNVERIFIED` (XcodeGen, `xcodebuild`, CI macOS, ký/notarize).
- **Phụ thuộc khởi tạo repo:** Repository chưa có `Package.swift` và `Sources/WinNest*`; mọi task triển khai code của `app-list` chỉ bắt đầu sau khi `embed-wine` T001 hoàn tất tạo khung SPM và Human duyệt lại Architecture Profile (`ENG-03` RFC-002).

---

## 2. Architectural Approach

Áp dụng Clean Architecture / Hexagonal theo `ARCH-01`: toàn bộ nghiệp vụ (giải mã 2 pha `schemaVersion` trước `apps`, chuẩn hóa `AppEntry`, sắp xếp tất định trong cùng locale, chính sách bảo toàn dữ liệu `DATA-01`, timeout kiểm tra đĩa 3 giây/mục, upsert giữ `addedAt`) nằm trong `WinNestDomain` và `WinNestUsecase`, giao tiếp với hệ thống tệp/đồng hồ/ảnh qua **port** (Swift protocol). `WinNestInfrastructure` triển khai port bằng Foundation/AppKit/ImageIO; `WinNestInterface` (SwiftUI) chỉ gọi Usecase và không bao giờ truy cập trực tiếp filesystem hay `library.json`.

- **Giải mã 2 pha (`REQ-010`, `REQ-011`):** Đọc lớp vỏ JSON chứa `schemaVersion` trước; nếu là số nguyên dương `> 1` thì dừng ngay ở `IncompatibleVersion` mà không giải mã `apps`.
- **Kiểm tra đĩa song song & timeout 3 giây không bị treo (`REQ-001`, `REQ-007`, `NFR-01`):** Giới hạn tối đa 16 probe chạy song song qua `withTaskGroup` để tránh cạn file descriptor. **Timeout 3 giây tính từ lúc từng probe bắt đầu chạy**, triển khai bằng một `withCheckedContinuation` duy nhất có khóa chống resume 2 lần kết hợp `DispatchQueue` + timer (`AppListClockPort`) để trả ngay `Inaccessible` sau 3 giây mà **không bị `withTaskGroup` đợi syscall treo**.
- **Kiểm thử hoàn toàn độc lập:** Toàn bộ `AC-01`–`AC-17` kiểm chứng được bằng `swift test` qua port giả (tệp > 5 MiB, > 16 mục cùng treo quá 3 giây, đủ 5 bản sao lưu, symlink, lỗi quyền I/O, 200 mục ≤ 500 ms) mà không cần ổ rời thật hay D3/D4.

---

## 3. Components

Mọi file đặt dưới thư mục con `AppList/` để tách biệt sở hữu file với `embed-wine`; mỗi file ≤ 200 dòng, method ≤ 50 dòng (`.sdd/constraints/global.md` §3); mọi business method trong `WinNestUsecase` gắn `/// @ears .sdd/features/app-list/SPEC.md#REQ-XXX` (`ENG-01`).

| Layer / Target | File (đề xuất) | Trách nhiệm & giao diện chính |
| :--- | :--- | :--- |
| `WinNestDomain` | `Sources/WinNestDomain/AppList/AppEntry.swift` | Entity `AppEntry`, `AppLibraryDocument`, `AppAvailability`, `AppListItem` |
| `WinNestDomain` | `Sources/WinNestDomain/AppList/AppListState.swift` | `AppLibraryViewState`, `AppListBlockedReason`, `AppIconSource` (`loaded`/`fallback`) |
| `WinNestDomain` | `Sources/WinNestDomain/AppList/AppEntryNormalizer.swift` | Cắt khoảng trắng `id`/`name`/`version`, giữ nguyên `bundlePath`/`iconPath`, validate `addedAt`, kiểm trùng `id`, comparator A → Z (`localizedStandardCompare` → `addedAt` → `id` UTF-8) |
| `WinNestShared` | `Sources/WinNestShared/AppList/AppListError.swift` | Typed error `AppListError` map sang thông báo an toàn không lộ stack trace/PII/đường dẫn tuyệt đối (`SEC-01`, `ENG-02`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/AppList/AppListPorts.swift` | Protocol `AppLibraryStorePort`, `AppDiskProbePort`, `AppIconLoaderPort`, `AppListClockPort` |
| `WinNestUsecase` | `Sources/WinNestUsecase/AppList/AppLibraryCodec.swift` | Giải mã 2 pha (`schemaVersion` trước `apps`), chuẩn hóa đọc (`W-02`), phát hiện hỏng/trùng `id` (`REQ-010`, `REQ-011`) |
| `WinNestUsecase` | `Sources/WinNestUsecase/AppList/LoadAppListUseCase.swift` | Điều phối `REQ-001`–`REQ-013`, `REQ-017`: kiểm 5 MiB, đọc, giải mã 2 pha, phục hồi tệp hỏng (< 5 bản), gọi probe song song, sắp xếp |
| `WinNestUsecase` | `Sources/WinNestUsecase/AppList/ParallelDiskProbeRunner.swift` | Hàng đợi song song (tối đa 16 probe), timeout 3 giây tính từ lúc từng probe bắt đầu qua single guarded `withCheckedContinuation` + `DispatchQueue` + timer |
| `WinNestUsecase` | `Sources/WinNestUsecase/AppList/SaveAppEntryUseCase.swift` | Điều phối `REQ-014`–`REQ-017`, `W-03`: validate, chặn ghi đè khi tệp hiện có bị chặn/hỏng `DATA-01`, tạo mới `schemaVersion = 1`, upsert giữ `addedAt`, ghi nguyên tử |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/AppList/JSONAppLibraryStore.swift` | Triển khai `AppLibraryStorePort`: kiểm ≤ 5 MiB trước khi đọc, không đi theo symlink (`library.json` và `Backups/`), `countCorruptBackups()` chỉ đếm tệp khớp mẫu `library-corrupt-<yyyyMMdd-HHmmss>-<shortUUID>.json` (bỏ qua `.DS_Store`/tệp lạ; chưa có `Backups/` → trả 0 và chỉ tạo khi sao lưu), ghi tệp tạm cùng volume rồi thay thế nguyên tử |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/AppList/LocalAppDiskProbe.swift` | Triển khai `AppDiskProbePort`: UTF-8/khoảng trắng/symlink, phân biệt `NotFoundOnDisk` vs `Inaccessible` (kèm heuristic mount point `/Volumes/<volumeName>` — Q3) |
| `WinNestInfrastructure` | `Sources/WinNestInfrastructure/AppList/MacOSAppIconLoader.swift` | Triển khai `AppIconLoaderPort`: kiểm ≤ 10 MiB, giải mã ImageIO/`NSImage` (`W-01`), timeout 3 giây/ảnh, lỗi/quá hạn trả `nil` (fallback ảnh mặc định) |
| `WinNestInterface` | `Sources/WinNestInterface/AppList/AppListViewModel.swift` | `@MainActor`, quản lý `AppLibraryViewState`, hủy lượt tải cũ khi chồng lấn (`W-04`), không phát `Empty` khi đang `Loading`, tải icon bất đồng bộ theo dòng (`Q2`) |
| `WinNestInterface` | `Sources/WinNestInterface/AppList/AppListView.swift`, `AppListRowView.swift`, `AppListBlockedView.swift` | SwiftUI `List`, `Loading`, `Empty`, `CorruptedRecovered`, màn hình chặn `IncompatibleVersion`/`LoadBlockedError` + "Thử lại" (`REQ-012` trỏ thẳng `~/Library/Application Support/WinNest/Backups/`), badge tách biệt `NotFoundOnDisk` vs `Inaccessible` |
| `WinNestApp` | `Sources/WinNestApp/AppListAssembly.swift` | Composition root tách file riêng nối Infrastructure vào Usecase và ViewModel |

**Bố cục đĩa đã chốt (Q1 / Q6):** `~/Library/Application Support/WinNest/library.json` (tách biệt `state.json` của `embed-wine`) và bản sao lưu tệp hỏng tại `~/Library/Application Support/WinNest/Backups/library-corrupt-<yyyyMMdd-HHmmss>-<shortUUID>.json` (chỉ tạo thư mục `Backups/` khi cần sao lưu).

---

## 4. REQ-to-Component Mapping

| REQ / NFR | Component chính | Kiểm chứng (`swift test` trừ khi ghi khác) |
| :--- | :--- | :--- |
| REQ-001, REQ-002, NFR-01 | `AppListViewModel`, `LoadAppListUseCase`, `ParallelDiskProbeRunner` | Bất đồng bộ, `Loading` không nhấp nháy `Empty`, hủy lượt tải trùng (`W-04`), timeout 3s/mục từ lúc bắt đầu probe, benchmark 200 mục ≤ 500 ms (AC-01, AC-16) |
| REQ-003 | `LoadAppListUseCase`, `AppListView` | Không có tệp hoặc `apps: []` → `Empty`, không lỗi (AC-02) |
| REQ-004, NFR-06 | `AppEntryNormalizer`, `AppListRowView` | Sắp xếp `name` (localized natural) → `addedAt` → `id` (UTF-8 byte); ẩn `version` rỗng (AC-03) |
| REQ-005 | `LocalAppDiskProbe`, `LoadAppListUseCase` | Đường dẫn UTF-8, khoảng trắng đầu/cuối, symlink hợp lệ → `Available` (AC-04) |
| REQ-006 | `LocalAppDiskProbe`, `LoadAppListUseCase`, `AppListRowView` | Xóa/di chuyển/broken symlink → `NotFoundOnDisk`, giữ bản ghi, mục khác bình thường (AC-05) |
| REQ-007 | `LocalAppDiskProbe`, `ParallelDiskProbeRunner`, `AppListClockPort` | Thiếu quyền, `/Volumes/<name>` chưa gắn, probe > 3s, **và ca > 16 mục cùng treo song song vượt giới hạn concurrency** → `Inaccessible`, không treo `Loading` (AC-06) |
| REQ-008, NFR-03 | `MacOSAppIconLoader`, `AppListViewModel`, `AppListRowView` | Thiếu/rỗng/hỏng/thiếu quyền/> 10 MiB/quá 3s → ảnh mặc định theo dòng (`Q2`), không đổi `AppAvailability` (AC-07) |
| REQ-009, NFR-02 | `JSONAppLibraryStore`, `LoadAppListUseCase`, `AppListBlockedView` | Tệp > 5 MiB từ chối đọc, giữ tệp gốc, chỉ hiện `LoadBlockedError` + "Thử lại" (AC-08) |
| REQ-010 | `AppLibraryCodec`, `LoadAppListUseCase`, `AppListBlockedView` | `schemaVersion > 1` (kể cả `apps` khác cấu trúc) → dừng trước `apps`, `IncompatibleVersion` + "Thử lại", giữ tệp gốc (AC-09) |
| REQ-011, NFR-04 | `AppLibraryCodec`, `LoadAppListUseCase`, `JSONAppLibraryStore` | Hỏng cú pháp/`schemaVersion <= 0`/thiếu trường/trùng `id` (< 5 bản, bỏ qua `.DS_Store`/tệp lạ, tự tạo `Backups/`) → sao lưu rồi ghi tệp rỗng nguyên tử cùng volume (`CorruptedRecovered`, lần sau `Empty`); ghi tệp rỗng lỗi → giữ bản sao lưu, `LoadBlockedError` (AC-10) |
| REQ-012, NFR-04 | `LoadAppListUseCase`, `JSONAppLibraryStore`, `AppListBlockedView` | Đủ 5 bản khớp mẫu tên hoặc sao lưu lỗi (kể cả `Backups/` là symlink) → không xóa bản cũ, không ghi đè tệp gốc, `LoadBlockedError` trỏ `~/Library/Application Support/WinNest/Backups/` (AC-11) |
| REQ-013 | `JSONAppLibraryStore`, `LoadAppListUseCase`, `AppListBlockedView` | Lỗi quyền đọc / I/O hoặc `library.json` là symlink không hợp lệ → không coi là hỏng, giữ tệp gốc, `LoadBlockedError` + "Thử lại" (AC-12) |
| REQ-014, NFR-05 | `SaveAppEntryUseCase`, `AppEntryNormalizer`, `JSONAppLibraryStore` | Tạo mới `schemaVersion = 1` (`W-03`), cắt khoảng trắng `id`/`name`/`version`, giữ nguyên `bundlePath`/`iconPath`, upsert giữ `addedAt`, ghi tệp tạm cùng volume rồi thay thế nguyên tử (AC-13) |
| REQ-015 | `SaveAppEntryUseCase`, `AppEntryNormalizer` | `id`/`name` rỗng sau cắt, `bundlePath` rỗng/toàn khoảng trắng, sai `addedAt` → từ chối lưu, đĩa không đổi (AC-14) |
| REQ-016, NFR-05 | `SaveAppEntryUseCase`, `JSONAppLibraryStore` | Lỗi ghi I/O/đầy đĩa, `library.json` là symlink, hoặc tệp hiện có bị chặn/hỏng (`W-03` `DATA-01`) → không ghi đè, dữ liệu đĩa nguyên vẹn (AC-15) |
| REQ-017 | `AppListError`, `AppListBlockedView` | Mọi thông báo lỗi không chứa stack trace, `/Users/<name>`, username hay PII (AC-17) |

---

## 5. Data Flow

1. **Tải danh sách & kiểm tra đĩa (`REQ-001`–`REQ-013`, `REQ-017`, `W-01`, `W-02`, `W-04`):**
   `AppListView` (mở app / "Thử lại") → `AppListViewModel` (hủy `Task` tải cũ, phát `Loading`) → `LoadAppListUseCase` → `AppLibraryStorePort` (kiểm symlink/tồn tại/kích thước ≤ 5 MiB; đọc bytes hoặc lỗi quyền/I/O) → `AppLibraryCodec` (pha 1 kiểm `schemaVersion`, pha 2 giải mã & chuẩn hóa `apps`) → `ParallelDiskProbeRunner` (tối đa 16 probe song song, timeout 3s từ lúc từng probe bắt đầu qua guarded `withCheckedContinuation` + `DispatchQueue` + timer) → `AppEntryNormalizer` sắp xếp → trả `Empty` / `Populated` / `IncompatibleVersion` / `LoadBlockedError` về `AppListViewModel` → `AppListRowView` tải biểu tượng bất đồng bộ theo dòng qua `AppIconLoaderPort` (`Q2`, timeout 3s/ảnh, lỗi → ảnh mặc định).
2. **Phục hồi tệp hỏng thực sự (`REQ-011`, `REQ-012`, `REQ-017`):**
   `LoadAppListUseCase` → `AppLibraryStorePort.countCorruptBackups()` (chưa có `Backups/` trả 0; chỉ đếm tệp khớp `library-corrupt-<yyyyMMdd-HHmmss>-<shortUUID>.json`, bỏ qua `.DS_Store`/tệp lạ) → nếu `>= 5` trả `LoadBlockedError` trỏ `~/Library/Application Support/WinNest/Backups/`; nếu `< 5` → tạo `Backups/` nếu chưa có (không đi theo symlink) và `backupCorruptedFile()` (lỗi → `LoadBlockedError`, giữ tệp gốc) → `writeAtomic(emptyDocumentV1)` qua tệp tạm cùng volume (lỗi → giữ bản sao lưu, trả `LoadBlockedError`; thành công → trả `CorruptedRecovered`).
3. **Lưu bền vững mục ứng dụng (`REQ-014`–`REQ-017`, `W-03`):**
   Caller nội bộ (test / D3, D4) → `SaveAppEntryUseCase` → `AppEntryNormalizer` → `AppLibraryStorePort` kiểm tra tệp hiện có (không tồn tại → tạo `AppLibraryDocument(schemaVersion: 1, apps: [])`; symlink / > 5 MiB / `schemaVersion > 1` / lỗi đọc I/O / hỏng nội dung dù `< 5` bản sao lưu → từ chối ghi đè trả `AppListError`) → upsert theo `id` (giữ `addedAt` cũ nếu trùng `id`) → `writeAtomic(document)` (tệp tạm cùng volume + replace nguyên tử) → trả kết quả.

---

## 6. State-change classification & Shared-contract impact

| Luồng | Category | Checkpoint yêu cầu |
| :--- | :--- | :--- |
| Đọc `library.json`, kiểm tra đĩa, tải ảnh biểu tượng, hiển thị UI | `none` (read-only) | Post-code review chuẩn |
| Ghi `library.json` (tạo mới / upsert / khởi tạo tệp rỗng sau sao lưu) | `persistence schema / business-data mutation` (cục bộ) | Schema JSON & `DATA-01` duyệt cùng PLAN/TASKS; post-code review bắt buộc |
| Sao lưu tệp hỏng sang `Backups/` | `external side effect` (filesystem cục bộ; không xóa dữ liệu cũ) | Test chứng minh không tự xóa bản cũ, không đi theo symlink (`library.json` & `Backups/`); post-code review |

- **Shared-contract impact:** `AppEntry` (`Q1 APPROVED ASSUMPTION`, 6 trường tối thiểu) giao tiếp giữa `app-list` (D1 — consumer/store) và tính năng `.wapp` / `manifest.json` của Người 2 (producer cho D3/D4). Trạng thái: chưa đóng băng trong `.sdd/shared_context.md`; compatibility: `pending decision`; owner đồng bộ: Người 3 (`hyy04`) phối hợp Người 2 và Tech Lead (`@nangdvhe187101`) qua `/sdd-sync --feature=app-list` sau khi Người 2 chốt `manifest.json`.

---

## 7. Xử lý các điểm từ Lint & Context (`Q6`, `W-01`..`W-04`)

| Mã | Quyết định kỹ thuật áp dụng trong PLAN | Component |
| :--- | :--- | :--- |
| Q6 / Q1 | Tệp chính `~/Library/Application Support/WinNest/library.json`; bản sao lưu tệp hỏng tại `~/Library/Application Support/WinNest/Backups/library-corrupt-<yyyyMMdd-HHmmss>-<shortUUID>.json`; `countCorruptBackups()` chỉ đếm tệp đúng mẫu tên (bỏ qua `.DS_Store`/tệp lạ), trả 0 khi chưa có `Backups/` và chỉ tạo thư mục khi sao lưu; chờ `embed-wine` T001 xong trước `/add-execute`. | `JSONAppLibraryStore`, `AppListBlockedView`, `AppListAssembly` |
| W-01 / Q2 | Hỗ trợ ảnh gốc macOS (ImageIO/`NSImage`); tải biểu tượng bất đồng bộ theo từng dòng sau khi thoát `Loading`, timeout 3 giây/ảnh, lỗi/quá hạn giữ ảnh mặc định. | `MacOSAppIconLoader`, `AppListViewModel`, `AppListRowView` |
| W-02 | Giải mã tệp hợp lệ chuẩn hóa cắt khoảng trắng đầu/cuối `id`, `name`, `version` nhất quán `REQ-014`; giữ nguyên `bundlePath`, `iconPath`. | `AppLibraryCodec`, `AppEntryNormalizer` |
| W-03 | `SaveAppEntryUseCase`: chưa có tệp → tạo mới `schemaVersion = 1`; tệp hiện có bị hỏng (bất kể số bản sao lưu) → từ chối ghi đè theo `DATA-01`. | `SaveAppEntryUseCase` |
| W-04 | `AppListViewModel` giữ `Task` tải hiện tại; tải/"Thử lại" mới hủy `Task` cũ và bỏ qua kết quả đã hủy. | `AppListViewModel` |

---

## 8. Consistency Map

| REQ / NFR | Component | Task dự kiến | Exact approved command | Trace / test evidence | `/sdd-sync` | Post-code review |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Domain, REQ-004, 014, 015, NFR-06 | `AppEntry`, `AppListState`, `AppEntryNormalizer`, `AppListError` | T001 (Domain + Shared) | `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift` | Unit test AC-03, AC-14, AC-17 | Không | Có |
| REQ-010, 011, W-02 | `AppListPorts`, `AppLibraryCodec` | T002 (Ports + Codec 2 pha) | 3 lệnh swift | `@ears` + AC-09, AC-10 | Không | Có |
| REQ-001..013, 017, NFR-01..04 | `LoadAppListUseCase`, `ParallelDiskProbeRunner` | T003a (Load + Recovery) & T003b (Parallel Probe + 3s Timeout) | 3 lệnh swift | `@ears` + AC-01..12, AC-06 (> 16 mục treo), AC-16, AC-17 | Không | Có |
| REQ-014..017, NFR-05, W-03 | `SaveAppEntryUseCase` | T004 (Save/Upsert + DATA-01 Guard) | 3 lệnh swift | `@ears` + AC-13..15, AC-17 | Không | Có |
| REQ-009..016, NFR-02, 04, 05, Q1 | `JSONAppLibraryStore` | T005 (Infra Store) | 3 lệnh swift | Integration test riêng: `library.json` là symlink, `Backups/` là symlink (không đi theo symlink), ghi tệp tạm cùng volume + replace nguyên tử, lọc `.DS_Store`, 5 MiB | Không | Có |
| REQ-005..008, NFR-03, Q2, Q3 | `LocalAppDiskProbe`, `MacOSAppIconLoader` | T006 (Infra Probe + Icon) | 3 lệnh swift | Integration test UTF-8/khoảng trắng/symlink, `/Volumes/<name>`, 10 MiB + timeout 3s ảnh | Không | Có |
| REQ-001..013, 017, W-04 | `AppListViewModel`, SwiftUI Views, `AppListAssembly` | T007 (cân nhắc tách ViewModel vs Views + Assembly ở `/sdd-tasks`) | 3 lệnh swift | Unit test ViewModel (`Loading`/cancel) + kiểm thử tay trên máy Mac | Có | Có |

---

## 9. Dependencies & Sizing Signal

- **Phụ thuộc bên ngoài feature:** (1) Duyệt `.sdd/reviews/agents-edit.md` và cập nhật `AGENTS.md` (A-01); (2) `embed-wine` T001 tạo khung `Package.swift`, 6 target SPM và Human duyệt lại `.sdd/architecture-profile.md` theo `ENG-03` RFC-002. Mọi task của `app-list` chỉ thực thi sau mốc này.
- **Thứ tự nội bộ:** `T001` → `T002` → `T003a`, `T003b`, `T004` (song song được, `T003a` dùng `ParallelDiskProbeRunner` từ `T003b`) → `T005`, `T006` (song song được) → `T007` (Interface + Assembly).
- **Effort signal cho `/sdd-tasks`:** Đã chủ động tách `T003` thành 2 task riêng (`T003a`: Load + Recovery; `T003b`: Parallel Probe + Timeout 3 giây), và khi sang `/sdd-tasks` tiếp tục cân nhắc tách `T007` (ViewModel + unit test tách khỏi SwiftUI Views + Assembly) để không task nào vượt ngưỡng ~4 giờ.

---

## 10. Risks & Mitigations

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| **Security / PII leak:** Lỗi `NSError` chứa `/Users/<username>/...` lộ ra UI (`SEC-01`, `ENG-02`). | Cao | Map lỗi qua `AppListError` dùng thông điệp tĩnh + đường dẫn tương đối `~/Library/Application Support/WinNest/Backups/`; test khẳng định không chứa `NSHomeDirectory()`. |
| **Concurrency / Syscall treo:** `FileManager`/POSIX chặn thread khiến `withTaskGroup` đợi vô hạn dù đã hết 3 giây timeout. | Cao | Tách probe đĩa sang `DispatchQueue.global(qos: .utility)` với **single `withCheckedContinuation` có khóa chống resume 2 lần** + timer 3 giây tính từ lúc từng probe bắt đầu chạy → trả `Inaccessible` ngay sau 3 giây mà `withTaskGroup` không đợi syscall treo; test > 16 mục treo song song. |
| **Data loss khi crash hoặc symlink độc hại (`DATA-01`):** Mất điện giữa lúc ghi/phục hồi, hoặc ghi đè file ngoài qua symlink. | Cao | Từ chối đi theo symlink cho cả `library.json` và `Backups/` (có integration test riêng); sao lưu thành công trước rồi mới ghi tệp tạm cùng volume và thay thế nguyên tử; ghi tệp rỗng lỗi thì giữ bản sao lưu và báo `LoadBlockedError`. |
| **Giới hạn heuristic mount point `/Volumes/<volumeName>` (Q3):** Chưa bao phủ ổ mạng gắn ngoài `/Volumes` hoặc APFS firmlink. | Thấp | Chấp nhận cho phạm vi D1: rủi ro chỉ dừng ở nhãn hiển thị (`NotFoundOnDisk` vs `Inaccessible`), **không gây mất dữ liệu** nhờ `DATA-01` không bao giờ tự xóa bản ghi. |
| **Last-write-wins (`NFR-05`) & lệch schema `manifest.json` (`Q1`):** Ghi đè khi 2 phiên bản cùng ghi hoặc đổi trường khi tích hợp D3/D4. | Trung bình | Ghi nguyên tử tránh hỏng tệp; tách `AppLibraryCodec` để dễ nâng cấp schema; rà soát lại concurrency khi tích hợp D3/D4; đồng bộ `.sdd/shared_context.md` qua `/sdd-sync`. |

---

## 11. Questions for Human reviewer

Human đã chốt Q1–Q3 ngày 2026-12-04. Không còn câu hỏi mở chặn `PLAN.md`:

| # | Quyết định đã chốt | Giới hạn / Nơi áp dụng |
| :--- | :--- | :--- |
| Q1 | Đặt tệp chính tại `~/Library/Application Support/WinNest/library.json` và bản sao lưu tệp hỏng tại `~/Library/Application Support/WinNest/Backups/library-corrupt-<yyyyMMdd-HHmmss>-<shortUUID>.json`. `countCorruptBackups()` chỉ đếm tệp khớp đúng mẫu tên (bỏ qua `.DS_Store` và tệp lạ), trả 0 khi `Backups/` chưa tồn tại và chỉ tạo thư mục khi sao lưu. `REQ-012` hướng dẫn trực tiếp đường dẫn tương đối `~/Library/Application Support/WinNest/Backups/`. | `JSONAppLibraryStore`, `AppListBlockedView` |
| Q2 | Pha `Loading` chỉ chờ đọc `library.json` và kiểm tra đĩa (`AppAvailability`); biểu tượng (`iconPath`) tải bất đồng bộ theo từng dòng sau khi danh sách hiển thị (timeout 3 giây/ảnh, lỗi/quá hạn giữ ảnh mặc định). | `MacOSAppIconLoader`, `AppListViewModel`, `AppListRowView` |
| Q3 | `LocalAppDiskProbe` dùng heuristic kiểm tra mount point `/Volumes/<volumeName>` để phân loại ổ rời chưa gắn thành `Inaccessible` (`REQ-007`). **Giới hạn đã biết:** chưa bao phủ ổ mạng gắn ngoài `/Volumes` hoặc APFS firmlink; chấp nhận cho D1 vì rủi ro chỉ dừng ở nhãn hiển thị, không gây mất dữ liệu (`DATA-01`). | `LocalAppDiskProbe`, mục 10 |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/app-list/PLAN.md` v1.0.0 (`DRAFT`, cập nhật chốt Q1–Q3 và 5 bổ sung kỹ thuật) cho `SPEC.md` v1.0.0 (`APPROVED & LOCKED`, 17 REQ, 6 NFR, 17 AC), `Depth: DETAILED`, `Risk posture: elevated`
- Recommendation: Phê duyệt `.sdd/features/app-list/PLAN.md` v1.0.0 bằng `/sdd-review --feature=app-list --artifact=plan --status=APPROVED ...` để mở khóa chuyển sang `/sdd-tasks --feature=app-list`.
- Evidence: `.sdd/features/app-list/SPEC.md` v1.0.0 (`APPROVED & LOCKED`, `hyy04`, `2026-12-04T21:42:17+07:00`); `.sdd/reviews/lint-app-list.md` (`APPROVED`, `W-01`–`W-04`); chỉ đạo chốt Q1–Q3 và 5 bổ sung review ngày 2026-12-04; `.sdd/architecture-profile.md` v2.0.0 (`APPROVED`, `nang`); `CONSTITUTION.md` v2.1.0 (`LOCKED & APPROVED`); `.sdd/features/embed-wine/PLAN.md`.
- Risks and assumptions: 5 rủi ro kỹ thuật và biện pháp giảm thiểu ở mục 10 (gồm giới hạn heuristic Q3 không gây mất dữ liệu); Q1–Q3 đã chốt ở mục 11; triển khai code phụ thuộc `embed-wine` T001 và duyệt lại Architecture Profile; `AppEntry` (`Q1` từ CONTEXT) cần đồng bộ `.sdd/shared_context.md` qua `/sdd-sync` sau đồng thuận Người 2 & Tech Lead.
- Alternatives considered: (1) Đợi `withTaskGroup` kết thúc syscall treo thay vì single guarded `withCheckedContinuation` + timer — bị loại vì gây treo `Loading` vô hạn; (2) Đếm mọi tệp trong `Backups/` gồm `.DS_Store` — bị loại vì dễ kích hoạt sai trần 5 bản sao lưu; (3) Gộp `LoadAppListUseCase` + `ParallelDiskProbeRunner` thành một task lớn — tách thành `T003a`/`T003b` để giữ dưới 4 giờ và dễ test.
- Required human decision: Ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho `.sdd/features/app-list/PLAN.md` v1.0.0 qua `/sdd-review`.

## Human Final Review

- Status: APPROVED
- Decision: Duyet PLAN.md v1.0.0 cho app-list (D1): dong y Q1 (Backups/ chi dem tep khop mau library-corrupt-*.json, thong bao REQ-012 tro thang Backups/), Q2 (tai icon bat dong bo theo dong sau Loading, timeout 3s/anh), Q3 (heuristic /Volumes/<name>); da bo sung co che timeout 3s + test >16 muc treo va test symlink/atomic write
- Reviewer: hyy04
- Reviewed at: 2026-12-04T21:53:12+07:00
- Follow-up: /sdd-tasks --feature=app-list
