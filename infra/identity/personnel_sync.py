"""Decide what the personnel extracts change in the directory. ID-1.8.1 and ID-1.8.2,
under AMP Sections 1 and 4 and infra/identity/enrollment.yaml.

sync-personnel.yml passes each source's extract and the directory's accounts that carry
a DoD ID number. The decisions are:
  stage    an active person with no account gets a disabled account in their team's OU,
           which enroll-person.yml enables once the card is bound (ID-1.1.5)
  update   a changed name, team, email, or mark is written to the account (ID-1.8.1)
  reproof  a change enrollment.yaml lists as a re-proofing trigger, or a return after more
           than the set number of months, flags the account (ID-1.1.6)
  disable  a separated person, or one missing from their source's full extract, loses
           every account sharing their DoD ID number (ID-1.8.2)
  halt     a full extract that would disable more than the set share of a source's
           enabled accounts is held back, since a truncated file looks the same
  invalid  a row that breaks the agreed format is reported and never acted on

An explicit separation is acted on even when its source is halted, since only absences
can come from a broken file.

Usage: python personnel_sync.py input.json   (prints the decisions as JSON)
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = yaml.safe_load(open(os.path.join(HERE, 'enrollment.yaml'), encoding='utf-8'))
TEAMS = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'ansible', 'roles', 'ad_structure', 'defaults', 'main.yml'),
                            encoding='utf-8'))['ad_structure_teams']

MARK_FIELDS = ('affiliation', 'personnel_category', 'citizenship')
REPROOF_FIELDS = ('surname', 'given', 'citizenship', 'affiliation', 'personnel_category')
PLAIN_FIELDS = ('team', 'email')


def problems(row, feed):
    """Why a row breaks the agreed format, or an empty list."""
    out = [f'no {f}' for f in REG['feed_fields'] if f != 'separation_date' and not row.get(f)]
    if out:
        return out
    if not re.match(REG['binding']['anchor_pattern'], str(row['dod_id'])):
        out.append('the DoD ID number is not ten digits')
    if row['state'] not in REG['feed_states']:
        out.append(f"state {row['state']!r} is not one the feed may send")
    if row['team'] not in TEAMS:
        out.append(f"team {row['team']!r} is not a KESTREL team")
    if row['affiliation'] not in feed['statuses']:
        out.append(f"{feed['id']} may not send affiliation {row['affiliation']!r}")
    if row['personnel_category'] not in REG['marking']['personnel_categories']:
        out.append(f"personnel category {row['personnel_category']!r} is not in the taxonomy")
    if not re.match(REG['marking']['citizenship_pattern'], str(row['citizenship'])):
        out.append('citizenship is not an ISO 3166-1 alpha-3 code')
    if row['state'] == 'separated' and not row.get('separation_date'):
        out.append('a separation without its date')
    return out


def display_name(row):
    """The marked display name the AMP Appendix sets."""
    status = next(s for s in REG['marking']['statuses'] if s['id'] == row['affiliation'])
    prefix = status['prefix']
    if row['citizenship'] != REG['marking']['domestic']:
        prefix = f"{prefix} {row['citizenship']}".strip()
    return REG['marking']['display_name'].format(prefix=prefix, surname=row['surname'], given=row['given']).strip()


def months_between(earlier, later):
    return (later.year - earlier.year) * 12 + later.month - earlier.month - (later.day < earlier.day)


def decide(data):
    now = dt.datetime.fromisoformat(data['now'])
    feeds = {f['id']: f for f in REG['feeds']}
    accounts = data['accounts']
    by_anchor = {}
    for a in accounts:
        by_anchor.setdefault(a['dod_id'], []).append(a)
    out = {k: [] for k in ('stage', 'update', 'reproof', 'disable', 'halt', 'invalid')}
    disabled = set()

    def disable(anchor, reason, source):
        for a in by_anchor.get(anchor, []):
            if a['enabled'] and a['sam'] not in disabled:
                disabled.add(a['sam'])
                out['disable'].append({'sam': a['sam'], 'dod_id': anchor, 'tier0': bool(a.get('tier0')),
                                       'source': source, 'reason': reason})

    for source, extract in data['extracts'].items():
        feed = feeds.get(source)
        if feed is None:
            out['invalid'].append({'source': source, 'row': None, 'problems': ['not a registered feed']})
            continue
        seen = set()
        for row in extract['rows']:
            bad = problems(row, feed)
            if bad:
                out['invalid'].append({'source': source, 'dod_id': row.get('dod_id'), 'problems': bad})
                # A malformed row still shows the person is in the file, so it never
                # reads as an absence.
                seen.add(str(row.get('dod_id')))
                continue
            anchor = str(row['dod_id'])
            seen.add(anchor)
            gone = row['state'] == 'separated' or (
                row.get('separation_date') and dt.datetime.fromisoformat(row['separation_date']) <= now)
            if gone:
                disable(anchor, f"separation recorded for {row.get('separation_date')}", source)
                continue
            mine = [a for a in by_anchor.get(anchor, []) if not a.get('tier0')]
            if not mine:
                out['stage'].append({'dod_id': anchor, 'source': source, 'team': row['team'], 'email': row['email'],
                                     'display_name': display_name(row), 'surname': row['surname'], 'given': row['given'],
                                     **{f: row[f] for f in MARK_FIELDS}})
                continue
            for a in mine:
                if not a['enabled'] and a.get('disabled_on'):
                    gap = months_between(dt.datetime.fromisoformat(a['disabled_on']), now)
                    if gap > REG['returning_after_months']:
                        out['reproof'].append({'sam': a['sam'], 'dod_id': anchor,
                                               'reason': f'returns after {gap} months without an account'})
                changes = {f: row[f] for f in REPROOF_FIELDS + PLAIN_FIELDS if str(a.get(f, '')) != str(row[f])}
                if changes:
                    changes['display_name'] = display_name(row)
                    changes['source'] = source
                    out['update'].append({'sam': a['sam'], 'dod_id': anchor, 'set': changes})
                    hit = sorted(set(changes) & set(REPROOF_FIELDS))
                    if hit:
                        out['reproof'].append({'sam': a['sam'], 'dod_id': anchor,
                                               'reason': 'changed ' + ', '.join(f.replace('_', ' ') for f in hit)})

        if extract.get('kind') != 'full' or not REG['sync']['absent_means_departed']:
            continue
        mine = [a for a in accounts if a.get('source') == source and a['enabled'] and not a.get('tier0')]
        absent = sorted({a['dod_id'] for a in mine if a['dod_id'] not in seen})
        limit = max(REG['sync']['halt_minimum'], int(REG['sync']['halt_share'] * len(mine)))
        if len(absent) > limit:
            out['halt'].append({'source': source, 'absent': len(absent), 'enabled': len(mine), 'limit': limit})
            continue
        for anchor in absent:
            disable(anchor, f'missing from the {source} full extract', source)
    return out


if __name__ == '__main__':
    print(json.dumps(decide(json.load(open(sys.argv[1], encoding='utf-8'))), indent=1))
