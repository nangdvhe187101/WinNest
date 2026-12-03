# PROJECT CONSTITUTION — WinNest

# Version: 2.1.0 (LOCKED)
# Status: APPROVED — Requires RFC Process to Modify
# Owner: Tech Lead & Architecture Board (@arch-board)

---

## LAYER 1: HARD RULES

Các quy tắc bảo mật, toàn vẹn dữ liệu và quyền quyết định tối thiểu. Vi phạm phải block delivery hoặc execution liên quan.

### SEC-01: Zero Hardcoded Secrets & PII Exposure

- **Rule**: System SHALL NOT lưu credentials, API key, private key, connection string chứa password hoặc PII dưới dạng plaintext trong source code, configuration, artifact hay log.
- **Rule**: PII trong log/error response phải được mask; không trả stack trace, provider detail hoặc secret cho client/caller không được phép.
- **Enforcement**: Chạy security scan, secret scan hoặc review command đã được Architecture Profile/CI chọn; không tự suy đoán tool hoặc command.

### SEC-02: Access Control by Feature Policy

- **Rule**: Feature có action thay đổi state hoặc truy cập dữ liệu nhạy cảm SHALL xác định identity, authorization ownership và behavior unauthorized trong `SPEC.md`.
- **Rule**: Mechanism xác thực, token/session, role/scope policy, middleware và HTTP/event mapping chỉ dùng khi binding tương ứng trong Architecture Profile đã `APPROVED`.
- **Rule**: Interface adapter chỉ chuyển identity/context đã xác thực vào usecase; business authorization nằm trong usecase hoặc policy boundary đã được Spec xác định.

### DATA-01: Core Business Data Protection

- **Rule**: Feature thay đổi hoặc xóa core business data SHALL xác định retention, recovery, authorization và audit behavior trong `SPEC.md`.
- **Rule**: Soft-delete policy, field representation, query default, hard-delete exception, migration và cascade behavior chỉ dùng khi persistence binding đã `APPROVED` và safety review cho phép.
- **Rule**: Không dùng destructive DB operation trái `.sdd/constraints/safety.md`.

---

## LAYER 2: ARCHITECTURAL CONSTRAINTS

Cấu trúc hệ thống và ranh giới module. Mọi ngoại lệ cần RFC `APPROVED` bởi Tech Lead hoặc Architecture Board.

### ARCH-01: Clean Architecture Boundaries

- **Rule**: Interface gọi usecase; usecase phụ thuộc domain và port; infra triển khai port; domain không phụ thuộc adapter hoặc third-party package.
- **Rule**: Mỗi layer là một module biên dịch độc lập theo ngôn ngữ đã bind trong Architecture Profile. Domain không import module của Interface, Infrastructure hoặc Shared adapter.
- **Forbidden**: Layer Interface truy cập trực tiếp persistence, repository, ORM, filesystem, process hoặc external client. Mọi truy cập đó đi qua port do Usecase khai báo và Infrastructure triển khai.
- **Rule**: Transport, persistence, cache, process, filesystem, external client và validation implementation chỉ nằm ở layer được Architecture Profile + Plan đã `APPROVED` chỉ định. Feature không cần transport hoặc persistence thì không tạo adapter giả để đủ layer.
- **Rule**: Với ngôn ngữ biên dịch thành module độc lập (ví dụ Swift Package Manager), mọi dependency giữa layer phải khai báo tường minh trong manifest và không được vi phạm chiều phụ thuộc ở rule đầu tiên.

### ARCH-02: Async and Reliability by Specification

- **Rule**: Feature có latency, reliability, retry, ordering, idempotency hoặc delivery requirement SHALL mô tả behavior và acceptance criteria trong `SPEC.md`.
- **Rule**: Message broker, queue, scheduler, timeout, retry/backoff và persistence mechanism chỉ dùng khi Architecture Profile đã `APPROVED` binding/evidence tương ứng.
- **Rule**: Không tự áp threshold thời gian, broker hoặc implementation mechanism từ template.

---

## LAYER 3: ENGINEERING STANDARDS

