# Patch-diff CoreTrust giữa các bản iOS

Mục tiêu: tìm thay đổi trong CoreTrust giữa bản còn bug và bản đã vá, hoặc giữa 27.0 và 27.0.1.

## 1. Lấy binary CoreTrust

CoreTrust nằm trong kernelcache (kext `com.apple.CoreTrust` / code signature validation). Cách lấy:

- Dùng `ipsw` (github.com/blacktop/ipsw):
  - `ipsw download ipsw --device iPhone12,1 --build 24A446` (27.0.1)
  - `ipsw extract --kernel kernelcache.release.iPhone12,1 <ipsw>` hoặc `ipsw kernel extract`
- Hoặc giải nén IPSW (zip) → `kernelcache.release.*` → dùng `ipsw kernel dec` / `img4` để lấy Mach-O.

Với iOS 26.6.1 (`23G82`) làm mốc "còn hỗ trợ" nếu cần so sánh.

## 2. Diff

- Mở 2 kernelcache trong Ghidra/Binary Ninja, hoặc dùng BinDiff/Diaphora trên `CoreTrust` kext.
- Hàm cần chú ý (tên có thể khác theo version): validate CMS `SignedData`, duyệt `SignerInfo`, chọn `CodeDirectory`, set policy flags (`kSecCodeSignatureHost`, App Store flag).
- So sánh: số signer được duyệt, điều kiện dừng vòng lặp, hash nào được trả về AMFI, flag nào được set khi có nhiều signer.

## 3. Giả thuyết cần test

- Nhiều hơn 2 signer trong CMS.
- `SignerInfo` với unsigned attributes khác thứ tự / OID lạ.
- `CodeDirectory` SHA1 vs SHA256 chọn sai slot.
- Certificate chain kết thúc ở root khác nhưng vẫn được classify App Store.
- `cdhashes` trong attribute `1.2.840.113635.100.9.1/.9.2` bị truncate/duplicate.

## 4. Ghi kết quả

Mỗi thử nghiệm ghi vào `notes/<date>-<device>-<build>.md`: build number, binary test, entitlements, kết quả (`posix_spawn` errno, launch OK/kill, `ldid -e` output).
