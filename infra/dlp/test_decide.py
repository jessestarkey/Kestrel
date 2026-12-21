"""Prove decide.py takes the right DLP decision on each path, and rights.py wraps only
what may be wrapped. DA-1.5.3, DA-1.6.2, and DA-1.6.3.

The dirty word is read from the word list at run time, so no case depends on its text.
Run from the repository root: python infra/dlp/test_decide.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import rights  # noqa: E402

REL = {'kestrel-info-type': '4', 'kestrel-cui-category': 'General Intelligence', 'kestrel-dissemination': 'REL TO USA, GBR',
       'kestrel-owner': 'Mission Team 2', 'kestrel-vendor': 'Payload Vendor B'}
NOFORN = {**REL, 'kestrel-info-type': '3', 'kestrel-dissemination': 'NOFORN'}
WORD = decide.WORDS[0]


def act(*a, **k):
    return decide.decide(*a, **k)['action']


# The partner API: a release goes only to a nation its label names, and only from row 4.
assert act('partner-api', REL, 'A clean report.', context={'nation': 'GBR'}) == 'allow'
assert act('partner-api', REL, 'A clean report.', context={'nation': 'AUS'}) == 'block'
assert act('partner-api', NOFORN, 'A clean report.', context={'nation': 'GBR'}) == 'block'
assert act('partner-api', REL, f'Mentions {WORD} in passing.', context={'nation': 'GBR'}) == 'block'
d = decide.decide('partner-api', REL, 'x', context={'nation': 'AUS', 'actor': 'svc-partner-release'})
assert d['rules'] == ['DLP-L01'] and d['actor'] == 'svc-partner-release' and 'x' not in d.values()

# Zone release: a record missing a required label is blocked.
missing = {k: v for k, v in NOFORN.items() if k != 'kestrel-owner'}
assert act('zone-release', NOFORN) == 'allow'
assert act('zone-release', missing) == 'block'

# Source pushes: markings are only monitored, a codeword warns, and documentation paths are skipped.
assert act('source-push', {}, 'Header CUI//NOFORN here', name='src/app/report.py') == 'monitor'
assert act('source-push', {}, 'Header CUI//NOFORN here', name='tools/github/wiki/Data-Management-Plan.md') == 'allow'
assert act('source-push', {}, f'{WORD}', name='src/app/notes.txt') == 'warn'
assert act('source-push', {}, 'nothing of note', name='src/app/notes.txt') == 'allow'

# The CDS gateway blocks a marking above the transfer's.
assert act('cds-gateway', {**NOFORN, 'kestrel-info-type': '10'}, 'SECRET//NOFORN fragment') == 'block'

# An unnamed path is refused outright.
try:
    decide.decide('email', REL)
    raise AssertionError('an unnamed path was judged')
except ValueError:
    pass

# Rights: wrap only a row 4 record, REL TO an onboarded nation, as a Word document.
assert rights.wrap_label(REL, 'report.docx', 'GBR', nations=['GBR']) == ('KESTREL REL TO GBR', [])
for name, case in {
    'a nation that has not onboarded': (REL, 'report.docx', 'GBR', []),
    'a nation the label does not name': (REL, 'report.docx', 'AUS', ['AUS']),
    'a record outside row 4': (NOFORN, 'report.docx', 'GBR', ['GBR']),
    'a PDF, which cannot be revoked across clouds': (REL, 'report.pdf', 'GBR', ['GBR']),
}.items():
    label, reasons = rights.wrap_label(*case[:3], nations=case[3])
    assert label is None and reasons, f'{name}: was wrapped'
assert rights.revoke_call('0f8fad5b-d9cb-469f-a165-70867728950e').startswith('Set-AipServiceDocumentRevoked -ContentId 0f8fad5b')
try:
    rights.revoke_call('report.docx')
    raise AssertionError('a file name was taken for a content ID')
except ValueError:
    pass
print('12 DLP decisions and 6 rights decisions made as the rules set them')
