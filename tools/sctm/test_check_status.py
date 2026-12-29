"""Prove check_status.py rejects an SCTM whose Implemented rows outrun their operating record.

Each case edits a copy of the matrix page, written outside the repository, and expects the
check to fail. Rows are matched by control ID, never by a status or a placeholder. The
operating rules are then run on edited copies of the penetration test register and the
backup baseline, so a reported test and restore-tested backups are accepted. SAR-2030-007.
Run from the repository root: python tools/sctm/test_check_status.py
"""
import copy, os, re, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import operating  # noqa: E402

PAGE = open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read()


def row(cid):
    # The matrix row, not the gap register's row for the same control above it.
    m = re.search(rf'^\| {re.escape(cid)} \|.*$', PAGE[PAGE.index('\n## Matrix'):], re.M)
    assert m, f'{cid}: no row in the matrix'
    return m.group(0)


def status(cid, new):
    """The page with one row's status cell replaced."""
    r = row(cid)
    cells = r.replace('\\|', '\x00').split(' | ')
    cells[3] = new
    return PAGE.replace(r, ' | '.join(cells).replace('\x00', '\\|'))


def implemented_with_evidence():
    for line in PAGE.splitlines():
        if re.match(r'^\| [A-Z]{2}-\d', line) and ' | Implemented | ' in line and 'Evidence: [' in line:
            return line.split(' | ')[0][2:]


IMPL = implemented_with_evidence()
CASES = {
    'a penetration test control read Implemented before any test reported': status('CA-8', 'Implemented'),
    'a control read Implemented on a periodic activity that never ran a cycle': status('PM-11', 'Implemented'),
    'an Implemented row that links no evidence': PAGE.replace(row(IMPL), re.sub(r' Evidence: \[.*?\.( \||$)', r'\1', row(IMPL))),
    'an Implemented row that links a missing record': PAGE.replace(row(IMPL), re.sub(r'/([A-Z]{2}-\d+\.\d+\.\d+)/README', r'/\1.9/README', row(IMPL), count=1)),
    'a held control that does not name its owner': PAGE.replace(row('AC-18(1)'), row('AC-18(1)').replace('(`NE-2.8`) as the outcome that holds it', '(NE-2.8)')),
    'an Implemented row written in future tense': PAGE.replace(row(IMPL), row(IMPL).replace(' | Implemented | ', ' | Implemented | KESTREL will do this. ', 1)),
    'a gap register that drops a named owner': PAGE.replace('| SA-5 | AI-5.8, AI-6.2, GV-3.2 (Partial) | DI-6.1 |', '| SA-5 | AI-5.8, AI-6.2, GV-3.2 (Partial) | None |'),
}
# (5) The first standing determination, read from its file so the cases follow each delivery.
DETS = yaml.safe_load(open(os.path.join(HERE, 'determinations.yaml'), encoding='utf-8'))
DET = (DETS.get('determinations') or [None])[0]
if DET:
    CASES['a row that drops its Other Than Satisfied determination'] = PAGE.replace(
        row(DET['control']), re.sub(r' \*\*Assessment:\*\*.*?Tracked by [^|]*?\.(?= |$)', '', row(DET['control'])))
    CASES['a row that drops an item tracking its determination'] = PAGE.replace(
        row(DET['control']), row(DET['control']).replace(DET['tracked_by'][-1], 'POAM-2099-999'))

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, page in CASES.items():
        assert page != PAGE, f'{name}: the case changed nothing'
        path = os.path.join(tmp, 'index.md')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(page)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_status.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    if DET:
        # A determination whose delivery is not filed.
        dets = copy.deepcopy(DETS)
        dets['determinations'][0]['record'] = 'evidence/CO/CO-2/CO-2.3/CO-2.3.2/delivery-never-filed.md'
        dpath = os.path.join(tmp, 'determinations.yaml')
        with open(dpath, 'w', encoding='utf-8') as f:
            yaml.safe_dump(dets, f, sort_keys=False)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_status.py'), os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), dpath],
                           capture_output=True, text=True)
        if r.returncode == 0:
            failed.append('a determination resting on no filed delivery')
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: a determination resting on no filed delivery")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# The rules on their own records. A reported full test, and every baseline system bound
# and restore-tested, each clear the gap, so CP-9 reads Implemented once the backups land.
# The no-report case runs on an edited copy with every engagement set back to scheduled,
# so it holds whether or not a test has since reported.
reg = operating._y('tools', 'pentest', 'pentest.yaml')
unreported = copy.deepcopy(reg)
for e in unreported['engagements']:
    e['status'] = 'scheduled'
if not operating.pentest(unreported):
    failed.append('a register with no reported test shows no gap')
pending = copy.deepcopy(reg)
for e in pending['engagements']:
    e['counts_toward_ca8'] = 'Pending, for the AO to judge'
if not operating.pentest(pending):
    failed.append('a reported test the AO has not yet judged clears the gap')
done = copy.deepcopy(unreported)
done['engagements'][0].update(kind='full', status='reported', counts_toward_ca8='Yes')
if operating.pentest(done):
    failed.append('a reported full test still leaves a gap')
cov = operating._y('infra', 'backup', 'coverage.yaml')
bound = copy.deepcopy(cov)
for s in bound['systems']:
    s['status'] = 'in-place'
tested = [{'restores': [{'system': s['name'], 'checks_passed': True} for s in bound['systems']]}]
if operating.backups(bound, tested):
    failed.append('bound and restore-tested backups still leave a gap')
unbound = copy.deepcopy(bound)
unbound['systems'][0]['status'] = 'planned'
if not operating.backups(unbound, tested):
    failed.append('a baseline system not yet bound to its backup is accepted')
if not operating.backups(bound, [{'restores': tested[0]['restores'][1:]}]):
    failed.append('a bound system with no passing restore test is accepted')
failing = copy.deepcopy(tested)
failing[0]['restores'][0]['checks_passed'] = False
if not operating.backups(bound, failing):
    failed.append('a restore test that failed its checks is accepted')
print(f"{'held' if not failed else 'WRONG'}: the penetration test and backup rules on edited records")

if subprocess.run([sys.executable, os.path.join(HERE, 'check_status.py')], capture_output=True).returncode:
    failed.append('the real matrix')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken matrices rejected, the record rules accept a reported test and restore-tested backups, and the real matrix passes')
