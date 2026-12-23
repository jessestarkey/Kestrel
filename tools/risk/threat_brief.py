"""Draft the monthly threat brief from the threat landscape register. RK-2.2.3, under
Section 4 of the Risk Management Program Charter.

The draft carries the charter's three sections. It lists every technique reported in the
month, and every tracked entry reviewed in it, with the controls and detections each bears
on and the analyst's recommendation and decider. A technique still dated DATE-PENDING
counts as reported in the demo clock's month. The analyst edits the draft before it goes
to the steering committee, and the brief in the last month of a quarter is also the
quarterly threat landscape assessment.

Run from the repository root: python tools/risk/threat_brief.py [YYYY-MM] [OUT.md]
"""
import json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def month_of(v, clock_month):
    return clock_month if str(v) == 'DATE-PENDING' else str(v)[:7]


def draft(landscape, month, clock_month):
    b = landscape['brief']
    new = [x for x in landscape['techniques'] if month_of(x['reported'], clock_month) == month]
    seen = [t for t in landscape['tracked'] if month_of(t['reviewed'], clock_month) == month]
    quarter_end = month[5:] in ('03', '06', '09', '12')
    title = f"Threat brief {month}" + (', with the quarterly threat landscape assessment' if quarter_end else '')
    out = [f'# {title}', '', f"To: {', '.join(b['to'])}.", '', f"## {b['sections'][0]}", '']
    if not new and not seen:
        out.append('Nothing changed since the last brief.')
    for x in new:
        verdict = f"would succeed today, entered as {x['finding']}" if x['would_succeed'] else 'would not succeed today'
        out.append(f"- **{x['id']}** ({x['technique']}): {x['seen']}. It {verdict}.")
    for t in seen:
        out.append(f"- **{t['id']}** reviewed: {t['name']}.")
    out += ['', f"## {b['sections'][1]}", '']
    if not new:
        out.append('No new technique bears on a control or detection this month.')
    for x in new:
        dets = ', '.join(x['detections']) or 'no detection yet'
        out.append(f"- **{x['id']}**: controls {', '.join(x['controls'])}, and {dets}. {x['why']}.")
    out += ['', f"## {b['sections'][2]}", '']
    if not new:
        out.append('No change is recommended this month.')
    for x in new:
        out.append(f"- **{x['id']}**: {x['recommendation']}. Decided by {x['decider']}.")
    if quarter_end:
        out += ['', 'This brief is also the quarterly threat landscape assessment, which goes to the '
                + ', '.join(b['feeds'][:-1]) + ', and ' + b['feeds'][-1] + '.']
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    land = yaml.safe_load(open(os.path.join(HERE, 'landscape.yaml'), encoding='utf-8'))
    clock_month = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'][:7]
    month = sys.argv[1] if len(sys.argv) > 1 else clock_month
    text = draft(land, month, clock_month)
    if len(sys.argv) > 2:
        open(sys.argv[2], 'w', encoding='utf-8').write(text)
    else:
        print(text)
