# TASKS — embed-wine

# Version: 1.0.0 (DRAFT)
# Status: APPROVED
# Plan: `.sdd/features/embed-wine/PLAN.md` v1.0.0 APPROVED (nang, 2026-12-04T04:13:47+07:00)
# Spec: `.sdd/features/embed-wine/SPEC.md` v1.1.0 APPROVED & LOCKED
# Ngày tạo: 2026-12-04

---

## 1. Quy ước chung

- **Lệnh kiểm tra đã duyệt** (profile mục 3.1, `APPROVED`): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. Gọi tắt là **"3 lệnh swift"** trong từng task. Task phải chạy đủ 3 lệnh, đúng thứ tự trên, trên Mac của nang.
- **Ngoại lệ khởi tạo (RFC-002, `ENG-03`)**: chỉ T001 được chạy 3 lệnh swift với evidence từ package thử, và chạy `xcodegen generate` (lệnh `UNVERIFIED` duy nhất được ghi đích danh) để thu evidence. Mọi task khác `blockedBy` T001 và chỉ bắt đầu sau khi Human duyệt lại profile.
- **Người phụ trách** (Human quyết định 2026-12-04): nang chịu trách nhiệm mọi task code và mọi bước cần Mac, vì chỉ nang có Mac để chạy lệnh kiểm tra. Thực thi bằng Agent theo `Agent Execution: direct`. Ba thành viên không có Mac làm peer review, T018 và thiết kế ca thử tay cho T016; T017 giao cho người phù hợp.
- **Business method** trong `WinNestUsecase` mang `/// @ears .sdd/features/embed-wine/SPEC.md#REQ-XXX` (`ENG-01`).
- **Shared contract**: không có task nào đổi `.sdd/shared_context.md`.
- **Post-code review**: bắt buộc cho mọi task đổi `Package.swift`, `Sources/`, `Tests/`, `project.yml` hoặc `scripts/`, theo `/git-validate`.
- **Phạm vi**: dự án không giới hạn thời gian; cả 22 task đều phải làm, theo thứ tự phụ thuộc ở mục 4. T017 và T018 phải xong trước khi phát hành.

## 2. Điều kiện trước T001

1. `.sdd/reviews/agents-edit.md` (gồm `Sources/`, `Tests/`, `Package.swift`, `project.yml`, `.gitignore`) được duyệt (`APPROVED`) có peer review, và `AGENTS.md` đã sửa theo đúng diff đó.
2. nang đã tự cài XcodeGen.
3. `TASKS.md` này được duyệt.

## 3. Tasks

