# TASKS — embed-wine

# Version: 1.1.0 (DRAFT)
# Status: APPROVED
# Plan: `.sdd/features/embed-wine/PLAN.md` v1.1.0 APPROVED (nang, 2026-12-05T09:05:12+07:00)
# Spec: `.sdd/features/embed-wine/SPEC.md` v1.2.2 APPROVED & LOCKED
# Ngày tạo: 2026-12-04 · Cập nhật: 2026-12-05

---

## 1. Quy ước chung

- **Lệnh kiểm tra đã duyệt** (profile mục 3.1, `APPROVED`): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. Gọi tắt là **"3 lệnh swift"** trong từng task. Task phải chạy đủ 3 lệnh, đúng thứ tự trên, trên Mac của nang.
- **Ngoại lệ khởi tạo (RFC-002, `ENG-03`)**: chỉ T001 được chạy 3 lệnh swift với evidence từ package thử, và chạy `xcodegen generate` (lệnh `UNVERIFIED` duy nhất được ghi đích danh) để thu evidence. Mọi task khác `blockedBy` T001 và chỉ bắt đầu sau khi Human duyệt lại profile.
- **Người phụ trách** (Human quyết định 2026-12-04): nang chịu trách nhiệm mọi task code và mọi bước cần Mac, vì chỉ nang có Mac để chạy lệnh kiểm tra. Thực thi bằng Agent theo `Agent Execution: direct`. Ba thành viên không có Mac làm peer review, T018 và thiết kế ca thử tay cho T016a, T016b; T017 giao cho người phù hợp.
- **Business method** trong `WinNestUsecase` mang `/// @ears .sdd/features/embed-wine/SPEC.md#REQ-XXX` (`ENG-01`).
- **Shared contract**: không có task nào đổi `.sdd/shared_context.md`.
- **Post-code review**: bắt buộc cho mọi task đổi `Package.swift`, `Sources/`, `Tests/`, `project.yml` hoặc `scripts/`, theo `/git-validate`.
- **Phạm vi**: dự án không giới hạn thời gian; cả 28 task đều phải làm, theo thứ tự phụ thuộc ở mục 4. Điều kiện hoàn tất feature ở mục 5. T017 và T018 phải xong trước khi phát hành.
- **Giới hạn file** (`.sdd/constraints/global.md` mục 3): file ≤ 200 dòng, hàm ≤ 50 dòng. Boundary dạng `Tên*.swift` cho phép tách `Tên+Phần.swift` trong cùng thư mục.
- **Fake cho test**: T003 tạo fake cơ bản trong `Tests/WinNestUsecaseTests/Fakes/`; task sau chỉ **thêm file mới** `Fakes/T0xx*.swift`. Phải sửa fake hoặc port đã có thì dừng và hỏi.
- **Câu chữ** (REQ-025): mọi câu người dùng thấy nằm trong `RuntimeMessages*.swift`; view và Usecase không tự đặt câu. Task Usecase cần câu mới mà file lõi chưa có thì dừng và hỏi.

## 2. Điều kiện trước T001

1. `.sdd/reviews/agents-edit.md` (gồm `Sources/`, `Tests/`, `Package.swift`, `project.yml`, `.gitignore`) được duyệt (`APPROVED`) có peer review, và `AGENTS.md` đã sửa theo đúng diff đó.
2. nang đã tự cài XcodeGen.
3. `TASKS.md` này được duyệt.

### Sau T001 và trước thử tay (assumption, xem mục 8)

- Khi duyệt lại profile sau T001: thêm `xcodegen generate` vào lệnh được duyệt nếu T001 chạy đạt; quyết `flock` và các API ở audit W-03 của `wine-run-exe` trước T013c.
- Build `.app` cho T016a, T016b: Human tự mở project trong Xcode và bấm chạy; đây là bước thử tay, không phải lệnh xác minh.
- T016a tải từ địa chỉ release gốc của Gcenx qua `download-config.json` (WinNest chưa có release); SHA-256 vẫn là bản ghim.

## 3. Tasks

### T001 — Khởi tạo khung dự án (ngoại lệ RFC-002)
- Intent reference: PLAN mục 1, 3, 9; profile mục 2.1, 3.1; RFC-002; audit A-02, A-05. Không có REQ nghiệp vụ.
- Input and expected outcome: Repository chưa có manifest → có `Package.swift` 6 target theo profile 2.1 (mỗi target một file tối thiểu để build được; dependency của target và test target khai báo tường minh), `project.yml` cho app `WinNest`, `scripts/ci-verify.sh` chạy đúng 3 lệnh swift theo thứ tự và dừng ở lệnh lỗi đầu tiên; kết quả thật của 3 lệnh swift và `xcodegen generate` (lệnh, exit code, tóm tắt output, môi trường) ghi vào profile mục 3.1; profile về `PENDING HUMAN REVIEW`.
- Layer and file boundary: `Package.swift`, `project.yml`, `Sources/*/` (file tối thiểu), `Tests/*/` (file tối thiểu), `scripts/ci-verify.sh`, `.sdd/architecture-profile.md` mục 3.1 và review block. `.gitignore` (thêm `.build/`, `*.xcodeproj`; quyền ghi qua `agents-edit.md`, Human quyết định 2026-12-04). Xóa `src/`, `tests/` của template cần nang xác nhận lúc chạy (quyền xóa là Restricted).
- Owner and dependencies: nang; blockedBy: điều kiện mục 2.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift (evidence package thử, ngoại lệ RFC-002); `xcodegen generate` (`UNVERIFIED`, ghi đích danh trong profile mục 3.1 và task này, chỉ thu evidence). `scripts/ci-verify.sh` chưa phải lệnh đã duyệt: sau T001 thêm `- Command: sh scripts/ci-verify.sh` vào profile để Human duyệt lại (Human đồng ý 2026-12-04).
- Scope category: permission/security/dependency/runtime configuration (manifest build, cấu hình project); xóa file template.
- Human checkpoint: required; Human xác nhận xóa `src/`, `tests/` trước khi xóa; Human duyệt lại profile sau T001.
- Shared contract and sync-back: none; `/sdd-sync` sau T001; `/sdd-trace` N/A.
- High-risk review route: RFC-002 APPROVED.
- Post-code review: required.
- Execution readiness: single-owned; direct; boundary trên.

