"""Build KESTREL's Security Controls Traceability Matrix (SCTM).

Reads:
  - tools/sctm/data/*.json: NIST's OSCAL High and privacy baselines, a notional stand-in for
    the CNSSI 1253 High/High/Moderate selection the CCSD names
  - docs/02-ccsd.md: the information types (Section 2), their impact values (Section 3), and the
    tailoring actions (Section 7)
  - docs/03-sadd/control-coverage.md: every control the SADD's outcomes claim
  - tools/sctm/dispositions.py: provider portions, not-applicable controls, and unclaimed
    controls an outcome already meets

Writes:
  - docs/05-sctm/index.md: the matrix a person reads

The SSP build (tools/ssp/build.py) imports this module for the same rows, and writes them
into KESTREL's one OSCAL system security plan, docs/06-ssp/kestrel-ssp.oscal.json.

Run from the repository root: python tools/sctm/build.py
"""
import glob
import json
import os
import re
import sys
import uuid
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'evidence'))
import paths as EP  # noqa: E402
from dispositions import PROVIDERS, INHERITED, NOT_APPLICABLE, MET_UNCLAIMED, NARROW, HELD_BY  # noqa: E402
import operating  # noqa: E402

VERSION, DATE = '0.104', '2030-08-31'
SOURCES = {'CCSD': '1.2', 'SADD': '1.1', 'SIP': '1.5'}
DATA = os.path.join(ROOT, 'tools', 'sctm', 'data')
OUT = os.path.join(ROOT, 'docs', '05-sctm')
BASE_URL = 'https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev5/json/'
HIGH = 'NIST_SP-800-53_rev5_HIGH-baseline_profile.json'
PRIVACY = 'NIST_SP-800-53_rev5_PRIVACY-baseline_profile.json'
NS = 'https://github.com/jessestarkey/Kestrel/ns/sctm'
UUID_NS = uuid.UUID('6f1d4c2a-9b7e-4e1f-8a35-2c0d5e7b9a41')
FAMILIES = ['AC', 'AT', 'AU', 'CA', 'CM', 'CP', 'IA', 'IR', 'MA', 'MP', 'PE', 'PL', 'PM', 'PS',
            'PT', 'RA', 'SA', 'SC', 'SI', 'SR']
CHAPTERS = {'ID': '02-identity', 'DI': '03-device-and-infrastructure', 'NE': '04-network-and-environment',
            'AP': '05-application', 'AI': '06-artificial-intelligence', 'DA': '07-data', 'DE': '08-detection',
            'RS': '09-response', 'RC': '10-recovery', 'GV': '11-governance', 'RK': '12-risk', 'CO': '13-compliance'}


def uid(*parts):
    return str(uuid.uuid5(UUID_NS, '/'.join(parts)))


def from_oscal(i):
    m = re.fullmatch(r'([a-z]{2})-(\d+)(?:\.(\d+))?', i)
    return f"{m[1].upper()}-{m[2]}" + (f"({m[3]})" if m[3] else '')


def to_oscal(c):
    m = re.fullmatch(r'([A-Z]{2})-(\d+)(?:\((\d+)\))?', c)
    return f"{m[1].lower()}-{m[2]}" + (f".{m[3]}" if m[3] else '')


def key(c):
    m = re.fullmatch(r'([A-Z]{2})-(\d+)(?:\((\d+)\))?', c)
    return (FAMILIES.index(m[1]), int(m[2]), int(m[3] or 0))


def base(c):
    return c.split('(')[0]


def baseline(name):
    d = json.load(open(os.path.join(DATA, name), encoding='utf-8'))
    return [from_oscal(i) for imp in d['profile']['imports']
            for inc in imp.get('include-controls', []) for i in inc.get('with-ids', [])]


def section(text, heading):
    i = text.index(heading)
    j = text.find('\n## ', i + len(heading))
    return text[i:j if j > 0 else len(text)]


def rows(block):
    out = []
    for line in block.splitlines():
        if line.startswith('| ') and not line.startswith('|---'):
            out.append([c.strip() for c in line.strip().strip('|').split('|')])
    return out[1:]


def unbold(s):
    return s.replace('**', '').strip()


# Sources
ccsd = open(os.path.join(ROOT, 'docs', '02-ccsd.md'), encoding='utf-8').read()
actions = OrderedDict()
for r in rows(section(ccsd, '## 7. Tailoring Actions')):
    if r[0].isdigit():
        actions[r[1]] = {'n': int(r[0]), 'action': r[2], 'decision': r[-1]}
types = {}
for r in rows(section(ccsd, '## 2.')):
    if r[0].isdigit():
        types[int(r[0])] = {'title': r[1], 'id': r[2].split(',')[0].strip()}
for r in rows(section(ccsd, '## 3.')):
    if r[0].isdigit() and int(r[0]) in types:
        types[int(r[0])].update(c=unbold(r[2]), i=unbold(r[3]), a=unbold(r[4]))