### T001 — Khởi tạo khung dự án (ngoại lệ RFC-002)
- Intent reference: PLAN mục 1, 3, 9; profile mục 2.1, 3.1; RFC-002; audit A-02, A-05. Không có REQ nghiệp vụ.
- Input and expected outcome: Repository chưa có manifest → có `Package.swift` 6 target theo profile 2.1 (mỗi target một file tối thiểu để build được), `project.yml` cho app `WinNest`, `scripts/ci-verify.sh` chạy đúng 3 lệnh swift theo thứ tự và dừng ở lệnh lỗi đầu tiên; kết quả thật của 3 lệnh swift và `xcodegen generate` (lệnh, exit code, tóm tắt output, môi trường) ghi vào profile mục 3.1; profile về `PENDING HUMAN REVIEW`.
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
- Intent reference: SPEC mục 5; REQ-004, REQ-005, REQ-008, REQ-020, REQ-022, REQ-024 (dữ liệu).
- Input and expected outcome: Có `WineRelease`, `WineRuntimeRecord` (gồm cờ "đã từng cài thành công", bản sao giá trị ghim — W-16), `DownloadSessionRecord`, `MacOSVersion`, `LogSession`, `Codable`; test so sánh phiên bản và mã hóa/giải mã JSON.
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
- Intent reference: REQ-001, REQ-023, REQ-024; SPEC mục 5 (hai định nghĩa).
- Input and expected outcome: 12 port ở PLAN mục 3 (protocol); `RuntimeEligibility` trả "còn dùng được" và "đủ điều kiện tải lại", chọn phiên bản mới nhất (Q5); test với port giả cho AC-34, AC-37.
- Layer and file boundary: `Sources/WinNestUsecase/Ports/**`, `Sources/WinNestUsecase/RuntimeEligibility.swift`, `Tests/WinNestUsecaseTests/RuntimeEligibilityTests.swift`, `Tests/WinNestUsecaseTests/Fakes/**`.
- Owner and dependencies: nang; blockedBy T001, T002.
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
- Input and expected outcome: Một trạng thái màn hình cho mỗi tổ hợp; Rosetta chỉ cài sau khi người dùng đồng ý giấy phép; test AC-01, AC-02, AC-03, AC-11, AC-12, AC-22, AC-33, AC-34 với macOS giả.
- Layer and file boundary: `Sources/WinNestUsecase/StartupCheckUseCase.swift`, `Tests/WinNestUsecaseTests/StartupCheckUseCaseTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none (code); cài Rosetta thật thuộc T013b, T016.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T005 (không trùng file); direct.

### T005 — FailurePolicy
- Intent reference: REQ-007, REQ-010, REQ-011, REQ-012, REQ-021; W-09 (Q4), W-14.
- Input and expected outcome: Phân loại lỗi tải; lịch chờ 5/10/20 giây, tối đa 3 lần; 3 dấu hiệu giới hạn tần suất, `retry-after` dạng số giây và ngày giờ; chỉ 404 là "không còn ở nguồn tải"; test AC-06, AC-07, AC-08, AC-24, AC-25, AC-26 với đồng hồ giả.
- Layer and file boundary: `Sources/WinNestUsecase/FailurePolicy.swift`, `Tests/WinNestUsecaseTests/FailurePolicyTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T004; direct.

### T006a — Tải: dung lượng, đĩa, cấu hình, tiến trình, hủy
- Intent reference: REQ-004, REQ-005, REQ-006, REQ-009; NFR-05.
- Input and expected outcome: `DownloadRuntimeUseCase` phần chuẩn bị và tải; địa chỉ thiếu/sai → không tải; hủy/đóng → giữ phần đã tải; test AC-04, AC-05, AC-17, AC-27.
- Layer and file boundary: `Sources/WinNestUsecase/DownloadRuntimeUseCase.swift`, `Tests/WinNestUsecaseTests/DownloadPreparationTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T005.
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
- Layer and file boundary: `Sources/WinNestUsecase/DownloadRuntimeUseCase.swift` (phần resume và hash), `Tests/WinNestUsecaseTests/DownloadResumeTests.swift`.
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
- Input and expected outcome: Chỉ giải nén file đã khớp SHA vào staging; kiểm file bắt buộc; ghi toàn vẹn; đổi tên nguyên tử; xóa file tải; thất bại → dọn staging, giữ file tải, không tính vào 3 lần; dọn `.staging-*` khi mở app; test AC-30, AC-31, AC-32.
- Layer and file boundary: `Sources/WinNestUsecase/InstallRuntimeUseCase.swift`, `Tests/WinNestUsecaseTests/InstallRuntimeUseCaseTests.swift`.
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
- Intent reference: REQ-020, NFR-07; Q8; SPEC mục 9 (log trong nhánh REQ-020).
- Input and expected outcome: Kiểm tra nhanh (file bắt buộc + `wine --version`: lỗi khi không tạo được process, exit khác 0, hoặc quá 30 giây); kiểm tra toàn vẹn đầy đủ; các nhánh hỏng / không khởi động được; test AC-21, AC-23, AC-28.
- Layer and file boundary: `Sources/WinNestUsecase/RuntimeHealthUseCase.swift`, `Tests/WinNestUsecaseTests/RuntimeHealthUseCaseTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T006a/T006b (không trùng file); direct.

