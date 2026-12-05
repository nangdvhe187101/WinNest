# TASKS — wine-run-exe

# Version: 1.1.0 (DRAFT)
# Status: APPROVED
# Plan: `.sdd/features/wine-run-exe/PLAN.md` v0.1.0 APPROVED (nang, 2026-12-04T22:52:20+07:00)
# Spec: `.sdd/features/wine-run-exe/SPEC.md` v0.2.0 APPROVED & LOCKED
# Depth: DETAILED · Risk posture: elevated
# `embed-wine`: SPEC v1.2.2, PLAN v1.1.0, TASKS v1.1.0 (APPROVED, nang, 2026-12-05T09:10:00+07:00)
# Ngày tạo: 2026-12-04 · Cập nhật: 2026-12-05

---

## 1. Quy ước chung

- **Lệnh kiểm tra đã duyệt** (profile mục 3.1): `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`, gọi tắt là **"3 lệnh swift"**, chạy đủ và đúng thứ tự trên Mac của nang. PLAN mục 9 ghi riêng `swift test` hoặc build và lint cho vài task; TASKS dùng đủ 3 lệnh cho mọi task code.
- **`@ears` (`ENG-01`, audit W-02):** mọi business method trong `WinNestUsecase` và hàm xếp hạng mang `/// @ears .sdd/features/wine-run-exe/SPEC.md#REQ-XXX`. Task nào thêm business method đều ghi REQ tương ứng và chạy `/sdd-trace --feature=wine-run-exe --diff`.
- **Phụ thuộc:** ghi `embed-wine`/T0xx cho task của `embed-wine`; T0xx không có tiền tố là task của feature này. Không dùng ngoại lệ khởi tạo `ENG-03`; mọi task chờ `embed-wine`/T001 và Human duyệt lại profile.
- **Sửa `embed-wine`:** T002, T004, T005, T007 đến T010 cần `embed-wine` bản đã sửa trên nhánh riêng và duyệt lại (TASKS v1.1.0) (PLAN mục 2.1; `.sdd/reviews/embed-wine-pending-changes.md`). T001, T003, T006 không cần.
- **Ranh giới file:** source file tối đa 200 dòng, hàm tối đa 50 dòng. Test đặt trong thư mục con `WineRunExe/`.
- **Nhánh:** code chỉ trên `feature/wine-run-exe` hoặc `fix/wine-run-exe`.
- **Người phụ trách:** nang (chỉ nang có Mac); `team` + `direct`.
- **Shared contract:** không task nào đổi `.sdd/shared_context.md`.
- **Post-code review:** bắt buộc cho mọi task đổi `Sources/`, `Tests/`, trước `/git-validate`.

## 2. Điều kiện trước khi `/add-execute`

1. `.sdd/reviews/agents-edit.md` được duyệt có peer review và `AGENTS.md` đã sửa.
2. `embed-wine`/T001 xong; Architecture Profile được duyệt lại (kèm quyết định audit W-03).
3. `TASKS.md` này được duyệt.

## 3. Tasks

### T001 — Domain, port mới và xếp hạng (PLAN W01)
- Intent reference: CONTEXT WHAT; SPEC mục 5; REQ-005, REQ-006, REQ-008, REQ-013, REQ-014.
- Input and expected outcome: Khung SPM của `embed-wine` sẵn sàng → có `RunRequest`, `RunSession` với đúng bảng chuyển trạng thái (mã thoát không bao giờ dẫn tới `khởi chạy thất bại`), `FolderScan`, hàm xếp hạng thuần theo SPEC mục 5, và các port mới `ItemInspectorPort`, `FolderListingPort`, `SessionWindowPort`, `PreferencesPort`, `PrefixMarkerPort`, `FolderScanControlPort` (hủy lượt cũ) cùng bản giả để test. Test: AC-24, AC-31, AC-41, phần xếp hạng của AC-26. Hàm xếp hạng mang `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-014`.
- Layer and file boundary: `Sources/WinNestDomain/RunSession.swift`, `Sources/WinNestDomain/FolderScan.swift`, `Sources/WinNestDomain/ExeRanking.swift`, `Sources/WinNestUsecase/Ports/{ItemInspectorPort,FolderListingPort,SessionWindowPort,PreferencesPort,PrefixMarkerPort,FolderScanControlPort}.swift`, `Tests/WinNestDomainTests/WineRunExe/**`, `Tests/WinNestUsecaseTests/WineRunExe/Fakes/**`
- Owner and dependencies: nang; blockedBy `embed-wine`/T001, T002, T003 và profile duyệt lại.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=wine-run-exe --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct; boundary trên.

