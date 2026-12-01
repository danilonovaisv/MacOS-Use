#!/usr/bin/env bash
set -euo pipefail

PROFILE="${1:-modelscope-binding}"

if ! command -v aliyun >/dev/null 2>&1; then
  echo "[E001] aliyun CLI is not installed." >&2
  exit 1
fi

VERSION="$(aliyun version)"
echo "Alibaba Cloud CLI Version: $VERSION"

echo "Configured profiles:"
aliyun configure list

if ! aliyun configure list | grep -q "^${PROFILE}[[:space:]]"; then
  echo "[E003] Profile '${PROFILE}' not found." >&2
  exit 2
fi

echo "[OK] CLI is installed and profile '${PROFILE}' is registered."