### T009 — LaunchUseCase và LogPolicy
- Intent reference: REQ-016, REQ-017, REQ-018; NFR-06 (Q6); Q8.
- Input and expected outcome: Chạy `wine` với prefix mặc định, tắt `winemenubuilder`; không tạo được process → thông báo; log đủ trường, tổng `Logs/` ≤ 50 MiB, không xóa phiên đang chạy; ghi log lỗi → vẫn chạy, cảnh báo; test AC-15, AC-18, AC-19.
- Layer and file boundary: `Sources/WinNestUsecase/LaunchUseCase.swift`, `Sources/WinNestUsecase/LogPolicy.swift`, `Tests/WinNestUsecaseTests/LaunchAndLogTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T008.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T010 — RollbackUseCase và ReloadUseCase
- Intent reference: REQ-019, REQ-024; W-13 (Q5).
- Input and expected outcome: Đề nghị quay về, không tự rollback; rollback lỗi → không chạy bản lỗi; tải lại chỉ phiên bản đủ điều kiện, SHA của chính nó; không có file/SHA → không cài; test AC-16, AC-20, AC-29, AC-35, AC-36, AC-37.
- Layer and file boundary: `Sources/WinNestUsecase/RollbackUseCase.swift`, `Sources/WinNestUsecase/ReloadUseCase.swift`, `Tests/WinNestUsecaseTests/RollbackReloadTests.swift`.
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
- Layer and file boundary: `Sources/WinNestInfrastructure/URLSessionDownloader.swift`, `Tests/WinNestInfrastructureTests/URLSessionDownloaderTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: `URLSession`; 3 lệnh swift.
- Scope category: none (code); tải thật thuộc T016.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace` N/A (adapter).
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T012, T013a, T013b; direct.

### T012 — JSONStateStore và LocalFileStore
- Intent reference: REQ-009, REQ-022; SPEC mục 5 (dữ liệu người dùng); báo cáo kiểm chứng 9.4; `DATA-01`.
- Input and expected outcome: Ghi JSON nguyên tử; staging và đổi tên nguyên tử; xóa không đi theo symlink; test: symlink trỏ ra thư mục tạm → đích không bị đụng; `Prefixes/` không bao giờ bị xóa.
- Layer and file boundary: `Sources/WinNestInfrastructure/JSONStateStore.swift`, `Sources/WinNestInfrastructure/LocalFileStore.swift`, `Tests/WinNestInfrastructureTests/FileStoreTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: JSON (`Codable`), Foundation; 3 lệnh swift.
- Scope category: persistence schema/business-data mutation (cục bộ).
- Human checkpoint: required; Human xem test symlink trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T011, T013a, T013b; direct.

