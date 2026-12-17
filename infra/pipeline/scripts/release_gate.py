"""The release go/no-go gate. AP-4.5.2 and AP-4.5.3, under ASP Section 5.

Combines the reports the upstream scans already wrote for a release into one decision,
under the model in infra/policy/release-risk/model.yaml. It runs no scanner itself.

  1. Each GitLab security report is matched to a model input by scan.type and analyzer,
     and each finding's severity is mapped onto the program's scale. Findings dismissed
     in GitLab, and container findings accepted in infra/policy/vulnerability-exceptions.yaml,
     are left out, since their own gates already decided them.
  2. A disqualifying finding, or missing or mismatched release evidence, blocks the
     release whatever its score.
  3. Every other finding scores points, doubled when the intake record says the
     application is partner-facing, internet-reachable, or callable by an agent. A score
     above the threshold refers the release to the PMO ISSE.
  4. A blocked or referred release proceeds only under an override in
     infra/policy/release-risk/overrides.yaml whose acceptance is in force in the risk
     acceptance register and which names every finding it carries. Secrets and evidence
     failures are never overridden.

The decision, its inputs, and its score are written to --out, which the release job places
in the release bundle, so the signed manifest carries it.

Usage: release_gate.py --project PATH --release TAG --intake RECORD --image-ref FILE
                       [--evidence-dir DIR] [--dismissed FILE] [--today DATE|clock]
                       [--root DIR] --out FILE REPORT...
Exits 0 when the release may proceed, and 1 when it is blocked or referred.
"""
import argparse, datetime as dt, hashlib, json, os, re, sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))


