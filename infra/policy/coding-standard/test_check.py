"""Prove check.py rejects a broken secure coding standard. AP-2.2.1, AP-2.2.3, and AP-2.2.4.

Each case edits a copy of the standard, the Semgrep rules, or the program ruleset, and
expects the check to fail. Run from the repository root: python infra/policy/coding-standard/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
FILES = {'standard': os.path.join(HERE, 'standard.yaml'),
         'rules': os.path.join(INFRA, 'gitlab', 'semgrep', 'coding-standard.yml'),
         'ruleset': os.path.join(INFRA, 'gitlab', 'sast-ruleset.toml')}

# (file, old text, new text)
CASES = {
    'a language the ASP does not approve': ('standard', '  - { language: Java,', '  - { language: Kotlin, use: Android tools, frameworks: [] }\n  - { language: Java,'),
    'an approved language missing': ('standard', '  - { language: Rust, use: New services that parse untrusted or vendor-format data, frameworks: [axum, tonic] }\n', ''),
    'a prohibited entry the ASP does not list': ('standard', '    asp: MD5 or SHA-1 for any security purpose', '    asp: MD5, SHA-1, or SHA-224 for any security purpose'),
    'an ASP prohibition the standard drops': ('standard', '  - id: CS-P06\n    asp: Secrets in code, configuration, or pipeline variables\n    cwe: [CWE-798]\n    enforced_by: { other: GitLab push protection and Secret Detection, AP-2.4, and the pipeline credential register, AP-2.25 }\n', ''),
    'a prohibition nothing enforces': ('standard', "    enforced_by: { other: \"Clippy's undocumented_unsafe_blocks lint, denied in the native build template, and code owner review of each unsafe block\" }", '    enforced_by: {}'),
    'a named rule missing from the rules file': ('rules', '  - id: kestrel-go-weak-hash\n', '  - id: kestrel-go-md5\n'),
    'a rule tagged to the wrong entry': ('rules', 'metadata: { kestrel_standard: CS-P08, cwe: "CWE-120" }', 'metadata: { kestrel_standard: CS-P05, cwe: "CWE-120" }'),
    'a rule that would not block a merge': ('rules', '  - id: kestrel-java-object-stream\n    languages: [java]\n    severity: ERROR', '  - id: kestrel-java-object-stream\n    languages: [java]\n    severity: WARNING'),
    'an error handling rule with no verification': ('standard', '    verified_by: { test: a security test that compares the responses for a real and an unknown account }', '    verified_by: {}'),
    'Advanced SAST replacing its default rules': ('ruleset', '[gitlab-advanced-sast]\n  description = "KESTREL secure coding standard"\n  keepdefaultrules = true', '[gitlab-advanced-sast]\n  description = "KESTREL secure coding standard"\n  keepdefaultrules = false'),
    'the Semgrep analyzer without the rules': ('ruleset', '[[semgrep.passthrough]]\n    type  = "file"\n    value = ".gitlab/kestrel-coding-standard.yml"', '[[semgrep.passthrough]]\n    type  = "file"\n    value = ".gitlab/other.yml"'),
    'a C profile weaker than the template': ('standard', '-D_FORTIFY_SOURCE=3 -D_GLIBCXX_ASSERTIONS -fstrict-flex-arrays=3', '-D_FORTIFY_SOURCE=2 -D_GLIBCXX_ASSERTIONS -fstrict-flex-arrays=3'),
    'a Go profile without position independence': ('standard', '      goflags: "-buildmode=pie -trimpath"', '      goflags: "-trimpath"'),
    'a property the verifier cannot check': ('standard', '      required: [pie, relro, nx, stack-protector, fortify, cfi]', '      required: [pie, relro, nx, stack-protector, fortify, cfi, safe-stack]'),
    'no yearly review': ('standard', 'review_cycle: Periodic (Annual)', 'review_cycle: As needed'),
}


def check(paths):
    cmd = [sys.executable, os.path.join(HERE, 'check.py'), paths['standard'], paths['rules'], paths['ruleset']]
    return subprocess.run(cmd, capture_output=True, text=True)


r = check(FILES)
assert r.returncode == 0, f'check.py fails on the committed files: {r.stdout}'
failed = []
for name, (which, old, new) in CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        paths = dict(FILES)
        paths[which] = os.path.join(tmp, os.path.basename(FILES[which]))
        shutil.copy(FILES[which], paths[which])
        text = open(paths[which], encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches its input'
        open(paths[which], 'w', encoding='utf-8').write(text.replace(old, new))
        r = check(paths)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken standards passed the check')
print(f'{len(CASES)} broken standards rejected')