### T002 — `RunIntakeUseCase` và `RunMessages` (PLAN W02)
- Intent reference: REQ-001, REQ-002, REQ-003, REQ-011, REQ-016, REQ-017; NFR-03.
- Input and expected outcome: Câu "WinNest chưa khởi chạy được phần mềm Windows" lấy lại từ `RuntimeMessages` của `embed-wine`, không viết lại. Có phân loại mục đưa vào (file, thư mục, gói, alias, nhiều mục), kiểm điều kiện, chặn khi runtime chưa sẵn sàng và không giữ mục lại, thay lượt cũ chỉ khi mục mới được chấp nhận. `RunMessages` chứa mọi câu chữ của feature (REQ-002 đến REQ-007, REQ-011, REQ-013 đến REQ-016) và có test không câu nào chứa "wine" (không phân biệt hoa thường). Test: AC-03, AC-04, AC-05, AC-06, AC-18, AC-39, AC-43, AC-44, phần quyết định của AC-19, AC-20, phần câu chữ của AC-14. `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-001` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-002` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-003` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-016` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-017`.
- Layer and file boundary: `Sources/WinNestUsecase/RunIntakeUseCase.swift`, `Sources/WinNestShared/RunMessages.swift`, `Tests/WinNestUsecaseTests/WineRunExe/RunIntakeTests.swift`, `Tests/WinNestUsecaseTests/WineRunExe/RunMessagesTests.swift`
- Owner and dependencies: nang; blockedBy T001; `embed-wine`/T003b, T004.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=wine-run-exe --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T003 và T006 (không trùng file); direct.

### T003 — `FolderScanUseCase` (PLAN W03)
- Intent reference: REQ-013, REQ-014, REQ-015; NFR-05.
- Input and expected outcome: Duyệt theo từng cấp, giới hạn 4 cấp / 10.000 mục (mọi mục được liệt kê, kể cả mục bị bỏ qua) / 10 giây, hủy được, bỏ qua ẩn, gói, alias, symlink, đếm thư mục con không đọc được, ghi chú chưa quét hết; không tự chạy file nào. Test với cây giả và đồng hồ giả: AC-26, AC-27, AC-29, AC-32 đến AC-38, AC-42, AC-45. `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-013` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-014` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-015`.
- Layer and file boundary: `Sources/WinNestUsecase/FolderScanUseCase.swift`, `Tests/WinNestUsecaseTests/WineRunExe/FolderScanTests.swift`
- Owner and dependencies: nang; blockedBy T001; `embed-wine`/T003 (`ClockPort`).
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=wine-run-exe --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T002 và T006; direct.

