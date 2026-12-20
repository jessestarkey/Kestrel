"""Check a project's feature flags against KESTREL's change control. AP-4.6.3, under ASP
Section 5.

The release gate needs the feature-flag-gate job, which runs this on the project's
.kestrel/feature-flags.yaml. A project with no file has no flags and passes. The rules,
from infra/gitlab/feature-flags.yaml:
  (1) Each flag names its owner, mechanism, what it switches, the date it was added, and
      a retirement date no more than max_days after it.
  (2) A flag that switches a security-relevant category says so and names the category,
      and uses release-config, never a runtime GitLab flag.
  (3) A release-config flag carries its value, and a runtime flag carries none.
  (4) No flag is past its retirement date on the day the gate runs.
  (5) Names are unique.

Usage: python3.12 feature_flags.py [FILE] [--today DATE|clock]
"""
import argparse, datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
RULES = os.path.join(ROOT, 'infra', 'gitlab', 'feature-flags.yaml')


def day(v):
    if v == 'clock':
        v = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
    return dt.date.fromisoformat(str(v))


def problems(flags, rules, today):
    out = []
    names = [f.get('name') for f in flags]
    for n in sorted({n for n in names if names.count(n) > 1}):
        out.append(f'{n}: declared twice')
    for f in flags:
        n = f.get('name', '?')
        for k in ('owner', 'mechanism', 'switches', 'added', 'retire_by'):
            if not f.get(k):
                out.append(f'{n}: needs {k}')
        if f.get('mechanism') and f['mechanism'] not in rules['mechanisms']:
            out.append(f"{n}: {f['mechanism']} is not a flag mechanism")
        if f.get('added') and f.get('retire_by'):
            added, retire = day(f['added']), day(f['retire_by'])
            if (retire - added).days > rules['max_days']:
                out.append(f"{n}: retires more than {rules['max_days']} days after it was added")
            if retire < today:
                out.append(f'{n}: past its retirement date of {retire}, so remove it or renew it through review')
        if f.get('security_relevant'):
            if f.get('category') not in rules['categories']:
                out.append(f"{n}: a security-relevant flag names its category, one of {sorted(rules['categories'])}")
            if f.get('mechanism') != 'release-config':
                out.append(f'{n}: a security-relevant flag must ship as release configuration, never as a runtime GitLab flag')
        elif f.get('category') in rules['categories']:
            out.append(f"{n}: switches {f['category']}, so it is security relevant")
        if 'security_relevant' not in f:
            out.append(f'{n}: must say whether it is security relevant')
        if f.get('mechanism') == 'release-config' and 'value' not in f:
            out.append(f'{n}: a release-config flag carries its value')
        if f.get('mechanism') == 'gitlab' and 'value' in f:
            out.append(f'{n}: a runtime flag takes its value from GitLab, not the file')
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('file', nargs='?', default='.kestrel/feature-flags.yaml')
    ap.add_argument('--today', default=dt.date.today().isoformat())
    a = ap.parse_args(argv)
    if not os.path.exists(a.file):
        print(f'{a.file} does not exist, so the project declares no feature flags')
        return 0
    rules = yaml.safe_load(open(RULES, encoding='utf-8'))
    flags = (yaml.safe_load(open(a.file, encoding='utf-8')) or {}).get('flags') or []
    found = problems(flags, rules, day(a.today))
    for p in found:
        print(f'FAIL    {p}')
    if found:
        return 1
    print(f"{len(flags)} feature flags, {sum(1 for f in flags if f.get('security_relevant'))} security relevant and shipped as release configuration")
    return 0


if __name__ == '__main__':
    sys.exit(main())
