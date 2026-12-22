# Delivery: Partner Nation B identity provider metadata

> **Notional.** KESTREL is fictional, and so is this delivery. It records what a real delivery from a partner nation would plausibly contain, on the demo clock.

| Field | Value |
|---|---|
| Party | Partner Nation B's designated official, under the draft memorandum of agreement KESTREL-MOA-2028-02 |
| Delivered | The SAML metadata of the nation's identity provider, its signing certificate, and a statement of how the provider signs users in (notional) |
| Delivery date | DATE-PENDING |
| Received by | IT Operations |
| Unblocks | ID-1.2.3 |

## What Was Delivered

Partner Nation B chose to federate its national identity provider instead of presenting PKI certificates directly. The delivery has three parts. First, the provider's metadata names its issuer, its sign-in address, and its metadata address, all under the nation's own domain. Second, the signing certificate's public half expires on 2030-04-30, and the nation states that it publishes a successor in the metadata 60 days before each expiry. Third, the nation states that its provider signs users in only with the nation's PKI smart card, and that its assertion carries a persistent NameID and the email address.

The metadata also offered role and clearance claims. KESTREL declined both, since roles come only from the sponsor's access package.

## What It Allows KESTREL to Build

- The staged federation entry in `infra/identity/external-trust.yaml` (ID-1.2.3).
- The Graph request the federation script builds once the agreement is signed.

## Limits and Open Terms

- The agreement is not yet signed, so the federation is not created. The partner's legal review of the release terms is still open.
- The card sign-in at the partner's provider is the nation's statement. Entra ID does not confirm it from the assertion, so the agreement carries it as a term.