### T004 — Thông báo truy cập file và bắt đầu phiên (PLAN W04, phần 1)
- Intent reference: REQ-001, REQ-004, REQ-007, REQ-014.
- Input and expected outcome: Yêu cầu chạy → hỏi xác nhận nếu chưa có, ghi nhớ; hủy hoặc đóng → không chạy; ghi nhớ lỗi → vẫn chạy lần đó; đang hiện thông báo thì không nhận yêu cầu mới; kiểm lại file và runtime; gọi `LaunchUseCase` với thư mục làm việc là thư mục chứa file; không tạo được tiến trình → câu của REQ-007 kèm bước tiếp theo. Test với port giả: AC-07, AC-10, AC-21, AC-22, AC-28, AC-30. `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-001` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-004` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-007` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-014`.
- Layer and file boundary: `Sources/WinNestUsecase/FileAccessNoticeUseCase.swift`, `Sources/WinNestUsecase/RunSessionUseCase.swift`, `Tests/WinNestUsecaseTests/WineRunExe/RunStartTests.swift`
- Owner and dependencies: nang; blockedBy T002; `embed-wine`/T009a, T009b **bản đã sửa và duyệt lại**.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: external side effect (khởi chạy chương trình, qua port); persistence (xác nhận thông báo).
- Human checkpoint: required; xác nhận trong post-code review rằng không đường nào chạy khi chưa xác nhận.
- Shared contract and sync-back: tiêu thụ `LaunchUseCase` của `embed-wine`; `/sdd-trace --feature=wine-run-exe --diff`.
- High-risk review route: Human Final Review theo `Project Ownership: team`.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T005 — Vòng đời phiên, nhiều phiên và cảnh báo log (PLAN W04, phần 2)
- Intent reference: REQ-005, REQ-006, REQ-008, REQ-009, REQ-010; `embed-wine` REQ-018, NFR-08, AC-40; PLAN mục 12 Q3, Q4.
- Input and expected outcome: Phiên đi từ "Đang chuẩn bị" sang "đã khởi chạy" khi port cửa sổ báo, sang "Đã kết thúc" kèm mã thoát hoặc "không có mã thoát"; bị signal tính là không có mã thoát; nhiều phiên độc lập; chỉ giữ trong bộ nhớ; thoát không gọi gì tới tiến trình con. Cảnh báo khi không tạo được file log hoặc không ghi được phần đầu (vẫn chạy, bỏ output); kiểm dung lượng trống mỗi 10 giây, dưới 10 MiB (giá trị tạm) thì cảnh báo rằng log có thể không còn được ghi đủ, không dừng chương trình. Cảnh báo dung lượng chỉ áp cho phiên bắt đầu trong lần mở WinNest hiện tại. Kiểm `embed-wine` AC-40 bằng `DiskSpacePort` và đồng hồ giả: có phiên của lần mở này và dung lượng dưới ngưỡng → cảnh báo, phiên không bị dừng; chỉ còn chương trình chạy từ lần mở trước → không cảnh báo. Test: AC-08, AC-09, AC-11, AC-13, AC-23, AC-24, hai cảnh báo của Q4, và `embed-wine` AC-40. `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-005` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-006` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-008` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-009` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-010` `@ears .sdd/features/embed-wine/SPEC.md#REQ-018`.
- Layer and file boundary: `Sources/WinNestUsecase/SessionMonitor.swift`, `Sources/WinNestUsecase/RunSessionUseCase.swift`, `Tests/WinNestUsecaseTests/WineRunExe/SessionLifecycleTests.swift`
- Owner and dependencies: nang; blockedBy T004; `embed-wine`/T013d (`DiskSpacePort`).
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none (chỉ trạng thái trong bộ nhớ).
- Human checkpoint: N/A.
- Shared contract and sync-back: tiêu thụ `LogStorePort` của `embed-wine`; `/sdd-trace --feature=wine-run-exe --diff` và `/sdd-trace --feature=embed-wine --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff (cùng file với T004); direct.

### T006 — `FileItemInspector`, `FolderLister`, `PreferencesStore` (PLAN W05)
- Intent reference: REQ-001, REQ-004, REQ-013, REQ-016; NFR-04.
- Input and expected outcome: Adapter thật: phân loại file, thư mục, gói; giải alias bằng `URL(resolvingAliasFileAt:)`, symlink được chọn trực tiếp xử lý như alias; liệt kê một thư mục không đi theo alias hay symlink, phân biệt không đọc được và chưa được cấp quyền; `preferences.json` ghi theo cách ghi nguyên tử của `JSONStateStore`. Test trong thư mục tạm với alias thật và đường dẫn có dấu cách, chữ tiếng Việt: AC-16 (phần adapter), AC-19, AC-20, AC-33, AC-34, AC-37, AC-39, AC-42.
- Layer and file boundary: `Sources/WinNestInfrastructure/FileItemInspector.swift`, `Sources/WinNestInfrastructure/FolderLister.swift`, `Sources/WinNestInfrastructure/PreferencesStore.swift`, `Tests/WinNestInfrastructureTests/WineRunExe/FileAdapterTests.swift`
- Owner and dependencies: nang; blockedBy T001; `embed-wine`/T012.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: persistence schema/business-data mutation (cục bộ): `preferences.json`.
- Human checkpoint: required; Human duyệt hình dạng JSON trong post-code review.
- Shared contract and sync-back: none; `/sdd-trace` N/A (adapter).
- High-risk review route: Human Final Review theo `Project Ownership: team`.
- Post-code review: required.
- Execution readiness: parallel-owned với T002, T003; direct.

### T007 — `SessionWindowObserver` và kiểm log gắn thẳng vào file (PLAN W06a)
- Intent reference: REQ-005, REQ-009; PLAN mục 6.1, 6.2.
- Input and expected outcome: Adapter hỏi `CGWindowListCopyWindowInfo` mỗi 0,5 giây, khớp cửa sổ theo nhóm tiến trình (`getpgid`); phần khớp là hàm thuần có test với danh sách cửa sổ giả. Test adapter: tiến trình chạy dài của `embed-wine` được gắn thẳng file log (không pipe), file vẫn tăng sau khi WinNest bỏ tham chiếu; lỗi ghi không dừng tiến trình con (AC-25 ở mức adapter, AC-12 phần tự động). Việc app thoát thật chỉ kiểm được bằng tay ở T012. Nếu test cho thấy phải sửa file của `embed-wine`: dừng và hỏi.
- Layer and file boundary: `Sources/WinNestInfrastructure/SessionWindowObserver.swift`, `Tests/WinNestInfrastructureTests/WineRunExe/SessionWindowTests.swift`, `Tests/WinNestInfrastructureTests/WineRunExe/SessionLogSurvivalTests.swift`
- Owner and dependencies: nang; blockedBy T001; `embed-wine`/T009a, T009b, T013b, T013c (adapter của `LogStorePort`; thay Q3 mục 6) **bản đã sửa và duyệt lại**.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: external side effect (test tạo tiến trình `/bin/sh` trong thư mục tạm).
- Human checkpoint: required nếu test cần chạy gì ngoài `/bin/sh` trong thư mục tạm.
- Shared contract and sync-back: tiêu thụ `ProcessPort`, `LogStorePort`; `/sdd-sync --feature=wine-run-exe` sau task.
- High-risk review route: Human Final Review.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T008 — Chuẩn bị môi trường không vẽ cửa sổ (PLAN W06b)
- Intent reference: REQ-005, REQ-012; PLAN mục 6.3.
- Input and expected outcome: Khi chưa có dấu "đã chuẩn bị cho runtime phiên bản X": chạy `wineboot --init` với `WINEDLLOVERRIDES=winemenubuilder.exe=d;winemac.drv=d`, đợi `wineserver -w`, chỉ ghi dấu khi cả hai thành công; bị ngắt thì lần sau chạy lại; không giới hạn thời gian; mọi phiên mới chờ cùng một lần chuẩn bị; chuẩn bị lỗi → xử lý như REQ-007. Dấu là file nằm trong prefix (Q1 mục 6). Test giá trị đối số, biến môi trường, dấu và trường hợp chờ chung; AC-08, phần tự động của AC-15. Biến `winedbg.exe=d` lúc chạy chương trình thuộc `embed-wine`/T009a đã sửa. `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-005` `@ears .sdd/features/wine-run-exe/SPEC.md#REQ-012`.
- Layer and file boundary: `Sources/WinNestUsecase/PrefixPreparationUseCase.swift`, `Sources/WinNestInfrastructure/PrefixMarkerStore.swift`, `Sources/WinNestUsecase/RunSessionUseCase.swift` (chỉ nối bước chuẩn bị), `Tests/WinNestUsecaseTests/WineRunExe/PrefixPreparationTests.swift`, `Tests/WinNestInfrastructureTests/WineRunExe/PrefixMarkerTests.swift`
- Owner and dependencies: nang; blockedBy T005, T006; `embed-wine`/T009a, T009b, T013b **bản đã sửa và duyệt lại**.
- Estimated effort: 3,5 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: permission/security/runtime configuration; persistence (dấu trong prefix).
- Human checkpoint: required; test không tạo prefix thật; chạy Wine thật chỉ ở T012 khi Human cho phép.
- Shared contract and sync-back: tiêu thụ `ProcessPort`; `/sdd-sync --feature=wine-run-exe` sau task.
- High-risk review route: Human Final Review.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T009 — Giao diện chọn, kéo thả, quét và danh sách (PLAN W07)
- Intent reference: REQ-001, REQ-002, REQ-003, REQ-013 đến REQ-017; NFR-02.
- Input and expected outcome: Nút chọn file/thư mục (`NSOpenPanel`, tắt tự giải alias), vùng kéo thả, trạng thái quét có nút hủy, danh sách có nhãn "Gợi ý", lý do từ chối, trạng thái tắt khi runtime chưa sẵn sàng. View model mỏng, quyết định nằm ở Usecase; mọi câu lấy từ `RunMessages`. Kiểm tự động: build, test hồi quy, lint. Hành vi giao diện (AC-02, AC-06, AC-43, AC-44) kiểm tay ở T012.
- Layer and file boundary: `Sources/WinNestInterface/Launch/Intake/**`
- Owner and dependencies: nang; blockedBy T002, T003, T006; `embed-wine`/T014b **đã sửa và duyệt lại**.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI, AppKit (xem W-03 mục 6); 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=wine-run-exe --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T010 (thư mục con khác nhau); direct.

