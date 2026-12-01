# ModelScope Account Binding — Observed Flow & Compatibility Blocker

## Observed State

- **ModelScope Account**: `danilonovaisv` (authenticated on `https://modelscope.cn/my/settings/account`)
- **Current Binding Status**: **UNBOUND** (`Account not bound`)
- **Notice Shown on ModelScope**:
  > *"Welcome to ModelScope community! If you can register with a mainland China +86 phone number, you'll have access to our full-fledged services."*

## Initiated Official Binding Flow

1. Navigated to `https://modelscope.cn/my/settings/account` -> `Basic Information` -> `Alibaba Cloud` -> clicked **Bind Now**.
2. Landed on `https://modelscope.cn/auth/platform/open` (`Bind to Alibaba Cloud` / `Alibaba Cloud real-name authentication`).
3. Clicked **Link your Alibaba Cloud account to get free resources**.
4. Redirected exclusively to **Alibaba Cloud China (`CN` / `aliyun.com`)**:
   - `https://signin.aliyun.com/oauth2/v1/auth?signin_strategy=force_account&access_type=offline&prompt=admin_consent&response_type=code&client_id=4461761566237141912&...&redirect_uri=https://auth.modelscope.cn/api/v1/auth/aliyun/oauth/callback/aliyun`
   - Login page: `https://account.aliyun.com/login/login.htm?...`
   - No International (`alibabacloud.com`) login option was offered.

## Compatibility Assessment (`BLOCKED: ACCOUNT_COMPATIBILITY`)

- **Authenticated CLI Account**: `5269********8100` — **Alibaba Cloud International (`INTL` / Brazil)**.
- **ModelScope.cn Requirement**: **Alibaba Cloud China (`CN` / `aliyun.com`)** account + **Real-Name Verification (实名认证)**.
- **Result**: `BLOCKED: ACCOUNT_COMPATIBILITY` (`E006` / `E007`).

## Official Alternatives

1. **If you have a separate Alibaba Cloud China (`aliyun.com`) account**: Log in directly on the open `account.aliyun.com` tab, complete OAuth consent, and re-authenticate the CLI profile with `--oauth-site-type CN`.
2. **If you only have an Alibaba Cloud International (`alibabacloud.com`, Brazil) account**: Use **Alibaba Cloud Model Studio (DashScope International)** directly on `https://www.alibabacloud.com/` (already compatible with your `INTL` account `5269********8100` and `aliyun bl` extension) instead of ModelScope.cn's CN-bound cloud services.
