# RFC-001 — Swift Native Desktop Stack

- Status: APPROVED
- Type: BREAKING (Layer 2 + Layer 3)
- Constitution version target: 1.1.0 → 2.0.0
- Author: Agent (proposal only)
- Required approver: Tech Lead / Architecture Board
- Created from decision: Human chọn phương án C (Swift + SwiftUI) cho WinNest

---

## Thay đổi trong bản sửa này (rev 2)

1. R1: tham chiếu bước rà skill sửa từ "bước 3–4" thành đúng **bước 6** (và bước 7 cho CI) của Migration Plan.
2. R1: thay khẳng định "toàn bộ skill" bằng danh sách file cụ thể đã kiểm chứng bằng grep (xem R1).
3. Thêm rủi ro **R6**: nhóm 4 người học Swift, cần máy Mac và Xcode cho từng người. Mức độ và cách giảm thiểu để Human quyết (câu hỏi mở trong §7).
4. §2 thêm **2.5**: cập nhật mục 4 của AI Agent Self-Check Protocol cho khớp `ARCH-01` mới.
5. Migration Plan bước 4: dùng đúng tên mục đang có trong `CLAUDE.md` (`Kiến trúc và cấu trúc` → `Clean Architecture / Hexagonal Architecture`, `Cấu trúc chính`, `Nguồn chuẩn`; `Nguyên tắc cốt lõi`), thay cho ghi chú `§2.1` sai.
6. §5: thêm gate đóng các điểm chưa kiểm chứng — V1 và V4 trước `PLAN.md` của `embed-wine`, V2 trước khi phát hành, V3 ngoài phạm vi.

---

## 1. Motivation

`CONSTITUTION.md` hiện mô tả một hệ thống server-side: `ARCH-01` giả định có
persistence adapter và ghi cứng đường dẫn `src/interface/`; `ENG-01` ghi cứng
JSDoc. WinNest là ứng dụng desktop macOS: nhúng Wine, quản lý process, sinh
`.app` bundle, ký binary. Không có HTTP transport, không có database, và ngôn ngữ
triển khai được chọn là Swift.

Ba vấn đề cụ thể khiến Constitution hiện tại không còn đúng:

1. **Sai ngôn ngữ.** `ENG-01` yêu cầu JSDoc — không tồn tại trong Swift.
2. **Sai cấu trúc đường dẫn.** `ARCH-01` viết `src/interface/`, trong khi layout
   Swift dùng SPM target, không có thư mục `src/`.
3. **Sai mô hình adapter.** `ARCH-01` giả định persistence và transport; WinNest
   chỉ có boundary giữa UI/IPC và usecase, cùng các adapter hệ điều hành.

`.sdd/architecture-profile.md` hiện `Status: DRAFT` với `Human Final Review`
`PENDING`. Do đó đây là lần chốt binding đầu tiên, không phải phá một quyết định
đã được phê duyệt trước đó.

---

## 2. Proposed Change

### 2.1 `ARCH-01` — viết lại language-neutral, bỏ path cứng

**Văn bản hiện tại:**

> - **Rule**: Interface gọi usecase; usecase phụ thuộc domain và port; infra triển khai port; domain không phụ thuộc adapter hoặc third-party package.
> - **Forbidden**: `src/interface/` truy cập DB/repository/ORM trực tiếp.
> - **Rule**: HTTP/event adapter, persistence, cache, external client và validation implementation chỉ nằm ở layer được Architecture Profile + Plan đã `APPROVED` chỉ định.

**Văn bản đề xuất:**

> - **Rule**: Interface gọi usecase; usecase phụ thuộc domain và port; infra triển khai port; domain không phụ thuộc adapter hoặc third-party package.
> - **Rule**: Mỗi layer là một module biên dịch độc lập theo ngôn ngữ đã bind trong Architecture Profile. Domain không import module của Interface, Infrastructure hoặc Shared adapter.
> - **Forbidden**: Layer Interface truy cập trực tiếp persistence, repository, ORM, filesystem, process hoặc external client. Mọi truy cập đó đi qua port do Usecase khai báo và Infrastructure triển khai.
> - **Rule**: Transport, persistence, cache, process, filesystem, external client và validation implementation chỉ nằm ở layer được Architecture Profile + Plan đã `APPROVED` chỉ định. Feature không cần transport hoặc persistence thì không tạo adapter giả để đủ layer.
> - **Rule**: Với ngôn ngữ biên dịch thành module độc lập (ví dụ Swift Package Manager), mọi dependency giữa layer phải khai báo tường minh trong manifest và không được vi phạm chiều phụ thuộc ở rule đầu tiên.