### T002 — Mô hình Domain
- Intent reference: SPEC mục 5; REQ-004, REQ-005, REQ-008, REQ-020, REQ-022, REQ-024, REQ-025 (dữ liệu).
- Input and expected outcome: Có `WineRelease` (gồm thư viện kèm tên hiển thị không chứa "Wine"), `WineRuntimeRecord` (gồm cờ "đã từng cài thành công", bản sao giá trị ghim — W-16), `DownloadSessionRecord`, `MacOSVersion`, `LogSession`, `Codable`; test so sánh phiên bản và mã hóa/giải mã JSON.
- Layer and file boundary: `Sources/WinNestDomain/**`, `Tests/WinNestDomainTests/**`.
- Owner and dependencies: nang; blockedBy T001 (và profile duyệt lại).
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM; 3 lệnh swift.
- Scope category: persistence schema (hình dạng JSON của `state.json`).
- Human checkpoint: required; Human duyệt hình dạng JSON trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A (Domain không có business method).
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T003 — Port và RuntimeEligibility
- Intent reference: REQ-001, REQ-023, REQ-024; SPEC mục 5 (hai định nghĩa); PLAN mục 3, 5.
- Input and expected outcome: 12 port ở PLAN mục 3 (protocol). `ProcessPort` có kiểu ngắn (thu output, thời hạn tùy chọn, cho phép không giới hạn) và kiểu dài (stdout/stderr vào file, thư mục làm việc, trả mã tiến trình và cách kết thúc: mã thoát hoặc signal). `LogStorePort` tạo file phiên đã khóa, trả file để gắn vào tiến trình, liệt kê log kèm trạng thái bị giữ. `SystemInfoPort` gồm kiểm sự có mặt thư viện. `RuntimeEligibility` trả "còn dùng được" và "đủ điều kiện tải lại", chọn phiên bản mới nhất (Q5); test AC-34, AC-37.
- Layer and file boundary: `Sources/WinNestUsecase/Ports/**`, `Sources/WinNestUsecase/RuntimeEligibility*.swift`, `Tests/WinNestUsecaseTests/RuntimeEligibilityTests.swift`, `Tests/WinNestUsecaseTests/Fakes/**`.
- Owner and dependencies: nang; blockedBy T001, T002.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T003b — Câu chữ người dùng thấy (`RuntimeMessages`, `UserFacingError`)
- Intent reference: REQ-017, REQ-020, REQ-025; D1a, D2a; `ENG-02`.
- Input and expected outcome: Một chỗ chứa mọi câu chữ của feature: câu "WinNest chưa khởi chạy được phần mềm Windows", "thành phần tương thích", `UserFacingError` theo loại (không lấy câu chữ của hệ thống hay của `tar`). Chia file lõi, `+Setup`, `+Runtime` (hai file sau tạo rỗng cho T014a, T014b); mỗi file khai danh sách câu của mình; test duyệt toàn bộ danh sách, không câu nào chứa "wine" (không phân biệt hoa thường); AC-38, AC-39 phần câu chữ.
- Layer and file boundary: `Sources/WinNestShared/UserFacingError*.swift`, `Sources/WinNestShared/RuntimeMessages*.swift`, `Tests/WinNestUsecaseTests/RuntimeMessagesTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T004 — StartupCheckUseCase
- Intent reference: REQ-001, REQ-002, REQ-003, REQ-014, REQ-015, REQ-023; thứ tự kiểm tra SPEC mục 9; Q3, Q7.
- Input and expected outcome: Một trạng thái màn hình cho mỗi tổ hợp, gọi `RuntimeHealthUseCase` đúng thứ tự; trả danh sách thư viện phụ thiếu để hiển thị và ghi log; Rosetta chỉ cài sau khi người dùng đồng ý giấy phép; test AC-01, AC-02, AC-03, AC-11, AC-12 (phần cảnh báo, dùng tên hiển thị), AC-22, AC-33, AC-34 với macOS giả.
- Layer and file boundary: `Sources/WinNestUsecase/StartupCheckUseCase*.swift`, `Tests/WinNestUsecaseTests/StartupCheckUseCaseTests.swift`, file fake mới `Tests/WinNestUsecaseTests/Fakes/T004*.swift`.
- Owner and dependencies: nang; blockedBy T001, T003, T003b, T008.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none (code); cài Rosetta thật thuộc T013e và thử tay có Human cho phép.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff (sau T008); direct.

### T005 — FailurePolicy
- Intent reference: REQ-007, REQ-010, REQ-011, REQ-012, REQ-021; W-09 (Q4), W-14.
- Input and expected outcome: Phân loại lỗi tải; lịch chờ 5/10/20 giây, tối đa 3 lần; 3 dấu hiệu giới hạn tần suất, `retry-after` dạng số giây và ngày giờ; chỉ 404 là "không còn ở nguồn tải"; test AC-06, AC-07, AC-08, AC-24, AC-25, AC-26 với đồng hồ giả.
- Layer and file boundary: `Sources/WinNestUsecase/FailurePolicy*.swift`, `Tests/WinNestUsecaseTests/FailurePolicyTests.swift`, file fake mới `Tests/WinNestUsecaseTests/Fakes/T005*.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T008 (không trùng file); direct.