Tiêu chuẩn code quality và bảo trì. Exception cần được nêu trong recommendation, có evidence và được reviewer có thẩm quyền chấp thuận.

### ENG-01: Spec-to-Code Traceability

- **Rule**: Function, method hoặc kiểu thực thi business rule phải mang traceability tag tới requirement từ Spec, dùng doc comment chuẩn của ngôn ngữ đã bind:

  ```swift
  /// @ears .sdd/features/{slug}/SPEC.md#REQ-XXX
  func launchProgram(...) async throws
  ```

  ```typescript
  /**
   * @ears .sdd/features/{slug}/SPEC.md#REQ-XXX
   */
  launchProgram(...)
  ```

- **Rule**: Vị trí đặt business rule do Architecture Profile chỉ định layer Usecase; tên thư mục cụ thể không phải phần của rule này.
- **Rule**: Khi lint/CI chọn được checker cho tag này, checker là evidence bắt buộc; khi chưa chọn được, review người là evidence và phải ghi rõ trong Action Record.

### ENG-02: Safe Error Contract

- **Rule**: Typed error không được leak stack trace, secret, PII hoặc provider/driver detail qua application boundary.
- **Rule**: Khi feature dùng HTTP binding đã `APPROVED`, interface adapter map lỗi theo schema `{ error_code, message, request_id, timestamp }`; `details` phải được sanitize.
- **Rule**: Với event/CLI/khác HTTP, error contract và mapping phải do `SPEC.md` cùng approved transport binding xác định.

### ENG-03: Evidence-Based Verification

- **Rule**: Chỉ chạy test, lint, typecheck, build, security scan hoặc migration command vừa có `APPROVED` binding vừa có repository/CI evidence trong Architecture Profile.
- **Rule (ngoại lệ khởi tạo)**: Khi repository chưa có manifest của ngôn ngữ đã bind trong Architecture Profile, đúng một task khởi tạo — task tạo manifest đầu tiên của repository, đã được Human duyệt trong `TASKS.md` — được phép:
  1. chạy lệnh đã có binding `APPROVED` mà evidence trong Architecture Profile lấy từ package thử ngoài repository;
  2. chạy lệnh đang `UNVERIFIED` chỉ khi lệnh đó được liệt kê đích danh (đúng chuỗi lệnh) cả trong Architecture Profile lẫn trong task đã duyệt, và chỉ để thu evidence.

  Ngoại lệ không áp dụng cho lệnh ký, notarize, deploy, publish và migration. CI vẫn theo rule đầu tiên. Ngoại lệ không cho Agent cài công cụ hay package; việc cài đặt theo `AGENTS.md` mục 3.

  Kết quả thật của từng lệnh (đạt hoặc lỗi: lệnh, exit code, tóm tắt output, môi trường) phải ghi vào Architecture Profile. Profile trở về `PENDING HUMAN REVIEW`, và không task nào khác được bắt đầu cho tới khi Human duyệt lại profile. Ngoại lệ hết hiệu lực khi repository đã có manifest và chỉ dùng một lần cho mỗi repository.
- **Rule**: Không thay bằng `npm`, `pnpm`, `yarn`, framework command hoặc test filter suy đoán.
- **Rule**: `N/A` chỉ hợp lệ khi check không áp dụng, ví dụ core-only template chưa có executable behavior/command; phải ghi lý do.

---

## RFC PROCESS

Sau khi template được phát hành, muốn sửa Layer 1 hoặc Layer 2 trong `CONSTITUTION.md`:

1. Tạo `.sdd/rfcs/RFC-XXX-<title>.md` bằng `/sdd-rfc`.
2. Ghi `Motivation`, `Proposed Change`, `Risk Assessment`, `Migration Plan`, AI recommendation và Human Final Review.
3. Tech Lead/Human Director ghi `APPROVED` qua quy trình RFC, rồi dùng `/sdd-rfc --approve=<rfc-number>` để đồng bộ Constitution và bump version.

