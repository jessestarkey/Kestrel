"""Refuse an image or release whose Trivy report fails a required hardening check. AP-2.16.1.

Reads the JSON reports the container-hardening-scan job wrote, one for the pushed image's
configuration and one for the release's manifests. A failed check that
infra/policy/hardening/benchmark.yaml marks required stops the job, unless a waiver in
infra/policy/hardening/waivers.yaml covers that project, subject, and check and has not
expired. Every other finding is listed and does not block.

Usage: hardening_gate.py --project PATH [--manifest-root DIR] [--root DIR] REPORT...
--manifest-root is the directory trivy config scanned, so a manifest's path can be read as
its path in the project. A Containerfile in that directory is checked as the image it
builds, under its own path.
"""
import argparse, datetime as dt, json, os, sys
import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))


def repository(ref):
    """An image reference without its digest or tag."""
    ref = ref.split('@', 1)[0]
    head, _, tail = ref.rpartition(':')
    return head if head and '/' not in tail else ref


def findings(report, manifest_root):
    """Each failed check as (kind, subject, check ID, title)."""
    image = report.get('ArtifactType') == 'container_image'
    for r in report.get('Results') or []:
        for m in r.get('Misconfigurations') or []:
            if m.get('Status') != 'FAIL':
                continue
            if image:
                yield 'image', repository(report['ArtifactName']), m['ID'], m.get('Title', '')
                continue
            path = os.path.normpath(os.path.join(manifest_root, r['Target'])).replace(os.sep, '/')
            # A Containerfile read from source stands in for the image it builds.
            yield 'image' if r.get('Type') == 'dockerfile' else 'manifest', path, m['ID'], m.get('Title', '')


def day(value):
    """A date, or the demo clock in tools/clock.json when the value is clock."""
    if value == 'clock':
        value = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
    return dt.date.fromisoformat(value)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', required=True)
    ap.add_argument('--manifest-root', default='')
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--today', type=day, default=dt.date.today(), help='a date, or clock for the demo clock')
    ap.add_argument('reports', nargs='+')
    a = ap.parse_args(argv)
    pol = os.path.join(a.root, 'infra', 'policy', 'hardening')
    required = {c['id'] for c in yaml.safe_load(open(os.path.join(pol, 'benchmark.yaml'), encoding='utf-8'))['required']}
    waivers = yaml.safe_load(open(os.path.join(pol, 'waivers.yaml'), encoding='utf-8')).get('waivers') or []

    blocking, waived, reported = set(), set(), set()
    for path in a.reports:
        for kind, subject, check, title in findings(json.load(open(path, encoding='utf-8')), a.manifest_root):
            if check not in required:
                reported.add((subject, check, title))
                continue
            w = next((w['id'] for w in waivers if w.get('kind') == kind and w.get('project') == a.project
                      and w.get('subject') == subject and check in w.get('rules', [])
                      and isinstance(w.get('expires'), dt.date) and w['expires'] >= a.today), None)
            (waived if w else blocking).add((subject, check, title, w))
    for s, c, t in sorted(reported):
        print(f'report  {s}: {c} {t}')
    for s, c, t, w in sorted(waived):
        print(f'waived  {s}: {c} {t}, under {w}')
    for s, c, t, _ in sorted(blocking):
        print(f'FAIL    {s}: {c} {t}')
    if blocking:
        print(f'{len(blocking)} required hardening checks fail. Fix the image or manifest, or record a waiver under ASP Section 3.')
        return 1
    print(f'Every required hardening check passes, {len(waived)} under a waiver, with {len(reported)} other findings reported')
    return 0


if __name__ == '__main__':
    sys.exit(main())