### 2.2 `ENG-01` — `@ears` dùng doc comment native của ngôn ngữ

**Văn bản hiện tại:** yêu cầu JSDoc trong `src/usecase/`.

**Văn bản đề xuất:**

> - **Rule**: Function, method hoặc kiểu thực thi business rule phải mang traceability tag tới requirement từ Spec, dùng doc comment chuẩn của ngôn ngữ đã bind:
>
>   ```swift
>   /// @ears .sdd/features/{slug}/SPEC.md#REQ-XXX
>   func launchProgram(...) async throws
>   ```
>
>   ```typescript
>   /**
>    * @ears .sdd/features/{slug}/SPEC.md#REQ-XXX
>    */
>   launchProgram(...)
>   ```
>
> - **Rule**: Vị trí đặt business rule do Architecture Profile chỉ định layer Usecase; tên thư mục cụ thể không phải phần của rule này.
> - **Rule**: Khi lint/CI chọn được checker cho tag này, checker là evidence bắt buộc; khi chưa chọn được, review người là evidence và phải ghi rõ trong Action Record.

### 2.3 Mục 4 của AI Agent Self-Check Protocol — khớp `ARCH-01` mới

Mục 4 hiện tại của Self-Check Protocol:

> 4. [ ] Dependency direction khớp `ARCH-01`; interface không truy cập DB trực tiếp.

Mục 4 đề xuất, khớp `ARCH-01` mới ở §2.1 (bỏ "DB" vì là adapter cụ thể, mở rộng
đúng tập forbidden mới):

> 4. [ ] Dependency direction khớp `ARCH-01`: layer Interface không truy cập trực
>       tiếp persistence, repository, ORM, filesystem, process hoặc external
>       client; domain không import module của Interface, Infrastructure hoặc
>       Shared adapter; mọi truy cập đó đi qua port do Usecase khai báo.

### 2.4 Không đổi

`SEC-01`, `SEC-02`, `DATA-01`, `ARCH-02`, `ENG-02`, `ENG-03` giữ nguyên. Lý do:
các rule này language-neutral hoặc đã có nhánh "khác HTTP". Việc WinNest có
persistence cục bộ (bottle, prefix) rơi vào `DATA-01` hiện hành, không cần sửa.

### 2.5 Version bump

`1.1.0` → `2.0.0`. Major vì thay đổi ngôn ngữ và cấu trúc layer là breaking với
mọi artifact đã sinh theo binding TypeScript.

---

## 3. Risk Assessment

