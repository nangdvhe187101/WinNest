# Ngữ cảnh ownership, execution và API contract

# Version: 2.0.0
# Last-Updated: 2026-12-14
# Lead Agent: Orchestrator (@main-agent)
# Project Ownership: team
# Agent Execution: direct

> `Project Ownership` là nguồn canonical cho human governance và delivery: `solo` có một Human project owner; `team` có nhiều Human collaborator và là mặc định. `Agent Execution` là nguồn canonical cho cách thực thi: `direct` chạy task trong session hiện tại; `orchestrated` cho phép `/add-execute` điều phối một hoặc nhiều worker sau khi runtime capability được quan sát. Hai trục độc lập; không suy số Human từ số Agent hoặc ngược lại.
>
> Trong một transition release, legacy `# Collaboration Mode: solo|team` chỉ được đọc khi **cả hai** header mới không tồn tại: `solo` map thành `solo/direct`, `team` map thành `team/orchestrated`. Legacy state phải báo migration warning và không được tự rewrite. Invocation mới không nhận `--team-size`, `--project-ownership` hoặc `--agent-execution`.
>
> **Resolver bắt buộc cho mọi consumer:** (1) chỉ dùng canonical khi có đúng một header hợp lệ cho mỗi trục. (2) Khi cả hai canonical header vắng mặt, chỉ dùng đúng một legacy header `# Collaboration Mode: solo|team`; header duplicate hoặc malformed là `BLOCKED`. Map header hợp lệ thành legacy pair rồi báo migration warning. (3) Thiếu, trùng hoặc malformed canonical header là `BLOCKED`; không fallback legacy. (4) Khi có canonical header, legacy header không được dùng để resolve và phải được ghi migration cleanup. `/add-execute` persist source của resolution trong Execution Record, không ghi invocation override.

---

## 1. Human ownership và Agent execution

| Project ownership | Human accountability | Delivery policy |
| :--- | :--- | :--- |
| `solo` | Một Human project owner; họ có thể tự persist Human Final Review. | Human-owned direct delivery sau validation/review; không bắt buộc PR. |
| `team` | Nhiều Human collaborator; collaborator được project ủy quyền có thể persist Human Final Review. | Remote PR/review flow. |

| Agent execution | Hành vi |
| :--- | :--- |
| `direct` | Agent hiện tại thực thi `/add-execute`; vẫn cần Shadow Plan, Action Record, checkpoint, exact command và validation. |
| `orchestrated` | `/add-execute` điều phối worker sau khi runtime Claude Code `Agent` availability được quan sát; unavailable là `BLOCKED`, không fallback sang direct. |

Human Final Review, Architecture Profile, shared-contract ownership, material-state checkpoint, validation và delivery safety không bị nới bởi bất kỳ combination nào. Agent không self-approve hoặc `git push`.

---

## 2. Agent roles và ownership boundary

Các role dưới đây là mẫu cho `Agent Execution: orchestrated`, dùng được trong cả `solo` và `team`. Project ownership chỉ quyết định Human accountability; không giới hạn số Agent.

| Tên Agent | Vai trò / chuyên môn | Ownership boundary |
| :--- | :--- | :--- |
| `@lead-architect` | Governance Plan và shared contract | `.sdd/`, `CLAUDE.md`; sau khi template phát hành, `CONSTITUTION.md` chỉ thay đổi qua RFC đã `APPROVED` |
| `@backend-agent` | Usecase và domain | `src/domain/`, `src/usecase/` |
| `@infra-agent` | DB, cache và integration | `src/infra/`, `tests/integration/` |
| `@interface-agent` | HTTP/event adapter, DTO và presenter | `src/interface/` |
| `@tester-agent` | Verification và E2E | `tests/unit/`, `tests/e2e/` |

`/add-execute` tạo Execution Record, chọn task hoặc feature snapshot, cấp task execution grant, invoke worker khi route orchestrated được persisted và runtime capability đã observed, rồi validate integration. Chỉ contract owner được mutate shared artifact. Mỗi grant có opaque consumer reference do `/add-execute` cấp trước direct action hoặc handoff; mỗi worker nhận feature, task ID, task execution grant ID/attempt, consumer reference, `DISPATCHED` lifecycle eligibility, `UNCONSUMED` consumption state, host execution-claim evidence bound to feature/task/grant/route/consumer khi có, frozen contract version, profile version, binding liên quan, evidence, exact command được phép chạy, ownership/file boundary, allowed action/checkpoint, audit evidence reference và MCP policy profile. Markdown record chỉ là cooperative evidence; consumer reference không chứng minh host đã ngăn replay. Khi host claim unavailable, runtime enforcement phải ghi `UNVERIFIED` và không claim host-level replay prevention; stale/mismatch recorded claim là `BLOCKED`. Worker trả consumer và consumption evidence; chỉ `/add-execute` được allocate, revoke, retire hoặc renew grant. Worker chỉ request contract change, không tự apply; Agent không được thêm package, adapter, path hoặc command ngoài profile đã approved.

Execution evidence lưu dưới `## Current Handoff State` của feature `TASKS.md`. Runtime identity/enforcement phải ghi `VERIFIED` hoặc `UNVERIFIED` theo observed host evidence; `.sdd/mcp-config.yaml` là policy specification, không phải chứng cứ enforcement. Historical Dispatch Record giữ immutable evidence nhưng không cấp authority cho invocation mới.

## 2. Quy tắc thay đổi shared contract (Shared-contract mutation rule)

