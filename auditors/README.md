# Audit workstreams

These checklists identify code paths to inspect. They are not exploit recipes and do not imply that a defect exists.

## CMS / ASN.1 / DER

- Confirm parser rejects truncated, overlong and inconsistent length encodings.
- Check integer overflow and allocation-size calculations.
- Compare declared element counts with actual parsed elements.
- Check duplicate or ambiguous fields are rejected consistently.
- Trace parse errors to fail-closed behavior.

## Signer and certificate chain

- Verify every signer is bound to the intended signed content.
- Check signer-to-certificate matching is unambiguous.
- Review chain-building limits, path constraints and trust-anchor selection.
- Confirm unsupported critical extensions fail closed.
- Review alternate-chain and duplicate-certificate handling.

## CDHash and code identity

- Trace the exact bytes hashed and the digest algorithm selected.
- Check slice selection and architecture handling.
- Verify the identity used for policy decisions is the same identity that was validated.
- Review length, offset and integer-boundary handling.

## Entitlements and policy

- Confirm entitlement data is covered by the expected signature.
- Check canonicalization and duplicate-key behavior.
- Verify policy decisions cannot be influenced by untrusted metadata.
- Confirm errors do not silently downgrade validation.

For every concern, record the function, binary offset, build, artifact SHA-256, control-flow evidence and a safe reproduction test.