| ID | Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- | :--- |
| R1 | Skill trong `.claude/skills/` có giả định TypeScript hoặc `src/`. Kiểm chứng bằng grep ngày 2026-12-03 cho ra các file sau, **theo mức độ cụ thể**: (a) giả định cấu trúc lẫn lẫn trong thân rule — `sdd-layer-edit/SKILL.md` (dòng 35–37: `src/domain/`, `src/usecase/`, `src/interface/`, "thuần TypeScript"), `sdd-trace/SKILL.md` (dòng 32, 37–39: path `src/usecase/*.ts`), `sdd-audit/SKILL.md` (dòng 29: `src/usecase/`), `_shared/architecture-profile-protocol.md` (dòng 13: core-only baseline "TypeScript + Node.js"); (b) seed mặc định — `sdd-init/SKILL.md` (dòng 27: "seed TypeScript + Node.js"); (c) chỉ trong ví dụ minh họa, không phải rule — `sql-performance-tuner/SKILL.md` (dòng 9, 64), `api-security-auditor/SKILL.md` (dòng 71), `error-handler-pattern/SKILL.md` (dòng 36). Ngoài ra 5 file (`sdd-review`, `sdd-adopt`, `sdd-update`, `git-validate`, `git-commit`) chỉ có 1 lượt trùng từ khóa mức thấp (`node`, `package.json`) — cần rà tay khi đến bước 6, chưa kết luận được. **Kết luận: không phải "toàn bộ" skill; nhóm (a) là bắt buộc sửa, nhóm (b) cần đổi seed, nhóm (c) chỉ đổi ví dụ.** | Cao (nhóm a) / Trung bình (nhóm b, c) | Migration Plan **bước 6** (rà và sửa skill) và **bước 7** (CI); sửa theo nhóm ưu tiên trên. |
| R2 | Template này được dùng lại làm starter cho dự án khác. Đổi sang Swift làm template mất tính tổng quát. | Trung bình | Ghi rõ trong `CLAUDE.md` và `.sdd/architecture-profile.md` rằng binding là Swift-native, không phải baseline trung tính. |
| R3 | Mất khả năng chạy CI trên Linux. | Trung bình | `.github/` workflow phải chuyển sang `macos-latest` runner; chấp nhận chi phí runner cao hơn. |
| R4 | `@ears` không còn được kiểm tra tự động nếu chưa có checker. | Trung bình | Rule mới bắt buộc ghi evidence review người khi chưa có checker; không được im lặng bỏ qua. |
| R5 | Chuyển ngôn ngữ khi chưa có dòng code nào nghĩa là rủi ro migration kỹ thuật bằng 0, nhưng rủi ro governance là thật. | Thấp | RFC này chính là bản ghi quyết định. |
| R6 | Cả 4 người trong nhóm đều phải học Swift từ đầu, trong khi hạn dự án chỉ dưới 1 tháng. Nếu người nào học chậm thì phần việc của người đó chậm theo, kéo cả lộ trình. | Thấp (Human xác nhận 2026-12-04) | 1 người đi trước, dựng khung xong rồi hướng dẫn lại 3 người còn lại (quyết định Human). Người đi trước chịu trách nhiệm phần khó nhất: cấu trúc project, build, lint, codesign. 3 người còn lại chỉ làm trên khung đã chạy, không phải tự tìm hiểu từ số 0. Nên ghi lại các bước người đi trước đã làm thành tài liệu nội bộ để 3 người đọc theo. |
| R7 | **Chỉ có đúng 1 máy Mac chạy được Xcode trong nhóm** để build và test, trong khi hạn dưới 1 tháng. Máy này là điểm nghẽn duy nhất: build, test UI, ký code, kiểm chứng Wine (V1/V4) đều phải chờ máy này. Máy hỏng hoặc người giữ máy bận là cả dự án đứng. | **Cao** (Human xác nhận: 1/4 người có Mac) | (1) **Dùng CI macOS** (GitHub Actions runner `macos-latest`) làm nơi build và chạy test tự động cho mọi commit — máy Mac local chỉ giữ những việc bắt buộc phải làm trên máy thật: chạy Wine, codesign/notarytool, test UI cuối. Nhờ vậy 3 người không có Mac vẫn push code và xem kết quả build/test trên CI. (2) **Làm theo thứ tự ưu tiên: A1, A2, A3, A4, A7, A8 trước; A5 và A6 làm sau** (quyết định Human) — phần gấp và phần nền được làm trước, 1 tháng không bị dồn hết vào khối lượng. (3) Lên lịch dùng máy Mac duy nhất (ai dùng, lúc nào, làm gì) và đẩy mọi việc có thể lên CI để giảm thời gian chờ máy. |

### Thay đổi trong rev 3 (2026-12-04)

- Điền R6 theo câu trả lời Human: mức Thấp, hạn dưới 1 tháng, chiến lược 1 người đi trước.
- Thêm rủi ro riêng **R7**: chỉ 1 máy Mac để build/test với hạn dưới 1 tháng, mức Cao.
- Đề xuất giảm thiểu R7: CI macOS, thứ tự ưu tiên A1–A4/A7/A8 trước, A5/A6 làm sau, lịch dùng máy.
- §7 đổi từ "câu hỏi mở" thành "câu trả lời đã ghi nhận".
- Recommendation bỏ yêu cầu trả lời Q1–Q3 (đã có).

