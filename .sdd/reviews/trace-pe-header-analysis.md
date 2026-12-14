# SDD Trace — pe-header-analysis

- Ngày: 2026-12-10
- Phạm vi: `--feature=pe-header-analysis --diff`; `SPEC.md` v0.2.0 (APPROVED & LOCKED) → `PLAN.md` v0.1.0 (APPROVED) → `TASKS.md` v0.1.0 (APPROVED) → code/test → shared contract
- Kết quả: **PASS / COVERED (mức đặc tả và kế hoạch)** — 43/43 REQ, 8/8 NFR, 48/48 AC truy vết tới PLAN và TASKS; 0 `STALE`, 0 untraced requirement, 0 orphan code; 1 `WARNING` (NFR-05 chỉ phủ gián tiếp). Code và test là `N/A`: chưa có mã nguồn; Human quyết định feature này chỉ làm tài liệu.
- Cách kiểm: script đọc trường `Intent reference` của 12 task và bảng độ phủ AC (TASKS mục 5); đối chiếu thủ công với PLAN mục 4.

---

## 1. Requirement Traceability Matrix

Cột “Code / Test” là `N/A (chưa triển khai)` cho mọi dòng.

| Requirement | Plan component | Task | AC | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| REQ-001 | `AnalysisSessionUseCase`; ghép `wine-run-exe` | T005, T011 | AC-01, 33, 47 | COVERED (T011 chờ D-5) |
| REQ-002 | `AnalysisSessionUseCase`, view | T005, T010 | AC-06 | COVERED |
| REQ-003 | `AnalysisSessionUseCase` | T005 | AC-15, 48 | COVERED |
| REQ-004 | `FileHandleByteSource`, `AnalysisSessionUseCase` | T005, T008 | AC-16 | COVERED |
| REQ-005, 006 | `PEHeaderParser` | T001, T002 (006 thêm T010) | AC-05 | COVERED |
| REQ-007 | `PEHeaderParser`, `ImportReader` | T001, T002, T003 | AC-01 | COVERED |
| REQ-008 | `ImportReader` | T001, T003 | AC-10 | COVERED |
| REQ-009, 010 | `AssessmentEngine`, `Assessment` | T001, T004 | AC-01, 02, 04, 13 | COVERED |
| REQ-011 | `AssessmentEngine`, `RuntimeVersionReader` | T004, T009 | AC-13 | COVERED |
| REQ-012–015 | `AssessmentEngine`, `CompatibilityRules` | T004 | AC-01–04 | COVERED |
| REQ-016, 017 | `ImportReader` | T003 | AC-07–09, 37 | COVERED |
| REQ-018, 019 | `AssessmentEngine` | T004 | AC-10, 11 | COVERED |
| REQ-020 | `AnalysisMessages`, view | T004, T010 | AC-12 | COVERED |
| REQ-021 | `AnalysisSessionUseCase`, `CryptoKitSHA256Accumulator` | T005, T008 | AC-14 | COVERED |
| REQ-022 | `AnalysisSessionUseCase` | T005 | AC-14, 42 | COVERED |
| REQ-023 | `AnalysisSessionUseCase`, `ApplicationLinkUseCase`, view | T001, T005, T006, T010 | AC-17 | COVERED |
| REQ-024 | `ApplicationLinkUseCase` | T006 | AC-18, 43 | COVERED |
| REQ-025 | `ApplicationLinkUseCase`, view | T006, T010 | AC-19 | COVERED |
| REQ-026, 027 | `ApplicationLinkUseCase`, `JSONAnalysisHistoryStore` | T006, T009 (026 thêm T001) | AC-20, 21 | COVERED |
| REQ-028 | `AnalysisSessionUseCase`, `ApplicationLinkUseCase` | T005, T006 | AC-38 | COVERED |
| REQ-029 | `ApplicationLinkUseCase` | T006 | AC-22 | COVERED |
| REQ-030 | `AnalysisHistoryUseCase`, view | T006, T010 | AC-39 | COVERED |
| REQ-031–033 | `AnalysisHistoryUseCase`, `JSONAnalysisHistoryStore`, view | T006, T009, T010 | AC-23–25 | COVERED |
| REQ-034, 035 | `AnalysisHistoryUseCase`, `JSONAnalysisHistoryStore` | T006, T009 | AC-26, 40 | COVERED |
| REQ-036 | `TryRunUseCase` | T007 | AC-03, 11, 30 | COVERED |
| REQ-037 | `TryRunUseCase`, view | T007, T010 | AC-29 | COVERED |
| REQ-038 | `TryRunUseCase`, adapter định danh, `RunHandoffPort` | T001, T007, T008, T011 | AC-27, 30, 34, 35, 46 | COVERED (phần giao file chờ D-5) |
| REQ-039 | `TryRunUseCase` | T007 | AC-27, 28, 34 | COVERED |
| REQ-040 | `PathMasker`, `FileAnalysisLog` | T004, T009 | AC-31 | COVERED |
| REQ-041 | `AnalysisHistoryUseCase`, `FileAnalysisLog` | T006, T009 | AC-31, 44 | COVERED |
| REQ-042 | Bộ lọc của `wine-run-exe` | T011 | AC-36, 47 | COVERED (chờ D-5) |
| REQ-043 | `AnalysisMessages`, view | T004, T010 | AC-45 | COVERED |