claims = {}
for line in open(os.path.join(ROOT, 'docs', '03-sadd', 'control-coverage.md'), encoding='utf-8'):
    m = re.match(r'\| ([A-Z]{2}-\d+(?:\(\d+\))?) \| (Full|Partial) \| ([^|]+) \|', line)
    if m:
        claims[m[1]] = (m[2], [o.strip() for o in m[3].split(',')])

high, privacy = baseline(HIGH), baseline(PRIVACY)
removed = {c for c, a in actions.items() if a['action'] == 'Removed'}
added = {c for c, a in actions.items() if a['action'] == 'Added'}
selected = (set(high) | set(privacy) | added)
removed_all = {c for c in selected if base(c) in removed or c in removed} | removed
selected -= removed_all


def tailoring(c):
    a = actions.get(c)
    if a:
        d = a['decision']
        pending = ', proposed' if d.startswith('Pending') else (', approved with conditions' if d.startswith('Modified') else '')
        return f"Action {a['n']}: {a['action'].lower()}{pending}"
    if base(c) in actions and actions[base(c)]['action'] == 'Removed':
        return f"Removed with its base, action {actions[base(c)]['n']}"
    return ''


# Rows
matrix = []
for c in sorted(selected | removed_all, key=key):
    row = {'control': c, 'tailoring': tailoring(c), 'claim': claims.get(c), 'providers': [], 'portion': '',
           'note': '', 'gap': None}
    prov = INHERITED.get(c) or INHERITED.get(c[:2])
    if prov:
        row['providers'], row['portion'] = prov
    if c in removed_all:
        row['designation'] = 'Removed'
    elif c in NOT_APPLICABLE:
        row['designation'], row['note'] = 'Not applicable', NOT_APPLICABLE[c]
    elif c in claims:
        row['designation'] = 'Hybrid' if prov else 'System-Specific'
    elif c in MET_UNCLAIMED:
        o, why = MET_UNCLAIMED[c]
        row['designation'] = 'Hybrid' if prov else 'System-Specific'
        row['note'] = f"Held by {o}, which does not claim it. {why}"
        row['gap'] = ('met', o)
    elif prov:
        row['designation'] = 'Inherited'
    else:
        row['designation'] = 'Unassigned'
        row['note'] = 'No outcome or provider holds it.'
        row['gap'] = ('open', None)
    if c in NARROW and c in claims and c not in HELD_BY:
        row['note'] = (row['note'] + ' ' if row['note'] else '') + 'Its only owners are narrow outcomes. A system-wide owner is still to be named.'
        row['gap'] = ('narrow', None)
    if c in HELD_BY and row['designation'] in ('System-Specific', 'Hybrid'):
        row['held'] = HELD_BY[c][0]
    matrix.append(row)
beyond = sorted(set(claims) - selected - removed_all, key=key)


def outcomes(row):
    if not row['claim']:
        return 'None'
    return f"{', '.join(row['claim'][1])} ({row['claim'][0]})"


def providers(row):
    return ', '.join(PROVIDERS[p][0] for p in row['providers'])


def cell(s):
    return s.replace('|', '\\|')


# Control names, each outcome's claim sentences, and each outcome's build status
TITLES = json.load(open(os.path.join(DATA, 'control-titles.json'), encoding='utf-8'))['titles']
FAMILY_NAMES = {'AC': 'Access Control', 'AT': 'Awareness and Training', 'AU': 'Audit and Accountability',
                'CA': 'Assessment, Authorization, and Monitoring', 'CM': 'Configuration Management',
                'CP': 'Contingency Planning', 'IA': 'Identification and Authentication', 'IR': 'Incident Response',
                'MA': 'Maintenance', 'MP': 'Media Protection', 'PE': 'Physical and Environmental Protection',
                'PL': 'Planning', 'PM': 'Program Management', 'PS': 'Personnel Security',
                'PT': 'PII Processing and Transparency', 'RA': 'Risk Assessment', 'SA': 'System and Services Acquisition',
                'SC': 'System and Communications Protection', 'SI': 'System and Information Integrity',
                'SR': 'Supply Chain Risk Management'}


def slug(heading):
    s = re.sub(r'[^\w\- ]', '', heading.strip().lower())
    return s.replace(' ', '-')


OUTCOME = {}      # outcome ID -> (title, SADD chapter file), for the links into the SSP
CAPS = {}         # capability ID -> title, since the SSP narrates by capability
for code, chapter in CHAPTERS.items():
    path = os.path.join(ROOT, 'docs', '03-sadd', chapter + '.md')
    if not os.path.exists(path):
        continue
    text = open(path, encoding='utf-8').read()
    for m in re.finditer(r'^## ([A-Z]{2}-\d+): (.+)$', text, re.M):
        CAPS[m.group(1)] = m.group(2).strip()
    for blk in re.split(r'\n### ', text)[1:]:
        head, _, _ = blk.partition('\n')
        oid, _, title = head.partition(': ')
        OUTCOME[oid.strip()] = (title.strip(), chapter + '.md')

# Evidence records, one per activity, mapped to the controls each one's record says it supports.
EVIDENCE = {}     # control ID -> [activity IDs with an evidence record]
BLOB = 'https://github.com/jessestarkey/Kestrel/blob/main'


