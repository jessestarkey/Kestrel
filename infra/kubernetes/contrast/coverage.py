"""Find every production instance running without its Contrast agent. AP-5.9.1.

The runtime audit job runs this daily beside deployments.py, on the same per-cluster
export from runtime_export.py (pods.json), and on the TeamServer's server list, which the
job exports from the TeamServer's API. Two things make an instance covered:
  (1) the pod carries the operator's injection marker, named in contrast.yaml, which the
      operator adds when it injects the agent at pod start, and
  (2) the TeamServer heard from that namespace's agent within the reporting window. The
      operator names each server kubernetes-{namespace} unless told otherwise.
A running pod in an instrumented production namespace that fails either is a coverage
gap, never a tolerated exception. Gaps are written as JSON lines for Splunk's
runtime audit index, and the script exits 1 when any remain.

  python coverage.py EXPORT_DIR SERVERS.json [--as-of 2029-06-01T06:00:00Z] [--out gaps.jsonl]
"""
import datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def parse(ts):
    return dt.datetime.fromisoformat(str(ts).replace('Z', '+00:00'))


def gaps(reg, pods, spoke, servers, now):
    """One gap per uncovered running pod in an instrumented production namespace."""
    marker = reg['coverage']['injection_annotation']
    window = dt.timedelta(minutes=reg['coverage']['reporting_window_minutes'])
    namespaces = {a['prod']['namespace']: a['application'] for a in reg['applications']
                  if a.get('prod') and a['prod']['cluster'] == spoke}
    heard = {s['name']: parse(s['last_activity']) for s in servers}
    out = []
    for p in pods:
        meta, ns = p['metadata'], p['metadata'].get('namespace')
        if ns not in namespaces or (p.get('status') or {}).get('phase') != 'Running':
            continue
        why = []
        if str((meta.get('annotations') or {}).get(marker, '')).lower() != 'true':
            why.append('the operator did not inject the agent')
        last = heard.get(f'kubernetes-{ns}')
        if not last or now - last > window:
            why.append('the TeamServer has not heard from the agent within the window')
        if why:
            out.append({'time': now.isoformat().replace('+00:00', 'Z'), 'class': 'rasp-coverage-gap', 'spoke': spoke,
                        'namespace': ns, 'application': namespaces[ns], 'pod': meta['name'], 'reasons': why})
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opt = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None  # noqa: E731
    reg = yaml.safe_load(open(os.path.join(HERE, 'contrast.yaml'), encoding='utf-8'))
    pods = json.load(open(os.path.join(args[0], 'pods.json'), encoding='utf-8'))
    servers = json.load(open(args[1], encoding='utf-8'))['servers']
    now = parse(opt('--as-of')) if opt('--as-of') else dt.datetime.now(dt.timezone.utc)
    found = gaps(reg, pods['items'], pods['spoke'], servers, now)
    if opt('--out'):
        with open(opt('--out'), 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(g) + '\n' for g in found)
    for g in found:
        print(f"GAP: {g['spoke']}/{g['namespace']}/{g['pod']}: {'; '.join(g['reasons'])}")
    sys.exit(1 if found else 0)


if __name__ == '__main__':
    main()
