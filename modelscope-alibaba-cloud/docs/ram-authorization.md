# RAM Authorization Requirements & Diagnostics

## Diagnostic Results (Account `5269********8100`, `IdentityType: Account`)

Read-only queries executed on profile `modelscope-binding`:

- `aliyun ram ListRoles --profile modelscope-binding`
  - Found: `AliyunServiceRoleForAccessAnalyzer`, `AliyunServiceRoleForResourceMetaCenter`
  - Missing: `VendorCrossAccountMODELSCOPERole`
- `aliyun ram ListPolicies --profile modelscope-binding --PolicyType Custom`
  - Found: `[]` (no custom policies)
  - Missing: `VendorCrossAccountMODELSCOPERolePolicy`

## Official ModelScope RAM Requirements

### Main Account (Current IdentityType: `Account`)
- Does **not** require `ProvisionExternalApplicationPolicy`.
- During official ModelScope authorization (Section 1.2 of official doc), ModelScope automatically creates:
  - Policy: `VendorCrossAccountMODELSCOPERolePolicy`
  - Role: `VendorCrossAccountMODELSCOPERole` (trusting `acs:ram::1970854481833065:user/cosplay` via `sts:AssumeRole`).

### RAM User (Reference Only)
- Requires Main Account to create `ProvisionExternalApplicationPolicy` (`ram:ProvisionExternalApplication` on `*`) and attach it to the RAM user.
- Requires `VendorCrossAccountMODELSCOPERolePolicy` and `VendorCrossAccountMODELSCOPERole` (either auto-created by Main Account or manually created per official JSON).

## Guardrails Enforced

- Zero RAM roles or policies were created or modified automatically.
- `AdministratorAccess` and `AliyunRamFullAccess` were **not** attached.
