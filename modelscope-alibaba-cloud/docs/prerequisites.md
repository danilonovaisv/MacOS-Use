# Prerequisites

## Local Environment (Verified on macOS 27.3 / arm64)

- **Alibaba Cloud CLI (`aliyun`)**: v3.3.0+ required for OAuth mode (verified local version: **3.5.4** at `/opt/homebrew/bin/aliyun`).
- **Browser**: Graphical browser (Chrome/Safari/Brave) for OAuth login and ModelScope web binding.
- **Utilities**: `curl`, `git`, `python3`.

## Account Prerequisites (Per Official ModelScope Documentation)

1. **ModelScope Account**: Active account on `https://modelscope.cn/`.
2. **Alibaba Cloud China (`CN` / `aliyun.com`) Account**:
   - Required by ModelScope's official OAuth callback (`https://signin.aliyun.com/oauth2/v1/auth` -> `https://auth.modelscope.cn/api/v1/auth/aliyun/oauth/callback/aliyun`).
   - **Real-Name Verification (实名认证)** on Alibaba Cloud China is required to unlock free API-Inference quotas and cloud services.
   - **Important**: Alibaba Cloud International (`alibabacloud.com` / `INTL`) accounts are a separate identity domain and are **not** offered as a login target in ModelScope.cn's binding flow.
3. **1:1 Binding Constraint**: One Alibaba Cloud main account can only be bound to one ModelScope account.
