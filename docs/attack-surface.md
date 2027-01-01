# CoreTrust attack surface — iOS 26/27

Tổng hợp từ public research (Linus Henze / zhuowei writeup, sigreturn, xnu headers).

## CoreTrust hoạt động thế nào

- AMFI gọi `CTEvaluateAMFICodeSignatureCMS` (kernel, trong `CoreTrust.kext`).
- CoreTrust parse CMS `SignedData` → build X.509 chain → `X509ChainCheckPathWithOptions`:
  - `policy_flags = AND(policy_flags của mọi cert trong chain)`
  - mỗi cert: `X509CertificateCheckSignature` với cert kế tiếp
  - root phải là Apple root đã biết (`X509PolicySetFlagsForRoot` hardcode flags cho root quen)
  - sau CVE-2022-26766: root được check đúng, không nhận root tự tạo
- `X509CertificateParseImplicit`: map **OID extension trong cert → policy_flags**.
- Trả `policy_flags` về AMFI → quyết định trust level / App Store fast path / entitlement gating.
- CoreTrust **không** check entitlements — chỉ phân loại signer. Entitlement enforcement ở AMFI/userspace dựa trên flags.

## Policy flags liên quan iOS (xnu `EXTERNAL_HEADERS/CoreTrust/CTEvaluate.h`)

| Flag | Bit | Ý nghĩa |
| --- | --- | --- |
| `CORETRUST_POLICY_IPHONE_DEVELOPER` | 1<<7 | iOS developer signed |
| `CORETRUST_POLICY_IPHONE_APP_PROD` | 1<<8 | iOS App Store production |
| `CORETRUST_POLICY_IPHONE_APP_DEV` | 1<<9 | iOS App Store dev |
| `CORETRUST_POLICY_TEST_FLIGHT_PROD` | 1<<14 | TestFlight |
| `CORETRUST_POLICY_IPHONE_DISTRIBUTION` | 1<<16 | Ad-hoc/enterprise distribution |

## OID đã biết

| OID | Vai trò |
| --- | --- |
| `1.2.840.113635.100.6.1.3` | iPhone app signing leaf (fakeiphonecert) |
| `1.2.840.113635.100.6.2.18` | iPhone platform/root OID (fakeiphonecert) |
| `1.2.840.113635.100.6.22` | macOS platform (`CTOidAppleMacPlatform`) |
| `1.2.840.113635.100.9.1` | CMS signed attr: cdhashes dạng plist |
| `1.2.840.113635.100.9.2` | CMS signed attr: cdhashes dạng DER |

Nguồn cert giả mẫu: `zhuowei/CoreTrustDemo` (`badcert/`, `fakeiphonecert/` — `makecerts.sh` inject OID vào root/intermediate/leaf).

## Giả thuyết cần test (theo độ ưu tiên)

### H1 — OID flag injection (lead từ phân tích tĩnh iOS 26x, chưa verify)

Repo `zeroxjf/CoreTrust-OID-Bypass` (đã xóa/private) từng mô tả: CoreTrust trên iOS 17x/26x "sets policy flags" từ OID — nghi vấn flag được lấy từ cert attacker-controlled mà không AND đúng trên toàn chain đã validate.

Test: chain cert tự tạo nhưng **leaf/intermediate mang OID iPhone app/platform** + CMS SignedData. Ký binary test, spawn với entitlement vô hại, xem AMFI có set App Store fast path không.
- Rào cản: root phải là Apple root → cần chain thật. Biến thể: chèn cert OID vào `certificates` của CMS (SignerInfo) xem chain builder có pick nhầm không.
- Ghi chú: `policy_flags = AND` → thêm cert chỉ *xóa* bit; bug chỉ có nếu flag lấy từ leaf/1 cert đơn lẻ hoặc OR ở đâu đó.

### H2 — Biến thể multi-signer sau CVE-2023-41991

Fix 41991 chọn signer nào làm cdhash. Test các biến thể:
- 3+ SignerInfo, thứ tự đảo
- cdhashes OID `.9.1` (plist) vs `.9.2` (DER) đặt ở signer khác nhau
- attr trong signed vs unsigned attributes
- `certificates` SET chứa cert lạ xen giữa chain thật

### H3 — Superblob slot confusion

- SHA1 `CodeDirectory` slot vs SHA256 slot vs `CSSLOT_ALTERNATE_CODEDIRECTORIES`
- Entitlements: `CSSLOT_ENTITLEMENTS` (XML) vs `CSSLOT_DER_ENTITLEMENTS` — parse khác nhau?
- Requirements slot, `CSMAGIC_EMBEDDED_SIGNATURE`, multiple superblobs
- cdhash tính trên slot nào khi nhiều CodeDirectory

### H4 — Bug parsing trong xnu (open source, audit được ngay)

Code parse superblob/CodeDirectory/cs_blob nằm trong xnu public:
- `bsd/kern/kern_cs.c` — exec/validation path, `cs_validate_page`, vnode_check_signature
- `EXTERNAL_HEADERS/coretrust/CTEvaluate.h` — API + flags
- Tìm `csd_superblob_*`, `CS_SuperBlob`, `ubc_cs_blob` trong source

Diff `xnu-12377.1.9` (iOS 26.0) → `xnu-12377.121.6` (iOS 26.x mới nhất) trên các file cs-* để tìm security fix → suy ra bug đã vá (và bug tương tự còn sót).

## Cách kiểm chứng trên máy thật

1. Ký binary test nhỏ (static, không entitlements trước) bằng candidate signer.
2. Spawn/exec → quan sát: launch OK? `posix_spawn` errno? `Killed: 9`?
3. Thêm entitlement `get-task-allow`/`platform-application` → check `ldid -e` hoặc app in entitlement thực tế.
4. Ghi mọi kết quả vào `notes/` kèm `kern.osversion`.
