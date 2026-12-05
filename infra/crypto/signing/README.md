# Signing keys' public halves

The public halves of the pipeline's two HSM-backed Key Vault signing keys, AP-2.13.1.
The release gate verifies provenance attestations against them, and the admission trust
files in `infra/kubernetes/admission` carry the same keys. The admission check confirms
the two copies match.

> **Notional.** KESTREL is fictional, so these public keys were generated for the demo
> and match no real signing key.
