# ModelScope × Alibaba Cloud Integration Workspace

Isolated operational workspace for configuring, diagnosing, and validating the **Alibaba Cloud CLI (`aliyun`)** and **ModelScope (`modelscope.cn`) Account Binding and Authorization** workflow on macOS (Apple Silicon).

## Current Status

- **Execution Status**: `BLOCKED` (`BLOCKED: ACCOUNT_COMPATIBILITY` — `E006` / `E007`)
- **Layer 01 — CLI Authentication**: **VERIFIED** (`modelscope-binding`, `OAuth@INTL`, `ap-southeast-1`, Account `5269********8100`, `IdentityType: Account`)
- **Layer 02 — Account Binding**: **BLOCKED** — ModelScope (`modelscope.cn`) OAuth binding redirects exclusively to **Alibaba Cloud China (`account.aliyun.com` / `signin.aliyun.com`)**, while the authenticated account (`5269********8100`, Brazil) is **Alibaba Cloud International (`alibabacloud.com` / `INTL`)**.
- **Layer 03 — Service Authorization**: **UNVERIFIED** (blocked by Layer 02; `VendorCrossAccountMODELSCOPERole` and `VendorCrossAccountMODELSCOPERolePolicy` are not present).

## Structure

- [docs/official-references.md](docs/official-references.md) — Inspected official ModelScope & Alibaba Cloud references
- [docs/prerequisites.md](docs/prerequisites.md) — Local environment and account prerequisites
- [docs/implementation-plan.md](docs/implementation-plan.md) — Approved implementation plan
- [docs/authentication.md](docs/authentication.md) — OAuth profile setup (`modelscope-binding`)
- [docs/account-binding.md](docs/account-binding.md) — ModelScope binding flow & CN vs. INTL compatibility findings
- [docs/ram-authorization.md](docs/ram-authorization.md) — Main Account & RAM User policy/role requirements
- [docs/troubleshooting.md](docs/troubleshooting.md) — Error codes (`E001`–`E014`) and remediation
- [docs/rollback.md](docs/rollback.md) — Safe rollback instructions
- [scripts/](scripts/) — Executable, idempotent validation scripts for macOS/Linux
- [artifacts/](artifacts/) — Structured JSON reports and [final-report.md](artifacts/final-report.md)