### T010 — Giao diện thông báo truy cập file và danh sách phiên (PLAN W08)
- Intent reference: REQ-004 đến REQ-008, REQ-010, REQ-011.
- Input and expected outcome: Hộp thông báo hai nút đúng câu của REQ-004; danh sách phiên với "Đang chuẩn bị" (không nút hủy), "Lần đầu có thể mất vài phút", "Đã kết thúc" kèm mã thoát và đường tới log, câu của REQ-007, cảnh báo log; không logo hay chữ "Wine" ngoài nội dung log. Kiểm tự động: build, test hồi quy, lint; hành vi (AC-07, AC-08, AC-09, AC-14) kiểm tay ở T012.
- Layer and file boundary: `Sources/WinNestInterface/Launch/Sessions/**`
- Owner and dependencies: nang; blockedBy T005; `embed-wine`/T014b **đã sửa và duyệt lại**.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SwiftUI; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: N/A.
- Shared contract and sync-back: none; `/sdd-trace --feature=wine-run-exe --diff`.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: parallel-owned với T009; direct.

### T011 — Ghép vào app (PLAN W09)
- Intent reference: PLAN mục 3 (App); REQ-001 đến REQ-017.
- Input and expected outcome: Nối adapter của feature vào port trong file ghép riêng, gắn màn hình A2 vào cửa sổ chính do `embed-wine`/T015 tạo; không đổi màn hình của feature khác. Bố cục chung với `app-list` phải được chốt trước task này (Q2 mục 6). App chạy được.
- Layer and file boundary: `Sources/WinNestApp/RunAssembly.swift`, và file cửa sổ chính trong `Sources/WinNestApp/` do `embed-wine`/T015 tạo (chỉ thêm chỗ gắn)
- Owner and dependencies: nang; blockedBy T007, T008, T009, T010; `embed-wine`/T015; quyết định bố cục màn hình chính.
- Estimated effort: 2 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Swift 6, SPM, Swift Testing; 3 lệnh swift.
- Scope category: none.
- Human checkpoint: required; Human và chủ `app-list` xác nhận bố cục trước khi sửa file chung.
- Shared contract and sync-back: file ghép app dùng chung với `embed-wine`, `app-list`; `/sdd-sync` sau task.
- High-risk review route: N/A.
- Post-code review: required.
- Execution readiness: sequential-handoff; direct.

