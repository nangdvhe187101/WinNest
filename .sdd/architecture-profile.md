# Architecture Profile
# Version: 2.0.0
# Status: APPROVED
# Mục đích: Nguồn sự thật tech stack và kiến trúc canonical cho artifact do SDD/ADD sinh ra.

---

## 1. Thứ tự chọn binding

Skill resolve quyết định công nghệ theo thứ tự:

1. Profile này khi `Status: APPROVED`.
2. Repository evidence rõ ràng: manifest, lockfile, runtime config, source layout.
3. Input explicit của command, ví dụ `/sdd-init --stack="..."`.
4. Core-only starter baseline.

Mâu thuẫn giữa các nguồn là **blocking configuration gap**. Skill phải lưu AI recommendation và yêu cầu Human reviewer có thẩm quyền quyết định; không được chọn một bên hoặc sinh artifact adapter-specific.

> Binding của repository này là **Swift-native cho macOS** theo RFC-001, không phải baseline trung tính của template (RFC-001 R2). Các thư mục `src/` và `tests/` còn lại từ template là placeholder TypeScript cũ, không phải evidence cho binding.

---

## 2. Baseline đề xuất

| Mối quan tâm | Giá trị đề xuất | Status | Evidence |
| :--- | :--- | :--- | :--- |
| Ngôn ngữ | Swift 6 (language mode 6, `swift-tools-version: 6.0`) | PENDING | RFC-001 §6 phương án C APPROVED; toolchain máy dev: Apple Swift 6.3.1 |
| UI framework | SwiftUI | PENDING | RFC-001 §6 phương án C (Swift + SwiftUI) |
| Nền tảng | macOS, chip Apple (arm64). Mac Intel deferred theo SPEC `embed-wine` mục 8 | PENDING | SPEC `embed-wine` APPROVED & LOCKED; Human giữ deferred ngày 2026-12-04 |
| macOS deployment target | macOS 26.0 cho bản đầu; xem lại khi có máy macOS cũ hơn để thử (quyết định Human 2026-12-04) | PENDING | Lý do: `lib/libvulkan.1.4.350.dylib` trong bản Wine Gcenx 11.21 có minos 26.0 (các binary khác 10.13–10.15), và nhóm chỉ có một máy chạy macOS 26.3 để thử. Xem `.sdd/reviews/verify-embed-wine-2026-12-04.md` mục 5 |
| Kiến trúc | Clean Architecture / Hexagonal; mỗi layer là một SPM target | PENDING | `CONSTITUTION.md` v2.1.0 `ARCH-01` |
| Build system | Swift Package Manager cho các layer; app target `.app` sinh bằng XcodeGen từ `project.yml` | PENDING | RFC-001 §4 bước 5 (`Package.swift`, `project.yml`, `Sources/`, `Tests/`) |
| Third-party package | Không có | PENDING | Mọi nhu cầu hiện tại có trong framework của Apple; thêm package cần Human approval (`AGENTS.md` §3) |

### 2.1 Layout và chiều phụ thuộc đề xuất

```text
Package.swift
project.yml                     # XcodeGen: app target WinNest (.app), composition root
Sources/
├── WinNestDomain/              # Entity, Value Object; không import target nào
├── WinNestShared/              # Error type, logging facade, tiện ích thuần
├── WinNestUsecase/             # Business rule (@ears), port (protocol)
├── WinNestInterface/           # SwiftUI view, view model; chỉ gọi Usecase
├── WinNestInfrastructure/      # Triển khai port: mạng, filesystem, process, hash
└── WinNestApp/                 # Composition root: nối Infrastructure vào port của Usecase
Tests/
├── WinNestDomainTests/
├── WinNestUsecaseTests/
└── WinNestInfrastructureTests/
```

| Target | Được phụ thuộc vào |
| :--- | :--- |
| `WinNestDomain` | không target nào |
| `WinNestShared` | không target nào |
| `WinNestUsecase` | `WinNestDomain`, `WinNestShared` |
| `WinNestInterface` | `WinNestUsecase`, `WinNestDomain`, `WinNestShared` |
| `WinNestInfrastructure` | `WinNestUsecase`, `WinNestDomain`, `WinNestShared` |
| `WinNestApp` | tất cả target trên |

Mọi dependency khai báo tường minh trong `Package.swift` theo `ARCH-01`. Business rule đặt trong `WinNestUsecase` và mang `/// @ears .sdd/features/{slug}/SPEC.md#REQ-XXX` theo `ENG-01`.

---

## 3. Technology binding

