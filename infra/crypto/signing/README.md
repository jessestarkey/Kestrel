# Signing keys' public halves

The public halves of the pipeline's two HSM-backed Key Vault signing keys, AP-2.13.1.
The release gate verifies provenance attestations against them, and the admission trust
files in `infra/kubernetes/admission` carry the same keys. The admission check confirms
the two copies match.

`pipeline-template-signing.pub` is the public half of the pipeline template signing key,
AP-2.23.1. Its private half is in the nShield security world, not Key Vault, so no runner
identity can use it. The pipeline integrity guard reads its copy in
`infra/gitlab/security-policies/template-trust.gitlab-ci.yml`, and `infra/gitlab/check.py`
confirms the two copies match.

> **Notional.** KESTREL is fictional, so these public keys were generated for the demo
> and match no real signing key.