### T012 — Thử tay nghiệm thu qua WinNest (PLAN W10, phần 1)
- Intent reference: AC-01, AC-02, AC-06, AC-07, AC-08, AC-09, AC-12, AC-14, AC-15, AC-16, AC-17, AC-19, AC-20, AC-26, AC-40, AC-43, AC-44.
- Input and expected outcome: Human chạy app thật trên Mac, chỉ với file nháp và bản Notepad++ portable tải cho việc thử: chọn và kéo thả, đường dẫn tiếng Việt, alias thật, thư mục Notepad++, hỏi quyền của macOS, thoát WinNest khi chương trình còn chạy rồi đọc log, rà chữ "Wine", tạo môi trường mới và gây sập bằng `rundll32.exe kernel32.dll,DebugBreak`, chạy Notepad++ trên prefix chuẩn bị theo cách mới; kiểm các hành vi giao diện AC-06 đến AC-09, AC-43, AC-44. Mỗi mục ghi đạt, không đạt hoặc chưa kiểm. REQ-009 hoặc REQ-012 không đạt: dừng và hỏi.
- Layer and file boundary: `.sdd/reviews/manual-test-wine-run-exe-<ngày>.md`; không sửa code
- Owner and dependencies: nang; blockedBy T011; `embed-wine`/T016a.
- Estimated effort: 4 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Không có lệnh tự động (thử tay trên Mac của nang).
- Scope category: external side effect (chạy chương trình thật, tạo prefix).
- Human checkpoint: required; Human cho phép trước khi chạy.
- Shared contract and sync-back: `/sdd-sync --feature=wine-run-exe` sau task.
- High-risk review route: Human Final Review.
- Post-code review: N/A (không đổi code).
- Execution readiness: single-owned; Human.

