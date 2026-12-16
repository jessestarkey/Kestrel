"""Check what each renewal endpoint actually presents. DA-3.8.2 and DA-3.9.1.

A renewed certificate that no service picked up still looks healthy in the issuer. This
probe opens a TLS connection to each host in infra/crypto/pki/renewal.yaml, trusts only
the program root, and fails if a presented certificate:
  - does not name the host it was reached by,
  - has fewer days left than its profile's renewal lead time, which means a renewal was
    missed or was never bound to the service, or
  - was issued by an authority other than its profile's, which means the service is
    presenting a certificate KESTREL's issuance path did not produce.

Each endpoint names the site that probes it in probe_from, so each site passes --from
with its own name and reaches only hosts it already may.

Run from the repository root:
  python tools/certs/probe.py --ca root.pem              probe every registered host
  python tools/certs/probe.py --ca root.pem --from plat-prod-runner
                                                         probe the hosts one site checks
  python tools/certs/probe.py --list                     list the hosts and their limits
  python tools/certs/probe.py --ca ca.pem --target localhost:8443:30
                                                         probe one host, needing 30 days
  python tools/certs/probe.py --ca ca.pem --target localhost:8443:30 --issuer "Test Root"
                                                         and expect its issuer
"""
import argparse, datetime, os, socket, ssl, sys
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PKI = os.path.join(ROOT, 'infra', 'crypto', 'pki')


def targets(site=None):
    reg = yaml.safe_load(open(os.path.join(PKI, 'renewal.yaml'), encoding='utf-8'))
    pki = yaml.safe_load(open(os.path.join(PKI, 'certificate-profiles.yaml'), encoding='utf-8'))
    profiles = {p['id']: p for p in pki['profiles']}
    issuers = {a['id']: a.get('adcs_name') for a in pki['authorities']}
    for e in reg['endpoints']:
        if site and e.get('probe_from') != site:
            continue
        p = profiles[e['profile']]
        for h in e.get('hosts', []):
            yield h, e['port'], p['renewal_days'], e['id'], issuers.get(p['issuer'])


def issuer_name(cert):
    """The issuer's common name, from the certificate ssl decodes."""
    for rdn in cert.get('issuer', ()):
        for key, value in rdn:
            if key == 'commonName':
                return value
    return None


def probe(host, port, min_days, ca, issuer=None, timeout=10):
    ctx = ssl.create_default_context(cafile=ca)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            with ctx.wrap_socket(s, server_hostname=host) as t:
                cert = t.getpeercert()
    except ssl.SSLCertVerificationError as e:
        return f'{host}:{port}: the presented certificate fails verification, {e.verify_message}'
    except OSError as e:
        return f'{host}:{port}: no TLS connection, {e}'
    end = datetime.datetime.fromtimestamp(ssl.cert_time_to_seconds(cert['notAfter']), datetime.timezone.utc)
    left = (end - datetime.datetime.now(datetime.timezone.utc)).days
    if left < min_days:
        return f'{host}:{port}: the presented certificate has {left} days left, inside its {min_days}-day renewal window'
    if issuer and issuer_name(cert) != issuer:
        return f'{host}:{port}: the presented certificate was issued by {issuer_name(cert)}, not by {issuer}'
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ca', help='the program root, in PEM')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--from', dest='site', help='probe only the endpoints this site checks, from probe_sites')
    ap.add_argument('--target', action='append', help='host:port:min_days, in place of the register')
    ap.add_argument('--issuer', help='the issuer common name a --target must present')
    a = ap.parse_args()
    if a.target:
        todo = [(h, int(p), int(d), 'target', a.issuer) for h, p, d in (t.rsplit(':', 2) for t in a.target)]
    else:
        todo = list(targets(a.site))
    if a.list:
        for h, p, d, eid, iss in todo:
            print(f'{eid}: {h}:{p}, at least {d} days left, issued by {iss}')
        return
    if not a.ca:
        sys.exit('--ca is required to probe')
    errors = [m for m in (probe(h, p, d, a.ca, iss) for h, p, d, _, iss in todo) if m]
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    print(f'{len(todo)} endpoints present a current certificate from their own authority, outside their renewal window')


if __name__ == '__main__':
    main()