Không feature nào hiện tại cần HTTP server, database, ORM, cache hoặc message broker. Theo `ARCH-01`, không tạo adapter giả cho các mục này.

| Mối quan tâm | Giá trị đề xuất | Status | Evidence / Human Decision |
| :--- | :--- | :--- | :--- |
| Transport (server) | Không dùng | N/A | Ứng dụng desktop, không nhận request (RFC-001 §1) |
| HTTP client (tải Wine) | `URLSession` (Foundation) trong `WinNestInfrastructure` | PENDING | SPEC REQ-006 đến REQ-012, REQ-021 cần range request, ETag, Retry-After. Hành vi GitHub Releases chờ V5 |
| Chạy process (Wine) | `Process` (Foundation) trong `WinNestInfrastructure` | PENDING | SPEC REQ-017, REQ-018, REQ-020 |
| Hash SHA-256 | `CryptoKit` trong `WinNestInfrastructure` | PENDING | SPEC REQ-013, REQ-020, REQ-022 |
| Lưu trạng thái cục bộ | File JSON (`Codable`) trong Application Support, không dùng database. Ghi file an toàn: dữ liệu không được hỏng khi app thoát đột ngột giữa lúc ghi (ví dụ ghi file tạm rồi thay thế nguyên tử); cách làm cụ thể chốt ở PLAN | PENDING | Quyết định Human 2026-12-04; SPEC mục 5 (WineRuntimeRecord, DownloadSessionRecord); thuộc `DATA-01` |
| Database / ORM | Không dùng | N/A | Không có yêu cầu trong SPEC |
| Cache / message broker | Không dùng | N/A | Không có yêu cầu trong SPEC |
| Validation library | Không dùng; kiểm tra bằng code Swift trong Usecase | PENDING | Không có transport nhận input bên ngoài |
| Test framework | Swift Testing (`import Testing`), chạy bằng `swift test` | PENDING | Đã chạy thử trên máy dev, xem mục 3.1. XCTest vẫn dùng được nếu cần UI test |
| Lint / format | `swift format` đi kèm toolchain (swift-format 6.3.0), cấu hình mặc định | PENDING | Đã chạy thử, xem mục 3.1. Không cần cài thêm; SwiftLint chưa cài và không đề xuất |
| Sinh project app | XcodeGen | PENDING, UNVERIFIED | Human chọn XcodeGen ngày 2026-12-04; giữ UNVERIFIED tới khi cài và chạy thử. **Chưa cài trên máy dev**; Human tự cài trước T001 (RFC-002) |
| CI | GitHub Actions `macos-latest` | PENDING, UNVERIFIED | RFC-001 R3, R7. Workflow hiện tại vẫn là `ubuntu-latest` |
| Giải nén runtime | `/usr/bin/tar` của macOS qua `Process` trong `WinNestInfrastructure`; chỉ giải nén file đã khớp SHA-256, vào thư mục staging tạm | PENDING | Quyết định Human 2026-12-04 (PLAN `embed-wine` Q2); SPEC REQ-022. Công cụ có sẵn trong macOS, không phải package bên thứ ba. Chưa chạy trên `.tar.xz` của Wine trong repository; test giải nén sẽ là evidence |
| Cài Rosetta 2 | `/usr/sbin/softwareupdate --install-rosetta --agree-to-license` qua `Process`, chỉ sau khi người dùng được báo lệnh này chấp nhận giấy phép của Apple và bấm đồng ý | PENDING | Quyết định Human 2026-12-04 (PLAN `embed-wine` Q3); SPEC REQ-003. Máy dev đã có Rosetta nên **chưa chạy thật được**; nhánh tự cài chỉ kiểm bằng port giả |
| Ký và notarize | `codesign`, `xcrun notarytool` | UNVERIFIED | V2 của RFC-001, chỉ cần trước khi phát hành |
| Deployment / phân phối | Ngoài App Store, Developer ID | OPTIONAL | Chọn khi lập kế hoạch phát hành |

### 3.1 Lệnh xác minh

Các lệnh dưới đây chạy từ thư mục gốc repository. Khi Human duyệt profile, ba lệnh ghi dạng `- Command:` trở thành exact approved command; `scripts/self-heal.sh` chỉ nhận đúng dạng này. Lệnh chưa kiểm chứng ghi dạng khác để không bị dùng nhầm và vẫn `UNVERIFIED` sau khi profile được duyệt.

Repository chưa có manifest, nên evidence của ba lệnh lấy từ package thử. Lần chạy đầu trong repository dùng ngoại lệ khởi tạo của `CONSTITUTION.md` v2.1.0 `ENG-03` (RFC-002), chỉ trong task khởi tạo T001.