### T006a — Tải: dung lượng, đĩa, cấu hình, tiến trình, hủy
- Intent reference: REQ-004, REQ-005, REQ-006, REQ-009; NFR-05.
- Input and expected outcome: `DownloadRuntimeUseCase` phần chuẩn bị và tải; địa chỉ thiếu/sai → không tải; hủy/đóng → giữ phần đã tải; test AC-04, AC-05, AC-17, AC-27.
- Layer and file boundary: `Sources/WinNestUsecase/DownloadRuntimeUseCase*.swift`, `Tests/WinNestUsecaseTests/DownloadPreparationTests.swift`, file fake mới `Tests/WinNestUsecaseTests/Fakes/T006a*.swift`.
- Owner and dependencies: nang; blockedBy T001, T003b, T005.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T006b — Tải: tiếp tục và kiểm tra SHA-256
- Intent reference: REQ-008, REQ-013; SPEC mục 9 (không lưu được phần đã tải).
- Input and expected outcome: ETag/Last-Modified thiếu hoặc khác, không hỗ trợ range → xóa, tải từ đầu; luôn gọi địa chỉ gốc; SHA sai → xóa, chờ, tải lại, tính vào 3 lần; test AC-09, AC-10.
- Layer and file boundary: `Sources/WinNestUsecase/DownloadRuntimeUseCase*.swift` (phần resume và hash), `Tests/WinNestUsecaseTests/DownloadResumeTests.swift`, file fake mới `Tests/WinNestUsecaseTests/Fakes/T006b*.swift`.
- Owner and dependencies: nang; blockedBy T001, T006a.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff (cùng file với T006a); direct.

### T007 — InstallRuntimeUseCase
- Intent reference: REQ-022; SPEC mục 9 (cài dở, ghi toàn vẹn thất bại); Q2.
- Input and expected outcome: Chỉ giải nén file đã khớp SHA vào staging; kiểm file bắt buộc; ghi toàn vẹn; đổi tên nguyên tử; xóa file tải; thất bại → dọn staging, giữ file tải, không tính vào 3 lần; có thao tác dọn `.staging-*` để composition root gọi khi mở app (T015); test AC-30, AC-31, AC-32.
- Layer and file boundary: `Sources/WinNestUsecase/InstallRuntimeUseCase*.swift`, `Tests/WinNestUsecaseTests/InstallRuntimeUseCaseTests.swift`, file fake mới `Tests/WinNestUsecaseTests/Fakes/T007*.swift`.
- Owner and dependencies: nang; blockedBy T001, T006b.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none (code); xóa thật thuộc T012.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T008 — RuntimeHealthUseCase
- Intent reference: REQ-020, REQ-025, NFR-07; Q8; SPEC mục 9 (log trong nhánh REQ-020).
- Input and expected outcome: Kiểm tra nhanh (file bắt buộc + `wine --version`: lỗi khi không tạo được process, exit khác 0, hoặc quá 30 giây); output lệnh giữ trong bộ nhớ cho màn hình log; kiểm tra toàn vẹn đầy đủ; nhánh toàn vẹn đạt trả câu D2a; test AC-21, AC-23, AC-28.
- Layer and file boundary: `Sources/WinNestUsecase/RuntimeHealthUseCase*.swift`, `Tests/WinNestUsecaseTests/RuntimeHealthUseCaseTests.swift`, file fake mới `Tests/WinNestUsecaseTests/Fakes/T008*.swift`.
- Owner and dependencies: nang; blockedBy T001, T003, T003b.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T005, T006a, T006b (không trùng file); direct.

