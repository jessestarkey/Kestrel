"""Prove check.py rejects a broken SAST gate, ruleset, or baseline.

Each case edits a copy of the baseline, the ruleset, or the approval policy and expects
the check to fail.
Run from the repository root: python infra/policy/sast/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GITLAB = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'gitlab')
FILES = [os.path.join(HERE, 'baseline.yaml'), os.path.join(GITLAB, 'sast-ruleset.toml'), os.path.join(GITLAB, 'security-policies', 'policy.yml')]
ORIG = [open(f, encoding='utf-8').read() for f in FILES]
DISABLE = '\n[semgrep]\n  [[semgrep.ruleset]]\n    disable = true\n    [semgrep.ruleset.identifier]\n      type = "semgrep_id"\n      value = "gosec.G107-1"\n'
CASES = {
    'a language with no analyzer': (0, '  Rust: gitlab-advanced-sast, beta\n', ''),
    'a rule disabled with no baseline entry': (1, None, DISABLE),
    'a baseline entry for a rule still on': (0, 'disabled_rules: []', 'disabled_rules:\n  - { analyzer: semgrep, rule: gosec.G107-1, reason: test only, approved_by: Security Team, review_by: 2028-02-16 }'),
    'a policy that allows one new finding': (2, 'scanners: [sast]\n        vulnerabilities_allowed: 0', 'scanners: [sast]\n        vulnerabilities_allowed: 1'),
    'a policy that lets High through': (2, 'severity_levels: [critical, high]', 'severity_levels: [critical]'),
    'a dismissal getting around the policy': (2, 'scanners: [sast]\n        vulnerabilities_allowed: 0\n        severity_levels: [critical, high]\n        vulnerability_states: [new_needs_triage, new_dismissed]', 'scanners: [sast]\n        vulnerabilities_allowed: 0\n        severity_levels: [critical, high]\n        vulnerability_states: [new_needs_triage]'),
    'a team lead approving the exception': (2, 'group_approvers: [kestrel/pmo-isse]', 'group_approvers: [kestrel/mission-team-1]'),
}
failed = []
for name, (i, old, new) in CASES.items():
    texts = list(ORIG)
    if old is None:
        texts[i] = texts[i] + new
    else:
        assert texts[i].count(old) == 1, f'{name}: the case no longer matches {os.path.basename(FILES[i])}'
        texts[i] = texts[i].replace(old, new)
    paths = []
    for t, f in zip(texts, FILES):
        with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', dir=HERE, suffix=os.path.splitext(f)[1]) as h:
            h.write(t)
        paths.append(h.name)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), *paths], capture_output=True, text=True)
    for p in paths:
        os.unlink(p)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
