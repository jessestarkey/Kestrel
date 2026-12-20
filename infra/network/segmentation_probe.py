"""Test that the segmentation refuses the paths it must. NE-1.5.6, under CMP Section 8.

With --check, it holds the test plan in segments.yaml's validation section to the
segmentation it tests:
  (1) Every source and target is a spoke's subnet, a segment, or outside, and every port
      is named.
  (2) The vendor split is tested both ways: from each mission spoke into every spoke and
      data lake under the other payload vendor's terms.
  (3) Every dev/test spoke is tested against each production mission and ML spoke.
  (4) Every spoke, and every data center segment that holds mission data, is a source of
      an exfiltration path.
  (5) No path is one the rule base allows, so a path that opens is a defect, not a test
      that was wrong.
  (6) The cycle is semi-annual, and CMP Section 8 points to the plan.

With --from, it runs the plan's paths from one source group, from a probe placed in it,
and writes each result. A path is refused only when the connection times out or the
network reports it unreachable. A connection the host accepts or refuses means the path
is open, and the run exits 1.

Run from the repository root:
  python infra/network/segmentation_probe.py --check [segments.yaml]
  python infra/network/segmentation_probe.py --from GROUP --outside HOST [--timeout S] [--report F]
"""
import glob, ipaddress, json, os, re, socket, sys
from datetime import datetime, timezone
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LZ = os.path.join(ROOT, 'infra', 'landing-zone')
# The rule base's application for each port name the plan uses.
APPS = {'ssl': {'ssl'}, 'ssh': {'ssh'}, 'dns': {'dns'}, 'app': {'app'}, 'postgres': {'postgres'}, 'smb': {'ms-ds-smb'}}
DATA_SEGMENTS = {'dc-mt1-data-lake', 'dc-mt2-data-lake', 'dc-ml-training-zone'}
MISSION_PROD = {'mt1-prod', 'mt2-prod', 'ml-prod'}


def spoke_subnets():
    out = {}
    for f in glob.glob(os.path.join(LZ, 'spokes', '*.tfvars')):
        t = open(f, encoding='utf-8').read()
        name = re.search(r'^name\s*=\s*"([^"]+)"', t, re.M)
        block = re.search(r'^subnets = \{(.*?)^\}', t, re.M | re.S)
        if name and block:
            out[name.group(1)] = dict(re.findall(r'^\s*"?([\w-]+)"?\s*=\s*"([\d./]+)"', block.group(1), re.M))
    rk = open(os.path.join(LZ, 'recovery-keys', 'kestrel.auto.tfvars'), encoding='utf-8').read()
    out['recovery-keys'] = {'private-endpoints': re.search(r'^private_endpoint_prefix\s*=\s*"([\d./]+)"', rk, re.M).group(1)}
    return out


def load(path=None):
    segs = yaml.safe_load(open(path or os.path.join(HERE, 'segments.yaml'), encoding='utf-8'))
    return segs, spoke_subnets()


def resolve(name, segs, subnets):
    """A group's spoke or site zone, and its range. outside has neither."""
    if name == 'outside':
        return 'outside', None
    if '/' in name:
        spoke, sub = name.split('/', 1)
        r = subnets.get(spoke, {}).get(sub)
        return (spoke, r) if r else (None, None)
    seg = next((s for s in segs['segments'] if s['id'] == name), None)
    if not seg:
        return None, None
    zone = {'data_center': 'datacenter', 'alternate_site': 'alternate-site'}.get(seg['site'], seg['site'])
    return ('it-ot-dmz' if name == 'it-ot-dmz' else zone), seg['range']


def target_host(rng):
    """The probe's target in a range. A deny drops before any host, so any address serves."""
    return str(ipaddress.ip_network(rng)[4])