### T013 — Thử tay các mục chưa kiểm và ghi giới hạn (PLAN W10, phần 2)
- Intent reference: PLAN mục 6, 7, 11; follow-up duyệt PLAN: mục chưa kiểm đưa vào W10 hoặc ghi giới hạn.
- Input and expected outcome: Thử các mục ghi `T013` ở bảng mục 5; mục không thử được thì ghi vào phần giới hạn của báo cáo kèm lý do. Không mở file thật; đăng xuất chỉ làm nếu Human muốn.
- Layer and file boundary: `.sdd/reviews/manual-test-wine-run-exe-<ngày>.md`; không sửa code
- Owner and dependencies: nang; blockedBy T012.
- Estimated effort: 3 giờ
- Sizing signal: within-guideline
- Profile binding and exact verification command: Không có lệnh tự động (thử tay).
- Scope category: external side effect.
- Human checkpoint: required; Human cho phép từng nhóm thử.
- Shared contract and sync-back: `/sdd-sync --feature=wine-run-exe` sau task.
- High-risk review route: Human Final Review.
- Post-code review: N/A (không đổi code).
- Execution readiness: single-owned; Human.

## 4. Thứ tự và ước lượng

| Task | Chờ task của feature | Chờ `embed-wine` đã sửa |
| :--- | :--- | :--- |
| T001 | — | Không |
| T002, T003, T006 (song song được) | T001 | T002: có; T003, T006: không |
| T004 | T002 | Có |
| T005 | T004 | Có |
| T007 | T001 | Có |
| T008 | T005, T006 | Có |
| T009 | T002, T003, T006 | Có |
| T010 | T005 | Có |
| T011 | T007, T008, T009, T010 | Có |
| T012 → T013 | T011 | Có |

| Nhóm | Task | Giờ |
| :--- | :--- | :--- |
| Domain, Usecase | T001 (3,5), T002 (4), T003 (4), T004 (3), T005 (3,5), T008 (3,5) | 21,5 |
| Infrastructure | T006 (4), T007 (4) | 8 |
| Interface, App | T009 (4), T010 (3), T011 (2) | 9 |
| Thử tay | T012 (4), T013 (3) | 7 |
| **Tổng 13 task** | | **45,5** |

PLAN ước 39 giờ cho 11 task. Chênh 6,5 giờ do: tách W04 thành T004, T005 (+2,5); T001 thêm port và bản giả (+0,5); T008 thêm kho dấu "đã chuẩn bị" (+0,5); tách W10 và thêm phần thử mục chưa kiểm (+3). Chưa gồm phần `embed-wine` và thời gian review.

### AC → task

