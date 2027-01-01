# CoreTrust-Lab

**CoreTrust vulnerability research for iOS 27 — iPhone 12 Pro Max (A14 Bionic).**

| Target | Value |
|---|---|
| Device | iPhone 12 Pro Max |
| ProductType | `iPhone13,4` |
| SoC | A14 Bionic |
| Initial OS target | iOS 27.0.1 |
| Initial build target | `24A446` |

> Research status: this repository provides extraction, static triage, binary comparison and audit scaffolding. It does not claim that a CoreTrust bypass exists. A crash, string difference or changed instruction is not by itself a vulnerability.

## Research objectives

- Extract the correct CoreTrust component from verified IPSWs.
- Inventory Mach-O metadata, hashes and printable strings.
- Compare builds without discarding immediate operands or instruction changes.
- Audit CMS, signer, certificate-chain, CDHash and entitlement validation paths.
- Maintain reproducible evidence and distinguish observations from hypotheses.
- Run non-destructive parser tests against locally generated test inputs.

## Layout

```text
.
├── analyzer/          # static component inventory and binary comparison
├── auditors/          # audit checklists and structured review helpers
├── docs/              # methodology, attack surface and finding templates
├── tests/             # unit tests
├── .github/workflows/ # CI
└── README.md
```

## Setup

Python 3.10+:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Optional tools for deeper local analysis: `ipsw`, `file`, `llvm-objdump`, `llvm-readobj`, and an ARM64-capable disassembler. Pin and record tool versions in reports.

## Workflow

1. Obtain an IPSW from a trusted source.
2. Verify its product identifier is `iPhone13,4`; do not substitute iPhone13,3.
3. Record the IPSW SHA-256, version, build and extraction-tool version.
4. Extract the actual CoreTrust Mach-O/kext component.
5. Run the inventory and comparison tools.
6. Map relevant functions and review ARM64 control flow, bounds checks and error paths.
7. Audit validation boundaries using the checklists in `auditors/`.
8. Reproduce any suspected defect with a minimal, non-destructive test and preserve logs.
9. Report impact only after the security property violation is demonstrated.

## Evidence labels

- **OBSERVED** — directly measured and reproducible output.
- **HYPOTHESIS** — a plausible explanation awaiting validation.
- **CONFIRMED** — independently reproducible defect with demonstrated security impact.
- **NOT REPRODUCED** — the stated test did not reproduce the issue under recorded conditions.

## Safety and scope

Only analyze firmware and devices you own or are authorized to assess. This project intentionally excludes automated signature-bypass payloads, exploit-chain assembly, persistence and deployment against third-party devices. It is suitable for static research, controlled parser testing and responsible vulnerability reporting.

## Current conclusion

No working CoreTrust signature-validation bypass for iOS 27.0.1 on A14 is established by this repository. Findings must be backed by exact build identifiers, artifact hashes, function-level evidence and reproducible tests.

## License

MIT for original code and documentation. Apple firmware and third-party tools remain subject to their respective licenses.


## iOS diagnostic app

A sandboxed iOS diagnostic app can be built from `.github/workflows/build-ipa.yml`. It reports basic device and app metadata only; it cannot inspect the protected system CoreTrust binary or prove a signature-validation vulnerability. The workflow produces an unsigned IPA artifact that must be signed before installation on a stock iPhone.
