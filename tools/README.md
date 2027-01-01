# Tools

## Signer contract

Bypass mới phải là 1 binary chạy trên macOS build (GitHub Actions), CLI tương thích:

```
<signer> --entitlements <entitlements.plist> <path-to-macho>
```

Nó phải:
1. Adhoc sign binary với entitlements (giữ nguyên entitlements trong superblob).
2. Áp dụng bypass CoreTrust để binary được coi là App Store-signed.
3. Exit code 0 khi thành công.

## Tích hợp vào MilTroll27

- TrollInstallerX app: `FAST_PATH_SIGN=/path/to/signer` trong `TrollInstallerX/build.sh`.
- Theos targets (TrollStore, RootHelper, TrollHelper): `TARGET_CODESIGN=/path/to/signer` (đã đổi sang `?=` để override được).
- Nếu CLI khác, chỉnh `*_CODESIGN_FLAGS` trong Makefile tương ứng.

## Kiểm tra nhanh trên device

- Build number: `sysctl kern.osversion` (ghi vào notes).
- Entitlements thực tế: `ldid -e <binary>` (nếu có) hoặc app tự in `SecTaskCopyValueForEntitlement`.
- Spawn root: log `posix_spawn failed: <errno>` từ `run_binary_root` — `1` = EPERM (thiếu persona-mgmt hiệu lực).