def evidence_url(activity):
    return f'{BLOB}/{EP.rel(activity, "README.md")}'


for _rec in sorted(glob.glob(os.path.join(ROOT, 'evidence', '*', '*', '*', '*', 'README.md'))):
    _m = re.search(r'^\| Controls supported \| (.+?) \|$', open(_rec, encoding='utf-8').read(), re.M)
    for _c in re.findall(r'\b[A-Z]{2}-\d+(?:\(\d+\))?', _m.group(1) if _m else ''):
        EVIDENCE.setdefault(_c, []).append(os.path.basename(os.path.dirname(_rec)))
# A control held by an outcome the SADD does not yet list for it takes that outcome's
# named records as its evidence (HELD_BY in dispositions.py).
for _c, (_o, _acts, _why) in HELD_BY.items():
    for _a in _acts:
        if os.path.exists(EP.record(_a, 'README.md')) and _a not in EVIDENCE.get(_c, []):
            EVIDENCE.setdefault(_c, []).append(_a)
RECORD = operating.Record()

# The SCA's standing Other Than Satisfied determinations (determinations.yaml). A row shows
# its determination beside its status, since the status is not an assessment result
# (SCA-2030-07, observation O-1).
import yaml  # noqa: E402
DETERMINED = {d['control']: d for d in (yaml.safe_load(open(os.path.join(ROOT, 'tools', 'sctm', 'determinations.yaml'), encoding='utf-8')) or {}).get('determinations') or []}


def determination(c):
    """The sentence a row carries for its standing Other Than Satisfied determination."""
    d = DETERMINED.get(c)
    if not d:
        return ''
    revised = f", revising the Satisfied result of {d['revises']}" if d.get('revises') else ''
    return (f"**Assessment:** The SCA determined it Other Than Satisfied on {d['date']} in {d['cycle']}{revised}. "
            f"{sentence(d['weakness'])}. Tracked by {', '.join(d['tracked_by'])}.")

_status_path = os.path.join(ROOT, 'tools', 'ssp', 'status.json')
BOARD = json.load(open(_status_path, encoding='utf-8'))['status'] if os.path.exists(_status_path) else {}


def built(oid):
    """How far an outcome is built, from the board snapshot."""
    if BOARD.get(oid) == 'Done':
        return 'done'
    if any(k.startswith(oid + '.') and v == 'Done' for k, v in BOARD.items()):
        return 'partial'
    return 'planned'


def owners(row):
    """The outcomes a row's status follows: its claims, or the outcome that holds it."""
    oids = row['claim'][1] if row['claim'] else [row['gap'][1]] if row['gap'] and row['gap'][1] else []
    return oids + ([row['held']] if row.get('held') and row['held'] not in oids else [])


def operating_gaps(row):
    """What the operating record still lacks for a row whose outcomes are Done."""
    return RECORD.gaps(row['control'], EVIDENCE.get(row['control'], []))


def impl_status(row):
    d = row['designation']
    if d in ('Removed', 'Not applicable', 'Inherited'):
        return d
    if d == 'Unassigned':
        return 'No owner'
    states = [built(o) for o in owners(row)]
    if states and all(s == 'done' for s in states):
        # SAR-2030-007. Done on the board is not enough without the operating record.
        return 'Partially implemented' if operating_gaps(row) else 'Implemented'
    if any(s != 'planned' for s in states):
        return 'Partially implemented'
    return 'Planned'


def sentence(s):
    s = s.strip()
    return s[0].upper() + s[1:] if s else s


WRITTEN = {}      # control -> its implementation narrative, from tools/sctm/narrative/<family>.md
for path in sorted(glob.glob(os.path.join(ROOT, 'tools', 'sctm', 'narrative', '[A-Z][A-Z].md'))):
    for blk in re.split(r'\n## ', open(path, encoding='utf-8').read())[1:]:
        cid, _, text = blk.partition('\n')
        WRITTEN[cid.strip()] = ' '.join(p.strip() for p in text.strip().split('\n\n'))


def tailoring_note(t):
    m = re.match(r'Action (\d+): (.+?)(, proposed|, approved with conditions)?$', t)
    if m:
        state = {', proposed': ", pending the AO's approval",
                 ', approved with conditions': ', approved by the AO with conditions'}
        return f"CCSD tailoring action {m.group(1)} ({m.group(2).lower()}) applies{state.get(m.group(3), '')}."
    m = re.match(r'Removed with its base, action (\d+)', t)
    return f'CCSD tailoring action {m.group(1)} removed it with its base control.' if m else ''


