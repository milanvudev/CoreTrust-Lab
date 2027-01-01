# Methodology

## Target identity

Initial target: iPhone 12 Pro Max, ProductType `iPhone13,4`, A14 Bionic, iOS 27.0.1 build `24A446`. Validate all identifiers from the IPSW metadata; never infer the target solely from a marketing name.

## Provenance required for every artifact

- IPSW source and retrieval date
- ProductType, version and build
- IPSW SHA-256
- Extraction utility and exact version
- Extraction command and resulting component path
- CoreTrust component SHA-256
- Analysis tool versions and commands

## Static analysis sequence

1. Identify the actual CoreTrust component and verify its Mach-O/container type.
2. Inventory load commands, segments, sections, symbols and function starts using a validated parser.
3. Map functions across builds using multiple signals, not function index alone.
4. Disassemble ARM64 and retain all immediate operands.
5. Review changed basic blocks and callers/callees.
6. Trace input validation, length arithmetic, signer matching and trust decisions.
7. Form a hypothesis with an explicit security invariant.
8. Test with non-destructive, locally generated inputs and negative controls.
9. Mark as confirmed only when the violation is reproducible and security impact is demonstrated.

## A14 caution

Do not transfer offsets or assumptions from a different SoC. Confirm the hardware-specific firmware, architecture and security mitigations. Keep CoreTrust policy analysis distinct from kernel exploitability, PAC/PPL and SPTM research.

## False-positive controls

A string change, function-size change, panic, timeout or parser rejection is not sufficient evidence of a bypass. Check whether the input reaches the relevant function, whether the result affects a real trust decision and whether the behavior differs from expected fail-closed handling.
