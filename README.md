# CoreTrust-Lab

Nghiên cứu CoreTrust / code-signing trên iOS 26–27 cho thiết bị của chính bạn.

Phạm vi: phân tích, patch-diff, và kiểm chứng giả thuyết trên máy thật. Repo này **không** chứa exploit payload hay bypass hoàn chỉnh; nó là nơi tập hợp ghi chú, công cụ phân tích và contract để tích hợp một bypass mới vào `MilTroll27` khi có PoC.

## Trạng thái hiện tại (2027-01)

| Bug | Loại | Trạng thái trên iOS 27.0.1 |
| --- | --- | --- |
| CVE-2022-26766 | CoreTrust root certificate validation | Đã vá từ lâu |
| CVE-2023-41991 | CoreTrust multiple signers (CMS SignerInfo) | Đã vá từ iOS 16.7 / 17.0.1 |
| CVE-2026-43813 | CloudAttestation code-signing enforcement | Không phải CoreTrust/entitlements, không đủ cho TrollStore |

Chưa có bug CoreTrust public nào cho iOS 26/27 tính đến thời điểm này.

## Layout

- `docs/known-bugs.md` — bảng bug đã biết, version vá, ghi chú.
- `docs/patchdiff-guide.md` — cách lấy CoreTrust từ IPSW và diff giữa các bản iOS.
- `tools/README.md` — contract cho signer mới (tương thích `fastPathSign`).
- `notes/` — ghi chú thử nghiệm trên thiết bị (build number, kết quả, log).

## Cách dùng khi có PoC

1. Viết signer mới tương thích CLI: `<signer> --entitlements <entitlements.plist> <binary>`.
2. Build thử: `FAST_PATH_SIGN=/path/to/signer make build_trollinstallerx` (hoặc `TARGET_CODESIGN=/path/to/signer` cho các target Theos).
3. Test trên máy thật, ghi build number (`kern.osversion`) và kết quả vào `notes/`.

## Pháp lý / đạo đức

Chỉ nghiên cứu trên thiết bị và tài khoản của bạn. Không phát tán bypass để cài phần mềm trái phép.