### T009a — LaunchUseCase: khởi chạy, phiên đang chạy, phần đầu log
- Intent reference: REQ-015 (phần ghi log), REQ-016, REQ-017, REQ-018; Q8; PLAN mục 5 luồng 4.
- Input and expected outcome: Nhận file, đối số, thư mục làm việc → `WINEPREFIX=Prefixes/default`, `WINEDLLOVERRIDES=winemenubuilder.exe=d;winedbg.exe=d` → phiên đang chạy (mã tiến trình, đường tới log, cảnh báo log, mã thoát hoặc signal). Phần đầu log đủ trường, che secret theo SPEC mục 5, ghi thư viện phụ đang thiếu. Không tạo được file hoặc phần đầu → vẫn chạy, bỏ output, cảnh báo. Không tạo được process → câu D2a, sự cố, bước tiếp theo. Test AC-12 (phần log), AC-15 (trường log), AC-18, AC-19, AC-39.
- Layer and file boundary: `Sources/WinNestUsecase/LaunchUseCase*.swift`, `Tests/WinNestUsecaseTests/LaunchUseCaseTests.swift`, file fake mới `Tests/WinNestUsecaseTests/Fakes/T009a*.swift`.
- Owner and dependencies: nang; blockedBy T001, T003b, T008.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none (code); chạy Wine thật thuộc T016a.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T009b — LogPolicy: xoay vòng log
- Intent reference: REQ-018, NFR-06; Q6, Q11.
- Input and expected outcome: Khi được gọi lúc mở app và khi phiên kết thúc: tổng > 50 MiB → xóa phiên cũ nhất không bị giữ; không xóa, không cắt file đang bị giữ dù tổng còn vượt; lần sau khi file được nhả thì xóa được. `LaunchUseCase` gọi khi phiên kết thúc. Test AC-15 (phần xoay vòng).
- Layer and file boundary: `Sources/WinNestUsecase/LogPolicy*.swift`, `Sources/WinNestUsecase/LaunchUseCase*.swift` (chỉ điểm gọi), `Tests/WinNestUsecaseTests/LogPolicyTests.swift`, file fake mới `Tests/WinNestUsecaseTests/Fakes/T009b*.swift`.
- Owner and dependencies: nang; blockedBy T001, T009a.
- Estimated effort: 2 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none (code); xóa thật thuộc T012.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff (cùng file với T009a); direct.

### T010 — RollbackUseCase và ReloadUseCase
- Intent reference: REQ-019, REQ-024; W-13 (Q5).
- Input and expected outcome: Đề nghị quay về, không tự rollback; rollback lỗi → không chạy bản lỗi; tải lại chỉ phiên bản đủ điều kiện, SHA của chính nó; không có file/SHA → không cài; test AC-16, AC-20, AC-29, AC-35, AC-36, AC-37.
- Layer and file boundary: `Sources/WinNestUsecase/RollbackUseCase*.swift`, `Sources/WinNestUsecase/ReloadUseCase*.swift`, `Tests/WinNestUsecaseTests/RollbackReloadTests.swift`, file fake mới `Tests/WinNestUsecaseTests/Fakes/T010*.swift`.
- Owner and dependencies: nang; blockedBy T001, T007, T008.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T011 — URLSessionDownloader
- Intent reference: REQ-006, REQ-007, REQ-008, REQ-021 (đọc header).
- Input and expected outcome: Hiện thực `DownloadPort`: range request, `If-Range`, status và header, timeout 30 giây không nhận byte, không lưu link đích; test bằng `URLProtocol` giả, không gọi mạng thật.
- Layer and file boundary: `Sources/WinNestInfrastructure/URLSessionDownloader*.swift`, `Tests/WinNestInfrastructureTests/URLSessionDownloaderTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: `URLSession`; 3 lệnh swift.
- Scope category: none (code); tải thật thuộc T016a.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace` N/A (adapter).
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T012, T013a, T013b, T013d; direct.

### T012 — JSONStateStore và LocalFileStore
- Intent reference: REQ-009, REQ-022; SPEC mục 5 (dữ liệu người dùng); báo cáo kiểm chứng 9.4; `DATA-01`.
- Input and expected outcome: Ghi JSON nguyên tử; staging và đổi tên nguyên tử; xóa không đi theo symlink; test: symlink trỏ ra thư mục tạm → đích không bị đụng; `Prefixes/` không bao giờ bị xóa.
- Layer and file boundary: `Sources/WinNestInfrastructure/JSONStateStore*.swift`, `Sources/WinNestInfrastructure/LocalFileStore*.swift`, `Tests/WinNestInfrastructureTests/FileStoreTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: JSON (`Codable`), Foundation; 3 lệnh swift.
- Scope category: persistence schema/business-data mutation (cục bộ).
- Human checkpoint: required; Human xem test symlink trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T011, T013a, T013b, T013d; direct.

### T013a — CryptoKitHasher và ArchiveExtractor
- Intent reference: REQ-013, REQ-020, REQ-022; Q2.
- Input and expected outcome: SHA-256 file lớn theo khối; giải nén bằng `/usr/bin/tar` vào thư mục chỉ định; test với file `.tar.xz` nhỏ tạo trong test (evidence cho binding giải nén).
- Layer and file boundary: `Sources/WinNestInfrastructure/CryptoKitHasher*.swift`, `Sources/WinNestInfrastructure/ArchiveExtractor*.swift`, `Tests/WinNestInfrastructureTests/HashAndArchiveTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: `CryptoKit`, `/usr/bin/tar` qua `Process`; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T011, T012, T013b, T013d; direct.

