"""Prove segmentation_probe.py rejects a weak test plan and reads each probe correctly.

The plan cases edit a copy of segments.yaml in a temporary folder outside the repository
and expect --check to fail for their own reason. The probe cases open a listener on the
loopback address, so a path is open, and point at a closed port, so the host refuses it,
and expect both to count as open. A connection that times out counts as refused.
Run from the repository root: python infra/network/test_segmentation_probe.py
"""
import os, shutil, socket, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, 'segmentation_probe.py')
sys.path.insert(0, HERE)
from segmentation_probe import probe, run  # noqa: E402

SEGS = open(os.path.join(HERE, 'segments.yaml'), encoding='utf-8').read()
# Each case is (text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a source that is no group': ('from: [mt1-prod/aks, mt1-prod/workloads], to: mt2-prod/private-endpoints', 'from: [mt1-prod/aks, mt1-prod/batch], to: mt2-prod/private-endpoints', 'mt1-prod/batch is no spoke subnet'),
    'a port with no name': ('to: mt2-prod/private-endpoints, ports: [ssl, postgres] }', 'to: mt2-prod/private-endpoints, ports: [ssl, rdp] }', 'port rdp is not named'),
    'the vendor split tested one way only': ("    - { id: vendor-b-to-a-devtest, kind: vendor-split, from: [mt2-devtest/aks, mt2-prod/aks], to: mt1-devtest/private-endpoints, ports: [ssl] }\n", '', 'from mt2-prod to mt1-devtest is not tested'),
    'a vendor never tested against the other data lake': ("    - { id: vendor-a-to-b-lake, kind: vendor-split, from: [mt1-prod/aks, mt1-devtest/aks], to: dc-mt2-data-lake, ports: [ssl, smb] }\n", '', 'from mt1-prod to dc-mt2-data-lake is not tested'),
    'a dev/test spoke left out': ('{ id: devtest-to-ml-prod, kind: devtest-to-prod, from: [plat-devtest/aks, ml-devtest/aks, ml-devtest/training, mt1-devtest/aks, mt2-devtest/aks]', '{ id: devtest-to-ml-prod, kind: devtest-to-prod, from: [plat-devtest/aks, ml-devtest/aks, ml-devtest/training, mt1-devtest/aks]', 'from mt2-devtest to ml-prod is not tested'),
    'a data lake with no exfiltration test': (' dc-mt1-data-lake, dc-mt2-data-lake, dc-ml-training-zone, dc-app-hosts, dc-forensics]', ' dc-mt2-data-lake, dc-ml-training-zone, dc-app-hosts, dc-forensics]', 'no exfiltration path is tested from dc-mt1-data-lake'),
    'a path the rule base allows': ('{ id: devtest-to-plat-prod-clusters, kind: devtest-to-prod, from: [plat-devtest/aks, ml-devtest/aks, mt1-devtest/aks, mt2-devtest/aks], to: plat-prod/aks, ports: [ssl, app] }', '{ id: devtest-to-plat-prod-clusters, kind: devtest-to-prod, from: [plat-devtest/aks, ml-devtest/aks, mt1-devtest/aks, mt2-devtest/aks], to: plat-prod/workloads, ports: [ssl, app] }', 'the rule base allows'),
    'a yearly cycle': ('  cycle: Periodic (Semi-Annual)\n', '  cycle: Periodic (Annual)\n', 'semi-annually'),
}

tmp = tempfile.mkdtemp()
failed = []
try:
    path = os.path.join(tmp, 'segments.yaml')

    def check(text):
        open(path, 'w', encoding='utf-8').write(text)
        r = subprocess.run([sys.executable, SCRIPT, '--check', path], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    code, out = check(SEGS)
    if code:
        failed.append('the plan: ' + out)
    for name, (old, new, expect) in CASES.items():
        assert SEGS.count(old) == 1, f'{name}: the case no longer matches segments.yaml'
        code, out = check(SEGS.replace(old, new))
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')

    # A listener answers, so the path is open.
    srv = socket.socket()
    srv.bind(('127.0.0.1', 0))
    srv.listen(1)
    port = srv.getsockname()[1]
    if probe('127.0.0.1', port, 2)[0] != 'open':
        failed.append('a path to a listening host must count as open')
    else:
        print('open: a host that accepts the connection')
    srv.close()
    # The host refuses on a closed port, which still proves the path is open. Windows retries
    # a refused connection for about two seconds before it reports it, so the wait is longer.
    if probe('127.0.0.1', port, 10)[0] != 'open':
        failed.append('a path to a host that refuses the connection must count as open')
    else:
        print('open: a host that refuses the connection')

    # A run reads each result the probe reports, and only the source's own paths.
    def fake(state):
        return lambda host, port, timeout: (state, 'fake')
    refused = run('mt1-devtest/aks', '192.0.2.10', connect=fake('refused'))
    opened = run('mt1-devtest/aks', '192.0.2.10', connect=fake('open'))
    if not refused or any(r['result'] != 'refused' for r in refused) or any(r['result'] != 'open' for r in opened):
        failed.append('a run must report each probe as the connection found it')
    elif not any(r['to'] == 'outside' and r['host'] == '192.0.2.10' for r in refused):
        failed.append('an exfiltration probe must target the outside listener')
    elif any(r['from'] != 'mt1-devtest/aks' for r in refused):
        failed.append('a run must probe only its own source')
    else:
        print(f'read: {len(refused)} probes from mt1-devtest/aks')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit('\n'.join(failed))
print(f'The plan passes, {len(CASES)} weak plans are rejected, and each probe result is read correctly')
