"""Prove check_exercises.py rejects broken copies of the exercise register and the CP.
RC-3.3.1 to RC-3.3.3.

Each case copies the register and the CP into a temporary folder outside the repository,
edits one, and runs the check on the copies. Cases match stable fields, never a
placeholder the coordinator fills.
Run from the repository root: python tools/contingency/test_check_exercises.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_exercises.py')
SRC = {'reg': os.path.join(HERE, 'exercises.yaml'), 'cp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')}
CASES = {
    'a full-scale exercise before the prerequisites exist': ('reg', '  window: { start: 2030-05-13, end: 2030-05-16 }', '  window: { start: 2029-02-09, end: 2029-02-10 }'),
    'a window that ends after its cycle is due': ('reg', '  cycle_due: 2030-06-30\n', '  cycle_due: 2030-05-15\n'),
    'a run from the data center': ('reg', '  run_from: The alternate site, from its', '  run_from: The data center, from its'),
    'a staged system left out of scope': ('reg', ', Privileged access platform, Firewall rule base,', ', Firewall rule base,'),
    'an exercise without failback': ('reg', '  failback: true\n', '  failback: false\n'),
    'success without the recovery point': ('reg', 'with no more than 15 minutes of data lost', 'with little data lost'),
    'a biennial full-scale exercise': ('reg', '  cadence: Periodic (Annual)\n  status: planned', '  cadence: Periodic (Biennial)\n  status: planned'),
    'a yearly tabletop': ('reg', '  cadence: Periodic (Semi-Annual)\n', '  cadence: Periodic (Annual)\n'),
    'a tabletop that skips recovery order': ('reg', '  tests: [activation authority, recovery order, handoffs]', '  tests: [activation authority, handoffs]'),
    'a facilitator who also decides': ('reg', '  facilitator: The ISSM, who holds', '  facilitator: The recovery coordinator, who holds'),
    'a tabletop naming an unlogged finding': ('reg', '      findings: [F-2028-H2-01,', '      findings: [F-2028-H2-09, F-2028-H2-01,'),
    'a finding due after the next cycle': ('reg', '    owner: Platform Team lead, with the ISSM\n    due: 2029-05-31', '    owner: Platform Team lead, with the ISSM\n    due: 2030-09-30'),
    'a finding with no owner': ('reg', '    owner: Program manager\n', '    owner: ""\n'),
    'a closed CP finding the CP does not show': ('reg', '    marker: "or the chief engineer if the program manager cannot be reached"', '    marker: "the deputy program manager"'),
    'a finding against a section the CP lacks': ('reg', 'ref: "7. Coordination with Related Plans and Information Sharing" }', 'ref: "9. Lessons" }'),
    'an architecture finding with no POA&M item': ('reg', 'poam: POAM-2028-002 }', 'poam: POAM-2099-001 }'),
    'a finding against nothing': ('reg', 'target: { kind: procedure, ref: Failing the directory', 'target: { kind: wish, ref: Failing the directory'),
    'a CP that drops the tabletop': ('cp', '**Tabletops.** *Traces to RC-3.3.2.*', '**Discussions.** *Traces to RC-3.3.2.*'),
    'a CP that counts the rehearsal as the exercise': ('cp', 'which does not count as this exercise', 'which counts as this exercise'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    paths = {k: os.path.join(tmp, os.path.basename(v)) for k, v in SRC.items()}

    def reset():
        for k, v in SRC.items():
            open(paths[k], 'w', encoding='utf-8', newline='').write(open(v, encoding='utf-8', newline='').read().replace('\r\n', '\n'))

    def run():
        return subprocess.run([sys.executable, CHECK, paths['reg'], paths['cp']], capture_output=True, text=True)

    reset()
    r = run()
    if r.returncode:
        sys.exit('the unbroken files fail the check: ' + r.stdout + r.stderr)
    for name, (which, old, new) in CASES.items():
        reset()
        text = open(paths[which], encoding='utf-8', newline='').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {which}'
        open(paths[which], 'w', encoding='utf-8', newline='').write(text.replace(old, new))
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} broken copies passed the check')
print(f'{len(CASES)} broken copies rejected')