**Không có migration dữ liệu.** Repository chưa có source, chưa có `package.json`,
chưa có feature artifact nào. Đây là điều kiện thuận lợi nhất để đổi binding.

---

## 4. Migration Plan

| Bước | Hành động | Artifact | Gate |
| :--- | :--- | :--- | :--- |
| 1 | Approve RFC này. | `.sdd/rfcs/RFC-001-swift-native-desktop-stack.md` | Tech Lead `APPROVED` |
| 2 | Đồng bộ `ARCH-01`, `ENG-01` và mục 4 của AI Agent Self-Check Protocol, bump `2.0.0`, ghi changelog. | `CONSTITUTION.md` | `/sdd-rfc --approve=RFC-001` |
| 3 | Bind stack Swift và exact command. | `.sdd/architecture-profile.md` | `/sdd-review` → `APPROVED` |
| 4 | Cập nhật các mục đang có trong `CLAUDE.md`: `Kiến trúc và cấu trúc` → `Clean Architecture / Hexagonal Architecture` (sơ đồ `src/` thành SPM targets), `Cấu trúc chính` (cây thư mục), `Nguồn chuẩn` (bổ sung tham chiếu binding Swift), `Nguyên tắc cốt lõi` (nêu `@ears` dùng `///` doc comment). Với `AGENTS.md`: mục `2. Scope & Boundaries` → `2.1 Path được phép` đổi path `src/` thành `Sources/`, `Tests/`; `docs/team-workflow.md` rà các chỗ nhắc `src/`. | `CLAUDE.md`, `AGENTS.md`, `docs/team-workflow.md` | Peer review theo `AGENTS.md` §8 |
| 5 | Tạo layout Swift (SPM targets + app target + `Tests/`). | `Package.swift`, `project.yml`, `Sources/`, `Tests/` | Plan/Tasks approved |
| 6 | Rà và sửa skill theo nhóm ưu tiên ghi ở R1: nhóm (a) `sdd-layer-edit`, `sdd-trace`, `sdd-audit`, `_shared/architecture-profile-protocol`; nhóm (b) `sdd-init`; nhóm (c) `sql-performance-tuner`, `api-security-auditor`, `error-handler-pattern`; rà tay 5 file còn lại. | `.claude/skills/` | Human approval từng skill được sửa |
| 7 | Chuyển `.github/` workflow sang `macos-latest`. | `.github/workflows/` | Human approval |

Bước 5–7 không thuộc phạm vi RFC này; chúng chỉ được liệt kê để chứng minh chi
phí thật của quyết định.

---

## 5. Điểm chưa kiểm chứng và gate đóng

Bốn điểm dưới đây ảnh hưởng trực tiếp đến thiết kế. Chúng **chưa được kiểm
chứng trong môi trường hiện tại** và không được dùng làm giả định khi viết code.

| ID | Nội dung | Trạng thái | Gate bắt buộc đóng | Cách kiểm chứng |
| :--- | :--- | :--- | :--- | :--- |
| V1 | Wine 11 dùng một binary `wine`, không còn `wine64` | UNVERIFIED | **Trước khi `embed-wine/PLAN.md` được duyệt** | Giải nén bản Gcenx sẽ dùng: `tar -tf <archive> \| grep -E '/bin/(wine\|wine64)$'`, rồi `<wineRoot>/bin/wine --version` và `file <wineRoot>/bin/wine`. Máy hiện tại không có Wine cài đặt nên chưa kiểm chứng được. |
| V4 | Bố cục thư mục chuẩn của bản Gcenx (vị trí `bin/`, `lib/`, `share/`) | UNVERIFIED | **Trước khi `embed-wine/PLAN.md` được duyệt** | Liệt kê nội dung archive trước khi thiết kế đường dẫn runtime. |
| V2 | Khả năng notarize bundle phát hành ngoài App Store với pipeline ký của dự án | UNVERIFIED | **Trước khi phát hành** (sau khi có app build được) | Chạy thử `codesign --verify --deep --strict` và `xcrun notarytool submit` trên một wrapper tối thiểu với Developer ID thật. |
| V3 | Giấy phép Apple Game Porting Toolkit / D3DMetal có cấm redistribute | UNVERIFIED | **Ngoài phạm vi** — Human đã quyết định chưa dùng D3DMetal/GPTK | Nếu sau này làm D3DMetal: đọc văn bản license trong DMG của Apple trước khi đưa vào bất kỳ artifact nào. Giữ lại mục này để không lặp lại khẳng định thiếu nguồn. |

