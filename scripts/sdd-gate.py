#!/usr/bin/env python3
"""Cổng kiểm tra quy trình SDD + ADD. Chỉ đọc file và git, không sửa gì.

  --staged        trước commit (đọc index)
  --base <ref>    trên Pull Request (so <ref>...HEAD)
  --claude-hook   PreToolUse của Claude Code (đọc JSON từ stdin)
"""
import json
import os
import re
import subprocess
import sys

SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
BRANCH = re.compile(rf"^(?:feature|fix)/({SLUG})$")
ORDER = ["CONTEXT.md", "SPEC.md", "PLAN.md", "TASKS.md"]
# Đường dẫn tài liệu/governance: không cần feature. Mọi thứ khác được coi là code.
FREE_DIRS = (".sdd/", ".claude/", ".github/", ".githooks/", "docs/", "scripts/")
FREE_FILES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "CONSTITUTION.md", "README.md",
              ".gitignore", ".gitattributes", ".agentignore"}
PROFILE = ".sdd/architecture-profile.md"


def git(*args, check=True):
    p = subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True)
    if check and p.returncode:
        sys.exit(f"SDD GATE: BLOCKED - git {' '.join(args)}: {p.stderr.decode(errors='replace').strip()}")
    return p.returncode, p.stdout.decode("utf-8", errors="replace")


def is_code(path):
    if path in FREE_FILES or path.startswith(FREE_DIRS):
        return False
    return os.path.basename(path) != ".gitkeep"


def is_secret(path):
    name = os.path.basename(path)
    if name == ".env.example":
        return False
    return (name == ".env" or name.startswith(".env.") or name.endswith((".pem", ".key"))
            or "secrets" in path.split("/")[:-1])


def strip_fences(text):
    out, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            out.append(line)
    return "\n".join(out)


def approved(text):
    """True khi có đúng một khối Human Final Review APPROVED đủ thông tin."""
    if text is None:
        return False
    parts = re.split(r"(?m)^## Human Final Review[ \t]*$", strip_fences(text))
    if len(parts) != 2:
        return False
    block = re.split(r"(?m)^## ", parts[1])[0]

    def field(name):
        m = re.search(rf"(?m)^- {name}:[ \t]*(.*)$", block)
        return m.group(1).strip().strip("`").strip() if m else ""

    if field("Status") != "APPROVED":
        return False
    return all(v and not v.startswith("<") for v in map(field, ("Decision", "Reviewer", "Reviewed at")))


def locked(text):
    return bool(text) and bool(re.search(r"(?m)^[#>*\- \t]*Status\**:\**[ \t]*`?APPROVED & LOCKED",
                                         strip_fences(text)))


def ready(read, path):
    text = read(path)
    if not approved(text):
        return False
    return locked(text) if path.endswith("/SPEC.md") else True


def check_order(read, slugs):
    errors = []
    for slug in sorted(slugs):
        base = f".sdd/features/{slug}/"
        for i, name in enumerate(ORDER[1:], 1):
            if read(base + name) is None:
                continue
            for prev in ORDER[:i]:
                if not ready(read, base + prev):
                    need = "APPROVED & LOCKED" if prev == "SPEC.md" else "APPROVED"
                    errors.append(f"{base}{name} đã có nhưng {prev} chưa {need}: làm sai thứ tự.")
    return errors


def check_code_allowed(read, branch):
    m = BRANCH.match(branch or "")
    if not m:
        return [f"Nhánh '{branch}' không được sửa code. Dùng feature/<slug> hoặc fix/<slug>."], None
    slug = m.group(1)
    errors = []
    if not approved(read(PROFILE)):
        errors.append(f"{PROFILE} chưa được Human APPROVED.")
    for name in ORDER:
        path = f".sdd/features/{slug}/{name}"
        if not ready(read, path):
            need = "APPROVED & LOCKED" if name == "SPEC.md" else "APPROVED"
            errors.append(f"{path} thiếu hoặc chưa {need}.")
    return errors, slug


