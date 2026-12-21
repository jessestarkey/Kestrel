"""Prove check_fallback.py rejects a fallback register or CP page that breaks one of its rules.

Each case edits a copy of the register or the CP page and runs the check on the copies.
Run from the repository root: python tools/contingency/test_check_fallback.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {
    'fallback.yaml': read(os.path.join(HERE, 'fallback.yaml')),
    'cp.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')),
}
CASES = {
    'a process with no reconciliation': ('fallback.yaml', '    reconcile: Releases resume in queue order\n', ''),
    'a process with no hand inputs': ('fallback.yaml', "    hand_inputs: [each product an analyst relies on, by its identifier and date]\n", ''),
    'an unbounded sustain figure': ('fallback.yaml', '    sustain_hours: 72\n', '    sustain_hours: a while\n'),
    'a step with no performer': ('fallback.yaml', '      - { by: Release lead, do: Hold', '      - { do: Hold'),
    'the BIA fallback with no procedure': ('fallback.yaml', '  - process: Flying the aircraft\n', '  - process: Flying the aircraft by hand\n'),
    'a CP table row that differs': ('cp.md', '| Analysis | Analysts work from the last delivered products |', '| Analysis | Analysts wait for the lake |'),
    'a CP sustain figure that differs': ('cp.md', '| Collecting data | 72 hours |', '| Collecting data | 96 hours |'),
    'a trigger no one observes': ('fallback.yaml', "    observed_by: Mission Team 2's on-call engineer, from the agent's health checks and the model registry\n", ''),
    'a trigger with no duration': ('fallback.yaml', '    measure: { signal: tunnels up to the cloud hub, threshold: none of the data center\'s, minutes: 60 }\n',
                                   '    measure: { signal: tunnels up to the cloud hub, threshold: none of the data center\'s }\n'),
    'an incident trigger with no severity': ('fallback.yaml', ', severity: [1, 2], minutes: 0 }', ', minutes: 0 }'),
    'a trigger the CP does not list': ('cp.md', '- The mission-planning agent answers no request for 30 minutes, or its model is withdrawn\n', ''),
    'a trigger naming no known process': ('fallback.yaml', '    processes: [Mission planning]\n', '    processes: [Mission planning by hand]\n'),
    'an ending role off the roster': ('fallback.yaml', '  end: { primary: Program manager, backup: Chief engineer }\n', '  end: { primary: Fleet Operations lead, backup: Chief engineer }\n'),
    'an immediate decision never confirmed': ('fallback.yaml', '    confirm_within_hours: 4\n', ''),
    'no end conditions in the CP': ('cp.md', '**Ending a fallback.**', '**Returning.**'),
    'a roster role with no training': ('fallback.yaml', '    - { role: Telecommunications liaison, content: [the circuit failover, carrier priority restoration] }\n', ''),
    'training due after 60 days': ('fallback.yaml', '  due_days: 30\n', '  due_days: 60\n'),
    'a trigger never drilled': ('fallback.yaml', '    - { id: FB-D3, trigger: FB-T3,', '    - { id: FB-D3, trigger: FB-T1,'),
    'a drill on a live station': ('fallback.yaml', 'run: spare station }', 'run: live station }'),
    'a first drill inside Phase 2': ('fallback.yaml', '  first: 2029-02\n', '  first: 2028-12\n'),
}

failed = []
for name, (rel, old, new) in CASES.items():
    files = dict(FILES)
    assert files[rel].count(old) == 1, f'{name}: the case no longer matches {rel}'
    files[rel] = files[rel].replace(old, new)
    with tempfile.TemporaryDirectory() as tmp:
        for f, text in files.items():
            with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_fallback.py'), os.path.join(tmp, 'fallback.yaml'), os.path.join(tmp, 'cp.md')],
                           capture_output=True, text=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
with tempfile.TemporaryDirectory() as tmp:
    for f, text in FILES.items():
        with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_fallback.py'), os.path.join(tmp, 'fallback.yaml'), os.path.join(tmp, 'cp.md')],
                       capture_output=True, text=True)
    if r.returncode:
        failed.append('the sound copies: ' + r.stdout.strip())
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} broken copies rejected, and the sound copies accepted')
