#!/usr/bin/env bash
set -euo pipefail

echo "=== Preflight Check: ModelScope x Alibaba Cloud ==="
echo "OS: $(uname -s) ($(uname -m))"
echo "Shell: ${SHELL:-unknown}"

MISSING=0
for tool in aliyun curl git python3; do
  if command -v "$tool" >/dev/null 2>&1; then
    echo "[OK] $tool: $(command -v "$tool")"
  else
    echo "[MISSING] $tool"
    MISSING=1
  fi
done

if [ -d "$HOME/.aliyun" ]; then
  echo "[OK] ~/.aliyun exists (perms: $(stat -f '%Sp' "$HOME/.aliyun" 2>/dev/null || stat -c '%A' "$HOME/.aliyun" 2>/dev/null || echo 'unknown'))"
else
  echo "[INFO] ~/.aliyun does not exist yet"
fi

for var in ALIBABA_CLOUD_ACCESS_KEY_ID ALIBABA_CLOUD_ACCESS_KEY_SECRET ALIBABA_CLOUD_SECURITY_TOKEN ALIBABA_CLOUD_REGION_ID MODELSCOPE_API_TOKEN; do
  if [ -n "${!var:-}" ]; then
    echo "[INFO] $var=SET"
  else
    echo "[INFO] $var=UNSET"
  fi
done

exit "$MISSING"
