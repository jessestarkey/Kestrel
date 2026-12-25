"""Prove check_adversarial_review.py rejects broken criteria, reviewers, CODEOWNERS, ASP text, and findings.

Each case edits a copy of one input, in a temporary folder outside the repository, and
expects the check to fail. A sound finding record is written first, and must pass.
Run from the repository root: python infra/gitlab/test_check_adversarial_review.py
"""
import datetime, json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read().replace('\r\n', '\n')


CFG = read('infra', 'pipeline', 'scripts', 'adversarial-review.yaml')
CO = read('infra', 'gitlab', 'CODEOWNERS')
ASP = read('tools', 'github', 'wiki', 'Application-Security-Plan.md')
# The criteria's own next review, and a date a year and a half past the clock, so the case
# survives each annual review and each move of the clock.
NEXT = re.search(r'^next_review: \S+', CFG, re.M).group(0)
CLOCK = datetime.date.fromisoformat(json.loads(read('tools', 'clock.json'))['as_of'])
FAR = f'next_review: {CLOCK + datetime.timedelta(days=548)}'
# A sound, closed finding: 60-day by its inputs, moved up to 14-day for a mission-essential application.
FINDING = """id: ARF-2028-901
merge_request: kestrel/mt1/assistant!7
criterion: AR-5
application: analyst-assistant
severity: High
summary: A retrieved report could make the assistant search another team's index
owner: Mission Team 1
ticket: APPSEC-901
opened: 2028-08-01
exposure: { exposed: false, automatable: false, total: true }
tier: 14-day
due: 2028-08-15
fix: { date: 2028-08-05, by: Developer One, change: kestrel/mt1/assistant!9 }
re_review: { date: 2028-08-06, by: Priya Raman, result: verified }
accepted: null
closed: 2028-08-06
"""
CASES = {
    'a criterion with no path or pattern': ('cfg', "    paths: [vendor_split/, vendor-split/, payload_vendor/]\n    content:\n      - '\\b(vendor_a|vendor_b|VendorA|VendorB|payload_vendor)\\b'\n", "    paths: []\n    content: []\n"),
    'a pattern that does not compile': ('cfg', "      - '\\b(releasab\\w*|REL TO|foreign_disclosure|partner_nation)\\b'", "      - '(releasab'"),
    'no criterion for cryptography': ('cfg', 'name: Cryptography or key use', 'name: Key material'),
    'a path missing from CODEOWNERS': ('co', 'releasability/\n', ''),
    'an optional CODEOWNERS section': ('co', '[Adversarial review][1]', '^[Adversarial review][1]'),
    'the section owned by the wrong group': ('co', '[Adversarial review][1] @kestrel/adversarial-reviewers', '[Adversarial review][1] @kestrel/mt1'),
    'a reviewer designated without shadow reviews': ('cfg', "      founding: true\n      basis: Designated at the process's start by the ISSM, as one of its first reviewers\n    - name: Tom", "      basis: Designated at the process's start by the ISSM, as one of its first reviewers\n    - name: Tom"),
    'no reviewer outside the Security Team': ('cfg', '      team: pmo\n', '      team: security\n'),
    'a review a year and a half away': ('cfg', NEXT, FAR),
    'the ASP not naming the job': ('asp', '(https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/adversarial-review.gitlab-ci.yml)', '(the job)'),
    'a finding with no ticket': ('finding', 'ticket: APPSEC-901\n', ''),
    'a finding for an unknown application': ('finding', 'application: analyst-assistant', 'application: portal'),
    'a finding given a later due date': ('finding', 'due: 2028-08-15', 'due: 2028-09-30'),
    'a finding not moved up': ('finding', 'tier: 14-day\ndue: 2028-08-15', 'tier: 60-day\ndue: 2028-09-30'),
    'a finding closed on the developer\'s word': ('finding', 're_review: { date: 2028-08-06, by: Priya Raman, result: verified }\n', ''),
    'a finding re-reviewed by its fixer': ('finding', 'by: Developer One', 'by: Priya Raman'),
    'a re-review by someone undesignated': ('finding', 'by: Priya Raman', 'by: Kendra Voss'),
    'a re-review before the fix': ('finding', 're_review: { date: 2028-08-06', 're_review: { date: 2028-08-04'),
    'a finding closed on an unknown acceptance': ('finding', 'accepted: null', 'accepted: ACC-2099-001'),
}


def run(texts):
    tmp = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmp, 'findings'))
        paths = []
        for key, name in (('cfg', 'cfg.yaml'), ('co', 'CODEOWNERS'), ('asp', 'asp.md')):
            with open(os.path.join(tmp, name), 'w', encoding='utf-8') as f:
                f.write(texts[key])
            paths.append(os.path.join(tmp, name))
        with open(os.path.join(tmp, 'findings', 'ARF-2028-901.yaml'), 'w', encoding='utf-8') as f:
            f.write(texts['finding'])
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_adversarial_review.py'), paths[0], paths[1],
                            os.path.join(tmp, 'findings'), paths[2]], capture_output=True, text=True)
        return r.returncode, r.stdout
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


BASE = {'cfg': CFG, 'co': CO, 'asp': ASP, 'finding': FINDING}
code, out = run(BASE)
if code:
    sys.exit(f'the sound inputs failed the check:\n{out}')
failed = []
for name, (which, old, new) in CASES.items():
    texts = dict(BASE)
    assert texts[which].count(old) >= 1, f'{name}: the case no longer matches its input'
    texts[which] = texts[which].replace(old, new, 1)
    code, out = run(texts)
    failed += [name] if code == 0 else []
    print(f"{'rejected' if code else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken inputs passed the check')
print(f'{len(CASES)} broken inputs rejected')
