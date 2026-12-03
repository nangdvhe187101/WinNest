#!/bin/sh
# Mỗi thành viên chạy một lần sau khi clone.
set -e
cd "$(git rev-parse --show-toplevel)"
git config core.hooksPath .githooks
chmod +x .githooks/* 2>/dev/null || true
echo "Đã bật git hooks của dự án."
