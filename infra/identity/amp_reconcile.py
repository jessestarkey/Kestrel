"""Reconcile the AMP with KESTREL's identity configuration. ID-5.2.1, under the AMP's
Compliance Verification Cross-Reference.

Each determination in amp-reconciliation.yaml is held three ways: what the AMP says, what
the repository configures, and what the running systems export. Two modes compare them:

  --check           On every change. Each determination's sentence is still in its AMP
                    section, the value it records for the AMP matches the repository,
                    and every disagreement is an open variance in amp-variances.yaml.
  --live DIR        Each month, from a privileged access workstation. Each export in DIR
                    is compared with the repository, and the variance report is written
                    to --out (default stdout). It exits 1 when any variance is found, so
                    the run's issue cannot close until each one is entered.

Export keys are compared case-insensitively, since ScubaGear's export mixes the Graph
SDK's PascalCase with the raw Graph API's camelCase.
Run from the repository root: python infra/identity/amp_reconcile.py --check
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
AMP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md')
y = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def lower(x):
    if isinstance(x, dict):
        return {str(k).lower(): lower(v) for k, v in x.items()}
    if isinstance(x, list):
        return [lower(v) for v in x]
    return x


def dig(data, path):
    for k in path.split('.'):
        data = data[k]
    return data


# Values the repository decides in more than one place, derived the way the code reads them.
DERIVE = {
    'cloud_break_glass_count': lambda: sum(len(s['accounts']) for s in y('infra', 'identity', 'break-glass.yaml')['sets'] if s['id'] == 'cloud'),
    'dual_control_safes': lambda: sorted(s['name'] for s in y('infra', 'identity', 'privileged.yaml')['cyberark']['safes'] if s['dual_control']),
    'domain_lockout_limit': lambda: next(l['limit'] for l in y('infra', 'identity', 'authentication.yaml')['lockout'] if l['population'].startswith('Server')),
    'access_package_review': lambda: y('infra', 'identity', 'entitlements.yaml')['cloud_only']['review'],
    'ground_segment_safe': lambda: next(s['name'] for s in y('infra', 'identity', 'privileged.yaml')['cyberark']['safes'] if s['name'] == 'KESTREL-GroundSegment'),
}


def intended(d):
    i = d['intended']
    v = DERIVE[i['derive']]() if 'derive' in i else dig(y(i['file']), i['path'])
    return sorted(v) if isinstance(v, list) else v


def sections():
    text = open(AMP, encoding='utf-8').read().replace('\r\n', '\n')
    return {m.group(1): m.group(2) for m in re.finditer(r'^## (\d+)\. [^\n]*\n(.*?)(?=^## |\Z)', text, re.M | re.S)}


# ---- Live comparisons. Each takes the lower-cased export and the intended value, and
# returns a list of what disagrees, empty when the running system matches.

def _policies(x):
    return [p for p in x.get('conditional_access_policies') or [] if str(p.get('state')).lower() == 'enabled']


def sign_in_frequency_hours(x, want):
    got = [(p.get('sessioncontrols') or {}).get('signinfrequency') or {} for p in _policies(x)]
    got = [g for g in got if g.get('isenabled')]
    if not got:
        return ['no enabled Conditional Access policy sets a sign-in frequency']
    return [f"a policy sets the sign-in frequency to {g.get('value')} {g.get('type')}, not {want} hours"
            for g in got if not (str(g.get('type')).lower() == 'hours' and int(g.get('value') or 0) <= want)]


def persistent_browser(x, want):
    got = [((p.get('sessioncontrols') or {}).get('persistentbrowser') or {}) for p in _policies(x)]
    got = [g for g in got if g.get('isenabled')]
    if not got:
        return ['no enabled Conditional Access policy sets the persistent browser mode']
    return [f"a policy sets the persistent browser mode to {g.get('mode')}" for g in got if str(g.get('mode')).lower() != want]


def _rules(x, tier):
    groups = {g['group'].lower() for g in y('infra', 'identity', 'privileged.yaml')['entra_groups'] if g['tier'] == tier}
    out = {}
    for role in x.get('privileged_roles') or []:
        for r in role.get('rules') or []:
            if str(r.get('rulesource', '')).lower() in groups:
                out.setdefault(r['rulesource'], {})[str(r.get('id')).lower()] = r
    missing = sorted(groups - {k.lower() for k in out})
    return out, missing


def _iso_hours(v):
    m = re.fullmatch(r'P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?)?', str(v).upper())
    if not m or not any(m.groups()):
        return None
    d, h, mi = (int(g or 0) for g in m.groups())
    return d * 24 + h + mi / 60


def _activation(x, want, tier):
    rules, missing = _rules(x, tier)
    out = [f'{g}: no PIM policy rules in the export' for g in missing]
    for g, r in rules.items():
        e = r.get('expiration_enduser_assignment') or {}
        got = _iso_hours(e.get('maximumduration'))
        if got is None or got > _iso_hours(want):
            out.append(f"{g}: activation lasts up to {e.get('maximumduration')}, beyond {want}")
    return out


def tier0_activation(x, want):
    return _activation(x, want, 'tier0')


def tier1_activation(x, want):
    return _activation(x, want, 'tier1')


def tier0_approval(x, want):
    rules, missing = _rules(x, 'tier0')
    out = [f'{g}: no PIM policy rules in the export' for g in missing]
    for g, r in rules.items():
        got = ((r.get('approval_enduser_assignment') or {}).get('setting') or {}).get('isapprovalrequired')
        if got is not want:
            out.append(f'{g}: activation approval required is {got}, not {want}')
    return out


def eligibility_expiry(x, want):
    out = []
    for tier in ('tier0', 'tier1'):
        rules, missing = _rules(x, tier)
        out += [f'{g}: no PIM policy rules in the export' for g in missing]
        for g, r in rules.items():
            e = r.get('expiration_admin_eligibility') or {}
            got = _iso_hours(e.get('maximumduration'))
            if not e.get('isexpirationrequired') or got is None or got > _iso_hours(want):
                out.append(f"{g}: eligible assignments expire after {e.get('maximumduration')}, required {e.get('isexpirationrequired')}, not {want}")
    return out


def disabled_methods(x, want):
    entry = (x.get('authentication_method') or [{}])[0]
    states = {str(c.get('id')).lower(): str(c.get('state')).lower() for c in entry.get('authentication_method_feature_settings') or []}
    return [f'{m}: state {states.get(m.lower(), "absent from the export")}, not disabled' for m in want if states.get(m.lower()) != 'disabled']


def global_administrators(x, want):
    holders = [u.get('displayname') for u in (x.get('privileged_users') or {}).values() if 'global administrator' in [str(r).lower() for r in u.get('roles') or []]]
    return [] if len(holders) == want else [f'{len(holders)} accounts hold Global Administrator ({", ".join(map(str, holders))}), not {want}']


def _safes(x):
    return {s.get('safename'): s for s in x.get('safes') or []}


def safes_and_cpm(x, want):
    have = _safes(x)
    out = []
    for s in y('infra', 'identity', 'privileged.yaml')['cyberark']['safes']:
        got = have.get(s['name'])
        if not got:
            out.append(f"{s['name']}: missing from the vault")
            continue
        expect = want if s.get('cpm', True) else ''
        if (got.get('managingcpm') or '') != expect:
            out.append(f"{s['name']}: managed by {got.get('managingcpm')!r}, not {expect!r}")
    return out


def dual_control(x, want):
    have = _safes(x)
    safes = {s['name']: s for s in y('infra', 'identity', 'privileged.yaml')['cyberark']['safes']}
    out = []
    for name in want:
        members = {m.get('membername'): m.get('permissions') or {} for m in (have.get(name) or {}).get('members') or []}
        users = members.get(safes[name]['users'])
        if users is None:
            out.append(f'{name}: its users group is not a member')
        elif users.get('accesswithoutconfirmation') is not False:
            out.append(f'{name}: its users can open an account without an approver')
        if not (members.get(safes[name]['approvers']) or {}).get('requestsauthorizationlevel1'):
            out.append(f'{name}: its approvers group cannot approve requests')
    return out


def domain_lockout(x, want):
    window = next(l['window_minutes'] for l in y('infra', 'identity', 'authentication.yaml')['lockout'] if l['population'].startswith('Server'))
    out = []
    if x.get('lockoutthreshold') != want:
        out.append(f"the lockout threshold is {x.get('lockoutthreshold')}, not {want}")
    w = x.get('lockoutobservationwindow')
    # ConvertTo-Json writes a TimeSpan as an object, and a string is accepted too.
    if isinstance(w, dict):
        minutes = w.get('totalminutes')
    else:
        h, m = (str(w).split(':') + ['0', '0'])[:2]
        minutes = int(h) * 60 + int(m) if h.isdigit() and m.isdigit() else None
    if minutes != window:
        out.append(f"the observation window is {x.get('lockoutobservationwindow')}, not {window} minutes")
    return out


def access_package_reviews(x, want):
    pools = {p['pool'] for p in y('infra', 'identity', 'entitlements.yaml')['cloud_only']['packages']}
    on_none = y('infra', 'identity', 'entitlements.yaml')['cloud_only']['on_no_decision'].lower()
    out, seen = [], set()
    for p in x.get('value') or []:
        name = str((p.get('accesspackage') or {}).get('displayname', ''))
        pool = next((q for q in pools if name.lower() == f'vdi {q} pool'), None)
        if not pool:
            continue
        seen.add(pool)
        r = p.get('reviewsettings') or {}
        pat = (((r.get('schedule') or {}).get('recurrence') or {}).get('pattern') or {})
        if not r.get('isenabled') or str(pat.get('type')).lower() != 'absolutemonthly' or pat.get('interval') != 3:
            out.append(f'{pool}: its access package is not reviewed {want}')
        if str(r.get('expirationbehavior')).lower() != on_none:
            out.append(f"{pool}: an unreviewed assignment is {r.get('expirationbehavior')}, not {on_none}")
    out += [f'{q}: no assignment policy in the export' for q in sorted(pools - seen)]
    return out


CHECKS = {f.__name__: f for f in (sign_in_frequency_hours, persistent_browser, tier0_activation, tier1_activation, tier0_approval,
                                  eligibility_expiry, disabled_methods, global_administrators, safes_and_cpm, dual_control,
                                  domain_lockout, access_package_reviews)}


def check(rec, variances):
    """The AMP against the repository. Returns the errors."""
    secs = sections()
    open_v = {v['determination'] for v in variances if v['status'] == 'open'}
    errors = []
    for d in rec['determinations']:
        sec = secs.get(str(d['section']), '')
        if d['amp']['says'] not in sec:
            errors.append(f"{d['id']}: AMP Section {d['section']} no longer says {d['amp']['says']!r}, so the determination is stale")
        if d.get('phase', 2) <= 2 and d['live']['check'] not in CHECKS:
            errors.append(f"{d['id']}: no comparison named {d['live']['check']}")
        if d['live']['export'] not in rec['exports'] and d.get('phase', 2) <= 2:
            errors.append(f"{d['id']}: reads export {d['live']['export']}, which the schedule does not name")
        amp = sorted(d['amp']['value']) if isinstance(d['amp']['value'], list) else d['amp']['value']
        if amp != intended(d) and d['id'] not in open_v:
            errors.append(f"{d['id']}: the AMP says {amp}, the repository configures {intended(d)}, and no open variance records it")
    return errors


def live(rec, folder):
    """The exports against the repository. Returns (determination, finding) pairs."""
    found = []
    for d in rec['determinations']:
        if d.get('phase', 2) > 2:
            continue
        path = os.path.join(folder, rec['exports'][d['live']['export']]['file'])
        if not os.path.exists(path):
            found.append((d, f"the {d['live']['export']} export is missing, so this was not compared"))
            continue
        x = lower(json.load(open(path, encoding='utf-8-sig')))
        for f in CHECKS[d['live']['check']](x, intended(d)):
            found.append((d, f))
    return found


def report(rec, found, as_of):
    out = [f'# AMP-to-Configuration Reconciliation, {as_of}', '',
           f"{len([d for d in rec['determinations'] if d.get('phase', 2) <= 2])} determinations compared, {len(found)} variances.", '',
           '| Determination | AMP section | What the AMP requires | Variance |', '|---|---|---|---|']
    out += [f"| {d['id']} | {d['section']} | {d['what']} | {f} |" for d, f in found]
    return '\n'.join(out) + '\n'


def main():
    rec = y('infra', 'identity', 'amp-reconciliation.yaml')
    var = y('infra', 'identity', 'amp-variances.yaml').get('variances') or []
    if '--live' in sys.argv:
        folder = sys.argv[sys.argv.index('--live') + 1]
        as_of = sys.argv[sys.argv.index('--as-of') + 1] if '--as-of' in sys.argv else 'this run'
        found = live(rec, folder)
        text = report(rec, found, as_of)
        if '--out' in sys.argv:
            open(sys.argv[sys.argv.index('--out') + 1], 'w', encoding='utf-8').write(text)
        else:
            print(text)
        sys.exit(1 if found else 0)
    errors = check(rec, var)
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    print(f"{len(rec['determinations'])} AMP determinations match the repository, each with its live comparison")


if __name__ == '__main__':
    main()
