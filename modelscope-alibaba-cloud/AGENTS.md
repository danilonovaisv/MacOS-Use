# AGENTS.md — ModelScope × Alibaba Cloud Binding Workspace

## Purpose

This isolated directory holds documentation, diagnostic scripts, and sanitized execution artifacts for the ModelScope × Alibaba Cloud Account Binding and Authorization workflow.

## Security Constitution

1. **Zero Secret Exposure**: Never store AccessKeys, OAuth tokens, STS tokens, passwords, MFA codes, or session cookies in this directory.
2. **Profile Isolation**: Always target `--profile modelscope-binding`. Never modify pre-existing profiles without explicit approval.
3. **Least Privilege**: Never attach `AdministratorAccess` or `AliyunRamFullAccess` automatically.
4. **Zero Paid Resources**: Never activate billable Alibaba Cloud services (PAI-DSW, FC, NAS, paid inference) automatically.
5. **No Bypass**: Never bypass CAPTCHA, MFA, SMS, passkeys, real-name verification, or regional restrictions (`CN` vs. `INTL`).
6. **Sanitized Reports**: Always mask Account IDs (e.g., `5269********8100`) in artifacts and logs.
