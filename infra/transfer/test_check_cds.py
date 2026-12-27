"""Prove check_cds.py rejects a cross domain register that breaks its rules. NE-2.10.

Each case edits a copy of cds.yaml or the rule base and expects the check to fail with
its own reason.
Run from the repository root: python infra/transfer/test_check_cds.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_cds.py')
RULEBASE = os.path.join(ROOT, 'infra', 'network', 'rulebase.yaml')

CASES = {
    'a provider the register does not list': ('cds', 'provider: cds\n', 'provider: cds-two\n', 'not a current entry'),
    'an agreement the register does not list': ('cds', 'agreement: KESTREL-ISA-2027-02\n', 'agreement: KESTREL-ISA-2099-09\n', 'not in the interconnection register'),
    'a flow the agreement does not cover': ('cds', 'flows: [F12, F13]\n', 'flows: [F12, F13, F14]\n', 'the agreement covers flows'),
    'no Baseline List entry': ('cds', '  baseline_list: Listed, as the provider', '  baseline_list: ""\n  was: Listed, as the provider', 'names no baseline_list'),
    'a confirmation with no delivery record': ('cds', 'record: evidence/NE/NE-2/NE-2.10/NE-2.10.6/delivery-reassessment.md', 'record: evidence/NE/NE-2/NE-2.10/NE-2.10.6/delivery-missing.md', 'does not exist'),
    'a requester who approves': ('cds', '      approver: Program Office (PMO ISSE)\n', '      approver: ML Team\n', 'must not be a requester role'),
    'baselines going up before Certification to Field': ('cds', "      prerequisite: The baseline's Certification to Field approval, cited by its record\n", "      prerequisite: The requester's own review\n", 'needs Certification to Field'),
    'self-approval allowed': ('cds', '  self_approval: false\n', '  self_approval: true\n', 'approve their own'),
    'a release rule coming down': ('cds', '  - id: CDS-R02\n    flow: F12\n', '  - id: CDS-R02\n    flow: F13\n', 'low to high only'),
    'a rule keyed on a type the gateway does not recognize': ('cds', '      - { name: POSIX tar archive, identifier: ustar at byte offset 257 }', '      - { name: ZIP archive, identifier: PK at byte offset 0 }', 'recognizes'),
    'a rule with no size limit': ('cds', '    max_size_mb: 512\n', '', 'a size limit'),
    'a rule without Certification to Field': ('cds', '  - id: CDS-R02', '  - id: CDS-R03', None),
    'automatic release coming down': ('cds', 'automated_high_to_low: false\n', 'automated_high_to_low: true\n', 'release high to low without a person'),
    'no SECRET spill marking': ('cds', 'spillage_markings: [SECRET, TOP SECRET, ', 'spillage_markings: [', 'possible spills'),
    'a missing dirty word list': ('cds', '    dirty_words: infra/transfer/dirty-words.yaml\n', '    dirty_words: infra/transfer/no-words.yaml\n', 'missing or empty'),
    'an audit detection that does not exist': ('cds', '    - Cross domain provider log silent\n', '    - Cross domain provider log quiet\n', 'does not exist'),
    'a monthly log review': ('cds', '  review: { cadence: Weekly,', '  review: { cadence: Monthly,', 'reviews the transfer logs weekly'),
    'a reassessment two years out': ('cds', 'first_due: 2031-03-31', 'first_due: 2033-03-31', 'due within 15 months'),
    'a third rule reaching the gateway': ('rulebase', '  - name: f29-dns-threat-feed\n', '  - name: f99-into-the-gateway\n    source: [any]\n    destination: [dmz-cds-gateway]\n    action: allow\n  - name: f29-dns-threat-feed\n', 'reach the gateway subnet'),
}
# A rule without Certification to Field needs a requires list edit, done below.
REQUIRES = '    requires: [certification-to-field-approval, signature-verified]\nautomated_high_to_low'

failed = []
with tempfile.TemporaryDirectory(dir=HERE) as tmp:
    cds_copy, rb_copy = os.path.join(tmp, 'cds.yaml'), os.path.join(tmp, 'rulebase.yaml')

    def run():
        env = dict(os.environ, CDS_RULEBASE=rb_copy)
        return subprocess.run([sys.executable, CHECK, cds_copy], capture_output=True, text=True, env=env)

    shutil.copy(os.path.join(HERE, 'cds.yaml'), cds_copy)
    shutil.copy(RULEBASE, rb_copy)
    if run().returncode:
        sys.exit('the unbroken register fails the check')
    for name, (which, old, new, expect) in CASES.items():
        shutil.copy(os.path.join(HERE, 'cds.yaml'), cds_copy)
        shutil.copy(RULEBASE, rb_copy)
        path = cds_copy if which == 'cds' else rb_copy
        text = open(path, encoding='utf-8').read()
        if name == 'a rule without Certification to Field':
            old, new, expect = REQUIRES, '    requires: [signature-verified]\nautomated_high_to_low', 'without Certification to Field'
        assert text.count(old) == 1, f'{name}: the case no longer matches {which}'
        text = text.replace(old, new)
        open(path, 'w', encoding='utf-8').write(text)
        r = run()
        ok = r.returncode != 0 and expect in r.stdout
        if not ok:
            failed.append(name)
        print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else f'\n{r.stdout}{r.stderr}'))
if failed:
    sys.exit(f'{len(failed)} broken registers passed or failed for the wrong reason')
print(f'{len(CASES)} broken registers rejected, each for its own reason')
