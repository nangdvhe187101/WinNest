# RFC-002 — Ngoại lệ khởi tạo cho ENG-03

- Status: APPROVED
- Type: Bổ sung ngoại lệ hẹp (Layer 3 — Engineering Standards)
- Constitution version target: 2.0.0 → 2.1.0
- Author: Agent (proposal only)
- Required approver: Tech Lead / Human Director
- Created from decision: Human chọn hướng (A) ngày 2026-12-04, kèm 5 giới hạn cho ngoại lệ

---

## 1. Motivation

`ENG-03` hiện viết: *"Chỉ chạy test, lint, typecheck, build, security scan hoặc migration command vừa có `APPROVED` binding vừa có repository/CI evidence trong Architecture Profile."* Quy định này tạo ra một vòng lặp ở lần khởi tạo repository:

1. Repository WinNest chưa có manifest (`Package.swift`), nên chưa thể có repository evidence cho `swift build`, `swift test`, `swift format lint`.
2. Manifest chỉ được tạo trong một task (`/add-execute`), sau khi TASKS được duyệt.
3. Task đó phải chạy lệnh để kiểm chứng manifest vừa tạo, nhưng `ENG-03` cấm chạy vì lệnh chưa có repository evidence.

Evidence hiện có (`.sdd/architecture-profile.md` mục 3.1, ngày 2026-12-04): ba lệnh swift đã chạy được trên một package thử ngoài repository, trên máy dev macOS 26.3, Xcode 26.4.1, Swift 6.3.1. `xcodegen generate` và `xcodebuild` chưa chạy được vì XcodeGen chưa cài và chưa có `project.yml`.

Ngoại lệ duy nhất hiện có của `ENG-03` là `N/A` cho template chưa có lệnh chạy được. Task khởi tạo tạo ra code chạy được, nên không dùng `N/A` được.

## 2. Proposed Change

### 2.1 Thêm rule vào `ENG-03`

Giữ nguyên ba rule hiện có. Thêm rule sau ngay dưới rule đầu tiên:

> - **Rule (ngoại lệ khởi tạo)**: Khi repository chưa có manifest của ngôn ngữ đã bind trong Architecture Profile, đúng một task khởi tạo — task tạo manifest đầu tiên của repository, đã được Human duyệt trong `TASKS.md` — được phép:
>   1. chạy lệnh đã có binding `APPROVED` mà evidence trong Architecture Profile lấy từ package thử ngoài repository;
>   2. chạy lệnh đang `UNVERIFIED` chỉ khi lệnh đó được liệt kê đích danh (đúng chuỗi lệnh) cả trong Architecture Profile lẫn trong task đã duyệt, và chỉ để thu evidence.
>
>   Ngoại lệ không áp dụng cho lệnh ký, notarize, deploy, publish và migration. CI vẫn theo rule đầu tiên. Ngoại lệ không cho Agent cài công cụ hay package; việc cài đặt theo `AGENTS.md` mục 3.
>
>   Kết quả thật của từng lệnh (đạt hoặc lỗi: lệnh, exit code, tóm tắt output, môi trường) phải ghi vào Architecture Profile. Profile trở về `PENDING HUMAN REVIEW`, và không task nào khác được bắt đầu cho tới khi Human duyệt lại profile. Ngoại lệ hết hiệu lực khi repository đã có manifest và chỉ dùng một lần cho mỗi repository.

### 2.2 Mục 9 của AI Agent Self-Check Protocol

Đổi thành:

> 9. [ ] Đã chạy exact approved verification command, hoặc lệnh thuộc ngoại lệ khởi tạo của `ENG-03` với kết quả đã ghi vào Architecture Profile, hoặc ghi `N/A` với lý do hợp lệ (`ENG-03`).

### 2.3 Không đổi

- Layer 1 (`SEC-01`, `SEC-02`, `DATA-01`) và Layer 2 (`ARCH-01`, `ARCH-02`).
- `ENG-01`, `ENG-02`, hai rule còn lại của `ENG-03`.
- Quy định cài third-party package trong `AGENTS.md` mục 3 (Restricted, cần Architecture Profile và Human approval).
- Quy định `scripts/self-heal.sh` chỉ nhận `- Command:` từ profile `APPROVED`. Lệnh `UNVERIFIED` không bao giờ được chạy qua script này.

### 2.4 Version bump

`2.0.0` → `2.1.0` (minor): thêm một ngoại lệ có giới hạn, không bỏ hay đổi nghĩa rule nào đang có.

## 3. Risk Assessment

| ID | Rủi ro | Mức | Giảm thiểu |
| :--- | :--- | :--- | :--- |
| R1 | Ngoại lệ bị dùng rộng hơn ý định (nhiều task tự gọi là "khởi tạo"). | Trung bình | Chỉ đúng một task tạo manifest đầu tiên, khi repository chưa có manifest; chỉ dùng một lần; task phải được Human duyệt. |
| R2 | Evidence từ package thử không giống repository thật (khác số target, khác phụ thuộc), nên lệnh lỗi khi chạy trong repository. | Trung bình | Kết quả thật, kể cả lỗi, phải ghi vào profile; Human duyệt lại profile trước khi task khác bắt đầu. Lỗi không bị che. |
| R3 | Lệnh `UNVERIFIED` (ví dụ `xcodegen generate`) sinh file ngoài dự kiến trong repository. | Thấp | Lệnh phải được ghi đích danh trong task đã duyệt, cùng file boundary của task; post-code review kiểm file sinh ra. `.gitignore` cập nhật trong cùng task nếu task đó ghi rõ. |
| R4 | Agent tự cài công cụ để chạy lệnh `UNVERIFIED`. | Thấp | Ngoại lệ không cho quyền cài đặt. Human tự cài XcodeGen trước task khởi tạo. |
| R5 | Skill (`add-execute`, `sdd-tasks`, protocol profile) vẫn chặn lệnh `UNVERIFIED`, nên ngoại lệ không dùng được trên thực tế. | Trung bình | Migration Plan bước 3 cập nhật các skill sau khi RFC được duyệt. |

