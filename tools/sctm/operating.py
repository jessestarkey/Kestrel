"""The operating record behind an Implemented control. SAR-2030-007, under GV-5.9.

The board says when an outcome's work is Done. It does not say the control has run since.
A control whose outcomes are all Done reads Implemented only when its operating record
shows three things:
  (1) Evidence. At least one evidence record supports it.
  (2) Cycles. Each periodic activity whose record supports it has completed a cycle, so a
      review or test that has never run does not count as in operation. A control with a
      record of its own under (3) is held to that record instead.
  (3) Records the control itself needs. A penetration test control needs a test that has
      reported, and a backup control needs every system in the backup coverage baseline
      bound to its backup with a passing restore test.
gaps() returns what is missing, so the SCTM, the SSP, and check_status.py read one rule.
"""
import glob, json, os, re

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PERIODIC = re.compile(r'^Periodic \((Annual|Semi-Annual|Quarterly|Monthly)\)')


def _y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def conmon():
    """Each SIP activity's ConMon value, after any re-rating the SIP records."""
    out = {}
    for path in glob.glob(os.path.join(ROOT, 'docs', '04-sip', '[0-9]*.md')):
        for m in re.finditer(r'^\| ([A-Z]{2}-\d+\.\d+\.\d+): [^|]*\|(?:[^|]*\|){4} ([^|]+) \|', open(path, encoding='utf-8').read(), re.M):
            out[m.group(1)] = m.group(2).strip()
    return out


def cycles():
    """The activities with at least one closed cycle on the board."""
    path = os.path.join(ROOT, 'tools', 'github', 'state', 'recurring.json')
    state = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    return {k.split('@')[0] for k, v in state.items() if v.get('closed')}


def pentest(reg=None):
    """A gap unless a full penetration test has reported and counts. CA-8 and CA-8(1).

    A test whose counts_toward_ca8 reads Pending or No has not yet been accepted for CA-8.
    """
    reg = reg or _y('tools', 'pentest', 'pentest.yaml')
    counts = lambda e: not str(e.get('counts_toward_ca8', 'Yes')).startswith(('Pending', 'No'))
    if any(e.get('kind') == 'full' and e.get('status') == 'reported' and counts(e) for e in reg.get('engagements') or []):
        return []
    return ['no full penetration test of the running system has reported and been accepted for CA-8 (tools/pentest/pentest.yaml)']


def backups(coverage=None, restores=None):
    """A gap unless every baseline system is bound and restore-tested. CP-9 and CP-10."""
    coverage = coverage or _y('infra', 'backup', 'coverage.yaml')
    if restores is None:
        restores = [yaml.safe_load(open(p, encoding='utf-8')) for p in sorted(glob.glob(os.path.join(ROOT, 'infra', 'backup', 'restore-tests', '*.yaml')))]
    passed = {r.get('system') for t in restores for r in (t or {}).get('restores') or [] if r.get('checks_passed') is True}
    systems = coverage.get('systems') or []
    short = [s['name'] for s in systems if s.get('status') != 'in-place' or s['name'] not in passed]
    if not systems:
        return ['the backup coverage baseline lists no systems']
    if short:
        return [f'{len(short)} of the {len(systems)} systems in the backup coverage baseline are not yet bound to a backup with a passing restore test (infra/backup/coverage.yaml)']
    return []


# Controls whose own operating record is more than an evidence record and a cycle.
RECORDS = {'CA-8': pentest, 'CA-8(1)': pentest, 'CP-9': backups, 'CP-10': backups}


class Record:
    """The operating record, read once."""

    def __init__(self):
        self.conmon, self.closed, self._memo = conmon(), cycles(), {}

    def gaps(self, control, evidence):
        """What keeps a control whose outcomes are Done from reading Implemented."""
        out = []
        # (1) Evidence.
        if not evidence:
            out.append('no evidence record supports it')
        # (2) Cycles. A control with a record of its own, below, is held to that record,
        # since its restore tests or reported tests are the cycles that matter.
        for a in ([] if control in RECORDS else evidence):
            if PERIODIC.match(self.conmon.get(a, '')) and a not in self.closed:
                out.append(f'{a} has not completed a cycle')
        # (3) The control's own record.
        f = RECORDS.get(control)
        if f:
            if f not in self._memo:
                self._memo[f] = f()
            out += self._memo[f]
        return out