def day(value, root):
    """A date, or the demo clock in tools/clock.json when the value is clock."""
    if value == 'clock':
        value = json.load(open(os.path.join(root, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
    return dt.date.fromisoformat(str(value))


def answers(record, item):
    raw = (record.get('answers') or {}).get(item)
    return [] if raw is None else [a.replace('[ANSWER REQUIRED]', '').strip() for a in str(raw).split(',') if a.strip()]


def repository(image):
    """An image reference as the exceptions file names it: no registry host, tag, or digest."""
    path = image.split('/', 1)[1] if '/' in image else image
    return re.split(r'[@:]', path)[0]


def key(input_id, v):
    """A finding's stable key, the same across pipeline runs, for dismissals and overrides."""
    ids = v.get('identifiers') or [{}]
    ident = next((i['value'] for i in ids if i.get('type') == 'cve'), ids[0].get('value', v.get('id')))
    loc = v.get('location') or {}
    where = loc.get('file') or loc.get('image') or ((loc.get('dependency') or {}).get('package') or {}).get('name') \
        or (loc.get('hostname', '') + loc.get('path', '')) or '-'
    return f'{input_id}|{ident}|{where}'


def match(model, report):
    scan = report.get('scan') or {}
    analyzer = (scan.get('analyzer') or {}).get('id')
    for i in model['inputs']:
        if i['scan_type'] != scan.get('type'):
            continue
        if 'analyzer' in i and analyzer != i['analyzer']:
            continue
        if 'not_analyzer' in i and analyzer == i['not_analyzer']:
            continue
        return i
    return None


def evidence_problems(model, evidence_dir, digest):
    """Each piece of release evidence that is missing or names another image."""
    problems = []
    for name, f in model['disqualifying']['evidence'].items():
        path = os.path.join(evidence_dir, f)
        if not os.path.isfile(path):
            problems.append(f'{name}: {f} is missing')
            continue
        doc = json.load(open(path, encoding='utf-8'))
        if name == 'signature':
            found = [((s.get('critical') or {}).get('image') or {}).get('docker-manifest-digest') for s in doc or []]
        else:
            found = ['sha256:' + (s.get('digest') or {}).get('sha256', '') for s in doc.get('subject') or []]
        if digest not in found:
            problems.append(f'{name}: {f} does not name the release image {digest}')
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', required=True)
    ap.add_argument('--release', required=True)
    ap.add_argument('--intake', required=True)
    ap.add_argument('--image-ref', required=True)
    ap.add_argument('--evidence-dir', default='.')
    ap.add_argument('--dismissed')
    ap.add_argument('--today', default=dt.date.today().isoformat())
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--out', required=True)
    ap.add_argument('reports', nargs='*')
    a = ap.parse_args(argv)
    today = day(a.today, a.root)
    pol = os.path.join(a.root, 'infra', 'policy')
    model = yaml.safe_load(open(os.path.join(pol, 'release-risk', 'model.yaml'), encoding='utf-8'))
    overrides = yaml.safe_load(open(os.path.join(pol, 'release-risk', 'overrides.yaml'), encoding='utf-8')).get('overrides') or []
    exceptions = yaml.safe_load(open(os.path.join(pol, 'vulnerability-exceptions.yaml'), encoding='utf-8')).get('accepted') or []
    record = yaml.safe_load(open(a.intake, encoding='utf-8'))
    image = open(a.image_ref, encoding='utf-8').read().strip()
    digest = image.split('@', 1)[1] if '@' in image else ''
    dismissed = set(json.load(open(a.dismissed, encoding='utf-8'))) if a.dismissed else set()
    accepted = {(e['image'], e['cve']) for e in exceptions if day(e['expires'], a.root) >= today}
    dq = model['disqualifying']

    findings, inputs, unknown = [], {}, []
    for path in a.reports:
        report = json.load(open(path, encoding='utf-8'))
        inp = match(model, report)
        if inp is None:
            unknown.append(os.path.basename(path))
            continue
        inputs[inp['id']] = {'report': os.path.basename(path), 'sha256': hashlib.sha256(open(path, 'rb').read()).hexdigest(),
                             'findings': len(report.get('vulnerabilities') or [])}
        for v in report.get('vulnerabilities') or []:
            k = key(inp['id'], v)
            sev = inp['map'].get(v.get('severity'), 'High')
            if sev is None or k in dismissed:
                continue
            if inp.get('accepted_from') and (repository(image), k.split('|')[1]) in accepted:
                continue
            findings.append({'key': k, 'input': inp['id'], 'severity': sev, 'name': v.get('name') or v.get('message', '')})

    blocking = [f for f in findings if (f['severity'] == 'Critical' and f['input'] in dq['critical_from'])
                or (f['severity'] == 'High' and f['input'] in dq['high_from'])]
    hard = [f'evidence {p}' for p in evidence_problems(model, a.evidence_dir, digest)]
    hard += [f"secret {f['key']}" for f in blocking if f['input'] in dq['never_overridden']]
    hard += [f'report {u} matches no input in the model' for u in unknown]
    scored = [f for f in findings if f not in blocking and f['severity'] in model['points']]
    double = any(set(answers(record, w['item'])) & set(w['any_of']) for w in model['double_when'])
    score = sum(model['points'][f['severity']] for f in scored) * (2 if double else 1)

    carried = [f['key'] for f in blocking if f['input'] not in dq['never_overridden']]
    if score > model['threshold']:
        carried += [f['key'] for f in scored]
    override, why = None, []
    if carried and not hard:
        sys.path.insert(0, os.path.join(a.root, 'tools', 'risk'))
        import acceptances  # noqa: E402
        for o in overrides:
            if o.get('project') != a.project or o.get('release') != a.release:
                continue
            acc = acceptances.in_force(o.get('acceptance'), today, os.path.join(a.root, 'tools', 'risk', 'acceptances.yaml'))
            missing = sorted(set(carried) - set(o.get('findings') or []))
            if acc is None:
                why.append(f"{o.get('id')}: acceptance {o.get('acceptance')} is not granted and in force on {today}")
            elif acc['source'].get('ref') != f'{a.project}@{a.release}' or 10 not in acc.get('ccsd_rows', []):
                why.append(f"{o.get('id')}: acceptance {o['acceptance']} is not for this release under CCSD row 10")
            elif missing:
                why.append(f"{o.get('id')}: does not name {', '.join(missing)}")
            else:
                override = {'id': o['id'], 'acceptance': o['acceptance'], 'granted_by': acc['granted_by'],
                            'expires': str(acceptances.expires_on(acc))}

    if hard or (blocking and not override):
        decision = 'block'
    elif score > model['threshold'] and not override:
        decision = 'refer'
    else:
        decision = 'proceed-under-override' if override else 'proceed'
    out = {'project': a.project, 'release': a.release, 'image': image, 'date': str(today),
           'model': model['version'], 'threshold': model['threshold'], 'doubled': double, 'score': score,
           'inputs': inputs, 'not_yet_reported': [i['id'] for i in model['inputs'] if i.get('pending')],
           'blocking': blocking, 'never_overridden': hard, 'scored': scored, 'override': override, 'decision': decision}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(out, open(a.out, 'w', encoding='utf-8'), indent=1)

    for f in blocking:
        print(f"BLOCK   {f['severity']:8} {f['key']}")
    for h in hard:
        print(f'BLOCK   {h}, which no override may cover')
    for w in why:
        print(f'override not applied: {w}')
    print(f"{a.project} {a.release}: score {score} against threshold {model['threshold']}"
          + (' (doubled for exposure)' if double else '') + f', {len(blocking)} disqualifying, decision {decision}')
    if decision == 'refer':
        print('Refer the release to the PMO ISSE, who sends it back or routes it for acceptance under the Risk Acceptance Process.')
    return 0 if decision.startswith('proceed') else 1


if __name__ == '__main__':
    sys.exit(main())
