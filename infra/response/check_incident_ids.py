"""Check that every register reading an incident record ID uses one format, INC-YYYY-NNNN.

Jira Service Management keys each incident record INC-YYYY-NNNN. Several registers hold
their own pattern for that key, so a pattern that drifts lets a mistyped or foreign key
through one tool while another refuses it. This check reads each pattern below and
requires it to accept a well-formed key and refuse the forms a drift has produced
before. CCB-2027-155 asked for this alignment.

Run: python infra/response/check_incident_ids.py [ROOT]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(HERE))

# Each file and the path to its incident pattern.
PATTERNS = [
    ('infra/response/evidence-store.yaml', ['custody', 'incident_pattern']),
    ('infra/response/notification.yaml', ['page', 'incident_pattern']),
    ('infra/jira/change.yaml', ['privileged_citation', 'incident_record_id']),
    ('infra/network/remote-access.yaml', ['disconnect', 'record_id']),
    ('infra/response/eradication.yaml', ['incident_pattern']),
    ('infra/endpoint/response.yaml', ['live_response', 'incident_pattern']),
]
GOOD = ['INC-2099-0042', 'INC-2031-9999']
BAD = ['INC-42', 'IR-2099-0042', 'INC-2099-42', 'INC-2099-0042 host', 'inc-2099-0042']

errors = []
for rel, keys in PATTERNS:
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(path):
        errors.append(f'{rel}: missing')
        continue
    node = yaml.safe_load(open(path, encoding='utf-8'))
    for k in keys:
        node = node.get(k) if isinstance(node, dict) else None
    if not isinstance(node, str):
        errors.append(f"{rel}: holds no pattern at {'.'.join(keys)}")
        continue
    try:
        rx = re.compile(node)
    except re.error as e:
        errors.append(f'{rel}: {node!r} is not a pattern ({e})')
        continue
    for g in GOOD:
        if not rx.fullmatch(g):
            errors.append(f'{rel}: refuses the well-formed key {g}')
    for b in BAD:
        if rx.fullmatch(b):
            errors.append(f'{rel}: accepts {b!r}, which is not an incident record key')

# The PIM citation detection must accept the same key.
det = open(os.path.join(ROOT, 'infra', 'splunk', 'detections', 'change-control.yaml'), encoding='utf-8').read()
if '(CHG|INC)-\\d{4}-\\d{4}' not in det:
    errors.append('change-control.yaml: the PIM citation detection must accept CHG and INC keys of the same form')

if errors:
    sys.exit('Incident ID check failed:\n  ' + '\n  '.join(errors))
print(f'{len(PATTERNS)} incident record patterns and the PIM citation detection all read INC-YYYY-NNNN')