NFR: NFR-01 → T005, T012 (AC-32); NFR-02 → T005, T012 (AC-14); NFR-03 → T003 (AC-09); NFR-04 → T002, T003, T008 (AC-32); **NFR-05 → AC-33 ở T005, T012, nhưng không task nào ghi NFR-05 trong `Intent reference`** (W-01); NFR-06 → T004 (AC-31); NFR-07 → T009 (AC-40); NFR-08 → T004 (AC-41).

---

## 2. Requirement Impact Analysis (`--diff`)

- Diff nguồn: SPEC v0.1.0 → v0.2.0 (minor, đồng bộ `wine-run-exe` v0.2.1, `embed-wine` v1.2.2; thêm REQ-043, AC-45–48). PLAN v0.1.0 và TASKS v0.1.0 lập từ SPEC v0.2.0, nên không có artifact downstream nào dẫn chiếu bản cũ.
- Code, test hiện có: không có; 0 broken trace, 0 `IMPL OUTDATED`.
- Phụ thuộc ngoài feature: D-5 (`wine-run-exe` REQ-001) ảnh hưởng REQ-001, REQ-038 (bước giao file), REQ-042 ở T011, T012.
- Shared contract: chưa có record nào; `analysis-history.json` theo TASKS T009 (xem `sync-pe-header-analysis.md`).

## 3. Phát hiện

| ID | Mức | Phát hiện | Đề xuất |
| :--- | :--- | :--- | :--- |
| W-01 | WARNING | NFR-05 (offline) được kiểm qua AC-33 ở T005 và T012 nhưng không có trong `Intent reference` của task nào. | Người nhận code ghi NFR-05 vào T005 qua `/sdd-update --artifact=tasks` khi bắt đầu; hoặc chấp nhận vì AC-33 đã nằm trong task. |

---

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: `.sdd/reviews/trace-pe-header-analysis.md` — truy vết SPEC v0.2.0 → PLAN v0.1.0 → TASKS v0.1.0, mức tài liệu.
- Recommendation: Chấp nhận **COVERED**; chấp nhận W-01 không cần sửa TASKS lúc này (AC-33 đã có task).
- Evidence: Script trên trường `Intent reference` của 12 task (43/43 REQ có task; NFR thiếu: chỉ NFR-05) và bảng TASKS mục 5 (48/48 AC); PLAN mục 4.
- Risks and assumptions: Chưa có code nên không kiểm `@ears`; cần trace lại khi có code.
- Alternatives considered: Sửa TASKS ngay để thêm NFR-05 (không chọn: phải duyệt lại TASKS chỉ vì một tham chiếu đã được phủ qua AC).
- Required human decision: `APPROVED`, `REVISE` hoặc `REJECTED`.

## Human Final Review

- Status: APPROVED
- Decision: Chấp nhận trace COVERED: 43/43 REQ, 8/8 NFR, 48/48 AC; chấp nhận W-01 (NFR-05 phủ qua AC-33), không sửa TASKS
- Reviewer: Bùi Ngọc Trường Giang
- Reviewed at: 2026-12-10T06:53:46+07:00
- Follow-up: /git-pr --base=main --head=feature/pe-header-analysis