| AC | Task | AC | Task |
| :--- | :--- | :--- | :--- |
| 01 | T012 | 24 | T001, T005 |
| 02 | T009, T012 | 25 | T007 |
| 03–05 | T002 | 26 | T001, T003, T012 |
| 06 | T002, T009, T012 | 27 | T003 |
| 07 | T004, T010, T012 | 28 | T004 |
| 08 | T005, T008, T010, T012 | 29 | T003 |
| 09 | T005, T010, T012 | 30 | T004 |
| 10 | T004 | 31 | T001 |
| 11 | T005 | 32 | T003 |
| 12 | T007, T012 | 33, 34 | T003, T006 |
| 13 | T005 | 35, 36 | T003 |
| 14 | T002, T010, T012 | 37 | T003, T006 |
| 15 | T008, T012 | 38 | T003 |
| 16 | T006, T012 | 39 | T002, T006 |
| 17 | T012 | 40 | T012 |
| 18 | T002 | 41 | T001 |
| 19, 20 | T002, T006, T012 | 42 | T003, T006 |
| 21, 22 | T004 | 43, 44 | T002, T009, T012 |
| 23 | T005 | 45 | T003 |

`embed-wine` AC-40 (khác AC-40 của feature này): T005.

## 5. Mục chưa kiểm: thử tay hoặc giới hạn

| Mục chưa kiểm (PLAN) | Xử lý |
| :--- | :--- |
| Log sau khi thoát, qua chính WinNest | T012 |
| Thoát bằng Cmd+Q hoặc Dock; Force Quit | T013 |
| Đăng xuất | T013 nếu Human muốn, nếu không ghi giới hạn |
| Lỗi ghi log sau khi thoát, qua chính WinNest | T013 (ổ ảo nhỏ trong thư mục tạm, nếu đặt được nơi ghi log); nếu không, ghi giới hạn |
| App đã ký và notarize | Giới hạn: chưa có Developer ID |
| Cập nhật prefix khi đổi phiên bản runtime | T013 nếu có phiên bản thứ hai; nếu không, giới hạn |
| Chương trình có cửa sổ bị sập; hộp thoại tự hiện khác | T013 nếu tìm được ca thử; phần còn lại ghi giới hạn |
| Chuẩn bị khi đã có phiên khác đang chạy | T013 |
| Icon Dock trong lúc chuẩn bị | T013 |
| Mã thoát của tiến trình tạo ra so với chương trình Windows | T013 nếu có `.exe` thử trả mã biết trước; nếu không, giới hạn |
| Chương trình đổi nhóm tiến trình | T013 quan sát với Notepad++; ngoài ra giới hạn |
| Notepad++ trên prefix chuẩn bị theo cách mới | T012 |
| Alias thật; macOS hỏi quyền thư mục | T012 |
| Quy tắc gợi ý và giới hạn quét trên thư mục thật | T012, T013 |
| Mất backtrace khi sập | Giới hạn đã chấp nhận; xem lại ở A7/A8 |
| Mọi phép thử trước chỉ một máy, mỗi ca một lần | Giới hạn |

## 6. Rủi ro giao hàng và câu hỏi mở

| Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- |
| `AGENTS.md`, `embed-wine`/T001 hoặc việc sửa `embed-wine` chậm | Cao | T001, T003, T006 không chờ việc sửa `embed-wine` |
| Một người có Mac, 45,5 giờ cộng phần `embed-wine`, hạn dưới 1 tháng | Cao | Human quyết thứ tự ưu tiên nếu trễ |
| REQ-009, REQ-012 không đạt qua WinNest thật | Trung bình | Phát hiện ở T012; dừng và hỏi |
| T004, T005, T008 cùng sửa `RunSessionUseCase.swift` | Thấp | Làm tuần tự; tách file khi gần 200 dòng |
| Audit W-03: AppKit, CoreGraphics chưa nêu trong profile | Thấp | Human quyết khi duyệt lại profile sau `embed-wine`/T001 |

Câu hỏi chờ Human; TASKS đang viết theo đề xuất:

