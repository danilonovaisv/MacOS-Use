#!/usr/bin/env bash
set -euo pipefail

PROFILE="${1:-modelscope-binding}"

if ! command -v aliyun >/dev/null 2>&1; then
  echo "[E001] aliyun CLI is not installed." >&2
  exit 1
fi

echo "Verifying STS caller identity for profile '${PROFILE}'..."
RAW_JSON="$(aliyun sts GetCallerIdentity --profile "$PROFILE")"

python3 - "$RAW_JSON" <<'PY'
import json, sys

data = json.loads(sys.argv[1])
def mask(val):
    if not val or len(val) <= 8:
        return "****"
    return f"{val[:4]}{'*' * (len(val) - 8)}{val[-4:]}"

account_id = data.get("AccountId", "")
arn = data.get("Arn", "")
if account_id and account_id in arn:
    arn = arn.replace(account_id, mask(account_id))

sanitized = {
    "AccountIdMasked": mask(account_id),
    "ArnMasked": arn,
    "IdentityType": data.get("IdentityType"),
    "RequestId": data.get("RequestId"),
}
print(json.dumps(sanitized, indent=2))
PY
