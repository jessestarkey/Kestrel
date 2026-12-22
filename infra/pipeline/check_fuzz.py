"""Check KESTREL's application fuzz testing. AP-3.6.1 and AP-3.6.2, under ASP Section 5.

The rules:
  (1) Every surface the design names has a target, and every target names a surface.
  (2) Each target's application runs in the spokes it names (infra/network/flows.yaml),
      its owner is a team, its runner is a runner in runners.yaml, and each engine it
      names can instrument its language.
  (3) A payload vendor format target runs its campaign in Platform Dev/Test's
      fuzz-campaigns namespace, from synthetic samples, and that namespace allows no
      traffic beyond the baseline's DNS. No other target runs there.
  (4) The template runs a change job and a campaign, resumes and stores the corpus, runs
      the triage script, and never pushes the fuzzed build to a registry. The campaign
      runs longer than any pipeline timeout default, and the change run is short.
  (5) Triage groups by a stated number of frames, people assess exploitability, and the
      ratings are the five the VPMP mapping below reads.
  (6) Each finding names a target, a unique signature, a minimized reproducer by sha256,
      an exploitability rating, its assessors, the target's owner, and a ticket. Its tier
      and deadline are the ones the VPMP model gives, and it takes a place in the
      remediation ranking. A closed finding names its fix and a clean replay of the
      reproducer.
  (7) ASP Section 5 points to this register.

Run from the repository root: python infra/pipeline/check_fuzz.py [fuzz.yaml]
"""
import datetime as dt, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'vpmp'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'risk'))
import tier as vpmp  # noqa: E402
import ranking  # noqa: E402

SURFACES = {'feedback endpoints', 'partner API', 'payload vendor formats'}
TEAMS = {'Platform Team', 'Data Team', 'ML Team', 'Mission Team 1', 'Mission Team 2', 'Security Team'}
RATINGS = ['code-execution', 'memory-write', 'memory-read', 'denial-of-service', 'not-reachable']
SHA256 = re.compile(r'^[0-9a-f]{64}$')
TIERS = vpmp.load()


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def context():
    return {
        'flows': y('infra', 'network', 'flows.yaml')['spokes'],
        'runners': {r['id'] for r in y('infra', 'pipeline', 'runners.yaml')['runners']},
        'template': open(os.path.join(HERE, 'templates', 'fuzz.gitlab-ci.yml'), encoding='utf-8').read(),
        'asp': open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read(),
    }


def inputs(f, targets):
    """The four VPMP inputs a fuzz finding takes."""
    t = targets[f['target']]
    e = f['exploitability']
    return t['exposed'], False, e != 'not-reachable', e in ('code-execution', 'memory-write')


def tier(f, targets):
    return vpmp.decide(TIERS, *inputs(f, targets))


def deadline(f, targets):
    found = f['found'] if isinstance(f['found'], dt.date) else dt.date.fromisoformat(str(f['found']))
    return vpmp.due(TIERS, tier(f, targets), found)


def entries(findings, targets):
    """Each open finding as the remediation ranking takes a vulnerability."""
    return [{'id': f['id'], 'kind': 'vulnerability', 'vpmp_tier': tier(f, targets), 'kev': False,
             'labels': ['exposure-public'] if targets[f['target']]['exposed'] else [],
             'criticality': f['criticality'], 'effort': f['effort'], 'deadline': deadline(f, targets),
             'opened': f['found']} for f in findings if f.get('status') == 'open']