1. Mọi agent đọc frozen contract record trước khi đổi interface, event, DTO, state hoặc shared behavior.
2. Chỉ contract owner hoặc Lead được sửa contract. Sub-agent phát hiện drift hoặc cần thay đổi ngoài ownership phải dừng, ghi evidence và gửi change request cho owner.
3. Shared contract chỉ dùng technology-neutral shape cho đến khi adapter binding được Architecture Profile approve.
4. Contract change phải cập nhật producer, consumers, compatibility và linked evidence; sau đó quyết định `/sdd-trace` và `/sdd-sync` theo Action Record.

## 3. Bản ghi shared contract đã đóng băng (Frozen shared-contract record)

Dùng một record cho từng contract đã fixed. Giữ placeholder khi chưa có contract thay vì suy đoán API syntax.

```markdown
### Contract: <contract-id>
- Version: <version>
- Status: DRAFT | FROZEN | SUPERSEDED
- Producer: <feature or component>
- Consumers: <feature/component list or none>
- Owner: <Lead or named role>
- Shape and semantics: <technology-neutral data/behavior contract>
- Compatibility: compatible | migration required | pending decision
- Linked requirements/tasks: <REQ-XXX, T00X>
- Review and execution evidence: <review/action-record reference>
- Last sync: <date and reason>
- Unresolved decision: <none or decision owner>
```

### Contract: dll-import-list
- Version: 0.1.0
- Status: DRAFT
- Producer: `pe-dll-imports` (B2), `DLLImportListReader.read(input:source:)`
- Consumers: `pe-header-analysis` (B1, F4 và F5; PLAN v0.2.0, TASKS v0.2.0 T003 `ImportFactsReader`); `package-creator` (D4) chỉ khi chủ D4 đồng ý (D-2, chưa quyết)
- Owner: Bùi Ngọc Trường Giang (chủ `pe-dll-imports`)
- Shape and semantics: Đầu vào `PEImportInput`: loại PE32/PE32+, `NumberOfRvaAndSizes`, Data Directory 1 (Import) và 13 (Delay Import), danh sách section (4 trường), kích thước file; bên gọi phải đã kiểm cấu trúc cốt lõi S1–S5. Đầu ra `DLLImportList`: `importStatus`, `delayImportStatus` (`co` | `khong-co` | `chua-du-du-lieu` + lý do), `entries` theo thứ tự đọc, không gộp DLL trùng tên; hoặc `da-huy`. Mỗi entry: `source` (`import` | `delay-import`), `order`, `name` (hoặc `chua-du-du-lieu` + lý do), `functionCount` + `functionCountStatus` (`day-du` | `chua-du-du-lieu` + lý do), `hasOrdinalImport`, `forwarderChainNonZero` (chỉ `import`). Lý do: `khong-anh-xa`, `ngoai-du-lieu`, `tran-so`, `ten-khong-hop-le`, `dinh-dang-cu`, `vuot-gioi-han`. Chi tiết: SPEC `pe-dll-imports` v0.1.0 mục 5.
- Compatibility: compatible với `pe-header-analysis` SPEC v0.2.0 (F4 = entry `import`, F5 = entry `delay-import`)
- Linked requirements/tasks: `pe-dll-imports` REQ-001–REQ-021, NFR-01–NFR-06; T001 (tạo kiểu), T006 (chuyển FROZEN)
- Review and execution evidence: SPEC v0.1.0 APPROVED & LOCKED (2026-12-14T00:56:17+07:00); PLAN v0.1.0 APPROVED, Q3 (2026-12-14T00:59:36+07:00); TASKS v0.1.0 APPROVED (2026-12-14T03:25:26+07:00); Action Record `.sdd/reviews/sync-pe-dll-imports.md` (sync-pe-dll-imports-1). Chưa có code.
- Last sync: 2026-12-14, ghi record DRAFT theo PLAN Q3; cập nhật consumer sau D-1 (sync-pe-dll-imports-2)
- Unresolved decision: D-2 (chủ D4 hyy04 quyết có dùng B2). D-1 đã xong (B1 PLAN v0.2.0, TASKS v0.2.0 APPROVED 2026-12-14)

### Contract: byte-source-port
- Version: 0.1.0
- Status: DRAFT
- Producer: `pe-dll-imports` (B2), `Sources/WinNestUsecase/Ports/ByteSourcePort.swift` (PLAN Q1)
- Consumers: `pe-header-analysis` (B1 PLAN v0.2.0, TASKS v0.2.0: T002, T003, T005, T007 đọc qua port; T008 `FileHandleByteSource` triển khai port; việc mở file thuộc `ByteSourceOpenerPort` của B1)
- Owner: Bùi Ngọc Trường Giang (chủ `pe-dll-imports`)
- Shape and semantics: Port đọc byte: đọc tối đa `count` byte tại vị trí `offset` trong file đang mở; trả về các byte đọc được thật (có thể ít hơn `count` khi gần cuối file). Bên gọi kiểm yêu cầu hủy trước mỗi lần gọi. Không gắn công nghệ đọc file.
- Compatibility: compatible (B1 PLAN v0.2.0 bỏ định nghĩa riêng, dùng port của B2)
- Linked requirements/tasks: `pe-dll-imports` REQ-001, REQ-020, REQ-021; T001
- Review and execution evidence: PLAN v0.1.0 APPROVED, Q1 và Q3 (2026-12-14T00:59:36+07:00); TASKS v0.1.0 APPROVED (2026-12-14T03:25:26+07:00); Action Record `.sdd/reviews/sync-pe-dll-imports.md` (sync-pe-dll-imports-1). Chưa có code.
- Last sync: 2026-12-14, ghi record DRAFT theo PLAN Q3; cập nhật consumer sau D-1 (sync-pe-dll-imports-2)
- Unresolved decision: none
