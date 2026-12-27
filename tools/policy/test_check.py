"""Prove check.py rejects a policy framework that breaks one of its rules.

Each case edits a copy of framework.yaml, of the SCTM for the retailoring cases, or of
the decision log for the version row cases, and runs the check on the copies.
Run from the repository root: python tools/policy/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ORIG = open(os.path.join(HERE, 'framework.yaml'), encoding='utf-8', newline='').read()
SCTM = open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8', newline='').read()
LOG = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Control-Board-Decision-Log.md'), encoding='utf-8', newline='').read()
CASES = {
    'a family with no statement': ('  AT:\n    statement: Every user is trained', '  XX:\n    statement: Every user is trained'),
    'a procedures document the SCTM does not name': ('  SR:\n    statement: KESTREL buys only from assessed suppliers and authorized sources, inspects what it receives, and manages supply chain risk across each component\'s life.\n    procedures: [scrm]',
                                                    '  SR:\n    statement: KESTREL buys only from assessed suppliers and authorized sources, inspects what it receives, and manages supply chain risk across each component\'s life.\n    procedures: [cmp]'),
    'a family held outside that the SCTM implements': ('  AC:\n    statement: Access to KESTREL is granted by role, for the least privilege the role needs, to identities that are proofed, sponsored, and reviewed on a fixed cadence.\n    procedures: [amp]',
                                                       '  AC:\n    holder: The parent organization'),
    'a KESTREL statement for an inherited family': ('  PS:\n    holder: The parent organization\'s enterprise policy, through the PSO\n', '  PS:\n    statement: Personnel are screened.\n    procedures: [amp]\n'),
    'a statement naming an unknown document': ('    procedures: [irp]\n', '    procedures: [irp-v2]\n'),
    'the policy issued before the enterprise policy arrived': ('  issued: 2028-05-12\n', '  issued: 2028-05-11\n'),
    'a document widening the scope': ('    names: [Key Management Plan]\n    owner: Platform Team (Tier 0 administrators)\n    locations: all\n',
                                      '    names: [Key Management Plan]\n    owner: Platform Team (Tier 0 administrators)\n    locations: [data-center, il6-enclave]\n'),
    'the policy binding less than everything': ('    names: [system security policy]\n    locations: all\n', '    names: [system security policy]\n    locations: [il5-cloud]\n'),
    'no control-system enclave named': ('    control-system: ground-segment\n', '    control-system: ot\n'),
    'no air-gapped statement': ('    air-gapped: KESTREL has no air-gapped enclave. Aircraft that operate disconnected in flight are bound as part of the fleet.\n', ''),
    'a procedure under no standard': ('    owner: ISSM\n    under: charter\n', '    owner: ISSM\n'),
    'a second document in the policy tier': ('    title: Governance Program Charter\n    tier: standard\n', '    title: Governance Program Charter\n    tier: policy\n'),
    'a page that does not exist': ('    page: Contingency-Plan\n', '    page: Contingency-Plan-v2\n'),
    'a review cadence longer than a year': ('    every_days: 365\n', '    every_days: 730\n'),
    'a review trigger the charter does not state': ('      - a serious incident\n', '      - a serious incident\n      - a change of program manager\n'),
    'a coordination step the charter does not state': ('      - The ISSM reviews the draft before it goes for approval\n', '      - The ISSM reviews the draft before it goes for approval\n      - Legal counsel signs the draft\n'),
    'a tier with no drafting template': ('      procedure: The step, owner, and evidence form of the standard it carries out\n', ''),
    'no copy for the control-system enclave': ('    enclave_copy: ground-segment\n', '    enclave_copy: fleet\n'),
    'an overdue review with no first review scheduled': ('    page: Privacy-Program-Charter-and-Policy\n    names: [Privacy Program Charter and Policy]\n    owner: Privacy officer\n    locations: all\n    populations: all\n    # Version 0.2 dates from 2026-11-26 and had no yearly review before the cadence was\n    # set, so its first review was scheduled for 2028-09-29. The privacy officer held it on\n    # 2028-09-27 under the GV-2.1.2 2028 cycle and found no change needed, so the next review\n    # falls a year later. GV-2.1.2. The privacy officer held the second review on 2029-09-25\n    # under the 2029 cycle, again with no change needed.\n    reviewed: 2029-09-25\n    review_due: 2030-09-25\n',
                                                         '    page: Risk-Acceptance-Process\n    names: [Privacy Program Charter and Policy]\n    owner: Privacy officer\n    locations: all\n    populations: all\n'),
    'a first review scheduled in the past': ('    review_due: 2030-09-25\n', '    review_due: 2028-01-31\n'),
    'a retirement with no archive retention': ('    retain_years: 6\n', ''),
    'a retirement another authority approves': ('    approved_by: tier\n', '    approved_by: the ISSM\n'),
    'a retirement retention the charter does not state': ('    retain_years: 6\n', '    retain_years: 3\n'),
    'a retired document still in the working space': ('retired: []\n', 'retired:\n  - { id: cp-old, page: Contingency-Plan, tier: standard, last_version: "0.9", retired: 2028-01-02, superseded_by: cp, approved_by: "The Configuration Control Board, or the AO where the AO reserves approval" }\n'),
    'a retired document with no successor or reason': ('retired: []\n', 'retired:\n  - { id: old-runbook, tier: procedure, last_version: "1.0", retired: 2028-01-02, approved_by: The ISSM }\n'),
    'a retirement the wrong authority approved': ('retired: []\n', 'retired:\n  - { id: old-runbook, tier: procedure, last_version: "1.0", retired: 2028-01-02, reason: Folded into the IRP, approved_by: The program manager }\n'),
    'a listed procedure past its review date': ("version: '1.2.1', reviewed: 2030-07-21, review_due: 2031-07-21 }", "version: '1.2.1', review_due: 2029-07-31 }"),
    'a listed procedure with no approver': ('title: Break-Glass Account Retrieval, owner: Platform Team (Tier 0 administrators), approver: The ISSM,', 'title: Break-Glass Account Retrieval, owner: Platform Team (Tier 0 administrators),'),
    'a listed procedure whose page does not exist': ('page: Key-Escrow-and-Recovery,', 'page: Key-Escrow-and-Recovery-v2,'),
    'a listed procedure reviewed after the clock': ('reviewed: 2030-06-26, review_due: 2031-06-26 }\n      - { page: Key-Escrow', 'reviewed: 2099-06-26, review_due: 2031-06-26 }\n      - { page: Key-Escrow'),
    'a listed procedure in two lists': ('page: Certificate-Revocation,', 'page: Break-Glass-Account-Retrieval,'),
    'a review_due that names no review': ('    reviewed: 2030-07-24\n    review_due: 2031-07-24\n  kmp:', '    review_due: 2031-07-24\n  kmp:'),
    'a review the page history does not show': ('    reviewed: 2030-07-23\n    review_due: 2031-07-23\n  training:', '    reviewed: 2030-07-20\n    review_due: 2031-07-20\n  training:'),
    'a listed procedure review the page does not show': ("version: '1.0.1', reviewed: 2030-07-22, review_due: 2031-07-22 }\n      - { page: Certificate-Revocation", "version: '1.0.1', reviewed: 2030-07-20, review_due: 2031-07-22 }\n      - { page: Certificate-Revocation"),
    'the AO-approved rules registered as board-approved': ('    owner: ISSM\n    approved_by_ao: true\n    locations: all\n    populations: all\n', '    owner: ISSM\n    locations: all\n    populations: all\n'),
}
# Each version row case edits the decision log the check reads beside the pages.
LOG_CASES = {
    'a version row citing a decision the log lacks': ('| CCB-2027-208 | 2030-07-28 |', '| CCB-2027-299 | 2030-07-28 |'),
    'a version recorded and never approved': ('ASP 1.27, CP 1.6, VPMP 1.10, and POA&M procedure 1.3, which CCB-2027-202 recorded without approving, taken to the board to approve, amend, or reject | GV-1.5.3, GV-2.1.2, from internal audit finding IA-2030-01-02 under POAM-2030-019 | Approved |',
                                              'ASP 1.27, CP 1.6, VPMP 1.10, and POA&M procedure 1.3, which CCB-2027-202 recorded without approving, taken to the board to approve, amend, or reject | GV-1.5.3, GV-2.1.2, from internal audit finding IA-2030-01-02 under POAM-2030-019 | Recorded |'),
    'a version row citing a later meeting': ('| CCB-2027-207 | 2030-07-14 |', '| CCB-2027-207 | 2030-07-15 |'),
}
SCTM_CASES = {
    'a retailoring that adds a family': ('### SR: Supply Chain Risk Management', '### ZZ: New Family\n\n### SR: Supply Chain Risk Management'),
    'an SCTM row that stops naming the plan': ('The Supply Chain Risk Management Plan holds the procedures.', 'Program office procedures carry it out.'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    fw, sc, lg = os.path.join(tmp, 'framework.yaml'), os.path.join(tmp, 'sctm.md'), os.path.join(tmp, 'log.md')
    for name, (old, new) in list(CASES.items()) + list(SCTM_CASES.items()) + list(LOG_CASES.items()):
        src = SCTM if name in SCTM_CASES else LOG if name in LOG_CASES else ORIG
        assert src.replace('\r\n', '\n').count(old) == 1, f'{name}: the case no longer matches its file'
        f_text, s_text, l_text = ORIG.replace('\r\n', '\n'), SCTM.replace('\r\n', '\n'), LOG.replace('\r\n', '\n')
        if name in SCTM_CASES:
            s_text = s_text.replace(old, new)
        elif name in LOG_CASES:
            l_text = l_text.replace(old, new)
        else:
            f_text = f_text.replace(old, new)
        open(fw, 'w', encoding='utf-8').write(f_text)
        open(sc, 'w', encoding='utf-8').write(s_text)
        open(lg, 'w', encoding='utf-8').write(l_text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), fw, sc, lg], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    open(fw, 'w', encoding='utf-8').write(ORIG.replace('\r\n', '\n'))
    open(sc, 'w', encoding='utf-8').write(SCTM.replace('\r\n', '\n'))
    open(lg, 'w', encoding='utf-8').write(LOG.replace('\r\n', '\n'))
    if subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), fw, sc, lg], capture_output=True).returncode:
        failed.append('the unchanged copies')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {", ".join(failed)}')
print(f'{len(CASES) + len(SCTM_CASES) + len(LOG_CASES)} broken frameworks rejected, and the unchanged copies pass')