### T013b — ProcessRunner: chạy ngắn và chạy dài
- Intent reference: REQ-017, REQ-018, REQ-020; Q8; PLAN mục 3, 7 (nhóm tiến trình).
- Input and expected outcome: Hiện thực `ProcessPort`. Ngắn: thu stdout/stderr, thời hạn tùy chọn, cho phép không giới hạn. Dài: không thời hạn, stdout/stderr trỏ vào file được đưa, nhận thư mục làm việc, trả mã tiến trình và mã thoát hoặc signal, không dừng tiến trình con khi app thoát. Test bằng lệnh có sẵn của macOS: quá hạn, không giới hạn, exit code, signal, output vào file, và mã nhóm tiến trình bằng mã tiến trình đã tạo. Test nhóm tiến trình không đạt thì dừng và hỏi.
- Layer and file boundary: `Sources/WinNestInfrastructure/ProcessRunner*.swift`, `Tests/WinNestInfrastructureTests/ProcessRunnerTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: `Process`; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T011, T012, T013a, T013d; direct.

### T013c — FileLogStore (adapter của `LogStorePort`)
- Intent reference: REQ-018, NFR-06; PLAN mục 3, 5, 7. Thay đổi so với Q3 đã duyệt ở TASKS `wine-run-exe` ("thêm vào T009 hoặc T013b").
- Input and expected outcome: Tạo file phiên, ghi phần đầu, giữ khóa `flock`, trả file để gắn vào tiến trình; liệt kê log kèm kích thước, tuổi, trạng thái bị giữ. Test trong thư mục tạm: khóa còn khi tiến trình con còn sống sau khi bên tạo đóng file, nhả khi tiến trình cuối kết thúc; thư mục không ghi được → báo lỗi (AC-19 phần adapter, AC-15 phần liệt kê).
- Layer and file boundary: `Sources/WinNestInfrastructure/FileLogStore*.swift`, `Tests/WinNestInfrastructureTests/FileLogStoreTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003, T012, T013b.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Foundation, `flock` (API macOS, profile chưa nêu — xem mục 2); 3 lệnh swift.
- Scope category: persistence (file log cục bộ).
- Human checkpoint: required; Human xem test khóa trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T013d — Đĩa, đồng hồ, danh mục ghim (adapter)
- Intent reference: REQ-004, REQ-005, REQ-006, REQ-018, REQ-025; NFR-05, NFR-08. Thay đổi so với Q3 đã duyệt ở TASKS `wine-run-exe`.
- Input and expected outcome: `VolumeDiskSpace` (`DiskSpacePort`), `SystemClock` (`ClockPort`), `BundledReleaseCatalog` (`ReleaseCatalogPort`): đọc danh mục từ URL được truyền vào; địa chỉ tải ghi đè từ `download-config.json`; thiếu hoặc sai → trả cấu hình không hợp lệ. Test bằng file JSON tạm (AC-17, AC-27 phần adapter).
- Layer and file boundary: `Sources/WinNestInfrastructure/VolumeDiskSpace*.swift`, `Sources/WinNestInfrastructure/SystemClock*.swift`, `Sources/WinNestInfrastructure/BundledReleaseCatalog*.swift`, `Tests/WinNestInfrastructureTests/BundledReleaseCatalogTests.swift`, `Tests/WinNestInfrastructureTests/PlatformAdapterTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Foundation, JSON (`Codable`); 3 lệnh swift.
- Scope category: runtime configuration (đọc địa chỉ tải).
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T011, T012, T013a, T013b; direct.

### T013e — SystemInfo và RosettaInstaller
- Intent reference: REQ-001, REQ-002, REQ-003, REQ-014, REQ-015; Q3, Q7.
- Input and expected outcome: Đọc macOS, chip, Rosetta, sự có mặt của thư viện trong danh mục (`SystemInfoPort`); `RosettaInstaller` chỉ gọi `softwareupdate --install-rosetta --agree-to-license` khi nhận cờ người dùng đã đồng ý. Test **không** chạy `softwareupdate`: kiểm lệnh được dựng qua `ProcessPort` giả.
- Layer and file boundary: `Sources/WinNestInfrastructure/SystemInfo*.swift`, `Sources/WinNestInfrastructure/RosettaInstaller*.swift`, `Tests/WinNestInfrastructureTests/SystemInfoTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003, T013b.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Foundation, `softwareupdate` (có đồng ý); 3 lệnh swift.
- Scope category: permission/security/runtime configuration (code gọi cài Rosetta).
- Human checkpoint: required; Human xem điều kiện đồng ý giấy phép trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff (sau T013b); direct.

### T014a — Giao diện thiết lập và tải
- Intent reference: REQ-001 đến REQ-015, REQ-021, REQ-022, REQ-023, REQ-025 (phần hiển thị); thông báo đồng ý giấy phép (Q3); `ENG-02`.
- Input and expected outcome: View và view model: chặn/cảnh báo macOS, Rosetta, thư viện thiếu (tên hiển thị, nút kiểm tra lại), dung lượng, tiến trình, hủy, đếm ngược, nút "Thử lại", cài đặt và lỗi cài; chữ chỉ lấy từ `RuntimeMessages`; không lộ đường dẫn hay stack trace.
- Layer and file boundary: `Sources/WinNestInterface/Setup/**`, `Sources/WinNestShared/RuntimeMessages+Setup*.swift`.
- Owner and dependencies: nang; blockedBy T001, T003b, T004, T006b, T007.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: SwiftUI; 3 lệnh swift (build và lint; view không có test tự động).
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T014b; direct.

### T014b — Giao diện runtime, log, rollback
- Intent reference: REQ-016, REQ-018 đến REQ-020, REQ-024, REQ-025 (phần hiển thị).
- Input and expected outcome: Màn hình log (output lệnh xem phiên bản và log phiên gần nhất; tiêu đề và nút không có "Wine"), kiểm tra toàn vẹn theo yêu cầu, thử lại, cài lại thủ công, đề nghị rollback, tải lại phiên bản đủ điều kiện (chỉ hiện số phiên bản), cảnh báo log. **Không** có chọn file `.exe`; `Launch/**` thuộc `wine-run-exe`.
- Layer and file boundary: `Sources/WinNestInterface/Runtime/**`, `Sources/WinNestShared/RuntimeMessages+Runtime*.swift`.
- Owner and dependencies: nang; blockedBy T001, T003b, T008, T009a, T009b, T010.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: SwiftUI; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T014a; direct.