def narrative(row):
    """How KESTREL meets one control, in plain implementation terms, then where the SSP tells it."""
    parts = []
    c, d = row['control'], row['designation']
    if d == 'Removed':
        a = actions.get(c)
        return f"CCSD tailoring action {a['n']} removed it." if a else tailoring_note(row['tailoring'])
    if c in WRITTEN:
        parts.append(WRITTEN[c])
    elif d not in ('Inherited', 'Not applicable', 'Unassigned'):
        parts.append('*Implementation narrative not yet written.*')
    if row['portion'] and not (d == 'Inherited' and c in WRITTEN):
        names = [PROVIDERS[p][0] for p in row['providers']]
        who = names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]
        parts.append(f"**Inherited from {who}:** {sentence(row['portion'])}.")
    if d == 'Not applicable':
        parts.append(row['note'])
    elif d == 'Unassigned':
        parts.append('Nothing in the design implements it yet, and it is tracked as a gap.')
    elif row['gap'] and row['gap'][0] == 'met':
        parts.append('The design meets it, but the SADD does not yet claim it, so it is tracked as a gap.')
    elif row['gap'] and row['gap'][0] == 'narrow':
        parts.append('A system-wide owner is still to be named, and it is tracked as a gap.')
    if row.get('held'):
        o = row['held']
        parts.append(f"The program names {OUTCOME.get(o, (o,))[0]} (`{o}`) as the outcome that holds it. {HELD_BY[c][2]} "
                     "The SADD takes the claim at its next revision.")
    if impl_status(row) == 'Partially implemented' and all(built(o) == 'done' for o in owners(row)):
        parts.append('Its outcomes are built, but it is not yet shown in operation. ' + ' '.join(sentence(g) + '.' for g in operating_gaps(row)))
    if row['tailoring']:
        parts.append(tailoring_note(row['tailoring']))
    if determination(c) and d != 'Removed':
        parts.append(determination(c))
    oids = [o for o in (owners(row) if row['claim'] else []) if o in OUTCOME]
    if oids:
        # The SSP narrates by capability, so each outcome links to its capability's section.
        links = [f"[{o}](../06-ssp/{OUTCOME[o][1]}#{slug(o.split('.')[0] + ': ' + CAPS[o.split('.')[0]])})" for o in oids]
        parts.append('The SSP describes ' + ('it' if len(links) == 1 else 'them') + ' under ' + ', '.join(links) + '.')
    ev = EVIDENCE.get(row['control'], [])
    if ev:
        parts.append('Evidence: ' + ', '.join(f'[{a}]({evidence_url(a)})' for a in ev) + '.')
    return ' '.join(parts)


