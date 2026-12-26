"""Prove check_rules.py rejects rules of behavior that break one of its rules.

Each case changes one value in a copy of rules-of-behavior.yaml and runs the check on the
copy. The cases edit the parsed file rather than its text, so dating the approval does not
stale them.
Run from the repository root: python tools/policy/test_check_rules.py
"""
import copy, os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = yaml.safe_load(open(os.path.join(HERE, 'rules-of-behavior.yaml'), encoding='utf-8'))


def rule(rb):
    return lambda d: next(r for r in d['rules'] if r['id'] == rb)


CASES = {
    'no rule on social media': lambda d: rule('RB-07')(d).update(topics=['public-posting']),
    'no rule on identifier reuse': lambda d: rule('RB-06')(d).update(topics=['authenticators']),
    'no rule on privacy': lambda d: rule('RB-11')(d).update(topics=['usage']),
    'two rules with one ID': lambda d: rule('RB-12')(d).update(id='RB-11'),
    'a population with no way to sign': lambda d: d['signing'].pop('vendor'),
    'a way to sign for no known population': lambda d: d['signing'].update({'contractor-x': 'Signs somehow'}),
    'approved by someone other than the AO': lambda d: d.update(approved_by='the ISSM'),
    'no board decision': lambda d: d.update(decision='verbal'),
    'an acknowledgment that names no version': lambda d: d.update(acknowledgment=d['acknowledgment'].replace('{version}', 'current')),
    'a consequence with no referral': lambda d: d.update(consequence='A breach can lead to suspension.'),
    'a history that ends in another version': lambda d: d['history'][-1].update(version='0.9'),
    'taking effect after the clock': lambda d: d.update(effective='2099-01-01'),
    'taking effect before approval': lambda d: d.update(approved='2028-01-02', effective='2028-01-01'),
    'a review row dated before the approval': lambda d: d['history'][-1].update(date='2028-01-01'),
    'a review row after the clock': lambda d: d['history'][-1].update(date='2099-01-01'),
    'a reviewed date that is not the last review row': lambda d: d.update(reviewed='2099-01-01'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'rules-of-behavior.yaml')
    for name, change in list(CASES.items()) + [('the unchanged copy', None)]:
        data = copy.deepcopy(ORIG)
        if change:
            change(data)
        yaml.safe_dump(data, open(path, 'w', encoding='utf-8'), sort_keys=False)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_rules.py'), path], capture_output=True, text=True)
        if bool(r.returncode) != bool(change):
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'accepted'}: {name}")
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {", ".join(failed)}')
print(f'{len(CASES)} broken sets of rules rejected, and the unchanged copy passes')
