# Vòng đời SDD và sổ đăng ký nhiều feature

> **Lần đầu dùng template?** Làm theo [Bắt đầu nhanh SDD + ADD](../docs/sdd-add-quickstart.md). Đây là lộ trình chính từ Context đến delivery.

## Governance dùng chung

- [`CONSTITUTION.md`](../CONSTITUTION.md): hard quality/security rules.
- [`AGENTS.md`](../AGENTS.md): phạm vi và quyền của Agent.
- [`CLAUDE.md`](../CLAUDE.md): bộ nhớ kiến trúc cho con người.
- [`architecture-profile.md`](./architecture-profile.md): tech binding, evidence và exact verification command canonical.
- [`shared_context.md`](./shared_context.md): shared contract/state.
- [`constraints/`](./constraints/): global, business và safety constraints.
- [`mcp-config.yaml`](./mcp-config.yaml): MCP/worker-execution policy, không phải runtime enforcement evidence.

## Sổ đăng ký feature

| Feature slug | Tên feature | Owner | Status | Path |
| :--- | :--- | :--- | :--- | :--- |
| `embed-wine` | Nhúng Wine runtime — chạy phần mềm Windows trên macOS | Human project owner | SPEC v1.1.0 APPROVED & LOCKED (24 REQ); báo cáo kiểm chứng APPROVED; Architecture Profile Swift APPROVED (RFC-002 APPROVED, Constitution v2.1.0; thêm binding `/usr/bin/tar`, `softwareupdate`); PLAN v1.0.0 APPROVED; TASKS v1.0.0 APPROVED (22 task); chưa task nào chạy — T001 chờ duyệt `agents-edit.md` (peer review) và cài XcodeGen | `.sdd/features/embed-wine/` |
| `pe-header-analysis` | Phân tích PE tĩnh trước khi chạy file `.exe` | Human project owner | CONTEXT v0.4.3 APPROVED (Bùi Ngọc Trường Giang, 2026-12-07); SPEC v0.1.0 APPROVED & LOCKED (Bùi Ngọc Trường Giang, 2026-12-08); PLAN chờ binding lưu trữ Analysis History trong Architecture Profile; chưa có PLAN, TASKS hoặc implementation; ghép luồng chạy phụ thuộc `embed-wine` T009, T014b | `.sdd/features/pe-header-analysis/` |

## Cấu trúc feature

Mỗi feature nằm trong `.sdd/features/{feature-slug}/`:

- `CONTEXT.md`: Intent Packet, Describe-back, Methodology Profile, glossary và question disposition.
- `SPEC.md`: executable requirements, Feature Lock và review/lock.
- `PLAN.md`: architecture/data flow, profile evidence, consistency và risk.
- `TASKS.md`: atomic tasks, owner, command, checkpoint, sizing và delivery trigger.

Context/Spec có thể core-only. Plan/Tasks cần binding/command liên quan từ Architecture Profile đã `APPROVED`.

## Cập nhật artifact

Dùng `/sdd-update --feature=<slug> --artifact=<context|spec|plan|tasks> --bump=<patch|minor|major> --reason="..."` để cập nhật artifact đã approved. `--bump` bắt buộc khi `--artifact=spec`. Update material invalidate review bị ảnh hưởng, tạo recommendation mới và cần Human review trước downstream work.
