"""Prove check_as_code.py rejects policy code that has drifted from its documents. GV-2.1.5.

The committed index passes. Each case breaks one link in a copy held in memory, and the
check must report it under the rule the case names.
Run from the repository root: python tools/policy/test_check_as_code.py
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_as_code as C  # noqa: E402

base = C.sources()
failed = []
if C.check(base):
    sys.exit(f'the committed index fails: {C.check(base)}')
print('held: the committed index passes')


def st(s, sid):
    return next(x for x in s['index']['statements'] if x['id'] == sid)


def case(name, change, rule):
    s = copy.deepcopy(base)
    change(s)
    ok = any(e.startswith(rule) for e in C.check(s))
    print(f"{'rejected' if ok else 'MISSED'}: {name}")
    if not ok:
        failed.append(name)


def orphan(s):
    s['files']['infra/policy/opa/new_rule.rego'] = '# A new guardrail. DI-3.1.3.\npackage main\n'


def drop_path(s):
    st(s, 'PAC-01')['paths'] = ['infra/policy/azure/definitions/kestrel-nonexistent.json']


def text_gone(s):
    st(s, 'PAC-01')['text'] = 'Resources in any region the Platform Team chooses'


def wrong_section(s):
    st(s, 'PAC-08')['section'] = 99


def unknown_doc(s):
    st(s, 'PAC-02')['document'] = 'handbook'


def value_gone(s):
    f = 'infra/policy/azure/definitions/kestrel-allowed-locations.json'
    s['files'][f] = s['files'][f].replace('usgovarizona', 'usgovtexas')


def no_values(s):
    st(s, 'PAC-05')['values'] = []


def uncited(s):
    f = 'infra/policy/azure/definitions/kestrel-allowed-locations.json'
    j = json.loads(s['files'][f])
    del j['properties']['metadata']['saberActivity']
    s['files'][f] = json.dumps(j)


def bad_activity(s):
    f = 'infra/policy/provenance/provenance.rego'
    s['files'][f] = s['files'][f].replace('AP-2.24.2', 'AP-9.99.9')


def initiative_orphan(s):
    st(s, 'PAC-08')['paths'] = [p for p in st(s, 'PAC-08')['paths'] if not p.endswith('min-tls.json')]


def charter_silent(s):
    s['pages']['Governance-Program-Charter'] = s['pages']['Governance-Program-Charter'].replace('as-code.yaml', 'index.yaml')


case('a policy file that enforces no indexed statement', orphan, '(1)')
case('a statement whose path matches nothing', drop_path, '(1)')
case('a phrase that has left its section', text_gone, '(2)')
case('a section the page does not have', wrong_section, '(2)')
case('a document outside the policy framework', unknown_doc, '(2)')
case('a value the code no longer carries', value_gone, '(3)')
case('a statement naming no checkable value', no_values, '(3)')
case('a definition that cites no activity', uncited, '(4)')
case('a policy file citing an activity the SIP lacks', bad_activity, '(4)')
case('an initiative grouping an unclaimed definition', initiative_orphan, '(1)')
case('a charter that does not name the index', charter_silent, '(5)')

if failed:
    sys.exit(f'{len(failed)} broken copies passed: {failed}')
print('the committed index held and 11 broken copies were rejected')
