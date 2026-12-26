"""Check KESTREL's rules of behavior. GV-2.4.1.

The rules:
  (1) Approval. The rules name a version and a version history ending in it, the AO
      approved them under a board decision, and they took effect on or after approval
      and not after the clock. The current version's first history row carries the
      approval date. A later row of the same version is a review, dated after the
      approval and not after the clock, and the page's date is the last row's.
  (2) Content. Every rule has a unique RB-nn ID and topics, and together they cover every
      topic PL-4 and PL-4(1) name: usage, security, and privacy responsibilities, and
      social media, external sites, public posting, and the reuse of KESTREL identifiers
      and authenticators elsewhere.
  (3) Signing. Every status in the enrollment register's marking taxonomy has a path for
      its signature, so no population is onboarded around the rules. The acknowledgment
      names the version signed, and the consequence names the PSO.
  (4) Placement. The policy framework registers the rules as a document the AO approves,
      the charter's Section 7 links the page, and the access prerequisites read this file
      for the current version.

Run from the repository root: python tools/policy/check_rules.py [rules-of-behavior.yaml]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'rules-of-behavior.yaml')
rob = yaml.safe_load(open(PATH, encoding='utf-8'))
fw = yaml.safe_load(open(os.path.join(HERE, 'framework.yaml'), encoding='utf-8'))
enrollment = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'enrollment.yaml'), encoding='utf-8'))
prereq = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'prerequisites.yaml'), encoding='utf-8'))
charter = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Governance-Program-Charter.md'), encoding='utf-8').read()
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
# PL-4 asks for usage, security, and privacy responsibilities. PL-4(1) adds social media,
# external sites, public posting, and identifiers and authenticators used elsewhere.
REQUIRED = {'usage', 'security', 'privacy', 'social-media', 'external-sites', 'public-posting', 'identifier-reuse'}
errors = []


def day(v):
    # DATE-PENDING is a lane's placeholder for an approval the coordinator dates. Until
    # it is filled it reads as the clock's date.
    if str(v).strip() == 'DATE-PENDING':
        return clock
    try:
        return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))
    except ValueError:
        return None


# (1) Approval.
version = str(rob.get('version', ''))
if not re.fullmatch(r'\d+\.\d+', version):
    errors.append('the rules need a version such as 1.0')
hist = rob.get('history') or []
if not hist or str(hist[-1].get('version')) != version:
    errors.append('the version history must end in the current version')
if rob.get('approved_by') != 'the government AO':
    errors.append('the government AO approves the rules')
if not re.fullmatch(r'CCB-(\d{4}-\d{3}|PENDING)', str(rob.get('decision', ''))):
    errors.append('the approval must cite its board decision')
approved, effective = day(rob.get('approved')), day(rob.get('effective'))
if not approved or not effective or effective < approved or effective > clock:
    errors.append('the rules take effect on or after their approval, and not after the clock')
first = next((h for h in hist if str(h.get('version')) == version), None)
if first and day(first.get('date')) != approved:
    errors.append('the current version\'s first history row carries the approval date')
for h in hist[hist.index(first) + 1:] if first else []:
    if not approved or not day(h.get('date')) or day(h['date']) <= approved or day(h['date']) > clock:
        errors.append(f"the review row of {h.get('date')} must fall after the approval and not after the clock")
if hist and len(hist) > 1 and str(hist[-1].get('version')) == version and hist[-1] is not first and day(rob.get('reviewed')) != day(hist[-1].get('date')):
    errors.append('the reviewed date is the last review row\'s date')

# (2) Content.
rules = rob.get('rules') or []
ids = [r.get('id') for r in rules]
if len(ids) != len(set(ids)) or not all(re.fullmatch(r'RB-\d{2}', str(i)) for i in ids):
    errors.append('every rule needs a unique RB-nn ID')
covered = {t for r in rules for t in r.get('topics') or []}
for t in sorted(REQUIRED - covered):
    errors.append(f'no rule covers {t}, which PL-4 or PL-4(1) requires')
for r in rules:
    if not r.get('text') or not r.get('topics'):
        errors.append(f"{r.get('id')}: needs its text and topics")

# (3) Signing.
statuses = {s['id'] for s in enrollment['marking']['statuses']}
signing = rob.get('signing') or {}
for s in sorted(statuses - set(signing)):
    errors.append(f'{s}: has no way to sign the rules before access')
for s in sorted(set(signing) - statuses):
    errors.append(f'{s}: is not a status in the enrollment register')
if '{version}' not in rob.get('acknowledgment', ''):
    errors.append('the acknowledgment must name the version signed')
if 'PSO' not in rob.get('consequence', ''):
    errors.append('the consequence must name the referral to the PSO')

# (4) Placement.
doc = next((d for d in fw['documents'].values() if d.get('page') == rob.get('page')), None)
if not doc or not doc.get('approved_by_ao'):
    errors.append('the policy framework must register the rules page as a document the AO approves')
sec7 = charter.split('## 7. ', 1)[-1].split('\n## ', 1)[0]
if f"]({rob.get('page')})" not in sec7:
    errors.append("the charter's Section 7 must link the rules page")
if not any(p.get('version_file') == 'tools/policy/rules-of-behavior.yaml' for p in prereq['prerequisites']):
    errors.append('the access prerequisites must read the current version from this file')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Rules of behavior {version}: {len(rules)} rules covering every PL-4 and PL-4(1) topic, "
      f"with a signing path for each of {len(statuses)} statuses")