### T015 — Ghép app, cửa sổ chính và danh mục phiên bản ghim
- Intent reference: PLAN mục 2, 3, 7; W-15; NFR-05, NFR-06; REQ-025; Q7.
- Input and expected outcome: Composition root nối mọi adapter vào port; cửa sổ chính ghép màn hình thiết lập và runtime, có chỗ để feature khác gắn màn hình; khi mở app dọn `.staging-*` rồi xoay vòng log; `wine-releases.json` cho Wine 11.21 (SHA `9909b486…24fa0ce`, 225.612.636 byte tải, 1.036.746.240 byte giải nén, macOS tối thiểu 26.0, đường dẫn gốc, file bắt buộc, thư viện theo Q7 kèm tên hiển thị); khai báo resource; file cấu hình địa chỉ tải; test W-15 kiểm đủ giá trị ghim và không tên hiển thị nào chứa "wine".
- Layer and file boundary: `Sources/WinNestApp/**` (gồm `Resources/wine-releases.json`), `Tests/WinNestInfrastructureTests/ReleaseCatalogTests.swift`, `Package.swift` (chỉ khai báo resource), `project.yml`.
- Owner and dependencies: nang; blockedBy T001, T009b, T011, T012, T013a, T013b, T013c, T013d, T013e, T014a, T014b.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift. Build app `.app` qua `xcodebuild` vẫn `UNVERIFIED`, không dùng làm lệnh kiểm tra.
- Scope category: runtime configuration (danh mục ghim, địa chỉ tải).
- Human checkpoint: required; Human đối chiếu giá trị ghim với báo cáo kiểm chứng mục 2, 6.
- Shared contract and sync-back: none; `/sdd-sync` sau T015.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T016a — Thử tay phần runtime trên Mac của nang
- Intent reference: REQ-004 đến REQ-006, REQ-016, REQ-020, REQ-025; AC-18 (thật), AC-38 (rà màn hình, trừ khởi chạy phần mềm Windows); Q8 (đo exit code `wine --version`).
- Input and expected outcome: Human chạy app thật: tải và cài Wine 11.21 từ địa chỉ ghi đè bằng `download-config.json` (xem mục 2), mở lại không mạng, làm hỏng runtime rồi kiểm, rà mọi màn hình; ghi cách đã build `.app` và việc đọc `wine-releases.json` trong app; báo cáo trong `.sdd/reviews/`.
- Layer and file boundary: `.sdd/reviews/manual-test-embed-wine-runtime-<ngày>.md`; không sửa code.
- Owner and dependencies: nang (chạy tay trên Mac); ca thử do thành viên không có Mac thiết kế; blockedBy T001, T015.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Không có lệnh tự động; thử tay có Human cho phép.
- Scope category: external side effect (mạng, đĩa, chạy Wine với quyền vào thư mục home — Q1 PLAN).
- Human checkpoint: required; Human cho phép trước khi chạy.
- Shared contract and sync-back: none; `/sdd-sync` sau T016a.
- High-risk review route: N/A.
- Post-code review: N/A (không đổi code); báo cáo cần Human review.
- Execution readiness: single-owned; Human.

### T016b — Thử tay chạy phần mềm Windows (AC-13, AC-14)
- Intent reference: AC-13, AC-14, AC-38 (phần khởi chạy); REQ-016, REQ-017; Q8.
- Input and expected outcome: Human chạy Notepad có trong runtime (không mạng) và Notepad++ qua giao diện của `wine-run-exe`; ghi exit code khi đóng Notepad; báo cáo trong `.sdd/reviews/`. Cách đưa Notepad của runtime vào giao diện chưa kiểm: không làm được thì dừng và hỏi. **Hai AC này phải thử trước phát hành.**
- Layer and file boundary: `.sdd/reviews/manual-test-embed-wine-launch-<ngày>.md`; không sửa code.
- Owner and dependencies: nang (chạy tay trên Mac); blockedBy T001, T016a, `wine-run-exe` T011.
- Estimated effort: 2 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Không có lệnh tự động; thử tay có Human cho phép.
- Scope category: external side effect (chạy Wine và phần mềm Windows).
- Human checkpoint: required; Human cho phép trước khi chạy.
- Shared contract and sync-back: none; `/sdd-sync` sau T016b.
- High-risk review route: N/A.
- Post-code review: N/A (không đổi code); báo cáo cần Human review.
- Execution readiness: single-owned; Human.

### T017 — Đo lại V5 trên release của WinNest (phải xong trước khi phát hành)
- Intent reference: Quyết định Human trên báo cáo kiểm chứng ("V5 phải đo lại trên release của WinNest"); REQ-008, REQ-021.
- Input and expected outcome: Khi repo WinNest có release thật: 3 request HEAD/Range/If-Range như báo cáo 8.1; ghi kết quả vào báo cáo mới.
- Layer and file boundary: `.sdd/reviews/verify-v5-winnest-<ngày>.md`.
- Owner and dependencies: thành viên phù hợp do nhóm giao (3 request không cần Mac); bước nào cần Mac thì do nang làm; blockedBy T001, và có release WinNest.
- Estimated effort: 1 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Không có lệnh tự động; request thủ công có Human cho phép.
- Scope category: external side effect (3 request mạng).
- Human checkpoint: required.
- Shared contract and sync-back: none; N/A.
- High-risk review route: N/A.
- Post-code review: N/A.
- Execution readiness: single-owned; Human.