## 4. Migration Plan

Chỉ làm sau khi RFC này `APPROVED` qua `/sdd-rfc --approve=RFC-002`.

1. Đồng bộ §2.1 và §2.2 vào `CONSTITUTION.md`, bump `2.0.0` → `2.1.0`, thêm changelog.
2. Sửa `.sdd/architecture-profile.md`:
   - Mục 4: `TASKS.md` được lập khi ba lệnh swift đã chạy được trên package thử; task khởi tạo T001 dùng ngoại lệ khởi tạo của `ENG-03`.
   - Mục 3.1: khi profile được duyệt, ba lệnh swift là approved command; `xcodegen generate` ghi đích danh là lệnh `UNVERIFIED` được phép chạy trong T001 để thu evidence; `xcodebuild`, CI macOS, `codesign`, `notarytool` vẫn `UNVERIFIED`.
   - Profile giữ review `PENDING` cho tới khi Human duyệt.
3. Cập nhật tham chiếu tới ngoại lệ trong `.claude/skills/_shared/architecture-profile-protocol.md` (mục Exact verification command), `.claude/skills/sdd-tasks/SKILL.md` và `.claude/skills/add-execute/SKILL.md`. Mỗi file sửa trong phạm vi được Human duyệt.
4. Human tự cài XcodeGen trên máy dev trước khi T001 bắt đầu.
5. T001: tạo khung dự án, chạy lại ba lệnh swift và `xcodegen generate` trong repository, ghi kết quả vào profile; Human duyệt lại profile; sau đó mới bắt đầu task khác.
6. Kiểm tra: `sh .githooks/run-gate.sh --staged` trả `SDD GATE: PASS` sau mỗi bước sửa tài liệu.

Rollback: nếu ngoại lệ gây vấn đề, tạo RFC mới bỏ rule ngoại lệ; Constitution quay về nội dung `ENG-03` của v2.0.0.

## 5. Alternatives considered

- (B) Chỉ sửa mục 4 của profile, không sửa Constitution: TASKS lập được nhưng T001 bị `BLOCKED` khi `/add-execute` vì vi phạm `ENG-03`. Không giải quyết vòng lặp.
- (C) Bỏ phần XcodeGen khỏi T001: vẫn cần RFC cho ba lệnh swift; XcodeGen sẽ vướng lại ở task sau.
- Hiểu rộng "repository evidence" thành "evidence từ package thử" mà không sửa Constitution: Agent không được tự diễn giải lại Constitution.

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `CONSTITUTION.md` Layer 3 `ENG-03` và mục 9 của AI Agent Self-Check Protocol; version `2.0.0` → `2.1.0`
- Recommendation: Approve ngoại lệ khởi tạo ở §2.1 và câu chữ mục 9 ở §2.2, rồi thực hiện Migration Plan theo thứ tự. Không đổi rule nào khác.
- Evidence: `CONSTITUTION.md` v2.0.0 `ENG-03` (rule đầu tiên và rule `N/A`); `.sdd/architecture-profile.md` mục 3.1 (ba lệnh swift chạy được trên package thử ngày 2026-12-04; XcodeGen chưa cài) và mục 4 (TASKS cần lệnh đã kiểm chứng trong repository); `.claude/skills/_shared/architecture-profile-protocol.md` dòng 31 và `.claude/skills/sdd-tasks/SKILL.md` dòng 19 (chỉ dùng exact approved command); `AGENTS.md` mục 3 (cài package là Restricted).
- Risks and assumptions: Năm rủi ro ở §3. Assumption của Agent: "chỉ dùng một lần cho mỗi repository" — nếu manifest bị xóa và tạo lại sau này thì không dùng lại ngoại lệ, cần quyết định mới. `ENG-03` thuộc Layer 3; RFC này dùng quy trình RFC vì Constitution đang `LOCKED`.
- Alternatives considered: (B), (C) và diễn giải rộng ở §5; đều không chọn.
- Required human decision: Tech Lead / Human Director ghi `APPROVED`, `REVISE` hoặc `REJECTED` cho RFC-002. Human đã đồng ý ngày 2026-12-04: ngoại lệ chỉ dùng một lần cho mỗi repository, và `ENG-03` (Layer 3) vẫn đi qua quy trình RFC.

## Human Final Review

- Status: APPROVED
- Decision: Approve RFC-002 — Ngoại lệ khởi tạo cho ENG-03. Đồng bộ §2.1 và §2.2 vào CONSTITUTION.md v2.1.0.
- Reviewer: nang (Human, lệnh `/sdd-rfc --approve=RFC-002`)
- Reviewed at: 2026-12-04T03:58:03+07:00
- Follow-up: Thực hiện Migration Plan bước 2–6: sửa mục 3.1 và 4 của `.sdd/architecture-profile.md`, cập nhật 3 skill, Human cài XcodeGen, rồi duyệt profile.
