# Authentication Guide — Alibaba Cloud CLI (`modelscope-binding`)

## Selected Strategy

- **Mode**: `OAuth` (preferred over static AccessKeys; issues short-lived STS tokens automatically).
- **Isolated Profile**: `modelscope-binding`
- **Observed Site Type**: `INTL` (`alibabacloud.com`)
- **Default Region**: `ap-southeast-1`

## Commands Executed

```bash
# 1. Interactive OAuth configuration (run by user in local terminal)
aliyun configure --profile modelscope-binding --mode OAuth --oauth-site-type CN
# Note: Browser login authenticated an Alibaba Cloud International (INTL) account (5269********8100).

# 2. Set default region so profile is marked Valid
aliyun configure set --profile modelscope-binding --region ap-southeast-1

# 3. Verify profile & STS identity
aliyun configure list
aliyun sts GetCallerIdentity --profile modelscope-binding
```

## Credential Separation

Do **not** confuse or treat these credentials as interchangeable:

| Credential | Scope |
| :--- | :--- |
| **Alibaba Cloud OAuth Token** | CLI browser session for `aliyun` (`~/.aliyun/config.json`) |
| **Alibaba Cloud STS Token** | Short-lived temporary token issued from OAuth or `AssumeRole` |
| **Alibaba Cloud AccessKey** | Static IAM key (avoid for Root/Main Account) |
| **ModelScope Access Token** | Token from `modelscope.cn/my/myaccesstoken` for ModelScope SDK/API |
| **Alibaba Cloud Model Studio API Key** | DashScope / Model Studio key on `alibabacloud.com` (official international alternative) |
