# Official References — ModelScope × Alibaba Cloud Binding

## Inspected Official Documentation

1. **ModelScope — Alibaba Cloud Account Binding and Authorization Tutorial**
   - URL: https://modelscope.cn/docs/accounts/aliyun-binding-and-authorization
   - Original Title: 阿里云账号绑定与授权教程
   - Key Findings:
     - Binding is a browser-based OAuth/authorization workflow (no public CLI binding API).
     - **Main Account Flow (Section 1)**:
       - 1.1 Binding: Avatar menu -> "Bind Alibaba Cloud Account" / "Bind Now" -> Alibaba Cloud login -> check all authorization checkboxes -> confirm.
       - 1.2 ModelScope Authorization: Service page -> "Go Authorize" -> Alibaba Cloud authorization page -> confirm. Automatically creates `VendorCrossAccountMODELSCOPERolePolicy` and `VendorCrossAccountMODELSCOPERole`.
       - 1.3 Service Activation (optional, may incur cloud fees if instances are created): "Activate and Authorize".
     - **RAM Account Flow (Section 2)**:
       - 2.1 Binding prerequisite: Main account creates custom policy `ProvisionExternalApplicationPolicy` granting `ram:ProvisionExternalApplication` on `*` and attaches it to the RAM user.
       - 2.2 Authorization prerequisite: Either main account already completed 1.2 (Method 1, automatic) OR main account manually creates `VendorCrossAccountMODELSCOPERolePolicy` and `VendorCrossAccountMODELSCOPERole` trusting `acs:ram::1970854481833065:user/cosplay` via `sts:AssumeRole` (Method 2). Note: policies created before March 15, 2025 must be updated/re-bound.
       - 2.3 Cloud service usage (PAI-DSW, FC, NAS): Requires service-specific roles (e.g., `AliyunFcDefaultRole` / `AliyunServiceRoleForFC` / `AliyunFCServerlessDevsRole`).

2. **Alibaba Cloud CLI — Official Documentation & Credentials**
   - URLs:
     - https://www.alibabacloud.com/help/en/cli/
     - https://www.alibabacloud.com/help/en/cli/configure-credentials/
     - https://github.com/aliyun/aliyun-cli
   - Context7 Library ID Resolved: `/websites/help_aliyun_zh_cli` (742 snippets, High reputation)
   - Key Findings:
     - Installed local version `3.5.4` supports `--mode OAuth` (available since v3.3.0+), `--oauth-site-type CN|INTL`, `--no-browser`, and isolated `--profile modelscope-binding`.
     - `aliyun configure set` cannot initialize OAuth; interactive `aliyun configure --mode OAuth --profile modelscope-binding` is mandatory.
     - Identity verification: `aliyun sts GetCallerIdentity --profile modelscope-binding` (or kebab-case `aliyun sts get-caller-identity --profile modelscope-binding`).

3. **ModelScope Library (Context7)**
   - Context7 Library ID Resolved: `/modelscope/modelscope` (4508 snippets, High reputation)

4. **Official Alibaba Cloud Agent Skills (Optional)**
   - Repository: https://github.com/aliyun/alibabacloud-aiops-skills
   - Skills:
     - `@aliyun/alibabacloud-cli-guidance` (https://modelscope.cn/skills/@aliyun/alibabacloud-cli-guidance)
     - `@aliyun/alibabacloud-ram-permission-diagnose` (https://modelscope.cn/skills/@aliyun/alibabacloud-ram-permission-diagnose)
   - Complementary only; not mandatory for account binding.

## Documented Limitations

- No official CLI API exists to bind a ModelScope account to an Alibaba Cloud account; browser-assisted human consent is mandatory.
- Free ModelScope API inference quotas and certain cloud features require Alibaba Cloud **Real-Name Verification (实名认证)** and typically an Alibaba Cloud China (`CN`) account.
- One Alibaba Cloud main account can only be bound to one ModelScope account.
