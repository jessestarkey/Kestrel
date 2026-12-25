"""Prove check.py passes the deception register and rejects broken copies. DE-1.5.1 to
DE-1.5.3.

Each case copies the register into a temporary folder outside the repository, breaks one
rule, and runs the check on the copy. Values are built at run time, so no text in this
file is shaped like a credential.
Run from the repository root: python infra/deception/test_check.py
"""
import copy, os, secrets, shutil, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check as C  # noqa: E402

BASE = yaml.safe_load(open(os.path.join(HERE, 'deception.yaml'), encoding='utf-8'))


def token(reg, ref):
    return next(t for t in reg['honeytokens'] + reg['decoys'] if t.get('reference') == ref or t.get('id') == ref)


def drop_spoke(r):
    r['honeytokens'] = [t for t in r['honeytokens'] if t.get('spoke') != 'mt1-prod']


def value_field(r):
    token(r, 'HT-01')['value'] = 'withheld'


def shaped(r):
    token(r, 'HT-02')['note'] = secrets.token_urlsafe(30)


def outside(r):
    token(r, 'DC-01')['address'] = '10.10.30.200'


def unmatched(r):
    token(r, 'HT-03')['reference'] = 'never-in-the-search'


def real_secret(r):
    token(r, 'HT-04')['reference'] = 'dtrack-jira-token'


def no_segment(r):
    r['decoys'] = [d for d in r['decoys'] if d['id'] != 'DC-10']


def no_reason(r):
    r['segments_without_decoy'] = []


def no_dataset(r):
    r['decoys'] = [d for d in r['decoys'] if d['id'] != 'DS-02']


def real_bucket(r):
    token(r, 'DS-01')['reference'] = 'kestrel-mt1-data-lake'


def account_drift(r):
    token(r, 'HT-12')['path'] = 'OU=Users,OU=Platform Team,OU=Teams,OU=KESTREL,DC=kestrel,DC=mil'


def wrong_generation(r):
    token(r, 'HT-05')['generation'] = 'none'


def bad_document(r):
    token(r, 'HT-13')['names'] = 'HT-99'


def duplicate(r):
    r['decoys'].append(copy.deepcopy(token(r, 'DC-02')))


def wrong_event(r):
    r['alerting']['severity_event'] = 'blocked'


CASES = [drop_spoke, value_field, shaped, outside, unmatched, real_secret, no_segment, no_reason, no_dataset,
         real_bucket, account_drift, wrong_generation, bad_document, duplicate, wrong_event]

failed = []
if C.check():
    failed.append('the register as it stands')
tmp = tempfile.mkdtemp()
try:
    for case in CASES:
        reg = copy.deepcopy(BASE)
        case(reg)
        path = os.path.join(tmp, 'deception.yaml')
        with open(path, 'w', encoding='utf-8') as f:
            yaml.safe_dump(reg, f, sort_keys=False)
        if C.check(path):
            print(f'rejected: {case.__name__}')
        else:
            failed.append(case.__name__)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
# The placement script never returns or keeps the value it writes.
import datetime as dt  # noqa: E402
import place_vault_canary as P  # noqa: E402
shown = P.place(P.token_entry('HT-01', BASE), dt.date(2099, 1, 1), send=False)
if shown['body']['value'] != '(withheld)' or 'kv-kestrel-dmz' not in shown['url']:
    failed.append('the placement script shows the value or the wrong vault')
else:
    print('placement withholds the value and writes to the spoke vault')
if failed:
    sys.exit(f'not rejected: {failed}')
print(f'The register passes, and {len(CASES)} broken copies were rejected')