**Đã kiểm chứng trên máy dev** (macOS 26.3 arm64, Xcode 26.4.1, Apple Swift 6.3.1), ngày 2026-12-04, bằng một package thử ngoài repository có 2 target thư viện và 1 test target:

- Command: swift build
- Status: APPROVED
- Evidence: package thử build thành công ("Build complete!"). Repository chưa có `Package.swift`.

- Command: swift test
- Status: APPROVED
- Evidence: package thử chạy 1 test Swift Testing, kết quả passed. Repository chưa có test.

- Command: swift format lint --strict --recursive Sources Tests Package.swift
- Status: APPROVED
- Evidence: lệnh chạy được, báo lỗi định dạng có dòng cụ thể và trả exit code 1 khi vi phạm. Chưa chạy trên code thật.

**Chưa kiểm chứng được trên máy này:**

- Lệnh đề xuất (UNVERIFIED): `xcodegen generate` — XcodeGen chưa cài, repository chưa có `project.yml`. **Lệnh `UNVERIFIED` duy nhất được liệt kê đích danh cho ngoại lệ khởi tạo `ENG-03`:** chỉ được chạy trong T001, khi T001 cũng ghi đúng chuỗi lệnh này, và chỉ để thu evidence. Human tự cài XcodeGen trước T001.
- Lệnh đề xuất (UNVERIFIED): `xcodebuild -project WinNest.xcodeproj -scheme WinNest -configuration Debug -destination 'platform=macOS' build` — phụ thuộc project do XcodeGen sinh ra.
- Lệnh đề xuất (UNVERIFIED): các lệnh trên chạy trên GitHub Actions `macos-latest` — chưa biết phiên bản Xcode của runner có hỗ trợ Swift 6.3 không.
- Lệnh đề xuất (UNVERIFIED): `codesign --verify --deep --strict <app>` và `xcrun notarytool submit` — V2, cần Developer ID thật. Không thuộc ngoại lệ khởi tạo (ký, notarize bị loại trừ).

T001 (task khởi tạo) tạo khung dự án, chạy lại ba lệnh swift và `xcodegen generate` trong repository, rồi ghi kết quả thật (đạt hoặc lỗi: lệnh, exit code, tóm tắt output, môi trường) vào mục này. Sau đó profile trở về `PENDING HUMAN REVIEW`; chưa task nào khác được bắt đầu khi T001 chưa đạt và Human chưa duyệt lại profile.

---

## 4. Artifact generation gate

| Artifact / skill | Có thể dùng core-only baseline? | Điều kiện |
| :--- | :--- | :--- |
| `CONTEXT.md` / `/sdd-context` | Có | Reference profile, chỉ ghi unknown liên quan feature. |
| `SPEC.md` / `/sdd-spec` | Có | Requirement technology-neutral. |
| `PLAN.md` / `/sdd-plan` | Không | Cần profile `APPROVED`; với `embed-wine` thêm V1, V4, V5 và phân loại thư viện. |
| `TASKS.md` / `/sdd-tasks` | Không | Cần Plan approved và ba lệnh `swift build`, `swift test`, `swift format lint` đã chạy được trên package thử (mục 3.1). Task đầu tiên T001 là task khởi tạo theo ngoại lệ `ENG-03` (RFC-002): tạo khung dự án, chạy thử `xcodegen generate` (XcodeGen do Human cài), chạy lại các lệnh trong repository và cập nhật evidence. Mọi task khác `blockedBy` T001 và chỉ bắt đầu sau khi Human duyệt lại profile. |
| `/add-execute`, `/sdd-layer-edit` | Không | Cần binding đã chọn và verification command runnable. Riêng T001 chạy theo ngoại lệ khởi tạo `ENG-03`. |
| Technical skill adapter guidance | Không, nếu adapter-specific | Báo `CONFIGURATION GAP`; chỉ đưa ra architecture check framework-neutral. |

---

## 5. Quyết định bắt buộc khi bị block

```markdown
## AI Agent Recommendation
- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/architecture-profile.md` — <feature or requested task>
- Recommendation: Select <binding / command> before technical planning or execution.
- Evidence: <files checked and no/conflicting evidence found>
- Risks and assumptions: Generating framework-specific files or commands now would be speculative.
- Alternatives considered: <supported stack options relevant to the project>
- Required human decision: Approve exact technology binding(s) and verification command(s).

