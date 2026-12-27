"""Prove check_execution_control.py rejects a broken execution and device control baseline.

Each case edits a copy of the baseline, the execution_control role's defaults, or the VDI
hardening script in a temporary folder outside the repository, and expects the check to
fail for its own reason.
Run from the repository root: python infra/endpoint/test_check_execution_control.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_execution_control.py')
ORIG = {'baseline': open(os.path.join(HERE, 'execution-control.yaml'), encoding='utf-8').read(),
        'role': open(os.path.join(ROOT, 'infra', 'ansible', 'roles', 'execution_control', 'defaults', 'main.yml'), encoding='utf-8').read(),
        'vdi': open(os.path.join(ROOT, 'infra', 'images', 'vdi', 'harden-vdi.ps1'), encoding='utf-8').read()}
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a blocked vector the role does not apply': ('baseline', '    obfuscated_scripts: 5beb7efe-fd9a-4556-801d-275e5ffc04cc', '    obfuscated_scripts: 5beb7efe-fd9a-4556-801d-275e5ffc04cd', 'obfuscated_scripts: rule'),
    'a rule left off without a reason': ('baseline', '      reason: Ansible and Configuration Manager manage every Windows host through WMI, so the rule would stop both\n', '', 'without the reason'),
    'a rule left off that the role applies': ('baseline', '    - guid: d1e49aac-8f56-4280-b9ba-993a6d77406c', '    - guid: 9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2', 'the role applies it'),
    'the baseline enforcing while the role audits': ('baseline', '  mode: audit\n', '  mode: enforce\n', 'as the execution_control role sets it'),
    'a coverage class left out of allow-listing': ('baseline', '    - { class: KVM hosts, method: rhel, status: in-place }\n', '', 'KVM hosts: a coverage class must be listed'),
    'a class without allow-listing or a reason': ('baseline', '    - { class: AKS nodes, method: none, reason:', '    - { class: AKS nodes, method: none, note:', 'without the reason'),
    'a planned class saying nothing of what remains': ('baseline', '    - { class: VDI session hosts, method: windows, status: in-place, note:', '    - { class: VDI session hosts, method: windows, status: planned, owner:', 'what remains'),
    'Windows scan paths on a RHEL group': ('role', '  veeam_backup_servers: [C:\\Program Files\\Veeam, C:\\Program Files\\Common Files\\Veeam]', '  veeam_hardened_repositories: [C:\\Program Files\\Veeam, C:\\Program Files\\Common Files\\Veeam]', 'not a Windows group'),
    'removable storage allowed in the VDI image': ('vdi', "Name = 'Deny_All'; Value = 1", "Name = 'Deny_All'; Value = 0", 'removable storage must be denied'),
    'USB storage loading on RHEL': ('role', 'execution_control_rhel_blocked_modules: [usb-storage, bluetooth,', 'execution_control_rhel_blocked_modules: [bluetooth,', 'RHEL must block USB storage'),
    'an exception with no approval': ('baseline', '      approval: CCB-2027-147\n', '', 'its approval'),
    'the camera left on for servers': ('role', 'name: AllowCamera, data: 0,', 'name: AllowCamera, data: 1,', 'AllowCamera: the execution_control role'),
    'the microphone left on in the VDI image': ('vdi', "Name = 'LetAppsAccessMicrophone'; Value = 2", "Name = 'LetAppsAccessMicrophone'; Value = 1", 'LetAppsAccessMicrophone: the VDI image'),
    'an Edge extension the baseline never approved': ('role', 'execution_control_edge_extensions: []', 'execution_control_edge_extensions: [abcdefghijklmnopabcdefghijklmnop]', 'exactly the approved Edge extensions'),
    'Edge extensions open in the VDI image': ('vdi', "ExtensionInstallBlocklist' -Name '1' -Value '*'", "ExtensionInstallBlocklist' -Name '1' -Value ''", 'block every extension'),
    'a VS Code extension the IDE settings never approved': ('vdi', '"kestrel.security-assist":true}', '"kestrel.security-assist":true,"github.copilot":true}', 'VS Code extensions'),
}

tmp = tempfile.mkdtemp()
failed = []
try:
    paths = {k: os.path.join(tmp, k) for k in ORIG}

    def run(which=None, old=None, new=None):
        for k, text in ORIG.items():
            open(paths[k], 'w', encoding='utf-8').write(text.replace(old, new) if k == which else text)
        r = subprocess.run([sys.executable, CHECK, paths['baseline']], capture_output=True, text=True,
                           env=dict(os.environ, EXEC_ROLE=paths['role'], EXEC_VDI=paths['vdi']))
        return r.returncode, r.stdout + r.stderr

    code, out = run()
    if code:
        failed.append('the baseline: ' + out)
    for name, (which, old, new, expect) in CASES.items():
        assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
        code, out = run(which, old, new)
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit('\n'.join(failed))
print(f'The baseline passes, and {len(CASES)} broken copies are rejected')
