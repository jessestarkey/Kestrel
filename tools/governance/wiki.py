"""Write the steering committee's tables into the Governance Program Charter. GV-1.4.1 to GV-1.4.3.

Section 3 carries the membership, the decision tiers, and the forums, and the appendix
carries the open decision and action items, all from tools/governance/steering.yaml, so
the charter and the log cannot differ.

Run from the repository root: python tools/governance/wiki.py [--check]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Governance-Program-Charter.md')


def money(v):
    return f'${v:,}'


def section(s):
    c, a = s['charter'], s['authority']
    out = ['| Position | Role on the committee |', '|---|---|']
    out += [f"| {m['position'][0].upper() + m['position'][1:]} | {m['role']} |" for m in c['members']]
    q = c['quorum']
    out += ['', f"**Quorum.** The {q['one_of'][0]} or the {q['one_of'][1]} as alternate, plus the "
            f"{' and the '.join(q['all_of'])}. It also needs at least half of the {len(c['team_leads'])} team leads "
            f"({', '.join(c['team_leads'])}).", '',
            '| Matter | The committee decides | It recommends or refers | It may never |', '|---|---|---|---|',
            f"| Risk | {a['risk']['decides']} | {a['risk']['recommends_to_ao']}, under the risk charter's acceptance-authority table | "
            f"{a['never_decides'][0]} |",
            f"| Schedule | A slip of up to {a['schedule']['decides_up_to_days']} days on a security deliverable | "
            f"A longer slip: {a['schedule']['above'][0].lower() + a['schedule']['above'][1:]} | {a['never_decides'][1]} |",
            f"| Cost | A reallocation of up to {money(a['cost']['decides_up_to_usd'])} (Notional) | "
            f"A larger one: {a['cost']['above'][0].lower() + a['cost']['above'][1:]} | {a['never_decides'][2]} |",
            '', '**What the AO keeps.** The committee recommends on these and never decides them:', '']
    out += [f'- {x}' for x in c['ao_retains']]
    out += ['', '| Forum | Relationship |', '|---|---|'] + [f"| {f['forum']} | {f['relationship']} |" for f in c['forums']]
    return out


def items(s):
    meet = {m['id']: m['date'] for m in s['meetings']}
    out = ['| Item | Kind | What | Source | Owner | Due | Status |', '|---|---|---|---|---|---|---|']
    for it in s['items']:
        st = 'Open' if it['status'] == 'open' else f"Closed at {it['closed']}"
        out.append(f"| {it['id']} | {it['kind'].capitalize()} | {it['title']} | {it['source']['ref']} | "
                   f"{it['owner']}, {it['owner_role']} | {it['due']} | {st} |")
    out += ['', f"Meetings held: {', '.join(f'{k} ({v})' for k, v in meet.items())}."]
    return out


def render(text, s):
    for tag, rows in (('steering', section(s)), ('steering-items', items(s))):
        block = f'<!-- {tag}:start -->\n' + '\n'.join(rows) + f'\n<!-- {tag}:end -->'
        text, n = re.subn(rf'<!-- {tag}:start -->.*?<!-- {tag}:end -->', lambda _: block, text, flags=re.S)
        if n != 1:
            sys.exit(f'the charter has no {tag} markers')
    return text


def main():
    s = yaml.safe_load(open(os.path.join(HERE, 'steering.yaml'), encoding='utf-8'))
    raw = open(PAGE, encoding='utf-8', newline='').read()
    crlf = '\r\n' in raw
    text = raw.replace('\r\n', '\n')
    new = render(text, s)
    if crlf:
        new = new.replace('\n', '\r\n')
    if '--check' in sys.argv:
        if new != raw:
            sys.exit('the charter\'s steering committee tables differ from tools/governance/steering.yaml. Run tools/governance/wiki.py')
        print('the charter\'s steering committee tables match the log')
        return
    open(PAGE, 'w', encoding='utf-8', newline='').write(new)
    print('wrote the steering committee tables')


if __name__ == '__main__':
    main()
