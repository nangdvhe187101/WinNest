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
| `embed-wine` | Nhúng Wine runtime — chạy phần mềm Windows trên macOS | Human project owner | CONTEXT v0.2.0 APPROVED (ẩn tên Wine, D1a); SPEC v1.2.2 APPROVED & LOCKED (25 REQ, 40 AC); báo cáo kiểm chứng APPROVED; Architecture Profile Swift APPROVED (RFC-002 APPROVED, Constitution v2.1.0; thêm binding `/usr/bin/tar`, `softwareupdate`); PLAN v1.1.0 APPROVED; TASKS v1.1.0 APPROVED (28 task) (`.sdd/reviews/embed-wine-pending-changes.md`); chưa task nào chạy — T001 còn chờ duyệt `agents-edit.md` (peer review) và cài XcodeGen | `.sdd/features/embed-wine/` |
| `wine-run-exe` | A2 — chạy file `.exe` bằng Wine runtime của `embed-wine` | nang | CONTEXT v0.2.1 APPROVED; SPEC v0.2.1 APPROVED & LOCKED (17 REQ, 45 AC; chạy `.exe` và chọn thư mục); kiểm chứng Q12 APPROVED (`.sdd/reviews/verify-q12-wine-run-exe-2026-12-04.md`); PLAN v0.2.0 APPROVED (thử A đến E cho REQ-009, REQ-012 đạt với app thử; chưa kiểm qua WinNest); TASKS v1.1.1 APPROVED (13 task, 45,5 giờ, phủ 45/45 AC; thêm kiểm `embed-wine` AC-40); chưa task nào chạy — chờ `AGENTS.md` (`agents-edit.md` còn PENDING), `embed-wine/T001` và duyệt lại Architecture Profile; T002, T004, T005, T007–T013 chờ task của `embed-wine` TASKS v1.1.0; mục ghi giới hạn khi thử tay phải xem lại trước phát hành; Q7 DEFERRED | `.sdd/features/wine-run-exe/` |
| `app-list` | D1 — Danh sách ứng dụng Windows đã cài | Người 3 (hyy04) | CONTEXT v0.1.0 APPROVED; SPEC v1.0.0 APPROVED & LOCKED (17 REQ, 6 NFR, 17 AC; lint PASS & APPROVED); PLAN v1.0.0 APPROVED; TASKS v1.0.0 APPROVED (10 task, 32 giờ, phủ 17/17 AC); chưa task nào chạy — T001 chờ `AGENTS.md` (A-01), `embed-wine/T001` và duyệt lại Architecture Profile | `.sdd/features/app-list/` |
| `delete-app` | D5 — Xoá app (hỏi trước khi xoá dữ liệu) | Người 3 (hyy04) | CONTEXT v0.1.0 APPROVED; SPEC v1.0.0 APPROVED & LOCKED (`Depth: FORMAL`, `Risk posture: high`, 22 REQ, 4 NFR, 7 INV, 18 AC; lint PASS & APPROVED); PLAN v1.0.0 APPROVED (Q1–Q4 chốt); TASKS v1.0.0 APPROVED (11 task, 35,5 giờ, phủ 18/18 AC); audit PASS, trace COVERED, sync UP-TO-DATE (đều APPROVED); chưa task nào chạy — T001 chờ `embed-wine/T001`, duyệt lại Architecture Profile và lõi `app-list` | `.sdd/features/delete-app/` |
| `run-stop-app` | D2 — Nút chạy, dừng app và hiển thị trạng thái đang chạy | Người 3 (hyy04) | CONTEXT v0.1.0 APPROVED; SPEC v1.0.0 APPROVED & LOCKED (`Depth: DETAILED`, `Risk posture: elevated`, 25 REQ, 4 NFR, 7 trạng thái, 18 AC; lint PASS & APPROVED); PLAN v1.0.0 APPROVED (Q1–Q4 chốt); TASKS v1.0.0 APPROVED (10 task, 32 giờ, phủ 18/18 AC); audit PASS & APPROVED, trace COVERED đang chờ `/sdd-review`; chưa task nào chạy — T001 chờ merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), `embed-wine/T001`, duyệt lại Architecture Profile và lõi D1/D5/A2 | `.sdd/features/run-stop-app/` |
| `wapp-file-association` | C4 — Đăng ký đuôi `.wapp` với macOS và nhận tệp mở từ hệ điều hành | Người 3 (hyy04) | CONTEXT v0.1.0 APPROVED; SPEC v1.0.0 APPROVED & LOCKED (`Depth: DETAILED`, `Risk posture: elevated`, 19 REQ, 4 NFR, 16 AC; lint PASS & APPROVED); PLAN v1.0.0 APPROVED (Q1–Q4 chốt); TASKS v1.0.0 APPROVED (8 task, 24 giờ, phủ 16/16 AC); audit PASS và trace COVERED đang chờ `/sdd-review`; chưa task nào chạy — T001 chờ merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), `embed-wine/T001`, duyệt lại Architecture Profile và trạng thái đọc D1/D5/`embed-wine` | `.sdd/features/wapp-file-association/` |
| `drag-drop-import` | D3 — Kéo thả thư mục hoặc gói `.wapp` vào cửa sổ WinNest kèm nút chọn thay thế | Người 3 (hyy04) | CONTEXT v0.1.0 APPROVED; SPEC v1.0.0 APPROVED & LOCKED (`Depth: DETAILED`, `Risk posture: elevated`, 22 REQ, 4 NFR, 18 AC; lint PASS & APPROVED); PLAN v1.0.0 APPROVED (Q1–Q4 chốt); TASKS v1.0.0 APPROVED (8 task, 24,5 giờ, phủ 18/18 AC); audit PASS và trace COVERED đang chờ `/sdd-review`; chưa task nào chạy — T001 chờ merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), `embed-wine/T001`, duyệt lại Architecture Profile và thành phần dùng chung C4/D1/D5/`embed-wine` | `.sdd/features/drag-drop-import/` |
| `package-creator` | D4 — Màn hình tạo gói (xem và chỉnh sửa kết quả phân tích trước khi tạo gói `.wapp`) | Người 3 (hyy04) | CONTEXT v0.1.0 APPROVED; SPEC v1.0.0 APPROVED & LOCKED (`Depth: DETAILED`, `Risk posture: elevated`, 25 REQ, 4 NFR, 7 trạng thái, 19 AC; lint PASS & APPROVED); PLAN v1.0.0 APPROVED (Q1–Q4 chốt); TASKS v1.0.0 APPROVED (9 task, 26,5 giờ, phủ 19/19 AC); audit PASS và trace COVERED đang chờ `/sdd-review`; chưa task nào chạy — T001 chờ merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), `embed-wine/T001`, duyệt lại Architecture Profile và thành phần dùng chung D3/C4 | `.sdd/features/package-creator/` |
| `log-viewer-diagnostics` | D7 — Xem log phiên chạy và hiển thị kết quả chẩn đoán lỗi | Người 3 (hyy04) | CONTEXT v0.1.0 APPROVED; SPEC v1.0.0 APPROVED & LOCKED (`Depth: DETAILED`, `Risk posture: elevated`, 22 REQ, 4 NFR, 2 trục trạng thái 5+6, 18 AC; lint PASS & APPROVED); PLAN v1.0.0 APPROVED (Q1–Q4 chốt); TASKS v1.0.0 APPROVED (9 task, 28 giờ, phủ 18/18 AC); audit PASS và trace COVERED đang chờ `/sdd-review`; chưa task nào chạy — T001 chờ merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), `embed-wine/T001`, duyệt lại Architecture Profile và các task dùng chung `embed-wine`/C4/D2 | `.sdd/features/log-viewer-diagnostics/` |
| `per-app-settings` | D6 — Cài đặt từng app (phiên bản Windows, đồ hoạ, tham số) | Người 3 (hyy04) | CONTEXT v0.1.0 APPROVED; SPEC v1.0.0 APPROVED & LOCKED (`Depth: DETAILED`, `Risk posture: elevated`, 22 REQ, 4 NFR, 6 trạng thái, 19 AC; lint PASS & APPROVED); PLAN v1.0.0 APPROVED (Q1–Q4 chốt); TASKS v1.0.0 APPROVED (8 task, 25 giờ, phủ 19/19 AC); audit PASS và trace COVERED đang chờ `/sdd-review`; chưa task nào chạy — T001 chờ merge PR `chore/approve-agents-edit` (`AGENTS.md` v2.1.0), `embed-wine/T001`, duyệt lại Architecture Profile và các task dùng chung `embed-wine`/C4/D1/D2/D5 | `.sdd/features/per-app-settings/` |
| `macos-release-packaging` | G1–G4 — Phát hành macOS (build `.app`, ký ad-hoc, đóng gói `.dmg`, kiểm thử máy sạch) | Người 3 (hyy04) | CONTEXT v0.1.0 APPROVED; SPEC v1.0.0 APPROVED & LOCKED (`Depth: DETAILED`, `Risk posture: elevated`, 22 REQ, 4 NFR, 7 trạng thái, 23 AC; lint PASS, trace SPEC-LEVEL COVERED và sync registry-only đều APPROVED); dừng có chủ đích trước `PLAN`/`TASKS` chờ `embed-wine/T001` và xác minh/duyệt lại công cụ đóng gói trong Architecture Profile | `.sdd/features/macos-release-packaging/` |
| `pe-header-analysis` | Phân tích PE tĩnh trước khi chạy file `.exe` | Human project owner | CONTEXT v0.4.3 APPROVED (Bùi Ngọc Trường Giang, 2026-12-07); SPEC v0.2.0 APPROVED & LOCKED (Bùi Ngọc Trường Giang, 2026-12-10; 43 REQ, 8 NFR, 48 AC; đồng bộ `wine-run-exe` v0.2.1, `embed-wine` v1.2.2; lint lần 2 PASS & APPROVED `.sdd/reviews/lint-pe-header-analysis-r2.md`); binding lưu trữ Analysis History: Tech Lead nang xác nhận dùng “Lưu trạng thái cục bộ”; PLAN v0.1.0 APPROVED (Bùi Ngọc Trường Giang, 2026-12-10; Q1–Q7 đồng ý; 12 task dự kiến, 43 giờ); chưa có TASKS hoặc implementation; ghép luồng chạy chờ `wine-run-exe` sửa REQ-001 (D-5) và task `wine-run-exe` T002, T004, `embed-wine` T009a | `.sdd/features/pe-header-analysis/` |

## Cấu trúc feature

Mỗi feature nằm trong `.sdd/features/{feature-slug}/`:

- `CONTEXT.md`: Intent Packet, Describe-back, Methodology Profile, glossary và question disposition.
- `SPEC.md`: executable requirements, Feature Lock và review/lock.
- `PLAN.md`: architecture/data flow, profile evidence, consistency và risk.
- `TASKS.md`: atomic tasks, owner, command, checkpoint, sizing và delivery trigger.

Context/Spec có thể core-only. Plan/Tasks cần binding/command liên quan từ Architecture Profile đã `APPROVED`.

## Cập nhật artifact

Dùng `/sdd-update --feature=<slug> --artifact=<context|spec|plan|tasks> --bump=<patch|minor|major> --reason="..."` để cập nhật artifact đã approved. `--bump` bắt buộc khi `--artifact=spec`. Update material invalidate review bị ảnh hưởng, tạo recommendation mới và cần Human review trước downstream work.
