# Implementation Plan — ModelScope × Alibaba Cloud Account Binding

## 1. Detected Tools & Environment

- **OS / Arch**: macOS 27.3 (`Darwin` / `arm64`, Apple Silicon)
- **Shell**: `/bin/zsh`
- **Alibaba Cloud CLI (`aliyun`)**: Already installed at `/opt/homebrew/bin/aliyun` — **v3.5.4** (supports OAuth, STS, RAM, isolated profiles). No reinstallation needed.
- **Package Managers / Tooling**: `brew`, `curl`, `git`, `python3`, `node`, `npx` all present.
- **Browsers**: Google Chrome, Safari, Brave Browser + built-in Browser Automation subagent.
- **Existing CLI Config**: `~/.aliyun/` exists, `~/.aliyun/config.json` does **not** exist (no existing profiles to conflict with).
- **Environment Variables**: All `ALIBABA_CLOUD_*` and `MODELSCOPE_API_TOKEN` variables are `UNSET`.

## 2. Missing Dependencies

- None required for core CLI authentication and browser-based ModelScope binding.
- Optional (only if approved): `modelscope` Python SDK in an isolated `venv`, and official Alibaba Cloud Agent Skills (`@aliyun/alibabacloud-cli-guidance`, `@aliyun/alibabacloud-ram-permission-diagnose`).

## 3. Proposed Commands & Authentication Strategy

- **Recommended Auth Method**: `OAuth` (preferred #1; avoids static AccessKeys).
- **Isolated Profile**: `modelscope-binding`
- **Commands (executed only after approval)**:
  1. CLI OAuth Authentication:
     ```bash
     aliyun configure --profile modelscope-binding --mode OAuth --oauth-site-type <CN|INTL>
     ```
     *(If browser auto-open fails in terminal, fallback to `--no-browser` and open the official SignIn URL in the browser.)*
  2. Identity Verification (Layer 1):
     ```bash
     aliyun configure list
     aliyun sts GetCallerIdentity --profile modelscope-binding
     ```
  3. Read-Only RAM Permission Diagnostics:
     ```bash
     aliyun ram ListRoles --profile modelscope-binding
     aliyun ram ListPolicies --profile modelscope-binding --PolicyType Custom
     ```
     *(Checking specifically for `ProvisionExternalApplicationPolicy`, `VendorCrossAccountMODELSCOPERolePolicy`, and `VendorCrossAccountMODELSCOPERole` without creating or modifying anything automatically.)*

## 4. Permission Requirements (Per Official ModelScope Docs)

- **Main Account**: No pre-created custom policy needed; ModelScope's official OAuth consent flow automatically creates `VendorCrossAccountMODELSCOPERolePolicy` and `VendorCrossAccountMODELSCOPERole`.
- **RAM User**:
  - Binding requires custom policy `ProvisionExternalApplicationPolicy` (`ram:ProvisionExternalApplication` on `*`) attached by the Main Account.
  - Authorization requires `VendorCrossAccountMODELSCOPERolePolicy` and `VendorCrossAccountMODELSCOPERole` (trusting `acs:ram::1970854481833065:user/cosplay`).
  - **Guardrail**: Never attach `AdministratorAccess` or `AliyunRamFullAccess` automatically. Any RAM modification requires separate explicit approval.

## 5. Automated vs. Human-in-the-Loop Steps

| Step | Mode | Details |
| :--- | :--- | :--- |
| Environment discovery & docs research | Automated | Completed |
| CLI OAuth initialization (`aliyun configure`) | Hybrid | Agent initiates command; user completes login, MFA/passkey, and clicks Authorize |
| STS identity verification & RAM read-only audit | Automated | Executed via `aliyun` CLI on profile `modelscope-binding` |
| ModelScope login & "Bind to Alibaba Cloud" | Hybrid | Agent opens `https://modelscope.cn/` and locates binding status/button; user performs login, MFA/CAPTCHA, and final consent |
| 3-Layer validation, security audit & artifacts | Automated | Agent verifies CLI auth, binding state, service auth, checks for secret leaks, generates scripts/docs/reports |

## 6. Regional & Account Compatibility Restrictions

- ModelScope (`modelscope.cn`) primarily operates with **Alibaba Cloud China (`CN`)** accounts.
- Using **Alibaba Cloud International (`INTL`)** may be incompatible with certain ModelScope features or free quotas — we will verify compatibility explicitly before binding.
- Free API-Inference quotas on ModelScope require **Real-Name Verification (实名认证)** on Alibaba Cloud.
- 1:1 binding constraint: one Alibaba Cloud main account can only be bound to one ModelScope account.

## 7. Risks & Potential Costs

- **Risks**:
  - Binding the wrong Alibaba Cloud account (1:1 limit requires unbinding support if mistaken).
  - Confusing CN vs. INTL site types during OAuth login.
  - Granting excessive RAM privileges if manual RAM setup is rushed.
- **Costs**:
  - Account binding, CLI OAuth, STS `GetCallerIdentity`, and RAM read-only queries are **free (zero cost)**.
  - **No paid cloud services (PAI-DSW, FC, NAS, Model Studio paid inference) will be activated or provisioned.**

## 8. Rollback Strategy

- **CLI Profile**: Delete only the isolated profile via `aliyun configure delete --profile modelscope-binding` (preserves any other profiles).
- **Local Files**: Remove the isolated directory `modelscope-alibaba-cloud/`.
- **Account Binding / RAM**: No destructive unbinding or RAM deletion is performed automatically; manual unbinding/revocation steps are documented in `docs/rollback.md`.
