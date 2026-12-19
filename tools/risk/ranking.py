"""Apply the enterprise remediation ranking, and write its tables into the risk charter. RK-3.1.1.

rank() orders a list of findings under tools/risk/ranking.yaml. Each finding is a dict:
  id, kind              vulnerability or risk
  vpmp_tier             a vulnerability's tier label from tier.py, such as 14-day
  kev                   true when the flaw is in CISA's KEV catalog
  labels                asset labels, among them exposure-public, admin-tier0, and fleet
  directive_date        the compliance date of an open IAVM notice or CYBERCOM order
  likelihood, impact    a register risk's Section 1 scores
  ccsd_rows             the information types at risk, which set the tolerance tier
  criticality           the business impact analysis rating of the asset's process
  effort                under-a-day, under-a-week, or longer
  deadline, opened      dates, for the tie-break
In a live system the weekly job reads the service desk's VULN, EXPO, and POA&M queues and
the risk register's Jira project, and writes each finding's rank and score back to it.

Run from the repository root:
  python tools/risk/ranking.py --file <export.yaml>   print the ranked queue for an export
  python tools/risk/ranking.py --wiki [--check]       write or check the charter's Section 5 tables
"""
import datetime as dt, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md')
BANDS = [(3, 'Very Low'), (6, 'Low'), (12, 'Moderate'), (16, 'High'), (25, 'Very High')]
y = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def rating(score):
    """Section 1's rating for a likelihood-times-impact score."""
    return next(name for top, name in BANDS if score <= top)


def tolerance(score, rows, tiers):
    """carried, treated, or never, for a score in the tolerance tier its CCSD rows fall in."""
    tier = next((t for t in tiers if set(rows or []) & set(t['ccsd_rows'])), None) \
        or next(t for t in tiers if t['id'] == 'mission-data')
    r = rating(score)
    return 'carried' if r in tier['carried'] else 'treated' if r in tier['treated'] else 'never'


def base(f, m):
    if f['kind'] == 'vulnerability':
        return m['vpmp_tier_score'][f['vpmp_tier']]
    return f['likelihood'] * f['impact']


def klass(f):
    if f.get('directive_date'):
        return 0
    labels = set(f.get('labels') or [])
    if f.get('vpmp_tier') == '3-day-triage' or (f.get('kev') and labels & {'exposure-public', 'admin-tier0', 'fleet'}):
        return 1
    return 2


def score(f, m, tiers):
    b = base(f, m)
    return round(b * m['tolerance_weight'][tolerance(b, f.get('ccsd_rows'), tiers)]
                 * m['criticality_weight'][f['criticality']] / m['effort_factor'][f['effort']], 2)


def rank(findings, model=None, tiers=None):
    """The findings in the order the model works them, each with its class and score."""
    model = model or y('tools', 'risk', 'ranking.yaml')['model']
    tiers = tiers or y('tools', 'risk', 'appetite.yaml')['tiers']
    out = []
    for f in findings:
        out.append(dict(f, rank_class=model['classes'][klass(f)]['id'], score=score(f, model, tiers)))
    far = dt.date(9999, 12, 31)
    key = lambda f: (klass(f), str(f.get('directive_date') or far) if klass(f) == 0 else '', -f['score'],
                     str(f.get('deadline') or far), str(f.get('opened') or far), f['id'])
    return sorted(out, key=key)


def tables(model):
    m = model
    out = ['| Class | Worked | Rule |', '|---|---|---|']
    out += [f"| {i} | {c['name']} | {c['rule']} |" for i, c in enumerate(m['classes'], 1)]
    out += ['', '| Input | Values |', '|---|---|',
            '| Base score | A register risk\'s Section 1 score, or for a vulnerability the floor score of its VPMP tier: '
            + ', '.join(f'`{k}` {v}' for k, v in m['vpmp_tier_score'].items()) + ' |',
            "| Tolerance weight | {carried} when the base score's rating is carried in its Section 2 tier, {treated} when it must be "
            "treated or accepted, and {never} when it is never carried |".format(**m['tolerance_weight']),
            '| Criticality weight | ' + ', '.join(f'{v} for {k}' for k, v in m['criticality_weight'].items()) + ' |',
            '| Effort factor | ' + ', '.join(f"{v} for {k.replace('-', ' ')}" for k, v in m['effort_factor'].items()) + ' |',
            '', f"Priority score = base score × tolerance weight × criticality weight ÷ effort factor. "
            f"Ties go to the {', then the '.join(t.replace('opened', 'older finding').replace('deadline', 'earlier deadline').replace('id', 'lower record ID') for t in m['tie_break'])}. "
            f"Model version {m['version']}."]
    return out


def wiki(check):
    model = y('tools', 'risk', 'ranking.yaml')['model']
    raw = open(PAGE, encoding='utf-8', newline='').read()
    crlf = '\r\n' in raw
    text = raw.replace('\r\n', '\n')
    block = '<!-- ranking:start -->\n' + '\n'.join(tables(model)) + '\n<!-- ranking:end -->'
    new, n = re.subn(r'<!-- ranking:start -->.*?<!-- ranking:end -->', lambda _: block, text, flags=re.S)
    if n != 1:
        sys.exit('the charter has no ranking markers')
    if crlf:
        new = new.replace('\n', '\r\n')
    if check:
        if new != raw:
            sys.exit('the charter\'s Section 5 tables differ from tools/risk/ranking.yaml. Run tools/risk/ranking.py --wiki')
        print('the charter\'s Section 5 tables match the ranking model')
        return
    open(PAGE, 'w', encoding='utf-8', newline='').write(new)
    print('wrote the charter\'s Section 5 tables')


def main():
    if '--wiki' in sys.argv:
        return wiki('--check' in sys.argv)
    if '--file' in sys.argv:
        findings = yaml.safe_load(open(sys.argv[sys.argv.index('--file') + 1], encoding='utf-8'))['findings']
        print('| Rank | Finding | Class | Score | Deadline |')
        print('|---|---|---|---|---|')
        for i, f in enumerate(rank(findings), 1):
            print(f"| {i} | {f['id']} | {f['rank_class']} | {f['score']} | {f.get('directive_date') or f.get('deadline') or ''} |")
        return
    sys.exit(__doc__)


if __name__ == '__main__':
    main()
