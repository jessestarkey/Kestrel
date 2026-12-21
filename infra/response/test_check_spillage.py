"""Prove check_spillage.py rejects a spillage register or IRP page that breaks one of its rules.

Each case edits a copy of the register or the IRP page and runs the check on the copies.
Run from the repository root: python infra/response/test_check_spillage.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {
    'spillage.yaml': read(os.path.join(HERE, 'spillage.yaml')),
    'irp.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')),
}
CASES = {
    'a catalog store in no class': ('spillage.yaml', '    stores: [report-index, portal-database]\n', '    stores: [report-index]\n'),
    'a store in two classes': ('spillage.yaml', '    stores: [kestrel-ml-training, aml-training]\n', '    stores: [kestrel-ml-training, aml-training, report-index]\n'),
    'a store not in the catalog': ('spillage.yaml', '    stores: [backup-store]\n', '    stores: [backup-store, tape-vault]\n'),
    'an exclusion with no reason': ('spillage.yaml', '  - { store: hsms, reason: The HSMs hold keys only, and no record or file reaches them }\n', '  - { store: hsms }\n'),
    'a feed to no class': ('spillage.yaml', '    feeds: [models, backups]\n', '    feeds: [models, backups, archives]\n'),
    'an arrival landing nowhere': ('spillage.yaml', 'lands_in: collaboration }', 'lands_in: mailboxes }'),
    'a class with no replacement': ('spillage.yaml', '    replacement: New snapshots built without the affected records\n', ''),
    'a class with no trace': ('spillage.yaml', "    traced_by: The report index's source identifiers for every affected report\n", ''),
    'an owner who is no team': ('spillage.yaml', '    owner: Mission Team 1\n', '    owner: The assistant\n'),
    'an unknown method': ('spillage.yaml', '    sanitize: purge\n    replacement: New snapshots', '    sanitize: overwrite\n    replacement: New snapshots'),
    'flash media purged rather than destroyed': ('spillage.yaml', '    media: flash\n    sanitize: destroy\n    replacement: Spare storage modules', '    media: flash\n    sanitize: purge\n    replacement: Spare storage modules'),
    'a cloud copy purged': ('spillage.yaml', '    media: cloud\n    sanitize: cryptographic-erase\n    replacement: New mailboxes', '    media: cloud\n    sanitize: purge\n    replacement: New mailboxes'),
    'locked backups not sanitized by key': ('spillage.yaml', '    locked_copies: key-destruction\n', '    locked_copies: delete\n'),
    'an IRP that omits the key destruction': ('irp.md', "A copy caught in a locked backup is sanitized by destroying that backup set's key, under the KMP, since retention lock prevents its deletion. ", ''),
    'release by the ISSM alone': ('spillage.yaml', 'release: [PSO, AO]\n', 'release: [ISSM]\n'),
    'no verifier recorded': ('spillage.yaml', '  record: [method, media, serial, performer, verifier, date]\n', '  record: [method, date]\n'),
    'an aircraft held in flight': ('spillage.yaml', 'and hold each aircraft on the ground at its next recovery, never in flight', 'and hold each aircraft at once'),
    'the IL6 enclave never told': ('spillage.yaml', '    - { to: "The IL6 enclave\'s owner, when the spill came through a high-to-low product",', '    - { to: "The enclave security office",'),
    'a report by email': ('spillage.yaml', '    - { to: The CSSP, by: The ISSM, deadline: 4 hours, path: Secure phone }\n', '    - { to: The CSSP, by: The ISSM, deadline: 4 hours, path: Email }\n'),
    'an IRP reporting table that differs': ('irp.md', '| The PSO | The ISSM | 1 hour | Phone or in person |', '| The PSO | The ISSM | 24 hours | Phone or in person |'),
    'an IRP that omits an owning team': ('irp.md', 'Fleet Operations, Mission Team 1, and the Security Team |', 'and the Security Team |'),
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
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_spillage.py'), os.path.join(tmp, 'spillage.yaml'), os.path.join(tmp, 'irp.md')],
                           capture_output=True, text=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
with tempfile.TemporaryDirectory() as tmp:
    for f, text in FILES.items():
        with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_spillage.py'), os.path.join(tmp, 'spillage.yaml'), os.path.join(tmp, 'irp.md')],
                       capture_output=True, text=True)
    if r.returncode:
        failed.append('the sound copies: ' + r.stdout.strip())
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} broken copies rejected, and the sound copies accepted')