Gate tổng quát: `PLAN.md` của `embed-wine` không được duyệt khi V1 hoặc V4 còn
`UNVERIFIED`; phát hành không được thực hiện khi V2 còn `UNVERIFIED`.

---

## 6. Alternatives considered

- **A. Electron + TypeScript** — giữ nguyên governance, không cần RFC. Loại vì
  Human chọn native.
- **B. Tauri 2 (Rust + TypeScript)** — bundle nhỏ nhưng hai toolchain và không
  có E2E chính thức trên macOS. Loại vì chi phí governance cao mà lợi ích chính
  (dung lượng) không đổi do Wine mới là phần chiếm chỗ.
- **C. Swift + SwiftUI** — được chọn. Cần RFC này.

---

## 7. Câu trả lời đã ghi nhận (R6/R7)

- **Q1 → Mức R6:** Thấp. Hạn dự án dưới 1 tháng (Human xác nhận 2026-12-04).
- **Q2 → Máy Mac:** 1 trong 4 người có Mac chạy được Xcode → phát sinh R7 mức Cao.
- **Q3 → Onboarding:** 1 người đi trước dựng khung, hướng dẫn lại 3 người còn lại.
- **Thứ tự ưu tiên:** A1, A2, A3, A4, A7, A8 trước; A5 và A6 làm sau (Human xác nhận 2026-12-04).

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `CONSTITUTION.md` Layer 2 `ARCH-01`, Layer 3 `ENG-01`, mục 4 của AI Agent Self-Check Protocol; version `1.1.0` → `2.0.0`
- Recommendation: Approve the rule rewrites in §2.1, §2.2 và §2.3, then proceed
  to bind the Swift stack in `.sdd/architecture-profile.md`. R6 và R7 đã có đủ
  mức độ và cách giảm thiểu (R6: Thấp, 1 người đi trước; R7: Cao, CI macOS +
  thứ tự A1–A4/A7/A8 trước, A5/A6 làm sau). Do not touch any other Constitution
  rule.
- Evidence: `CONSTITUTION.md` v1.1.0 (ARCH-01, ENG-01, Self-Check mục 4 chứa
  TypeScript và `src/` specific wording; Self-Check mục 4 hiện chỉ nhắc "DB");
  `.sdd/architecture-profile.md` header `Status: DRAFT` với `Human Final
  Review: PENDING`; repository không có `package.json`, source file, hay feature
  artifact (chỉ `.gitkeep`); grep `.claude/skills/` ngày 2026-12-03 cho danh sách
  file ở R1.
- Risks and assumptions: Migration cost is governance, not code — steps 5–7 in
  §4 là công việc thật. R6 chưa có mức và giảm thiểu vì thiếu input từ Human.
  Assumes the Human accepts losing generic TypeScript baseline for this
  repository.
- Alternatives considered: A (Electron + TypeScript, no RFC), B (Tauri 2, two
  toolchains, no official macOS E2E). Both rejected per Human decision for C.
- Required human decision: Tech Lead / Architecture Board (1) trả lời Q1–Q3 ở
  §7, (2) ghi `APPROVED` hoặc `REVISE` trên RFC rev 2 này.

## Human Final Review

- Status: APPROVED
- Decision: Approve RFC-001 — Swift Native Desktop Stack. Đồng bộ ARCH-01, ENG-01 và mục 4 Self-Check Protocol vào CONSTITUTION.md v2.0.0.
- Reviewer: Tech Lead (Human, lệnh `/sdd-rfc --approve=RFC-001`)
- Reviewed at: 2026-12-04
- Follow-up: Cập nhật `.sdd/architecture-profile.md` → binding Swift; thực hiện Migration Plan bước 4–7 theo RFC.
