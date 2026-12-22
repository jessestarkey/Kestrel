"""Decide which accounts a containment or reinstatement run acts on. RS-3.2.2, under IRP
Section 5 and infra/response/account-containment.yaml.

The contain-account.yml job template lists the directory's person accounts and passes
them here with the request SOAR launched it with. The answer has four lists:
  disable     accounts the job disables and marks with the incident
  reinstate   accounts the job re-enables and unmarks
  tier0       Tier 0 accounts, which become a task for the Tier 0 administrators
  skipped     accounts left alone, each with the reason
A request that breaks a rule is refused whole, with every reason, and the job fails.

Input, as JSON on a file or stdin:
  {"request": {"mode": "disable"|"reinstate", "scope": "account"|"person",
               "account": "<sam>", "incident": "INC-YYYY-NNNN",
               "release": {"by": "...", "eradication_confirmed": true, "pso_concurrence": "..."}},
   "accounts": [{"sam", "upn", "dod_id", "enabled", "tier0", "info"}, ...]}
Run: python infra/response/account_containment.py request.json
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def load():
    reg = yaml.safe_load(open(os.path.join(HERE, 'account-containment.yaml'), encoding='utf-8'))
    pattern = yaml.safe_load(open(os.path.join(HERE, 'notification.yaml'), encoding='utf-8'))['page']['incident_pattern']
    bg = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'break-glass.yaml'), encoding='utf-8'))
    upns = {a['upn'].lower() for s in bg['sets'] for a in s.get('accounts') or [] if a.get('upn')}
    return reg, pattern, upns


def decide(data, reg=None, pattern=None, bg_upns=None):
    if reg is None:
        reg, pattern, bg_upns = load()
    req, accounts = data.get('request') or {}, data.get('accounts') or []
    mode, scope, incident = req.get('mode'), req.get('scope'), str(req.get('incident', ''))
    problems = []
    if mode not in reg['job_template']['modes']:
        problems.append(f'mode {mode!r} is not one the job template takes')
    if scope not in {t['scope'] for t in reg['triggers'].values()}:
        problems.append(f'scope {scope!r} is not account or person')
    if not re.fullmatch(pattern, incident):
        problems.append(f'{incident!r} is not an incident record key')
    target = next((a for a in accounts if a.get('sam') == req.get('account')), None)
    if target is None:
        problems.append(f"{req.get('account')!r} is not a person account in the directory")
    if mode == 'reinstate':
        rel = req.get('release') or {}
        if not rel.get('by'):
            problems.append('reinstatement needs the incident lead\'s release on the record')
        if rel.get('eradication_confirmed') is not True:
            problems.append('reinstatement waits until eradication has rotated what the account could reach')
        if scope == 'person' and not rel.get('pso_concurrence'):
            problems.append('a significant-risk holder is reinstated only with the PSO\'s concurrence')
    if problems:
        return {'refused': problems}

    if scope == 'person' and target.get('dod_id'):
        chosen = [a for a in accounts if a.get('dod_id') == target['dod_id']]
    else:
        chosen = [target]
    marker = reg['marker']['format'].format(incident=incident)
    out = {'disable': [], 'reinstate': [], 'tier0': [], 'skipped': []}
    for a in sorted(chosen, key=lambda x: x['sam']):
        sam = a['sam']
        if str(a.get('upn', '')).lower() in bg_upns:
            out['skipped'].append({'sam': sam, 'reason': 'A break-glass account, which only its custodians act on'})
        elif a.get('tier0'):
            out['tier0'].append({'sam': sam, 'within_minutes': reg['tier0']['within_minutes']})
        elif mode == 'disable':
            if a.get('enabled'):
                out['disable'].append({'sam': sam, 'upn': a.get('upn'), 'marker': marker})
            else:
                out['skipped'].append({'sam': sam, 'upn': a.get('upn'), 'already': True,
                                       'reason': 'Already disabled, so only its sessions and memberships are removed'})
        elif a.get('info') == marker and not a.get('enabled'):
            out['reinstate'].append({'sam': sam, 'upn': a.get('upn')})
        else:
            out['skipped'].append({'sam': sam, 'reason': 'Not disabled by this incident\'s containment, so it is not re-enabled here'})
    # The cloud steps act on the same accounts the directory step did.
    out['cloud'] = [x['upn'] for x in out['disable']] + [x['upn'] for x in out['skipped'] if x.get('already')]
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = sys.stdin if sys.argv[1] == '-' else open(sys.argv[1], encoding='utf-8')
    res = decide(json.load(src))
    print(json.dumps(res, indent=2))
    sys.exit(1 if 'refused' in res else 0)