### T013a — CryptoKitHasher và ArchiveExtractor
- Intent reference: REQ-013, REQ-020, REQ-022; Q2.
- Input and expected outcome: SHA-256 file lớn theo khối; giải nén bằng `/usr/bin/tar` vào thư mục chỉ định; test với file `.tar.xz` nhỏ tạo trong test (evidence cho binding giải nén).
- Layer and file boundary: `Sources/WinNestInfrastructure/CryptoKitHasher.swift`, `Sources/WinNestInfrastructure/ArchiveExtractor.swift`, `Tests/WinNestInfrastructureTests/HashAndArchiveTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: `CryptoKit`, `/usr/bin/tar` qua `Process`; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T011, T012, T013b; direct.

### T013b — ProcessRunner, SystemInfo, RosettaInstaller
- Intent reference: REQ-001, REQ-003, REQ-017, REQ-018, REQ-020; Q3, Q8.
- Input and expected outcome: Chạy process có timeout, thu stdout/stderr; đọc macOS, chip, Rosetta; `RosettaInstaller` chỉ gọi `softwareupdate --install-rosetta --agree-to-license` khi nhận cờ người dùng đã đồng ý. Test chạy `/bin/echo` và process quá hạn; **không** chạy `softwareupdate` trong test.
- Layer and file boundary: `Sources/WinNestInfrastructure/ProcessRunner.swift`, `Sources/WinNestInfrastructure/SystemInfo.swift`, `Sources/WinNestInfrastructure/RosettaInstaller.swift`, `Tests/WinNestInfrastructureTests/ProcessAndSystemTests.swift`.
- Owner and dependencies: nang; blockedBy T001, T003.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: `Process`, `softwareupdate` (có đồng ý); 3 lệnh swift.
- Scope category: permission/security/runtime configuration (code gọi cài Rosetta).
- Human checkpoint: required; Human xem điều kiện đồng ý giấy phép trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T011, T012, T013a; direct.

### T014a — Giao diện thiết lập và tải
- Intent reference: REQ-001 đến REQ-013, REQ-021, REQ-023 (phần hiển thị); thông báo đồng ý giấy phép (Q3); `ENG-02`.
- Input and expected outcome: View và view model: chặn/cảnh báo macOS, Rosetta, dung lượng, tiến trình, hủy, đếm ngược, nút "Thử lại"; thông báo không lộ đường dẫn hay stack trace.
- Layer and file boundary: `Sources/WinNestInterface/Setup/**`.
- Owner and dependencies: nang; blockedBy T001, T004, T006b.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: SwiftUI; 3 lệnh swift (build và lint; view không có test tự động).
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T014b; direct.

### T014b — Giao diện runtime, chạy app, log, rollback
- Intent reference: REQ-016 đến REQ-020, REQ-024 (phần hiển thị).
- Input and expected outcome: Chọn file `.exe`, xem log, kiểm tra toàn vẹn theo yêu cầu, đề nghị rollback, tải lại phiên bản đủ điều kiện (hiện tên phiên bản).
- Layer and file boundary: `Sources/WinNestInterface/Runtime/**`, `Sources/WinNestInterface/Launch/**`.
- Owner and dependencies: nang; blockedBy T001, T009, T010.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: SwiftUI; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace` N/A.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T014a; direct.

### T015 — Ghép app và danh mục phiên bản ghim
- Intent reference: PLAN mục 2, 3; W-15; NFR-05; Q7.
- Input and expected outcome: Composition root nối adapter vào port; `wine-releases.json` cho Wine 11.21 (SHA `9909b486…24fa0ce`, 225.612.636 byte tải, 1.036.746.240 byte giải nén, macOS tối thiểu 26.0, đường dẫn gốc, file bắt buộc, thư viện theo Q7); file cấu hình địa chỉ tải; test W-15 kiểm đủ giá trị ghim.
- Layer and file boundary: `Sources/WinNestApp/**`, `Tests/WinNestInfrastructureTests/ReleaseCatalogTests.swift`, `project.yml` (nếu cần thêm resource).
- Owner and dependencies: nang; blockedBy T001, T011, T012, T013a, T013b, T014a, T014b.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: 3 lệnh swift. Build app `.app` qua `xcodebuild` vẫn `UNVERIFIED`, không dùng làm lệnh kiểm tra.
- Scope category: runtime configuration (danh mục ghim, địa chỉ tải).
- Human checkpoint: required; Human đối chiếu giá trị ghim với báo cáo kiểm chứng mục 2, 6.
- Shared contract and sync-back: none; `/sdd-sync` sau T015.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T016 — Thử tay trên Mac của nang
- Intent reference: AC-13, AC-14, AC-18 (thật), REQ-016, REQ-017; Q8 (đo exit code); báo cáo kiểm chứng 8.1.
- Input and expected outcome: Human chạy app thật: tải và cài Wine 11.21, mở lại không mạng, chạy Notepad và Notepad++; ghi exit code `wine --version` và khi đóng Notepad; báo cáo thử tay trong `.sdd/reviews/`.
- Layer and file boundary: `.sdd/reviews/manual-test-embed-wine-<ngày>.md`; không sửa code.
- Owner and dependencies: nang (chạy tay trên Mac); ca thử do thành viên không có Mac thiết kế; blockedBy T001, T015.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Không có lệnh tự động; thử tay có Human cho phép.
- Scope category: external side effect (mạng, đĩa, chạy Wine với quyền vào thư mục home — Q1 PLAN).
- Human checkpoint: required; Human cho phép trước khi chạy.
- Shared contract and sync-back: none; `/sdd-sync` sau T016.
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
- Input and expected outcome: Ghi bước phát hành: không xóa asset release cũ, cập nhật `wine-releases.json` khi thêm phiên bản, chạy test W-15.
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
- Owner and dependencies: nang; blockedBy T001, T016.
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
T001 → (Human duyệt lại profile) → T002 → T003 ─┬→ T004 ─────────────┐
                                                ├→ T005 → T006a → T006b → T007 ─┐
                                                ├→ T008 → T009 ─────────────────┼→ T010
                                                └→ T011, T012, T013a, T013b     │
T004 + T006b → T014a;  T009 + T010 → T014b;  tất cả adapter + T014a/b → T015 → T016
```

T017 sau khi có release WinNest; T018 bất kỳ lúc nào sau T001; T019 sau T016. T017 và T018 phải xong trước khi phát hành.

| Nhóm | Task | Giờ |
| :--- | :--- | :--- |
| Code, ghép app, thử tay | 19 task từ T001 đến T016 (kể cả T006a/b, T013a/b, T014a/b) | 70,5 |
| Đo lại, tài liệu, điều tra | T017 (1), T018 (1), T019 (2) | 4 |
| **Tổng 22 task** | | **74,5** |

Ước lượng chưa tính thời gian review.

## 5. Rủi ro giao hàng

| Rủi ro | Giảm thiểu |
| :--- | :--- |
| Chỉ một Mac, mọi lệnh kiểm tra phụ thuộc nang | Thành viên khác làm peer review, T018, thiết kế ca thử T016 |
| T001 lỗi (lệnh chạy được trên package thử nhưng lỗi trong repository) | Ghi lỗi thật vào profile theo RFC-002; Human quyết trước khi đi tiếp |
| AGENTS.md chưa duyệt kịp | T001 bị `BLOCKED`; cần peer review sớm |
| Giao diện không có test tự động | Kiểm qua T016; logic hiển thị đặt trong view model để test được nếu cần |

## 6. Quyết định của Human (2026-12-04)

1. `.gitignore`: chọn (b), thêm `.gitignore` vào đề xuất `.sdd/reviews/agents-edit.md`.
2. Ba thành viên không có Mac làm peer review, T018 và thiết kế ca thử tay; task code do nang chịu trách nhiệm; T017 giao người phù hợp, bước cần Mac do nang.
3. Sau T001 thêm `- Command: sh scripts/ci-verify.sh` vào profile, Human duyệt lại.
4. Dự án không giới hạn thời gian; cả 22 task đều làm theo phụ thuộc; T017, T018 phải xong trước khi phát hành.

## Current Handoff State

Chưa có Execution Record. `/add-execute` ghi tại đây.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/embed-wine/TASKS.md` v1.0.0 DRAFT — 22 task theo thứ tự phụ thuộc, ước tính 74,5 giờ
- Recommendation: Duyệt `.sdd/reviews/agents-edit.md` có peer review và áp dụng vào `AGENTS.md`, rồi duyệt TASKS và chạy `/add-execute --feature=embed-wine --task=T001` khi nang đã cài XcodeGen.
- Evidence: PLAN v1.0.0 APPROVED (mục 3, 4, 7, 8, 11); SPEC v1.1.0 APPROVED & LOCKED; profile APPROVED (nang, 2026-12-04T04:10:57+07:00) với 3 lệnh swift; `CONSTITUTION.md` v2.1.0 `ENG-03` (RFC-002); audit A-01, A-02, A-05; `.sdd/shared_context.md` (`team`, `direct`).
- Risks and assumptions: Ước lượng giờ là đoán, chưa có dữ liệu đo; T006a/T006b sửa cùng một file nên chạy nối tiếp; giao diện chỉ kiểm qua build, lint và T016; cài Rosetta thật và tải thật chỉ kiểm ở T016.
- Alternatives considered: Gộp T006a/T006b và T014a/T014b (vượt 4 giờ, không chọn); cho thành viên không có Mac viết code mà không chạy lệnh kiểm tra (vi phạm `ENG-03` khi báo hoàn thành, không chọn).
- Required human decision: Duyệt hoặc REVISE TASKS.

## Human Final Review

- Status: APPROVED
- Decision: Duyet 22 task embed-wine, khong gioi han thoi gian; T001 theo RFC-002; AGENTS.md phai duoc duyet sua truoc T001
- Reviewer: nang
- Reviewed at: 2026-12-04T04:19:50+07:00
- Follow-up: Duyet agents-edit co peer review, cai XcodeGen, roi moi chay T001