## Human Final Review
- Status: PENDING
- Decision:
- Reviewer:
- Reviewed at:
- Follow-up:
```

Dùng `/sdd-review --target=.sdd/architecture-profile.md ...` để ghi approval. Sau approval, cập nhật `PLAN.md` và `TASKS.md` bị ảnh hưởng; technical recommendation cũ mất hiệu lực.

---

## 6. Governance liên quan

- `CONSTITUTION.md` v2.1.0 là thẩm quyền cho hard security và architecture constraint (`ARCH-01`, `ENG-01` theo RFC-001; ngoại lệ khởi tạo `ENG-03` theo RFC-002).
- `CLAUDE.md` là bộ nhớ kiến trúc dành cho con người; phải phản ánh profile đã approved (RFC-001 §4 bước 4).
- `.sdd/constraints/` quản lý global, business và safety constraint. Constraint chỉ áp dụng adapter-specific khi Architecture Profile đã chọn binding tương ứng.
- `.sdd/mcp-config.yaml` kiểm soát quyền tool, không chọn công nghệ.

---

## AI Agent Recommendation
- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/architecture-profile.md` v2.0.0 — chuyển binding sang Swift + SwiftUI theo RFC-001 (Migration Plan bước 3); bổ sung ngày 2026-12-04 hai binding giải nén (`/usr/bin/tar`) và cài Rosetta (`softwareupdate`) theo PLAN `embed-wine` Q2, Q3. Lần duyệt trước (nang, 2026-12-04T04:00:30+07:00) mất hiệu lực vì profile đổi.
- Recommendation: Duyệt binding Swift 6 + SwiftUI, layout SPM 6 target ở mục 2.1, các framework Apple ở mục 3, lưu trạng thái bằng file JSON ghi an toàn và ba lệnh `swift build`, `swift test`, `swift format lint --strict --recursive Sources Tests Package.swift`. macOS deployment target 26.0 cho bản đầu. Chấp nhận rằng XcodeGen, `xcodebuild`, CI macOS và ký/notarize còn UNVERIFIED. TASKS lập được khi ba lệnh chạy trên package thử; T001 là task khởi tạo theo ngoại lệ `ENG-03` (RFC-002).
- Evidence: RFC-001 APPROVED (phương án C, Migration Plan bước 3 và 5, R3, R7, V2); `CONSTITUTION.md` v2.1.0 `ARCH-01`, `ENG-01`, ngoại lệ khởi tạo `ENG-03` (RFC-002 APPROVED); SPEC `embed-wine` v1.0.0 APPROVED & LOCKED (REQ-001, REQ-006 đến REQ-022, mục 5); máy dev macOS 26.3 arm64, Xcode 26.4.1, Swift 6.3.1; package thử ngoài repository chạy được `swift build`, `swift test` và `swift format lint`; `xcodegen` và `swiftlint` không có trên máy; `.github/workflows/sdd-gate.yml` dùng `ubuntu-latest`.
- Risks and assumptions: Ba lệnh mới chỉ kiểm chứng trên package thử, chưa chạy trên code thật. Chỉ có 1 máy Mac (RFC-001 R7), nên CI macOS chưa kiểm chứng là rủi ro cao. Tên target là đề xuất. `.gitignore` chưa có `.build/` và `*.xcodeproj` (nếu project được sinh ra, không commit).
- Alternatives considered: SwiftLint thay `swift format` (phải cài thêm, chưa có trên máy); XCTest thay Swift Testing (cũ hơn, vẫn dùng cho UI test được); commit `.xcodeproj` thay XcodeGen (không cần cài thêm nhưng dễ xung đột merge khi 4 người cùng sửa); SwiftData thay file JSON (thêm phụ thuộc framework và schema migration cho dữ liệu nhỏ).
- Required human decision: Duyệt lại profile, gồm hai binding mới ở mục 3 (giải nén, cài Rosetta). Human đã quyết ngày 2026-12-04: đồng ý Swift 6 + SwiftUI, layout và ba lệnh; deployment target 26.0 cho bản đầu vì `libvulkan` của bản Wine ghim yêu cầu macOS 26.0 và nhóm chỉ có máy macOS 26.3, xem lại khi có máy cũ hơn; lưu trạng thái bằng file JSON (`Codable`) ghi an toàn trong Application Support; dùng XcodeGen, giữ UNVERIFIED tới khi cài và chạy thử; Mac Intel deferred.

## Human Final Review
- Status: APPROVED
- Decision: Duyet them binding /usr/bin/tar va softwareupdate --install-rosetta co dong y cua nguoi dung; ba lenh swift tro lai APPROVED nhu lan duyet truoc
- Reviewer: nang
- Reviewed at: 2026-12-04T04:10:57+07:00
- Follow-up: Duyet PLAN embed-wine
