# xnu diff findings — iOS 26.0 → 26.x (xnu-12377.1.9 → xnu-12377.121.6)

Diff source công khai, không cần IPSW. File trọng tâm: `bsd/kern/ubc_subr.c`.

## File thay đổi liên quan code signing

| File | Thay đổi |
| --- | --- |
| `bsd/kern/ubc_subr.c` | +`primary_cd_exists` check; refactor vnode pager; **OSEntitlements v1→v2 (CEContext_t)** |
| `bsd/sys/code_signing.h`, `code_signing_internal.h` | `CEQueryContext_t*` → `const CEContext_t**` |
| `libkern/libkern/amfi/amfi.h` | `OSENTITLEMENTS_INTERFACE_VERSION` 1→2; `TRUST_CACHE_INTERFACE_VERSION` 3→4 (+`queryGetUUID`); thêm MTE hooks |
| `EXTERNAL_HEADERS/CoreTrust/CTEvaluate.h` | +3 policy flags: `BAA_SEP_APP`(45), `MAC_APP_STORE_DEV`(46), `MAC_PLATFORM_QA`(47) |
| `bsd/kern/kern_trustcache.c` | `kalloc_type` flag `Z_WAITOK_ZERO` → `Z_WAITOK_ZERO_NOFAIL` |
| `bsd/kern/code_signing/ppl.c`, `txm.c` | signature `ce_ctx` type change; txm không liên quan signing |

## Finding 1 — `primary_cd_exists` (hardening mới)

`cs_validate_csblob` trước đây chấp nhận superblob **không có** entry `CSSLOT_CODEDIRECTORY` (type 0) miễn là có CodeDirectory ở alternate slots (`*rcd != NULL`). Bản mới reject `missing primary code directory`.

→ Apple đã vá một edge case về slot semantics. Cần check iOS **27.0 vs 27.0.1** có khác nhau ở đây không (diff kernelcache, xem mục patchdiff-guide) — nếu 27.0 thiếu check này thì đó là differential đáng test.

## Finding 2 — OSEntitlements V2 / CoreEntitlements context

`accelerate_entitlement_queries()` (ubc_subr.c ~4430):

- `csm_accelerate_entitlements(csb_csm_obj, &ce_ctx)` → AMFI/CSD trả về `CEContext_t` (CoreEntitlements V2 context)
- `amfi->OSEntitlements.adjustContext(entitlements_blob, cs_blob, ce_ctx)` — AMFI chỉnh context
- fallback: `libCoreEntitlements->contextGetLegacyContext(ce_ctx, &ce_legacy_ctx)` rồi `adjustContextWithMonitor`

Entitlement evaluation giờ đi qua **CoreEntitlements** (closed-source, headers public ở `EXTERNAL_HEADERS/CoreEntitlements/`: `CoreEntitlements.h`, `Serialization.h`, `der_vm.h`...). Parsing DER entitlements (`CSMAGIC_EMBEDDED_DER_ENTITLEMENTS`) + XML entitlements → CEContext là code mới, phức tạp → **attack surface mới** cho iOS 26/27.

## Finding 3 — Kernel parser surface (audit tay)

`osfmk/kern/cs_blobs.h` + `bsd/kern/ubc_subr.c` — reachable bởi mọi `execve` trước khi CoreTrust chạy:

- `csblob_find_blob_bytes`: index entry `offset` **không** bị check `>= header + count*sizeof(index)` → blob overlap/index-array overlap có thể xảy ra; SIGNATURESLOT/IDENTIFICATION/TICKETSLOT không được check magic trong `cs_validate_csblob` (chỉ CD/entitlements/constraints được check).
- `hashes()` scatter path: comment `XXX check that basees doesn't overlap` / `targetOffset doesn't overlap` — scatter array không verify overlap; `hashindex` tích lũy `scount` không check `hashindex + scount <= nCodeSlots`.
- `find_special_slot`: dựa vào `hashOffset - slot*hashSize`, đã được bound bởi check `nSpecialSlots` nhưng slot region có thể trỏ vào CD header.

Bug memory-safety ở đây = kernel bug trigger được bằng app exec binary crafted — không cần CoreTrust bypass.

## Việc tiếp theo

1. Diff kernelcache iOS **27.0 vs 27.0.1** (cần IPSW ~8GB mỗi bản, `ipsw` tool) — tìm fix trong CoreTrust/AMFI/ubc_subr.
2. Audit `CoreEntitlements` DER parser (closed) qua kernelcache decompile — so sánh 26.x vs 27.
3. Viết mutator CMS/superblob (mở rộng `fastPathSign`/ChOma) để fuzz `cs_validate_csblob`/`hashes()` trên device thật.