def check(reg, ctx):
    errors = []
    targets = {t['id']: t for t in reg['targets']}
    engines = reg['engines']

    # (1) Surfaces.
    if set(reg['surfaces']) != SURFACES:
        errors.append('(1) the surfaces are the feedback endpoints, the partner API, and the payload vendor formats')
    for s in SURFACES - {t['surface'] for t in reg['targets']}:
        errors.append(f'(1) {s}: no target fuzzes it')
    for t in reg['targets']:
        if t['surface'] not in SURFACES:
            errors.append(f"(1) {t['id']}: {t['surface']} is not a surface the design names")

    # (2) Applications, owners, runners, and engines.
    for t in reg['targets']:
        tid = t['id']
        for s in t.get('spokes') or [None]:
            apps = {a['name'] for a in (ctx['flows'].get(s) or {}).get('apps', [])}
            if t['application'] not in apps:
                errors.append(f"(2) {tid}: {t['application']} does not run in {s}")
        if t.get('owner') not in TEAMS:
            errors.append(f'(2) {tid}: its owner is not a team')
        if t.get('runner') not in ctx['runners']:
            errors.append(f"(2) {tid}: runner {t.get('runner')} is not in runners.yaml")
        if not t.get('engines') or any(t['language'] not in (engines.get(e) or {}).get('languages', []) for e in t['engines']):
            errors.append(f"(2) {tid}: every engine must instrument {t['language']}")
        if not t.get('parser') or not t.get('input') or not t.get('seeds'):
            errors.append(f'(2) {tid}: names its parser, its input, and its seeds')
        if not isinstance(t.get('exposed'), bool):
            errors.append(f'(2) {tid}: says whether its input comes from outside KESTREL')
        if t.get('status') != 'running' and not str(t.get('status', '')).startswith('waits on '):
            errors.append(f'(2) {tid}: is running, or waits on a named task')

    # (3) Vendor formats stay in Platform Dev/Test, from synthetic samples.
    ns = next((a for a in ctx['flows'].get('plat-devtest', {}).get('apps', []) if a['name'] == 'fuzz-campaigns'), None)
    if not ns or ns.get('ingress') or ns.get('egress'):
        errors.append('(3) the fuzz-campaigns namespace in plat-devtest allows no traffic')
    for t in reg['targets']:
        vendor = t['surface'] == 'payload vendor formats'
        if vendor and (t.get('runs_in') != 'plat-devtest' or t['application'] != 'fuzz-campaigns' or t.get('runner') != 'platform'
                       or 'synthetic' not in str(t.get('seeds', '')).lower()):
            errors.append(f"(3) {t['id']}: a vendor format is fuzzed in Platform Dev/Test from synthetic samples, by the Platform Team's runner")
        if not vendor and t.get('runs_in') != 'CI':
            errors.append(f"(3) {t['id']}: only vendor formats run outside CI")

    # (4) The template.
    tpl, r = ctx['template'], reg['runs']
    for need in ('fuzz-change:', '.fuzz-campaign:', '.fuzz-campaign-devtest:', '.fuzz-triage:',
                 'infra/pipeline/scripts/fuzz_triage.py group', f"FUZZ_CORPUS_STORE: {r['corpus_store'].split('/')[-1]}",
                 f'FUZZ_CHANGE_SECONDS: "{r["change_seconds"]}"', f'FUZZ_CAMPAIGN_SECONDS: "{r["campaign_seconds"]}"',
                 'kubectl -n fuzz-campaigns', 'jf rt dl', 'jf rt u'):
        if need not in tpl:
            errors.append(f'(4) the template is missing {need}')
    if re.search(r'^\s*-.*\b(oras push|docker push|cosign sign|jf rt u[^\n]*fuzz-build)', tpl, re.M):
        errors.append('(4) the fuzzed build is never pushed or signed')
    if not r['change_seconds'] <= 900 or not r['campaign_seconds'] >= 3 * 3600:
        errors.append('(4) a change run lasts at most 15 minutes, and a campaign at least three hours')

    # (5) Triage.
    tr = reg['triage']
    if not isinstance(tr.get('signature_frames'), int) or tr['signature_frames'] < 1:
        errors.append('(5) triage names how many frames make a signature')
    if tr.get('exploitability') != RATINGS or tr.get('kev') is not False or not tr.get('assessed_by'):
        errors.append('(5) people assess exploitability on the five ratings, and no fuzz finding is in KEV')

    # (6) Findings.
    seen = set()
    for f in reg.get('findings') or []:
        fid = f.get('id', '?')
        for k in ('target', 'signature', 'kind', 'found', 'reproducer', 'exploitability', 'assessed_by', 'owner', 'ticket', 'status'):
            if not f.get(k):
                errors.append(f'(6) {fid}: missing {k}')
        if f.get('target') not in targets:
            errors.append(f'(6) {fid}: names a target that is not recorded')
            continue
        if f.get('signature') in seen:
            errors.append(f'(6) {fid}: repeats a signature, so it is a duplicate')
        seen.add(f.get('signature'))
        if not SHA256.match(str(f.get('reproducer'))) or f.get('minimized') is not True:
            errors.append(f'(6) {fid}: carries a minimized reproducer by sha256')
        if f.get('exploitability') not in RATINGS:
            errors.append(f'(6) {fid}: its exploitability is one of the five ratings')
            continue
        if f.get('assessed_by') not in tr['assessed_by']:
            errors.append(f'(6) {fid}: is assessed by a person triage names, not by the tool')
        if f.get('owner') != targets[f['target']]['owner']:
            errors.append(f"(6) {fid}: goes to its target's owner")
        try:
            want_tier, want_due = tier(f, targets), deadline(f, targets)
        except (KeyError, StopIteration, TypeError, ValueError):
            errors.append(f'(6) {fid}: its VPMP inputs are incomplete')
            continue
        if f.get('tier') != want_tier or str(f.get('deadline')) != str(want_due):
            errors.append(f'(6) {fid}: the VPMP model gives {want_tier}, due {want_due}')
        if f.get('status') == 'closed':
            if not f.get('fix') or f.get('replayed') != 'clean' or not f.get('closed'):
                errors.append(f'(6) {fid}: closes only with its fix, a clean replay of the reproducer, and the date')
        elif f.get('status') != 'open':
            errors.append(f'(6) {fid}: a status is open or closed')
    try:
        ranking.rank(entries([f for f in reg.get('findings') or [] if f.get('target') in targets and f.get('exploitability') in RATINGS], targets))
    except (KeyError, TypeError, ValueError) as e:
        errors.append(f'(6) an open finding cannot be ranked, for want of its {e}')

    # (7) The ASP.
    sec = ctx['asp'].split('## 5. Release Risk and Registry Hygiene', 1)
    if len(sec) < 2 or 'infra/pipeline/fuzz.yaml' not in sec[1].split('\n## ', 1)[0]:
        errors.append('(7) ASP Section 5 does not point to the fuzz register')
    return errors


if __name__ == '__main__':
    reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'fuzz.yaml'), encoding='utf-8'))
    errs = check(reg, context())
    if errs:
        sys.exit('\n'.join(errs))
    print(f"{len(reg['targets'])} fuzz targets across {len(SURFACES)} surfaces, and {len(reg.get('findings') or [])} findings triaged")
