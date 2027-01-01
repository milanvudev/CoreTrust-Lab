# Automated firmware extraction

This workflow is a first-stage, reproducible extraction pipeline for the target iPhone 12 Pro Max (ProductType `iPhone13,4`).

## Run

Open Actions → **CoreTrust firmware extraction** → Run workflow. Defaults target iOS 27.0.1 build 24A446. The workflow asks AppleDB for the IPSW URL, checks the returned firmware metadata, then uses `ipsw extract --remote --files --ranged` to retrieve filesystem paths matching CoreTrust. This avoids downloading the full multi-gigabyte IPSW where remote ranged extraction is supported.

## Output

The artifact contains extracted matching files and `coretrust-inventory.json` with file size, SHA-256, Mach-O magic and relevant printable strings. Preserve the artifact and workflow log as evidence.

## Important limits

- A missing match can mean the component path is in a different image, encrypted/not exposed by ranged extraction, or named differently; it is not evidence that CoreTrust is absent.
- The inventory is triage, not disassembly and not a vulnerability finding.
- No signature-bypass payloads are generated or run.
- Verify the actual build in the log before interpreting any result.
