"""Report base image lineage across the image portfolio and alert on stale bases.
AP-2.14.2, under ASP Section 3.

The lineage report job runs this each day. It reads two inputs the job gathers:

  --records   each running or fielded image's lineage attestation (AP-2.14.1), read back
              with Cosign by digest, as {owner, lineage: <predicate>}
  --current   each approved base's current digest in Artifactory, and the date each
              digest of it was published, as {name: {digest, published: {digest: date}}}

For every image it reports the final base and each stage base, and raises an alert when
a base digest:
  superseded   is no longer the base's current digest
  aged         was published more than staleness.age_days ago
  end-of-life  belongs to a base at or past its end of life
under infra/images/containers/base-images.yaml. Each alert names the image's owning
team, since the rebuild runs in that team's pipeline. The job fails when any alert
stands, so Splunk raises it (infra/splunk/detections/runtime-audit.yaml).

  python lineage_report.py --records r.json --current c.json --report out.md --alerts out.json [--as-of DATE]
"""
import datetime as dt, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base_lineage  # noqa: E402
import yaml  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))


def staleness():
    b = yaml.safe_load(open(os.path.join(INFRA, 'images', 'containers', 'base-images.yaml'), encoding='utf-8'))
    return b['staleness']['age_days']


def judge(records, current, today, age_days, eol):
    rows, alerts = [], []
    for rec in records:
        lin, team = rec['lineage'], rec['owner']
        bases = ([lin['base']] if lin.get('base') else []) + [b for b in lin.get('stage_bases', []) if b != lin.get('base')]
        for b in bases:
            name, digest = b['name'], b['digest']
            cur = current.get(name) or {}
            pub = (cur.get('published') or {}).get(digest)
            age = (today - dt.date.fromisoformat(str(pub))).days if pub else None
            row = {'image': lin['image'], 'owner': team, 'base': name, 'digest': digest, 'age_days': age,
                   'current': cur.get('digest'), 'end_of_life': str(eol.get(name)) if eol.get(name) else None, 'alerts': []}
            if cur.get('digest') and cur['digest'] != digest:
                row['alerts'].append('superseded')
            if age is None or age > age_days:
                row['alerts'].append('aged')
            if eol.get(name) and eol[name] <= today:
                row['alerts'].append('end-of-life')
            rows.append(row)
            alerts += [{'image': lin['image'], 'owner': team, 'base': name, 'digest': digest, 'alert': a} for a in row['alerts']]
    return rows, alerts


def markdown(rows, today, age_days):
    lines = [f'# Base image lineage, {today}', '', f'A base is stale when superseded, older than {age_days} days, or past end of life.', '',
             '| Image | Owner | Base | Age (days) | Current | Alerts |', '|---|---|---|---|---|---|']
    for r in sorted(rows, key=lambda r: (not r['alerts'], r['owner'], r['image'])):
        cur = 'yes' if r['current'] == r['digest'] else 'no'
        lines.append(f"| {r['image']} | {r['owner']} | {r['base']} | {r['age_days'] if r['age_days'] is not None else 'unknown'} | {cur} | {', '.join(r['alerts']) or 'none'} |")
    return '\n'.join(lines) + '\n'


def main(argv):
    o = dict(zip(argv[0::2], argv[1::2]))
    if not {'--records', '--current', '--report', '--alerts'} <= set(o):
        sys.exit(__doc__)
    today = dt.date.fromisoformat(o.get('--as-of', str(dt.date.today())))
    age = staleness()
    rows, alerts = judge(json.load(open(o['--records'], encoding='utf-8')), json.load(open(o['--current'], encoding='utf-8')),
                         today, age, base_lineage.end_of_life())
    open(o['--report'], 'w', encoding='utf-8').write(markdown(rows, today, age))
    json.dump(alerts, open(o['--alerts'], 'w', encoding='utf-8'), indent=1)
    for a in alerts:
        print(f"{a['alert']}: {a['image']} on {a['base']}, for the {a['owner']}")
    print(f'{len(rows)} base links reported, {len(alerts)} alerts')
    sys.exit(1 if alerts else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
