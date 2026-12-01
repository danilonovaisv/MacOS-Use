# Rollback Strategy

No destructive rollback is executed automatically. Use the exact steps below only if you want to revert local changes.

## Recorded Changes

1. **Alibaba Cloud CLI Profile Created/Updated**:
   - Profile: `modelscope-binding` in `~/.aliyun/config.json` (`mode: OAuth`, `siteType: INTL`, `region: ap-southeast-1`).
   - No pre-existing profiles were modified or deleted.
2. **Local Files Generated**:
   - Isolated folder: `/Users/danilonovais/MacOS-Use/modelscope-alibaba-cloud/`
3. **Cloud / RAM / ModelScope Changes**:
   - **None**. Zero RAM roles, RAM policies, billable resources, or account bindings were created or altered.

## Rollback Commands (Manual, Only If Desired)

```bash
# 1. Remove ONLY the isolated CLI profile (preserves all other profiles)
aliyun configure delete --profile modelscope-binding

# 2. Verify removal
aliyun configure list

# 3. (Optional) Remove the isolated documentation/artifacts workspace
rm -rf /Users/danilonovais/MacOS-Use/modelscope-alibaba-cloud
```
