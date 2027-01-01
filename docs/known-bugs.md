# Known CoreTrust / code-signing bugs

| CVE | Mô tả | Vuln | Fixed | Ghi chú |
| --- | --- | --- | --- | --- |
| CVE-2022-26766 | CoreTrust chấp nhận root certificate tự tạo | iOS < 15 (một số bản) | iOS 15 | TrollStore 1 dùng bug này |
| CVE-2023-41991 | CoreTrust validate sai CMS blob có nhiều signer: lấy policy flag từ signer App Store nhưng cdhash từ signer thứ hai | iOS 14.0b2–16.6.1, 17.0 | iOS 16.7, 17.0.1 | TrollStore 2 / `fastPathSign` hiện tại dùng bug này |
| CVE-2026-43813 | CloudAttestation bypass code-signing enforcement | iOS 26.6 | iOS 26.6.1? | Không phải CoreTrust, không cấp arbitrary entitlements |

## Vì sao CVE-2023-41991 không còn dùng được trên iOS 27

`Exploits/fastPathSign/src/coretrust_bug.c` tạo superblob gồm:
- `CSSLOT_CODEDIRECTORY` = App Store `CodeDirectory` (SHA1) từ `Templates/AppStoreCodeDirectory.h`
- `CSSLOT_ALTERNATE_CODEDIRECTORIES` = `CodeDirectory` SHA256 thật của binary
- `CSSLOT_SIGNATURESLOT` = CMS `SignedData` có 2 signer, gắn OID `1.2.840.113635.100.9.1` (plist cdhashes) và `1.2.840.113635.100.9.2` (DER cdhashes)

Apple đã vá việc chọn sai signer/cdhash từ 17.0.1, nên trên iOS 27.0.1 binary không được coi là App Store-signed → mất `platform-application`, `persona-mgmt`, v.v. → `posix_spawn` persona root trả `EPERM (1)`.

## Hướng tìm bug mới

- Diff `CoreTrust` giữa iOS 27.0 và 27.0.1 (và 26.6.1 `23G82` nếu còn liên quan).
- Quan tâm: vòng lặp signer trong CMS `SignedData`, chọn `CodeDirectory` nào để tính cdhash, policy flag nào được set, xử lý `SignerInfo` unsigned attributes.
- Kiểm chứng trên máy thật: ký 1 binary test với entitlements vô hại (`get-task-allow` hoặc `platform-application`) rồi xem có launch/entitlement không.