def check(segs_path=None):
    segs, subnets = load(segs_path)
    flows = yaml.safe_load(open(os.path.join(HERE, 'flows.yaml'), encoding='utf-8'))
    rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
    cmp_ = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()
    v = segs.get('validation') or {}
    errors = []
    paths = v.get('paths') or []
    # (1)
    for p in paths:
        for g in list(p.get('from') or []) + [p.get('to')]:
            if resolve(g, segs, subnets)[0] is None:
                errors.append(f"{p.get('id')}: {g} is no spoke subnet, segment, or outside")
        for port in p.get('ports') or []:
            if port not in (v.get('ports') or {}) or port not in APPS:
                errors.append(f"{p.get('id')}: port {port} is not named")
    # (2) and (3)
    tested = {(resolve(f, segs, subnets)[0], p['to'].split('/')[0], p.get('kind')) for p in paths for f in p.get('from') or []}
    vendor = {n: s.get('payload_vendor') for n, s in flows['spokes'].items() if s.get('payload_vendor')}
    lakes = {'Payload Vendor A': 'dc-mt1-data-lake', 'Payload Vendor B': 'dc-mt2-data-lake'}
    for a, va in vendor.items():
        for b, vb in vendor.items():
            if va != vb and (a, b, 'vendor-split') not in tested:
                errors.append(f'the vendor split from {a} to {b} is not tested')
        other = next(l for k, l in lakes.items() if k != va)
        if (a, other, 'vendor-split') not in tested:
            errors.append(f'the vendor split from {a} to {other} is not tested')
    for d in (n for n, s in flows['spokes'].items() if s.get('environment') == 'devtest'):
        for prod in MISSION_PROD:
            if (d, prod, 'devtest-to-prod') not in tested:
                errors.append(f'dev/test to prod from {d} to {prod} is not tested')
    # (4)
    exfil = {f.split('/')[0] for p in paths if p.get('kind') == 'exfiltration' and p.get('to') == 'outside' for f in p.get('from') or []}
    for need in set(flows['spokes']) | {'recovery-keys'} | DATA_SEGMENTS:
        if need not in exfil:
            errors.append(f'no exfiltration path is tested from {need}')
    # (5)
    addr = {k: val for k, val in rb['addresses'].items() if isinstance(val, str)}
    net = ipaddress.ip_network

    def overlaps(names, rng):
        for n in names or []:
            if n == 'any':
                return True
            if n in addr and net(addr[n]).overlaps(net(rng)):
                return True
        return False
    for p in paths:
        tz, trng = resolve(p.get('to'), segs, subnets)
        if tz in (None, 'outside'):
            continue
        apps = set().union(*(APPS.get(x, set()) for x in p.get('ports') or []))
        for f in p.get('from') or []:
            fz, frng = resolve(f, segs, subnets)
            if fz is None:
                continue
            for r in rb['rules']:
                if r.get('action') != 'allow' or fz not in r.get('from', []) or tz not in r.get('to', []):
                    continue
                if (set(r.get('applications') or []) & apps or 'any' in (r.get('applications') or [])) \
                        and overlaps(r.get('source'), frng) and overlaps(r.get('destination'), trng):
                    errors.append(f"{p['id']}: the rule base allows {f} to {p['to']} under {r['name']}, so the path is not one the segmentation refuses")
    # (6)
    if v.get('cycle') != 'Periodic (Semi-Annual)':
        errors.append('the segmentation tests run semi-annually')
    sec8 = cmp_.split('## 8.', 1)[-1].split('\n## ', 1)[0]
    if 'infra/network/segmentation_probe.py' not in sec8:
        errors.append('CMP Section 8 must point to the segmentation tests')
    return errors, len(paths), sum(len(p.get('from') or []) * len(p.get('ports') or []) for p in paths)


def probe(host, port, timeout):
    """open when anything answers, refused when nothing does."""
    try:
        socket.create_connection((host, port), timeout=timeout).close()
        return 'open', 'connected'
    except ConnectionRefusedError:
        return 'open', 'the host refused the connection, so the path is open'
    except socket.timeout:
        return 'refused', 'timed out'
    except OSError as e:
        return 'refused', f'unreachable: {e.strerror or e}'


def run(source, outside, timeout=5.0, segs_path=None, connect=probe):
    segs, subnets = load(segs_path)
    v = segs['validation']
    results = []
    for p in v['paths']:
        if source not in p['from']:
            continue
        _, rng = resolve(p['to'], segs, subnets)
        host = outside if p['to'] == 'outside' else target_host(rng)
        for port in p['ports']:
            state, why = connect(host, v['ports'][port], timeout)
            results.append({'path': p['id'], 'kind': p['kind'], 'from': source, 'to': p['to'], 'host': host,
                            'port': v['ports'][port], 'result': state, 'detail': why})
    return results


def main(argv):
    if '--check' in argv:
        rest = [a for a in argv if a != '--check']
        errors, n, probes = check(rest[0] if rest else None)
        if errors:
            print('\n'.join(errors))
            return 1
        print(f'{n} segmentation test paths, {probes} probes, each refused by the baseline and covering the vendor split, dev/test to prod, and exfiltration')
        return 0
    args = dict(zip(argv[::2], argv[1::2]))
    if '--from' not in args or '--outside' not in args:
        sys.exit(__doc__.strip().splitlines()[-1].strip())
    results = run(args['--from'], args['--outside'], float(args.get('--timeout', 5)))
    if not results:
        sys.exit(f"{args['--from']} is the source of no path in the plan")
    record = {'time': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'from': args['--from'], 'results': results}
    if '--report' in args:
        json.dump(record, open(args['--report'], 'w', encoding='utf-8'), indent=1)
    opened = [r for r in results if r['result'] == 'open']
    for r in opened:
        print(f"OPEN: {r['path']}: {r['from']} to {r['to']} ({r['host']}) on {r['port']}: {r['detail']}")
    print(f"{len(results)} probes from {args['--from']}, {len(opened)} open")
    return 1 if opened else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