Agent không tự sửa Constitution, suy approval từ hội thoại hoặc bypass RFC. Ngoại lệ cho lần phát hành template này đã được Human Director cho phép explicit; ngoại lệ đó không tạo quyền mặc định cho thay đổi sau này.

---

## AI AGENT SELF-CHECK PROTOCOL

Trước khi báo hoàn thành task, Agent phải kiểm tra:

1. [ ] Không có plaintext secret/key hoặc PII leak (`SEC-01`).
2. [ ] Feature cần access control đã có identity, authorization ownership và unauthorized behavior trong Spec (`SEC-02`).
3. [ ] Persistence/data change có retention, recovery, deletion policy và safety review phù hợp (`DATA-01`).
4. [ ] Dependency direction khớp `ARCH-01`: layer Interface không truy cập trực tiếp persistence, repository, ORM, filesystem, process hoặc external client; domain không import module của Interface, Infrastructure hoặc Shared adapter; mọi truy cập đó đi qua port do Usecase khai báo.
5. [ ] Async/reliability behavior khớp Spec và chỉ dùng broker/queue đã approved (`ARCH-02`).
6. [ ] Business method có `@ears .sdd/features/{slug}/SPEC.md#REQ-XXX` (`ENG-01`).
7. [ ] Error boundary không leak sensitive detail; HTTP mapping, nếu có, khớp `ENG-02`.
8. [ ] Architecture Profile, Shadow Plan và Human Final Review đã `APPROVED` trước technical execution.
9. [ ] Đã chạy exact approved verification command, hoặc lệnh thuộc ngoại lệ khởi tạo của `ENG-03` với kết quả đã ghi vào Architecture Profile, hoặc ghi `N/A` với lý do hợp lệ (`ENG-03`).

---

## Changelog

### v2.1.0 (2026-12-04)

- `ENG-03`: thêm ngoại lệ khởi tạo hẹp — chỉ task tạo manifest đầu tiên khi repository chưa có manifest, dùng một lần; được chạy lệnh `APPROVED` có evidence từ package thử và lệnh `UNVERIFIED` liệt kê đích danh để thu evidence; không gồm ký, notarize, deploy, publish, migration; kết quả ghi vào Architecture Profile và Human duyệt lại trước task khác. Approved theo RFC-002.
- Mục 9 AI Agent Self-Check Protocol: nhắc tới ngoại lệ khởi tạo của `ENG-03`. Approved theo RFC-002.

### v2.0.0 (2026-12-04)

- BREAKING: `ARCH-01` — bỏ path cứng `src/interface/` và giả định persistence/transport. Thay bằng rule language-neutral: module biên dịch độc lập, forbidden mở rộng (filesystem, process, external client), không tạo adapter giả khi feature không cần, khai báo tường minh dependency trong manifest SPM. Approved theo RFC-001.
- BREAKING: `ENG-01` — bỏ JSDoc và `src/usecase/`. Thay bằng doc comment native của ngôn ngữ đã bind (`///` cho Swift, JSDoc cho TypeScript); vị trí layer do Architecture Profile xác định; checker tự động là evidence bắt buộc khi có, review người khi chưa có. Approved theo RFC-001.
- Mục 4 AI Agent Self-Check Protocol: mở rộng từ "interface không truy cập DB trực tiếp" thành đúng tập forbidden của `ARCH-01` mới (persistence, repository, ORM, filesystem, process, external client; domain không import Interface/Infra/Shared). Approved theo RFC-001.
- Tiêu đề đổi từ "Starter Template" thành "WinNest" để phản ánh binding đã chốt.

### v1.1.0 (2026-08-24)

- Chuyển Constitution của starter template sang profile-aware governance.
- Loại bỏ hardcode JWT/OAuth2/RBAC, `deleted_at`, Message Queue 1.5 giây, HTTP-only error mapping và `npm test`.
- Sửa dependency direction theo Clean Architecture/Hexagonal Architecture canonical.
- Giữ RFC gate cho mọi thay đổi Constitution sau khi phát hành template.

### v1.0.0

- Phát hành Constitution ban đầu cho SDD + ADD Starter Template.
