#!/usr/bin/env bash
set -euo pipefail

PROFILE="${1:-modelscope-binding}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=== Layer 01: CLI Authentication & Identity ==="
"$SCRIPT_DIR/verify-cli.sh" "$PROFILE"
"$SCRIPT_DIR/verify-identity.sh" "$PROFILE"

echo "=== Layer 03 (Partial CLI Check): ModelScope RAM Role & Policy Presence ==="
ROLES_JSON="$(aliyun ram ListRoles --profile "$PROFILE")"
POLICIES_JSON="$(aliyun ram ListPolicies --profile "$PROFILE" --PolicyType Custom)"

python3 - "$ROLES_JSON" "$POLICIES_JSON" <<'PY'
import json, sys

roles = [r.get("RoleName") for r in json.loads(sys.argv[1]).get("Roles", {}).get("Role", [])]
policies = [p.get("PolicyName") for p in json.loads(sys.argv[2]).get("Policies", {}).get("Policy", [])]

role_ok = "VendorCrossAccountMODELSCOPERole" in roles
policy_ok = "VendorCrossAccountMODELSCOPERolePolicy" in policies

print(f"VendorCrossAccountMODELSCOPERole present: {role_ok}")
print(f"VendorCrossAccountMODELSCOPERolePolicy present: {policy_ok}")
print("Note: Layer 02 (ModelScope Account Binding) must be verified in https://modelscope.cn/my/settings/account.")

if not (role_ok and policy_ok):
    sys.exit(10)
PY