### T018 — Quy trình phát hành giữ bản cũ (phải xong trước khi phát hành)
- Intent reference: SPEC mục 9 (giữ file và SHA-256 bản cũ); W-15.
- Input and expected outcome: Ghi bước phát hành: không xóa asset release cũ, cập nhật `wine-releases.json` khi thêm phiên bản, chạy test W-15; nhắc kiểm các điều kiện hoàn tất ở mục 5 trước khi phát hành.
- Layer and file boundary: `docs/` (file mới về phát hành).
- Owner and dependencies: thành viên không có Mac, nang duyệt; blockedBy T001.
- Estimated effort: 1 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: N/A (tài liệu).
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; N/A.
- High-risk review route: N/A.
- Post-code review: N/A (docs-only).
- Execution readiness: single-owned; direct.

### T019 — Tìm nguyên nhân font khó đọc
- Intent reference: Báo cáo kiểm chứng 9.6 (font khó đọc, chưa rõ nguyên nhân); không thuộc REQ nào.
- Input and expected outcome: Ghi nguyên nhân có bằng chứng và đề xuất; nếu cần đổi hành vi thì đi qua `/sdd-update`.
- Layer and file boundary: `.sdd/reviews/` (báo cáo); không sửa code.
- Owner and dependencies: nang; blockedBy T001, T016b.
- Estimated effort: 2 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: N/A (điều tra, chạy Wine cần Human cho phép).
- Scope category: external side effect (chạy Wine).
- Human checkpoint: required.
- Shared contract and sync-back: none; N/A.
- High-risk review route: N/A.
- Post-code review: N/A.
- Execution readiness: single-owned; Human.

## 4. Thứ tự và tổng giờ

```text
T001 → (Human duyệt lại profile) → T002 → T003 → T003b
T003  → T011, T012, T013a, T013b, T013d;   T013b → T013e;   T012 + T013b → T013c
T003b → T005 → T006a → T006b → T007
T003b → T008 → T004;   T008 → T009a → T009b;   T007 + T008 → T010
T004 + T006b + T007 → T014a;   T008 + T009b + T010 → T014b
mọi adapter + T009b + T014a + T014b → T015 → T016a → T016b → T019
T015 → wine-run-exe T011 → T016b
```

T017 sau khi có release WinNest; T018 bất kỳ lúc nào sau T001. T017 và T018 phải xong trước khi phát hành.

| Nhóm | Task | Giờ |
| :--- | :--- | :--- |
| Code, ghép app, thử tay | 25 task từ T001 đến T016b | 89,5 |
| Đo lại, tài liệu, điều tra | T017 (1), T018 (1), T019 (2) | 4 |
| **Tổng 28 task** | | **93,5** |

Ước lượng chưa tính thời gian review. Không task nào quá 4 giờ; task nào vượt khi làm thì dừng và đề xuất tách.

## 5. Điều kiện hoàn tất `embed-wine`

`embed-wine` **chưa được coi là hoàn tất** khi còn một trong các mục sau:

1. Task ở mục 3 chưa xong.
2. AC-13, AC-14 chưa thử (T016b). Hai AC này phải thử trước phát hành.
3. AC-40 chưa đạt: cần `wine-run-exe` T005 xong (gắn `@ears` tới REQ-018 của SPEC này) và được thử qua phần theo dõi phiên của feature đó.
4. T017, T018 chưa xong trước phát hành.
5. Mục "Giới hạn đã biết" của SPEC, gồm ba giới hạn về log, chưa được Human xem lại trước phát hành.

## 6. Rủi ro giao hàng

| Rủi ro | Giảm thiểu |
| :--- | :--- |
| Chỉ một Mac, mọi lệnh kiểm tra phụ thuộc nang | Thành viên khác làm peer review, T018, thiết kế ca thử T016a |
| T001 lỗi (lệnh chạy được trên package thử nhưng lỗi trong repository) | Ghi lỗi thật vào profile theo RFC-002; Human quyết trước khi đi tiếp |
| AGENTS.md chưa duyệt kịp | T001 bị `BLOCKED`; cần peer review sớm |
| Giao diện không có test tự động | Kiểm qua T016a, T016b; logic hiển thị đặt trong view model |
| T016b chờ feature khác | Điều kiện hoàn tất mục 5; `wine-run-exe` T011 chỉ chờ T015 và các task trước nó |
| Khóa log, nhóm tiến trình mới thử bằng app thử | Test adapter ở T013b, T013c; không đạt thì dừng và hỏi |
| `.app` do XcodeGen sinh có thể không đọc được resource | Kiểm ở T016a; lỗi thì quay lại T015 qua `/sdd-update` |

## 7. Quyết định của Human

