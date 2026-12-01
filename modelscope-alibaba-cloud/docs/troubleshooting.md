# Troubleshooting Guide

| Internal Code | Category | Observed / Remediation |
| :--- | :--- | :--- |
| `E001` | CLI unavailable | Install via `brew install aliyun-cli` (not needed; v3.5.4 installed). |
| `E003` | Invalid auth / empty region | Run `aliyun configure set --profile modelscope-binding --region ap-southeast-1`. |
| `E006` | **Account compatibility (ACTIVE)** | Authenticated account `5269********8100` is Alibaba Cloud International (`INTL`, Brazil), whereas `modelscope.cn` redirects strictly to Alibaba Cloud China (`aliyun.com`). Use a CN account for ModelScope.cn binding, or use Alibaba Cloud Model Studio International (`alibabacloud.com`) with your `INTL` account. |
| `E007` | **Regional restriction (ACTIVE)** | ModelScope.cn states full services require a mainland China `+86` phone number and CN real-name verification. Do not attempt to bypass regional/identity rules. |
| `E009` | Consent pending / OAuth timeout | Observed on first CLI OAuth attempt (5-minute callback timeout); resolved by running `aliyun configure` directly in local terminal. |
| `E011` | Real-name verification pending | Required on Alibaba Cloud CN after binding to unlock free ModelScope API quotas. |
| `E014` | Authorization not confirmed | `VendorCrossAccountMODELSCOPERole` and `VendorCrossAccountMODELSCOPERolePolicy` are absent until ModelScope binding & consent succeed. |
