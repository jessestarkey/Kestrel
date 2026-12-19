"""Prove check_timestamps.py rejects timestamp settings that break its rules. DE-3.4.4.

Each case copies the register, the source register, the rendered props, and the Splunk
deployment playbook into a temporary folder outside the repository, edits one, and runs
the check on the copies.
Run from the repository root: python infra/splunk/test_check_timestamps.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_timestamps.py')
FILES = {'timestamps.yaml': os.path.join(HERE, 'timestamps.yaml'), 'sources.yaml': os.path.join(HERE, 'sources.yaml'),
         'props.conf': os.path.join(HERE, 'apps', 'kestrel_parsing', 'default', 'props.conf'),
         'deploy-splunk.yml': os.path.join(ROOT, 'infra', 'ansible', 'deploy-splunk.yml')}
CASES = {
    'a source with no entry': ('timestamps.yaml', '  vnet-flows: { zone: utc, granularity: subsecond }\n', ''),
    'an entry for no source': ('timestamps.yaml', '  vnet-flows: { zone: utc, granularity: subsecond }\n', '  vnet-flows: { zone: utc, granularity: subsecond }\n  netflow: { zone: utc, granularity: subsecond }\n'),
    'local time accepted': ('timestamps.yaml', '  edge: { zone: utc, granularity: subsecond }\n', '  edge: { zone: local, granularity: subsecond }\n'),
    'a normalized source nobody sets to UTC': ('timestamps.yaml', "    clock_set_by: The NIOS grid's time zone, set to UTC when the network devices join the time hierarchy\n", ''),
    'a normalized sourcetype not read as UTC': ('props.conf', '[nshield:audit]\nSHOULD_LINEMERGE = false\nTZ = UTC\n', '[nshield:audit]\nSHOULD_LINEMERGE = false\n'),
    'a whole-second source not flagged': ('timestamps.yaml', '  endpoint-health: { zone: utc, granularity: second, flagged: One health report per host every 15 minutes }\n', '  endpoint-health: { zone: utc, granularity: second }\n'),
    'an own format ending in Z not read as UTC': ('props.conf', 'TIME_FORMAT = %Y-%m-%dT%H:%M:%SZ\nTZ = UTC\n\n[kestrel:cds:provider]', 'TIME_FORMAT = %Y-%m-%dT%H:%M:%SZ\n\n[kestrel:cds:provider]'),
    'an offset source with no offset in its format': ('props.conf', 'TIME_FORMAT = %Y-%m-%dT%H:%M:%S.%3N%z\n', 'TIME_FORMAT = %Y-%m-%dT%H:%M:%S.%3N\n'),
    'a whole-second format called sub-second': ('timestamps.yaml', "  vault-network: { zone: utc, granularity: second, flagged: One result per scheduled run, so no two records need ordering within a second }\n", '  vault-network: { zone: utc, granularity: subsecond }\n'),
    'indexers without the parsing': ('deploy-splunk.yml', ', kestrel_uf_linux-hosts, kestrel_parsing]', ', kestrel_uf_linux-hosts]'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    def reset():
        for n, src in FILES.items():
            shutil.copyfile(src, os.path.join(tmp, n))

    def run():
        return subprocess.run([sys.executable, CHECK] + [os.path.join(tmp, n) for n in FILES], capture_output=True, text=True)

    reset()
    if run().returncode:
        sys.exit('the unbroken files fail the check: ' + run().stdout)
    for name, (rel, old, new) in CASES.items():
        reset()
        path = os.path.join(tmp, rel)
        text = open(path, encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} broken copies passed the check')
print(f'{len(CASES)} broken copies rejected')