1. `.gitignore`: chọn (b), thêm `.gitignore` vào đề xuất `.sdd/reviews/agents-edit.md`.
2. Ba thành viên không có Mac làm peer review, T018 và thiết kế ca thử tay; task code do nang chịu trách nhiệm; T017 giao người phù hợp, bước cần Mac do nang.
3. Sau T001 thêm `- Command: sh scripts/ci-verify.sh` vào profile, Human duyệt lại.
4. Dự án không giới hạn thời gian; mọi task đều làm theo phụ thuộc; T017, T018 phải xong trước khi phát hành.
5. (2026-12-05) `embed-wine` chưa hoàn tất khi AC-13, AC-14 chưa thử; hai AC phải thử trước phát hành.
6. (2026-12-05) Adapter còn thiếu giao T013c, quá 4 giờ thì tách (T013c, T013d). Thay đổi so với Q3 đã duyệt ở TASKS `wine-run-exe`.
7. (2026-12-05) PLAN v1.1.0: Q14 chọn B; chấp nhận T003b, T013c, T013d, T016a, T016b và điều kiện hoàn tất.

## 8. Câu hỏi cho Human

| # | Câu hỏi | Assumption trong bản này |
| :--- | :--- | :--- |
| TQ1 | Build `.app` để thử tay bằng gì, và có duyệt `xcodegen generate` sau T001 không? | Duyệt `xcodegen generate` khi duyệt lại profile; Human bấm chạy trong Xcode |
| TQ2 | T016a tải Wine từ đâu khi WinNest chưa có release? | Ghi đè bằng `download-config.json` tới release gốc của Gcenx; T017 đo release WinNest sau |
| TQ3 | REQ-015 "ghi vào log": ghi ở đâu? | Ghi vào phần đầu log của mỗi phiên chạy (T009a) |

## Current Handoff State

Chưa có Execution Record. `/add-execute` ghi tại đây.

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: theo PLAN v1.1.0 và SPEC v1.2.2. Thêm T003b, T013c, T013d, T013e; tách T009 thành T009a, T009b và T016 thành T016a, T016b; viết lại T013b; bỏ chọn file `.exe` khỏi T014b.
- Rà task đã duyệt: (1) `Sources/WinNestShared/` không task nào được sửa → T003b, T014a, T014b; (2) T004 gọi `RuntimeHealthUseCase` nhưng không chờ T008; (3) T014a hiển thị cài đặt nhưng không chờ T007; (4) task Usecase không được thêm fake; boundary một file không cho tách khi quá 200 dòng; (5) T015 không được sửa `Package.swift`; (6) thiếu adapter của `LogStorePort`, `DiskSpacePort`, `ClockPort`, `ReleaseCatalogPort` và phần kiểm thư viện của `SystemInfoPort`; (7) T013b thêm kiểu chạy dài thì quá 4 giờ → tách T013e; (8) REQ-015 "ghi log" chưa task nào nhận → T009a.
- Feature Lock boundary affected: no change.
- Material state-change classification: persistence (file log), runtime configuration (`winedbg.exe=d`, resource trong `Package.swift`), permission/security (Rosetta), external side effect (thử tay).
- Downstream artifacts invalidated: review TASKS v1.0.0. Chưa có code, test hay Execution Record. `wine-run-exe` TASKS cần sửa điều kiện chờ (`.sdd/reviews/embed-wine-pending-changes.md` mục 8, 10).
- Required trace, test, and sync actions: `/sdd-sync --feature=embed-wine`; `/sdd-trace` N/A (chưa có code).
- Review follow-up: Human trả lời TQ1–TQ3, review TASKS v1.1.0; sau đó `/sdd-update --feature=wine-run-exe --artifact=tasks`.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/embed-wine/TASKS.md` v1.1.0 DRAFT — 28 task, ước tính 93,5 giờ
- Recommendation: Xác nhận TQ1–TQ3, duyệt TASKS, rồi sửa TASKS `wine-run-exe`. T001 vẫn chờ `.sdd/reviews/agents-edit.md` được duyệt có peer review và XcodeGen được cài.
- Evidence: PLAN v1.1.0 APPROVED; SPEC v1.2.2 APPROVED & LOCKED; `.sdd/reviews/embed-wine-pending-changes.md`; profile mục 2.1, 3, 3.1; `.sdd/constraints/global.md` mục 3.
- Risks and assumptions: Ước lượng giờ là đoán. T013e không có tên trong PLAN mục 8 (tách từ T013b). T004 chuyển sang chạy sau T008, chặt hơn thứ tự ở PLAN mục 9. Chưa kiểm trên máy: khóa log, nhóm tiến trình qua WinNest, resource trong `.app`, đưa Notepad vào giao diện. Không thử gì trong lượt này.
- Alternatives considered: Giữ T013b gộp SystemInfo và Rosetta (quá 4 giờ); giữ T009 một task (quá 4 giờ); cho mọi task sửa chung `RuntimeMessages.swift` (trùng file khi chạy song song).
- Required human decision: TQ1–TQ3; Approve hoặc REVISE TASKS v1.1.0.

## Human Final Review

- Status: APPROVED
- Decision: Duyet TASKS embed-wine v1.1.0 (28 task); dong y TQ1, TQ2, TQ3 theo de xuat; chap nhan tach T013e va T004 chay sau T008; T001 van cho AGENTS.md duoc duyet
- Reviewer: nang
- Reviewed at: 2026-12-05T09:10:00+07:00
- Follow-up: Chay sdd-sync, roi sdd-update TASKS wine-run-exe

Lần duyệt trước (v1.0.0): APPROVED, nang, 2026-12-04T04:19:50+07:00, "Duyet 22 task embed-wine, khong gioi han thoi gian; T001 theo RFC-002; AGENTS.md phai duoc duyet sua truoc T001"; hết hiệu lực do cập nhật v1.1.0.
