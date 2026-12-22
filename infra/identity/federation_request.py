"""Build and check KESTREL's partner identity provider federations. ID-1.2.3, under AMP
Section 2 and external-trust.yaml.

Two uses:
  request   writes the Microsoft Graph body that creates one partner's SAML federation,
            from its entry in external-trust.yaml and the signing certificate the partner
            delivered. It refuses a partner whose memorandum of agreement is not signed,
            since a federation is a trust KESTREL may extend only under a signed agreement.
  check     holds every federation entry to the register's rules, the interconnection
            agreements, and the demo clock, as check_federation.py runs it.

Run: python infra/identity/federation_request.py request <agreement> <certificate.b64>
The body is printed for the External Identity Provider Administrator to send through the
Graph call the register names, under a change record.
"""
import datetime, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def host(url):
    m = re.match(r'^https://([^/:]+)', str(url or ''))
    return m.group(1) if m else None


def in_domains(url, domains):
    h = host(url)
    return bool(h) and any(h == d or h.endswith('.' + d) for d in domains)


def check(reg, agreements, today):
    fed = reg.get('federation') or {}
    errors = []
    if fed.get('protocol') != 'saml' or 'samlOrWsFedExternalDomainFederation' not in str(fed.get('graph')):
        errors.append('federation: partners federate as SAML identity providers through samlOrWsFedExternalDomainFederation')
    if fed.get('permission') != 'IdentityProvider.ReadWrite.All':
        errors.append('federation: the request needs IdentityProvider.ReadWrite.All and nothing broader')
    acc = fed.get('accepted_claims') or {}
    if set(acc) != {'nameid', 'emailaddress'} or 'persistent' not in str((acc.get('nameid') or {}).get('format')):
        errors.append('federation: only a persistent NameID and the email address are read from an assertion')
    if not {'role', 'groups'} <= set(fed.get('dropped') or []):
        errors.append('federation: role and group claims must be dropped, or a partner could grant access')
    if any('sponsor' not in str(v.get('from', '')).lower() and 'agreement' not in str(v.get('from', '')).lower() for v in (fed.get('namespace') or {}).values()):
        errors.append('federation: every program attribute comes from the sponsor record or the agreement, never the assertion')
    ro = fed.get('rollover') or {}
    if ro.get('metadata_url') != 'required' or not (ro.get('alert_days') or 0) > (ro.get('provider_renews_days') or 0):
        errors.append('federation: a metadata URL is required, and KESTREL alerts before the provider renews')
    seen = set()
    for t in fed.get('trusts') or []:
        a = agreements.get(t.get('agreement'))
        k = t.get('agreement')
        if not a or 'F7' not in (a.get('flows') or []):
            errors.append(f'{k}: names no partner agreement carrying F7')
            continue
        if k in seen:
            errors.append(f'{k}: federated twice')
        seen.add(k)
        doms = t.get('domains') or []
        for f in ('issuer_uri', 'passive_sign_in_uri', 'metadata_url'):
            if not in_domains(t.get(f), doms):
                errors.append(f'{k}: {f} must be an https address in the trust\'s own domains')
        exp = t.get('signing_certificate', {}).get('expires')
        if not isinstance(exp, datetime.date) or (exp - today).days <= ro.get('alert_days', 60):
            errors.append(f'{k}: its signing certificate expires within {ro.get("alert_days")} days of {today}, so its rollover is due')
        if not os.path.exists(os.path.join(ROOT, t.get('source', ''))):
            errors.append(f"{k}: its metadata source {t.get('source')} is not filed")
        if t.get('status') not in ('staged', 'active'):
            errors.append(f"{k}: status {t.get('status')!r} is not staged or active")
        if t.get('status') == 'active' and a.get('status') != 'signed':
            errors.append(f'{k}: active before its memorandum of agreement is signed')
    return errors


def request(reg, agreements, key, certificate_b64):
    t = next((x for x in reg['federation']['trusts'] if x['agreement'] == key), None)
    if not t:
        raise SystemExit(f'{key}: no federation entry')
    if agreements.get(key, {}).get('status') != 'signed':
        raise SystemExit(f'{key}: the memorandum of agreement is not signed, so no federation is created')
    cert = re.sub(r'-----[A-Z ]+-----|\s', '', certificate_b64)
    if not re.fullmatch(r'[A-Za-z0-9+/]+=*', cert):
        raise SystemExit(f'{key}: the signing certificate must be the base64 public certificate')
    return {
        '@odata.type': 'microsoft.graph.samlOrWsFedExternalDomainFederation',
        'displayName': f"KESTREL partner {t['nation_code']}",
        'issuerUri': t['issuer_uri'],
        'metadataExchangeUri': t['metadata_url'],
        'passiveSignInUri': t['passive_sign_in_uri'],
        'preferredAuthenticationProtocol': 'saml',
        'signingCertificate': cert,
        'domains': [{'@odata.type': 'microsoft.graph.externalDomainName', 'id': d} for d in t['domains']],
    }


if __name__ == '__main__':
    reg = load('infra', 'identity', 'external-trust.yaml')
    agr = load('tools', 'interconnections', 'agreements.yaml')['agreements']
    print(json.dumps(request(reg, agr, sys.argv[2], open(sys.argv[3], encoding='utf-8').read()), indent=1))
