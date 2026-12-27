"""Prove check_vendor_risk.py rejects an AI supplier tier or finding that breaks a rule.

Each case edits a copy of vendor-risk.yaml and runs the check on the copy. Cases match
stable keys, never a placeholder the coordinator fills.
Run from the repository root: python tools/ai/test_check_vendor_risk.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_vendor_risk.py')
ORIG = open(os.path.join(HERE, 'vendor-risk.yaml'), encoding='utf-8', newline='').read().replace('\r\n', '\n')
CASES = {
    'a starting tier rated again': ('    starting_tier: High\n    ai_tier: High\n  - id: AIV-02', '    starting_tier: Moderate\n    ai_tier: High\n  - id: AIV-02'),
    'an AI tier the rule does not give': ('    starting_tier: Low\n    ai_tier: Moderate\n  - id: AIV-04', '    starting_tier: Low\n    ai_tier: High\n  - id: AIV-04'),
    'an undefined exposure': ('    exposures: [integrity]\n', '    exposures: [integrity, rumour]\n'),
    'an outside model with no tier': ('    catalog: [torchvision-detection-checkpoint]\n', '    catalog: []\n'),
    'a supplier not in the register': ('    supplier: microsoft\n', '    supplier: microsoft-gov\n'),
    'a finding the board never treated': ('  - id: AIVF-006\n', '  - id: AIVF-007\n'),
    'a severity off the scale': ('    likelihood: 3\n    impact: 2\n    severity: Low\n', '    likelihood: 3\n    impact: 2\n    severity: Very Low\n'),
    'an unknown treatment': ('    treatment: supplier fix\n', '    treatment: wait and see\n'),
    'an open finding past its target': ('    state: closed\n    closed: 2029-09-14\n', '    state: open\n'),
    'an accepted residual not routed': ('    routed: ACC-2028-006\n', '    routed: ACC-2028-099\n'),
    'a registered model whose catalog entry is untiered': ('    catalog: [azure-openai-chat, azure-openai-embedding]\n', '    catalog: [azure-openai-chat]\n'),
    'a vendor API supplier with no posture review': ('  reviews:\n    - supplier: AIV-01\n', '  reviews: []\n  set_aside:\n    - supplier: AIV-01\n'),
    'a posture review not by the ISSM': ('      date: 2029-02-16\n      by: Marcus Oyelaran\n', '      date: 2029-02-16\n      by: Priya Raman\n'),
    # Only the latest review must still be current, so the overdue case ages that one.
    'a posture review overdue': ('      next_due: 2030-12-07\n', '      next_due: 2030-01-31\n'),
    'a posture review more than a year out': ('      next_due: 2029-12-31\n', '      next_due: 2099-12-31\n'),
    'an attestation that does not cover the product': ('          covers_product: true\n          checked: The provider delivered', '          covers_product: false\n          checked: The provider delivered'),
    'a pending attestation with no delivery': ('the list names Azure OpenAI\n          delivery: evidence/AI/AI-8/AI-8.3/AI-8.3.3/delivery-soc2-scope.md\n', 'the list names Azure OpenAI\n          delivery: evidence/AI/AI-8/AI-8.3/AI-8.3.3/missing.md\n'),
    'a lapse that is no finding': ('      lapses: []\n      next_due: 2029-12-31\n', '      lapses: [AIVF-099]\n      next_due: 2029-12-31\n'),
    'a posture review missing the subprocessors': ('      subprocessors: Checked against', '      subprocessor_list: Checked against'),
    'a posture cadence other than annual': ('  cadence: Periodic (Annual)\n  reviewer: ISSM\n', '  cadence: Periodic (Triennial)\n  reviewer: ISSM\n'),
    'a closed finding with no control': ('    control: Each use case keeps the manual procedure it ran on before the model, and alert triage exercises its fallback before first use\n', ''),
}

# ACC-2028-006 was granted on 2029-03-16, expired on 2030-03-31 with POAM-2030-031 in its
# place, and was granted again by the AO's second extension on 2030-05-31. This case runs
# the real findings against a copy of the acceptance register in which that acceptance
# is still only requested.
ACC = open(os.path.join(HERE, '..', 'risk', 'acceptances.yaml'), encoding='utf-8', newline='').read().replace('\r\n', '\n')
GRANT = ('    granted_by: PMO ISSE\n    decided: 2029-03-16\n    expires: 2029-09-30\n'
         '    # Expired on 2030-03-31, and from 2030-04-01 to 2030-05-30 the exposure held no\n'
         '    # acceptance. The government AO granted the second extension on 2030-05-31, ruling 5\n'
         '    # of its decision on ATO-2029, so the entry reads granted again.\n'
         '    status: granted\n')

failed = []
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, 'vendor-risk.yaml')
acc_path = os.path.join(tmp, 'acceptances.yaml')
try:
    assert ACC.count(GRANT) == 1, 'an accepted residual closed before the grant: the case no longer matches its file'
    open(path, 'w', encoding='utf-8').write(ORIG)
    open(acc_path, 'w', encoding='utf-8').write(ACC.replace(GRANT, '    status: requested\n'))
    r = subprocess.run([sys.executable, CHECK, path, acc_path], capture_output=True, text=True)
    if r.returncode == 0 or 'before ACC-2028-006 was granted' not in r.stdout:
        failed.append('an accepted residual closed before the grant')
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: an accepted residual closed before the grant")
    os.remove(acc_path)
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches its file'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    open(path, 'w', encoding='utf-8').write(ORIG)
    if subprocess.run([sys.executable, CHECK, path], capture_output=True).returncode:
        failed.append('the unchanged copy')
finally:
    if os.path.exists(path):
        os.remove(path)
    os.rmdir(tmp)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {", ".join(failed)}')
print(f'{len(CASES) + 1} broken records rejected, and the unchanged copy passes')
