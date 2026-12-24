"""Prove check_ide.py rejects broken plugin selections and settings.

Each case edits a copy of the plugin register or the settings file, in a temporary folder
outside the repository, and expects the check to fail.
Run from the repository root: python infra/endpoint/test_check_ide.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REG = open(os.path.join(HERE, 'ide', 'plugins.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
SET = open(os.path.join(HERE, 'ide', 'vscode-settings.json'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'Go analyzed by nothing': ('reg', '      Go: {}\n', ''),
    'Rust left with no scan named': ('reg', '  Rust: SonarQube for IDE has no Rust analyzer, so Rust is checked by Clippy in the native build template and by GitLab Advanced SAST\n', ''),
    'a plugin in connected mode': ('reg', '    mode: standalone              # never connected mode', '    mode: connected'),
    'a plugin that sends code out': ('reg', '    sends_code: false             # standalone', '    sends_code: true              # standalone'),
    'no plugin detecting secrets': ('reg', '    secrets: true\n', '    secrets: false\n'),
    'an editor too old for the policy': ('reg', "minimum_version: '1.96'", "minimum_version: '1.90'"),
    'dismissals with no not-applicable': ('reg', '  dispositions: [fixed, false-positive, not-applicable]', '  dispositions: [fixed, false-positive]'),
    'a threshold out of step with the script': ('reg', '  tuning_threshold_developers: 3', '  tuning_threshold_developers: 5'),
    'plugin telemetry on': ('set', '"sonarlint.disableTelemetry": true', '"sonarlint.disableTelemetry": false'),
    'editor telemetry on': ('set', '"telemetry.telemetryLevel": "off"', '"telemetry.telemetryLevel": "all"'),
    'labs turned on': ('set', '"sonarlint.ideLabsEnabled": false', '"sonarlint.ideLabsEnabled": true'),
    'a connected-mode server bound': ('set', '"sonarlint.connectedMode.connections.sonarqube": []', '"sonarlint.connectedMode.connections.sonarqube": [{"serverUrl": "https://sonar.example"}]'),
    'extensions updating themselves': ('set', '"extensions.autoUpdate": false', '"extensions.autoUpdate": true'),
    'a whole publisher allowed': ('set', '"golang.go": true', '"golang": true'),
    'an extension outside the register': ('set', '"kestrel.security-assist": true', '"kestrel.security-assist": true,\n    "github.copilot": true'),
    'an assistant that sends code elsewhere': ('reg', '    sends_code_to: coding-agent\n', '    sends_code_to: vendor-cloud\n'),
    'an assistant over a flow nothing allows': ('reg', '    flow: F54\n', '    flow: F99\n'),
}


def run(reg, st):
    tmp = tempfile.mkdtemp()
    try:
        a, b = os.path.join(tmp, 'plugins.yaml'), os.path.join(tmp, 'vscode-settings.json')
        open(a, 'w', encoding='utf-8').write(reg)
        open(b, 'w', encoding='utf-8').write(st)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_ide.py'), a, b], capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


r = run(REG, SET)
if r.returncode:
    sys.exit(f'the sound register failed the check:\n{r.stdout}')
failed = []
for name, (which, old, new) in CASES.items():
    texts = {'reg': REG, 'set': SET}
    assert texts[which].count(old) == 1, f'{name}: the case no longer matches its file'
    texts[which] = texts[which].replace(old, new)
    r = run(texts['reg'], texts['set'])
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