# Page
def main():
    counts = Counter(r['designation'] for r in matrix if r['designation'] != 'Removed')
    gaps_met = [r for r in matrix if r['gap'] and r['gap'][0] == 'met']
    gaps_open = [r for r in matrix if r['gap'] and r['gap'][0] == 'open']
    gaps_narrow = [r for r in matrix if r['gap'] and r['gap'][0] == 'narrow']
    held = [r for r in matrix if r.get('held')]
    in_set = [r for r in matrix if r['designation'] != 'Removed']
    L = []
    L += ['> **Notional system.** KESTREL is fictional. Its control selection uses NIST\'s published baselines as a stand-in, as Control Set explains.', '',
          '# KESTREL Security Controls Traceability Matrix (SCTM)', '',
          '*Generated by `tools/sctm/build.py` from the CCSD, the SADD, and the curated dispositions in `tools/sctm/dispositions.py`. Edit those, not this page.*', '',
          'This matrix carries every control in KESTREL\'s approved set to the SADD outcomes that implement it, the providers it inherits from, and where its evidence is kept. '
          "The same rows are kept as OSCAL in KESTREL's system security plan, [`kestrel-ssp.oscal.json`](../06-ssp/kestrel-ssp.oscal.json), under SCTM Automation via Machine-Readable Format (OSCAL) (`GV-5.9.4`).", '',
          '---', '', '## Document Control', '', '| Field | Value |', '|---|---|',
          '| Program / System Name | KESTREL |', f'| SCTM Version | {VERSION} |', f'| Date | {DATE} |',
          '| Prepared By | KESTREL ISSM, with the PMO ISSE |',
          f"| Source CCSD Version | {SOURCES['CCSD']} |", f"| Source SADD Version | {SOURCES['SADD']} |", f"| Source SIP Version | {SOURCES['SIP']} |",
          '| SSP Validation | Built from the same sources as the SSP, and compared with it control by control on every change, as Review and Update describes. |',
          '| Classification / Handling | Notional, Unclassified |', '', '### Version History', '',
          '| Version | Date | Author | Description of Changes |', '|---|---|---|---|',
          '| 0.1 | 2026-11-25 | KESTREL ISSM | Initial matrix, built against the SADD before SSP validation |',
          f'| 0.2 | 2027-02-15 | KESTREL ISSM | Recast as a checklist by control family, with control names, implementation status from the board, and a narrative per control. The OSCAL moved into the SSP. |',
          f'| 0.3 | 2027-02-15 | KESTREL ISSM | Wrote an implementation narrative for every control KESTREL implements in whole or in part |',
          f'| 0.4 | 2027-02-15 | KESTREL ISSM | Moved the 21 held-but-unclaimed controls to their new SABER v2.0 claims, and recorded MP-6(3) as not applicable |',
          f'| 0.5 | 2027-02-15 | KESTREL ISSM | Assigned AC-18(5) to Wireless Network Access Control, leaving no control without an owner |',
          f'| 0.6 | 2027-02-15 | KESTREL ISSM | Recorded the first implemented controls, and linked each control to its evidence records |',
          f'| 0.7 | 2027-03-15 | KESTREL ISSM | Recorded the identity platform and the approved AMP |',
          f'| 0.8 | 2027-04-15 | KESTREL ISSM | Recorded the centralized key management infrastructure |',
          f'| 0.9 | 2027-05-15 | KESTREL ISSM | Recorded the HSMs and their security world |',
          f'| 0.10 | 2027-06-15 | KESTREL ISSM | Recorded private DNS, certificates, and private connectivity |',
          f'| 0.11 | 2027-07-15 | KESTREL ISSM | Recorded the shared rule base, segmentation, and the cloud hub |',
          f'| 0.12 | 2027-07-22 | KESTREL ISSM | Recorded the CCSD as Done, with its check against this matrix |',
          f'| 0.13 | 2027-07-22 | KESTREL ISSM | Tied every inherited and hybrid control to a provider in the authorization register |',
          f'| 0.14 | 2027-07-29 | KESTREL ISSM | Recorded the DMZ edge and managed service integration |',
          f'| 0.15 | 2027-08-05 | KESTREL ISSM | Recorded the board and the isolated build runners |',
          '| 0.16 | 2027-08-12 | KESTREL ISSM | Recorded the asset inventory and license tracking |',
          '| 0.17 | 2027-08-26 | KESTREL ISSM | Recorded the compute baselines, and corrected SC-4 to Azure Dedicated Host |',
          '| 0.18 | 2027-09-02 | KESTREL ISSM | Recorded the VDI golden image, completing secure compute baselines |',
          '| 0.19 | 2027-09-16 | KESTREL ISSM | Recorded key rotation, the key hierarchy, customer-managed key provisioning, and the recovery vaults |',
          '| 0.20 | 2027-09-30 | KESTREL ISSM | Recorded encryption at rest and its compliance monitoring |',
          '| 0.21 | 2027-09-30 | KESTREL ISSM | Moved the assessment and ATO dates under the schedule re-baseline, CCB-2027-019 |',
          '| 0.22 | 2027-10-02 | KESTREL ISSM | Recorded the security monitoring platform, its sources, and its routing |',
          '| 0.23 | 2027-10-07 | KESTREL ISSM | Recorded resource logging for data services, clusters, and the edge |',
          '| 0.24 | 2027-10-09 | KESTREL ISSM | Recorded network logging for flows, firewalls, and resolvers |',
          '| 0.25 | 2027-10-13 | KESTREL ISSM | Recorded user authentication, the notice and consent banner, and logon limits |',
          '| 0.26 | 2027-10-14 | KESTREL ISSM | Recorded cloud workload identities |',
          '| 0.27 | 2027-10-16 | KESTREL ISSM | Rebased on CCSD 1.1 and SADD 1.0, which the AO approved |',
          '| 0.28 | 2027-10-18 | KESTREL ISSM | Rebased on Security Implementation Plan 0.16 |',
          '| 0.29 | 2027-10-24 | KESTREL ISSM | Recorded just-in-time privileged access and privileged session brokering |',
          '| 0.30 | 2027-10-27 | KESTREL ISSM | Recorded vault access controls and least-privilege build infrastructure |',
          '| 0.31 | 2027-10-30 | KESTREL ISSM | Added the reconciliation with the SSP and the update triggers, as Review and Update |',
          '| 0.32 | 2027-11-01 | KESTREL ISSM | Recorded administrative tiering and privileged access workstations |',
          '| 0.33 | 2027-11-02 | KESTREL ISSM | Recorded the tagging framework |',
          '| 0.34 | 2027-11-03 | KESTREL ISSM | Recorded the cryptographic inventory and the TLS actions from NSA advisory PP-26-4956 |',
          '| 0.35 | 2027-11-04 | KESTREL ISSM | Recorded the package sources and reserved package names |',
          '| 0.36 | 2027-11-06 | KESTREL ISSM | Recorded the approved Application Security Plan |',
          '| 0.37 | 2027-11-08 | KESTREL ISSM | Recorded image signing and signature checking at admission |',
          '| 0.38 | 2027-11-10 | KESTREL ISSM | Recorded build provenance and its check at the release gate |',
          '| 0.39 | 2027-11-12 | KESTREL ISSM | Recorded the admission rules and the pipeline policy gate |',
          '| 0.40 | 2027-11-13 | KESTREL ISSM | Recorded the runtime configuration baseline |',
          '| 0.41 | 2027-11-14 | KESTREL ISSM | Recorded the sensitive path list and its required approvals |',
          '| 0.42 | 2027-11-15 | KESTREL ISSM | Recorded dependency review and its criteria |',
          '| 0.43 | 2027-11-16 | KESTREL ISSM | Recorded the SAST gate and its false-positive baseline |',
          '| 0.44 | 2027-11-17 | KESTREL ISSM | Recorded the container scanning gate |',
          '| 0.45 | 2027-11-18 | KESTREL ISSM | Recorded the approved risk assessment methodology |',
          '| 0.46 | 2027-11-19 | KESTREL ISSM | Recorded the business impact analysis tiers |',
          '| 0.47 | 2027-11-20 | KESTREL ISSM | Recorded the pipeline integrity guard |',
          '| 0.48 | 2027-11-23 | KESTREL ISSM | Recorded the Security Impact Analysis intake |',
          '| 0.49 | 2027-11-26 | KESTREL ISSM | Recorded application intake |',
          '| 0.50 | 2027-11-27 | KESTREL ISSM | Recorded the interim continuous monitoring plan |',
          '| 0.51 | 2027-11-29 | KESTREL ISSM | Recorded the approved VPMP |',
          '| 0.52 | 2027-11-30 | KESTREL ISSM | Recorded the evidence repository, and removed an evidence link SI-10 does not carry |',
          '| 0.53 | 2027-12-02 | KESTREL ISSM | Recorded the POA&M procedure |',
          '| 0.54 | 2027-12-03 | KESTREL ISSM | Recorded the appointment letters |',
          '| 0.55 | 2027-12-03 | KESTREL ISSM | Recorded automated certificate renewal |',
          '| 0.56 | 2027-12-06 | KESTREL ISSM | Recorded TLS enforcement |',
          '| 0.57 | 2027-12-08 | KESTREL ISSM | Recorded SBOM generation |',
          f'| 0.58 | 2027-12-09 | KESTREL ISSM | Recorded fielded dependency monitoring |',
          f'| 0.59 | 2027-12-11 | KESTREL ISSM | Recorded the AI use case inventory and its tier criteria |',
          f'| 0.60 | 2027-12-13 | KESTREL ISSM | Recorded the AI/ML Governance Review Board |',
          f'| 0.61 | 2027-12-16 | KESTREL ISSM | Recorded AI use case intake |',
          '| 0.62 | 2027-12-17 | KESTREL ISSM | Recorded the approved AI/ML Security Plan |',
          '| 0.63 | 2027-12-18 | KESTREL ISSM | Recorded the privileged role catalog and group baseline |',
          '| 0.64 | 2027-12-19 | KESTREL ISSM | Recorded the approved-flow baseline and micro-segmentation |',
          '| 0.65 | 2027-12-23 | KESTREL ISSM | Recorded threat modeling, its asset libraries, and the design gate |',
          '| 0.66 | 2027-12-23 | KESTREL ISSM | Recorded threat models built with one asset per declared resource |',
          '| 0.67 | 2027-12-23 | KESTREL ISSM | Recorded every Azure log routed to Splunk |',
          '| 0.68 | 2027-12-27 | KESTREL ISSM | Recorded infrastructure and identity logging and the audit procedures |',
          '| 0.69 | 2027-12-28 | KESTREL ISSM | Recorded audit record integrity and logging failure alerts |',
          '| 0.70 | 2027-12-30 | KESTREL ISSM | Recorded the interconnection agreements |',
          '| 0.71 | 2028-01-02 | KESTREL ISSM | Recorded the supplier register |',
          '| 0.72 | 2028-01-03 | KESTREL ISSM | Recorded the approved recovery objectives |',
          '| 0.73 | 2028-01-04 | KESTREL ISSM | Recorded the backup coverage baseline |',
          '| 0.74 | 2028-01-07 | KESTREL ISSM | Recorded endpoint coverage and the vulnerability scanners, and moved to SIP 0.20 |',
          '| 0.75 | 2028-01-08 | KESTREL ISSM | Recorded remediation tiers and the tiering job, and moved to SIP 0.21 |',
          '| 0.76 | 2028-01-08 | KESTREL ISSM | Moved to SIP 0.22, which adds AI assistance in security functions and changes no control claim |',
          f'| 0.77 | 2028-01-09 | KESTREL ISSM | Recorded the landing zone pipeline and detection of changes made outside code, and moved to SIP 0.23 |',
          '| 0.78 | 2028-01-10 | KESTREL ISSM | Recorded application registration in the shared inventory |',
          '| 0.79 | 2028-01-10 | KESTREL ISSM | Stated backups and recovery by recovery objective, kept separate from mission criticality, and moved to SIP 0.24 |',
          '| 0.80 | 2028-02-03 | KESTREL ISSM | Recorded the interim IRP\'s approval under IR-1, IR-8, and IR-8(1), and moved to SIP 0.28 |',
          '| 0.81 | 2028-02-04 | KESTREL ISSM | Recorded the interim authorization to test under CA-6 and PM-10 |',
          '| 0.82 | 2028-03-01 | KESTREL ISSM | Recorded the Phase 1 work of twenty outcomes, and moved to SIP 0.29 |',
          '| 0.83 | 2028-03-27 | KESTREL ISSM | Recorded the Phase 1 work of thirteen outcomes, and moved to SIP 1.0 |',
          '| 0.84 | 2028-05-12 | KESTREL ISSM | Recorded the Phase 1 work of twenty outcomes |',
          '| 0.85 | 2028-06-03 | KESTREL ISSM | Recorded the Phase 1 work of twelve outcomes, with the outside deliveries each waited on |',
          '| 0.86 | 2028-06-30 | KESTREL ISSM | Recorded the last Phase 1 work, twelve outcomes |',
          '| 0.87 | 2028-07-18 | KESTREL ISSM | Recorded the first Phase 2 batch, thirty-four outcomes |',
          '| 0.88 | 2028-08-05 | KESTREL ISSM | Recorded the second Phase 2 batch, twenty-eight outcomes |',
          '| 0.89 | 2028-08-24 | KESTREL ISSM | Recorded the third Phase 2 batch, thirty-four outcomes |',
          '| 0.90 | 2028-09-11 | KESTREL ISSM | Recorded the fourth Phase 2 batch, twenty-five outcomes |',
          '| 0.91 | 2028-09-29 | KESTREL ISSM | Recorded the fifth Phase 2 batch, twenty-two outcomes |',
          '| 0.92 | 2028-10-18 | KESTREL ISSM | Recorded the sixth Phase 2 batch, fifteen outcomes |',
          '| 0.93 | 2028-11-06 | KESTREL ISSM | Recorded the seventh Phase 2 batch, sixteen outcomes |',
          '| 0.94 | 2028-11-24 | KESTREL ISSM | Recorded the eighth Phase 2 batch, thirteen outcomes |',
          '| 0.95 | 2028-12-13 | KESTREL ISSM | Recorded the ninth Phase 2 batch, seventeen outcomes |',
          '| 0.96 | 2028-12-31 | KESTREL ISSM | Recorded the last Phase 2 batch, sixteen outcomes |',
          '| 0.97 | 2029-02-17 | KESTREL ISSM | Recorded the first Phase 3 batch, thirty outcomes |',
          '| 0.98 | 2029-04-05 | KESTREL ISSM | Recorded the second Phase 3 batch, twenty-three outcomes |',
          '| 0.99 | 2029-05-22 | KESTREL ISSM | Recorded the third Phase 3 batch, sixteen outcomes |',
          '| 0.100 | 2029-06-22 | KESTREL ISSM | Recorded the fourth Phase 3 batch, twenty-one outcomes |',
          '| 0.101 | 2029-12-31 | KESTREL ISSM | Recorded the first Phase 4 batch, twelve outcomes |',
          '| 0.102 | 2030-05-31 | KESTREL ISSM | Recorded the last Phase 3 batch, seven outcomes |',
          '| 0.103 | 2030-06-29 | KESTREL ISSM | Rebased on CCSD 1.2, wrote every narrative in present tense, and made the status check fail an Implemented row in future tense (ASR-2030-01-F10, POAM-2030-030) |',
          f'| 0.104 | {DATE} | KESTREL ISSM | Rebased on SADD 1.1 and SIP 1.5, which take up SABER 2.0. The controls its added activities carry read as partially implemented until the work lands, and the SIA-2030-0001 notice to the AO lists them (CCB-2027-217) |', '',
          '---', '', '## Control Set', '',
          f'The CCSD selects KESTREL\'s controls from the CNSSI 1253 columns for High confidentiality, High integrity, and Moderate availability. '
          f'This notional example does not reproduce those columns. It uses NIST\'s OSCAL [High baseline]({BASE_URL}{HIGH}) and [privacy baseline]({BASE_URL}{PRIVACY}) as a stand-in. '
          f'The CCSD\'s tailoring actions then apply. SI-8 is removed with its enhancements, and SR-11(3) and SA-9(5) are added.', '',
          f'That gives {len(in_set)} controls in the set. The cloud, OT, and IL5 overlays would add rows a real selection carries, and this stand-in omits them.', '',
          '---', '', '## How to Read Each Row', '',
          '- **Control ID** and **Control Name** come from NIST SP 800-53 Rev 5.',
          '- **Designation** is System-Specific when KESTREL implements the whole control, Inherited when a provider does, and Hybrid when both do.',
          "- **Implementation Status** comes from the project board, through the SSP's status snapshot, and from the operating record. A control is Planned until its outcomes' work starts reaching Done, and Partially implemented once some has. It is Implemented only when every outcome that holds it is done and its operating record shows it running: an evidence record supports it, each periodic activity behind that evidence has completed a cycle, and any record the control itself needs exists, such as a reported penetration test or restore-tested backups. A Hybrid control's status is KESTREL's own part, since the provider's part is already in place.",
          "- **Narrative** says how KESTREL meets the control, naming the products and where they run, in future tense until the work is built. It then gives any provider's part and any CCSD tailoring. Its last sentence links to the part of the [SSP](../06-ssp/index.md) that tells the whole story, and each linked entry closes with its [Security Implementation Plan](../04-sip/index.md) record.",
          '- **Evidence** for every row links the activity records that support it, one per activity under `evidence/<activity-id>/`, which the program evidence repository keeps under Compliance Evidence Collection and Retention (`CO-1.3`). A check holds each record to the controls its outcome claims in the SADD.',
          "- **Assessment** appears in a row's narrative when the SCA's latest determination of the control is Other Than Satisfied, with the weakness and the items that track it. Implementation Status is not a determination, so a row can read Implemented while an open weakness holds its determination. A row with no Assessment sentence has no standing Other Than Satisfied result, which does not mean the SCA found it Satisfied.", '',
          '---', '', '## Summary', '', '| Designation | Controls |', '|---|---|']
    for d in ['System-Specific', 'Hybrid', 'Inherited', 'Not applicable', 'Unassigned']:
        L.append(f'| {d} | {counts.get(d, 0)} |')
    L += [f'| **Total** | **{len(in_set)}** |', '',
          f'The SADD claims {sum(1 for r in in_set if r["claim"])} of these controls. It also claims {len(beyond)} controls outside the set, listed at the end.', '',
          '---', '', '## Assessment Determinations', '',
          f"The SCA's latest determinations hold {len(DETERMINED)} controls Other Than Satisfied. Each row below names its cycle, the weakness, and the items that track it. "
          'The SCA changes a determination, and the program records it from the delivery in `tools/sctm/determinations.yaml`.', '',
          '| Control | Cycle | Determined | Implementation Status | Tracked By |', '|---|---|---|---|---|']
    L += [f"| {d['control']} | {d['cycle']} | {d['date']} | {next((impl_status(r) for r in matrix if r['control'] == d['control']), 'Not in the set')} | {', '.join(d['tracked_by'])} |"
          for d in DETERMINED.values()] or ['| None | | | | |']
    L += ['', '---', '', '## Gaps for the SADD\'s Gap Register', '',
          'These rows go to the SADD\'s gap register (Section 9) for disposition.', '',
          f'**Held but unclaimed ({len(gaps_met)}).** An outcome already does this, or is where it belongs, but its mapping does not claim the control. Each needs a claim added to the outcome, or a recorded reason it stays unclaimed.', '',
          ]
    if gaps_met:
        L += ['| Control | Held By | How |', '|---|---|---|']
    for r in gaps_met:
        o, why = MET_UNCLAIMED[r['control']]
        L.append(f"| {r['control']} | {o} | {cell(why)} |")
    if not gaps_met:
        L.append('- None')
    L += ['', f'**No owner ({len(gaps_open)}).** No outcome or provider holds these.', '']
    L += [f"- {r['control']}" for r in gaps_open] or ['- None']
    L += ['', f'**Narrow owners ({len(gaps_narrow)}).** These rest only on narrow outcomes. The SCTM does not read them as system-wide, and each still needs a system-wide owner named.', '']
    L += [f"- {r['control']}: {outcomes(r)}" for r in gaps_narrow] or ['- None']
    L += ['', f'**Owners named outside the SADD ({len(held)}).** The SADD is approved and is not amended between revisions, so the program names these owners here and in the SSP. Each goes to the gap register for its claim at the next SADD revision.', '']
    L += ['| Control | SADD Claim | Held By | Why |', '|---|---|---|---|']
    L += [f"| {r['control']} | {outcomes(r)} | {r['held']} | {cell(HELD_BY[r['control']][2])} |" for r in held]
    L += ['', '---', '', '## Matrix', '']
    for fam in FAMILIES:
        fr = [r for r in matrix if r['control'].startswith(fam + '-')]
        if not fr:
            continue
        L += [f'### {fam}: {FAMILY_NAMES[fam]}', '',
              '| Control ID | Control Name | Designation | Implementation Status | Narrative |', '|---|---|---|---|---|']
        for r in fr:
            L.append(f"| {r['control']} | {cell(TITLES.get(r['control'], ''))} | {r['designation']} | "
                     f"{impl_status(r)} | {cell(narrative(r))} |")
        L.append('')
    L += ['---', '', '## Claimed Beyond the Set', '',
          f'The SADD claims these {len(beyond)} controls, though the set does not select them. They are design choices beyond the baseline, and the SCTM tracks them so a later selection change finds them.', '',
          ', '.join(beyond), '']
    L += ['---', '', '## Review and Update', '',
          '*Traces to GV-5.9.2 and GV-5.9.3.*', '',
          '**Validation against the SSP.** [`tools/sctm/check_ssp.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/sctm/check_ssp.py) '
          'compares every row with the SSP: its designation, its status for the part KESTREL implements, the status of each outcome the SSP names for it, '
          'and its evidence records. The SSP governs on implementation, so a disagreement is fixed in its source, and both are rebuilt together. '
          '[`tools/sctm/check_status.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/sctm/check_status.py) holds every Implemented row to its operating record, under the same rule as Implementation Status. '
          'The check runs in the Validate infrastructure workflow on every change, and the ISSM repeats the comparison by hand twice a year.', '',
          '**Update triggers.** The matrix is rebuilt whenever one of these changes, and the same change reaches the SSP in the same build:', '',
          '- The AO retailors the control set in the CCSD, or an overlay is applied or removed',
          '- The categorization moves the baseline',
          '- The work of an outcome reaches Done, or an implementation is replaced, through the status snapshot from the board',
          '- The authorization or responsibility matrix of a provider changes, through the provider authorization register', '',
          'A control the AO removes keeps its row, with its designation recorded as Removed and its disposition in the narrative.', '']
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, 'index.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    print(f"SCTM: {len(in_set)} controls, {dict(counts)}; gaps met {len(gaps_met)}, open {len(gaps_open)}, narrow {len(gaps_narrow)}; beyond {len(beyond)}")


if __name__ == '__main__':
    main()
