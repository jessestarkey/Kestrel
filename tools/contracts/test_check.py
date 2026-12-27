"""Prove check.py rejects a contract record or clause library that breaks one of its rules.

Each case edits a copy of contracts.yaml, or of clauses.yaml for the library cases, and runs
the check on the copies.
Run from the repository root: python tools/contracts/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REC = open(os.path.join(HERE, 'contracts.yaml'), encoding='utf-8', newline='').read().replace('\r\n', '\n')
LIB = open(os.path.join(HERE, 'clauses.yaml'), encoding='utf-8', newline='').read().replace('\r\n', '\n')
CASES = {
    'a contract with no record': ('  C30:\n    supplier: blancco\n', '  C99:\n    supplier: blancco\n'),
    'a supplier not in the register': ('    supplier: keyfactor\n', '    supplier: keyfactr\n'),
    'an executed date the register does not show': ('    supplier: gitlab\n    kinds: [software]\n    carries: [base, software]\n    executed: 2027-10-25\n',
                                                     '    supplier: gitlab\n    kinds: [software]\n    carries: [base, software]\n    executed: 2027-10-26\n'),
    'a hardware contract without the hardware set': ('    supplier: microchip\n    kinds: [hardware]\n    carries: [base, hardware]\n', '    supplier: microchip\n    kinds: [hardware]\n    carries: [base]\n'),
    'a contract without the base set': ('    supplier: paging\n    kinds: [service]\n    carries: [base, service]\n', '    supplier: paging\n    kinds: [service]\n    carries: [service]\n'),
    'a CUI clause on a contract without the CUI set': ('    supplier: pentest\n    kinds: [service, cui, personnel]\n    carries: [base, service, cui, personnel]\n',
                                                       '    supplier: pentest\n    kinds: [service, personnel]\n    carries: [base, service, personnel]\n'),
    'a new clause with no modification': ('    modification: {id: P00002, adds: [KC-80, KC-81], accepted: security-modifications}\n', ''),
    'a verification before the modification was accepted': ('    modification: {id: P00001, adds: [KC-85], accepted: security-modifications}\n    verified: 2028-05-12\n',
                                                            '    modification: {id: P00001, adds: [KC-85], accepted: security-modifications}\n    verified: 2028-05-11\n'),
    'a verification before award': ('    executed: 2027-12-20\n    verified: 2027-12-20\n', '    executed: 2027-12-20\n    verified: 2027-12-19\n'),
    'a flow-down verified before its contract': ('      - {party: The datalink firmware house, holds_cui: true, flowed: 2028-05-12}\n', '      - {party: The datalink firmware house, holds_cui: true, flowed: 2028-05-01}\n'),
    'a CUI subcontractor not recorded as a holder': ('      - {party: The datalink firmware house, holds_cui: true, flowed: 2028-05-12}\n', '      - {party: The datalink firmware house, holds_cui: true, flowed: 2028-05-12}\n      - {party: An unverified house, holds_cui: true, flowed: 2028-05-12}\n'),
    'an executed contract with no review': ('    executed: 2027-11-15\n    verified: 2027-11-15\n    review: {held: 2030-05-08, next: 2031-05-08, result: met}\n', '    executed: 2027-11-15\n    verified: 2027-11-15\n'),
    'a next review more than a year out': ('    executed: 2027-06-21\n    verified: 2027-06-21\n    review: {held: 2030-05-08, next: 2031-05-08, result: met}\n', '    executed: 2027-06-21\n    verified: 2027-06-21\n    review: {held: 2030-05-08, next: 2031-06-08, result: met}\n'),
    'a finding the register does not hold': ('result: finding, findings: [SCRM-25]}', 'result: finding, findings: [SCRM-99]}'),
    'a CUI holder assessed against the wrong revision': ('    contract: C28\n    holds: Test findings, rules of engagement, and the architecture extracts each test needs\n    assessed_against: 2\n',
                                                        '    contract: C28\n    holds: Test findings, rules of engagement, and the architecture extracts each test needs\n    assessed_against: 3\n'),
    'a lapse kept past the AO\'s date': ('return_or_destroy_by: 2030-09-25,', 'return_or_destroy_by: 2030-08-30,'),
    'a lapse with new CUI not stopped': ('    cui_stopped: 2030-08-31\n', '    cui_stopped: 2030-09-02\n'),
    'an expired CMMC certificate': ('cmmc: {level: 2, status: conditional, certified: 2030-06-24, expires: 2030-12-21,', 'cmmc: {level: 2, status: conditional, certified: 2025-04-20, expires: 2028-04-20,'),
    'a CMMC Level 1 holder': ('cmmc: {level: 2, certified: 2029-10-30,', 'cmmc: {level: 1, certified: 2029-10-30,'),
    'a lapsed affirmation': ('expires: 2032-08-28, affirmed: 2030-04-16,', 'expires: 2032-08-28, affirmed: 2027-04-20,'),
    'CUI shared before verification': ('    verified: 2027-12-09\n    shared: 2027-12-10\n', '    verified: 2027-12-11\n    shared: 2027-12-10\n'),
    'CUI shared before the certificate': ('    verified: 2027-12-09\n    shared: 2027-12-10\n', '    verified: 2027-12-01\n    shared: 2027-12-01\n'),
    'CUI shared before a recertified holder\'s first certificate': ('first_certified: 2026-11-20}', 'first_certified: 2027-03-09}'),
    'a recertified certificate running past three years': ('certified: 2029-10-30, expires: 2032-10-30,', 'certified: 2029-10-30, expires: 2033-10-30,'),
    'a CUI contract with no holder': ('    contract: C28\n', '    contract: prime\n'),
}
LIB_CASES = {
    'a clause the table names that the library lacks': ('    catalog: rules of engagement\n', '    catalog: engagement rules\n'),
    'a regulatory clause with no date': ('    title: Sources of Electronic Parts\n    date: JAN 2023\n', '    title: Sources of Electronic Parts\n'),
    'a clause in an unknown set': ('    title: Priority restoration of each circuit\n    set: specific\n', '    title: Priority restoration of each circuit\n    set: circuits\n'),
    'no NIST SP 800-171 basis': ('  revision: 2\n  basis: ', '  revision: 2\n  basis_was: '),
    'a headline clause the table does not name': ('    title: Prohibition on a ByteDance Covered Application\n    date: JUN 2023\n    set: base\n    flowdown: true\n',
                                                  '    title: Prohibition on a ByteDance Covered Application\n    date: JUN 2023\n    set: base\n    flowdown: true\n    catalog: FAR 52.204-27\n    headline: true\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    rp, lp = os.path.join(tmp, 'contracts.yaml'), os.path.join(tmp, 'clauses.yaml')
    for name, (old, new) in list(CASES.items()) + list(LIB_CASES.items()):
        src = LIB if name in LIB_CASES else REC
        assert src.count(old) == 1, f'{name}: the case no longer matches its file'
        open(rp, 'w', encoding='utf-8').write(REC if name in LIB_CASES else REC.replace(old, new))
        open(lp, 'w', encoding='utf-8').write(LIB.replace(old, new) if name in LIB_CASES else LIB)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), rp, lp], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    open(rp, 'w', encoding='utf-8').write(REC)
    open(lp, 'w', encoding='utf-8').write(LIB)
    if subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), rp, lp], capture_output=True).returncode:
        failed.append('the unchanged copies')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {", ".join(failed)}')
print(f'{len(CASES) + len(LIB_CASES)} broken records rejected, and the unchanged copies pass')