| # | Câu hỏi | Đề xuất (assumption) | Nếu sai |
| :--- | :--- | :--- | :--- |
| Q1 | Dấu "đã chuẩn bị" lưu ở đâu? PLAN chưa nêu. | File nằm trong prefix, để prefix mất thì dấu mất theo | Đổi T001, T008 |
| Q2 | Màn hình A2 đặt thế nào cạnh danh sách của `app-list`? | T011 chỉ gắn thêm phần A2; bố cục chốt cùng chủ `app-list` trước T011 | T011 đổi hoặc phát sinh task |
| Q3 | `embed-wine` TASKS không giao task nào viết adapter cho `LogStorePort`. | Thêm vào lần sửa `embed-wine` (T009 hoặc T013b). **Thay đổi 2026-12-05:** adapter giao task mới `embed-wine`/T013c (CONTEXT, PLAN, TASKS `embed-wine` đã duyệt) | T007 bị chặn |
| Q4 | Mục không thử được ở T013 xử lý sao? | Ghi giới hạn, không chặn hoàn tất feature | Cần thêm thời gian hoặc công cụ thử |
| Q5 | Câu cảnh báo log và cảnh báo dung lượng (T005, T010 hiển thị) do ai viết? Phạm vi `RunMessages` ở T002 chưa liệt kê, còn `embed-wine`/T003b chưa nêu đích danh. | `embed-wine`/T003b viết trong `RuntimeMessages` (câu thuộc `embed-wine` REQ-018); T005 chỉ trả loại cảnh báo, T010 lấy câu từ đó. Không thêm được thì `/add-execute` dừng và hỏi | Thêm câu vào T002 (`RunMessages`) |

---

## Current Handoff State

Chưa có Execution Record hoặc Action Record.

---

## Change Impact Record

- Changed intent, requirement, architecture, or task assumption: theo `.sdd/reviews/embed-wine-pending-changes.md` mục 8, 10. Điều kiện chờ: T002 thêm `embed-wine`/T003b; T004, T007, T008 đổi T009 thành T009a, T009b; T005 đổi T006a thành T013d; T007 chờ T013c (thay Q3); T012 đổi T016 thành T016a. T002 dùng lại câu D2a. T005 thêm kiểm `embed-wine` AC-40 và `@ears` tới `embed-wine` REQ-018. Ước lượng giờ không đổi.
- Feature Lock boundary affected: no change (AC-40 là hành vi `embed-wine` đã khóa, làm cùng phần theo dõi phiên).
- Material state-change classification: none.
- Downstream artifacts invalidated: review TASKS v1.0.0. Chưa có code, test, Execution Record. PLAN v0.1.0 còn ghi tên task `embed-wine` cũ (mục 2.1, 9); không sửa trong lượt này, TASKS này thay các tham chiếu đó.
- Required trace, test, and sync actions: `/sdd-sync --feature=wine-run-exe`; `/sdd-trace` N/A (chưa có code).
- Review follow-up: Human trả lời Q5, review TASKS v1.1.0.

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/features/wine-run-exe/TASKS.md` v1.1.0 DRAFT: 13 task, 45,5 giờ; chỉ sửa điều kiện chờ và việc kiểm `embed-wine` AC-40
- Recommendation: Trả lời Q5, duyệt TASKS. Duyệt TASKS chưa cấp quyền thực thi.
- Evidence: `embed-wine` TASKS v1.1.0 APPROVED, PLAN v1.1.0 APPROVED, SPEC v1.2.2 APPROVED & LOCKED; `.sdd/reviews/embed-wine-pending-changes.md` mục 7, 8, 10.
- Risks and assumptions: Assumption Q5. T005 giữ ước lượng 3,5 giờ dù thêm kiểm AC-40 (đoán). T005 gắn `@ears` sang feature khác nên cần trace cả hai feature. Chưa có `Package.swift` nên chưa chạy lệnh nào.
- Alternatives considered: Tách task mới cho AC-40 (không chọn: cùng file `SessionMonitor`, danh sách theo dõi giao cho T005).
- Required human decision: Q5; Approve hoặc REVISE TASKS v1.1.0.

## Human Final Review

- Status: APPROVED
- Decision: Duyet TASKS wine-run-exe v1.1.0: cap nhat dieu kien cho embed-wine va them kiem embed-wine AC-40 o T005; Q5 theo de xuat
- Reviewer: nang
- Reviewed at: 2026-12-05T09:14:36+07:00
- Follow-up: Chay sdd-sync, roi commit tai lieu

Lần duyệt trước (v1.0.0): APPROVED, nang, 2026-12-04T23:38:38+07:00, "Duyet 13 task wine-run-exe, dong y Q1-Q4 theo de xuat. Muc ghi gioi han o Q4 phai xem lai truoc phat hanh"; hết hiệu lực do cập nhật v1.1.0.