def disk_reader(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def index_reader(path):
    code, out = git("show", f":{path}", check=False)
    return None if code else out


def feature_slugs(paths):
    found = set()
    for p in paths:
        m = re.match(rf"^\.sdd/features/({SLUG})/", p)
        if m:
            found.add(m.group(1))
    return found


def changed(*args):
    return [p for p in git("diff", "--name-only", "--no-renames", "-z", *args)[1].split("\0") if p]


def run_staged():
    files = changed("--cached")
    branch = git("symbolic-ref", "--short", "-q", "HEAD", check=False)[1].strip()
    errors = []
    if branch in ("main", "master") and git("rev-parse", "--verify", "-q", "HEAD", check=False)[0] == 0:
        errors.append("Không commit trực tiếp vào main. Tạo nhánh rồi mở Pull Request.")
    errors += [f"File bí mật không được commit: {p}" for p in files if is_secret(p) and index_reader(p) is not None]
    tracked = git("ls-files", "-z", ".sdd/features")[1].split("\0")
    errors += check_order(index_reader, feature_slugs(tracked))
    if any(map(is_code, files)) and git("rev-parse", "--verify", "-q", "HEAD", check=False)[0] == 0:
        errors += check_code_allowed(index_reader, branch)[0]
    return errors


def run_ci(base, branch):
    files = changed(f"{base}...HEAD")
    errors = [f"File bí mật không được commit: {p}" for p in files if is_secret(p) and os.path.exists(p)]
    owners = disk_reader(".github/CODEOWNERS") or ""
    if "CHANGE-ME" in owners or not re.search(r"(?m)^\*[ \t]+@", owners):
        errors.append(".github/CODEOWNERS chưa khai báo người duyệt thật.")
    tracked = git("ls-files", "-z", ".sdd/features")[1].split("\0")
    errors += check_order(disk_reader, feature_slugs(tracked))
    code = [p for p in files if is_code(p)]
    if not code:
        return errors
    more, slug = check_code_allowed(disk_reader, branch)
    errors += more
    if not os.path.isfile("scripts/ci-verify.sh"):
        errors.append("Thiếu scripts/ci-verify.sh chứa lệnh test/lint/build đã approved trong Architecture Profile.")
    if slug:
        pattern = re.compile(rf"^\.sdd/reviews/post-code-{re.escape(slug)}-[^/]+\.md$")
        reports = [p for p in files if pattern.match(p) and approved(disk_reader(p))]
        # Report phải được cập nhật cùng hoặc sau commit code cuối cùng.
        last_code = git("log", "-1", "--format=%H", f"{base}..HEAD", "--", *code)[1].strip()
        fresh = False
        for report in reports:
            last = git("log", "-1", "--format=%H", f"{base}..HEAD", "--", report)[1].strip()
            if last and last_code and git("merge-base", "--is-ancestor", last_code, last, check=False)[0] == 0:
                fresh = True
        if not fresh:
            errors.append(f"Cần .sdd/reviews/post-code-{slug}-<delivery>.md đã APPROVED, cập nhật sau lần sửa code cuối.")
    return errors


def run_claude_hook():
    data = json.load(sys.stdin)
    inp = data.get("tool_input") or {}
    target = inp.get("file_path") or inp.get("notebook_path")
    if not target:
        return []
    root = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    os.chdir(root)
    rel = os.path.relpath(os.path.realpath(os.path.join(root, target)), root).replace(os.sep, "/")
    if rel.startswith("../"):
        return []
    m = re.match(rf"^\.sdd/features/({SLUG})/(SPEC|PLAN|TASKS)\.md$", rel)
    if m:
        errors = []
        for prev in ORDER[:ORDER.index(m.group(2) + ".md")]:
            path = f".sdd/features/{m.group(1)}/{prev}"
            if not ready(disk_reader, path):
                errors.append(f"Chưa được viết {m.group(2)}.md: {path} chưa được duyệt.")
        return errors
    if not is_code(rel):
        return []
    branch = git("symbolic-ref", "--short", "-q", "HEAD", check=False)[1].strip()
    return check_code_allowed(disk_reader, branch)[0]


def main(argv):
    if argv[:1] == ["--claude-hook"]:
        errors = run_claude_hook()
        fail = 2
    else:
        os.chdir(git("rev-parse", "--show-toplevel")[1].strip())
        fail = 1
        if argv[:1] == ["--staged"]:
            errors = run_staged()
        elif len(argv) == 2 and argv[0] == "--base":
            branch = os.environ.get("SDD_BRANCH") or git("symbolic-ref", "--short", "-q", "HEAD", check=False)[1].strip()
            errors = run_ci(argv[1], branch)
        else:
            sys.exit(__doc__)
    if errors:
        print("SDD GATE: BLOCKED", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        print("Quy trình: CONTEXT -> SPEC -> PLAN -> TASKS -> code -> post-code review. Xem docs/team-workflow.md", file=sys.stderr)
        return fail
    if argv[:1] != ["--claude-hook"]:
        print("SDD GATE: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
