"""Prove verify_export.py fails every bad export and passes a good one. RC-1.3.2.

Each case runs a stand-in export command in a temporary folder and checks the run's
status and reason in the line the wrapper writes to its log.
Run from the repository root: python infra/backup/scripts/test_verify_export.py
"""
import io, json, os, sys, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_export  # noqa: E402

PY = sys.executable
# A small zip archive, built in memory, standing in for StorageGRID's recovery package.
_buf = io.BytesIO()
with zipfile.ZipFile(_buf, 'w', zipfile.ZIP_DEFLATED) as _z:
    _z.writestr('gpt-backup/grid.json', '{"grid": "kestrel"}' * 20)
ZIP = _buf.getvalue()
# Each case is (format, minimum bytes, what the export writes or None, exit code, send
# exit code, expected status, a phrase the reason must contain).
CASES = {
    'a good pg_dump archive': ('pgdump', 10, b'PGDMP' + b'\0' * 64, 0, 0, 'succeeded', None),
    'a good JSON export': ('json', 2, b'{"fabric": []}', 0, None, 'succeeded', None),
    'a good recovery package': ('zip', 10, ZIP, 0, None, 'succeeded', None),
    'a recovery package that is an error page': ('zip', 10, b'<html>error page</html>' * 3, 0, None, 'failed', 'header'),
    'a truncated recovery package': ('zip', 10, ZIP[:40], 0, None, 'failed', 'not a readable zip'),
    'an export that exits non-zero': ('pgdump', 10, b'PGDMP' + b'\0' * 64, 3, None, 'failed', 'exited 3'),
    'an export that writes nothing': ('pgdump', 10, None, 0, None, 'failed', 'wrote no file'),
    'a zero-byte file that exits cleanly': ('pgdump', 10, b'', 0, None, 'failed', 'under the'),
    'a file that is not a pg_dump archive': ('pgdump', 10, b'<html>error page</html>' * 3, 0, None, 'failed', 'header'),
    'a truncated JSON export': ('json', 2, b'{"fabric": [', 0, None, 'failed', 'not valid JSON'),
    'a send that fails': ('pgdump', 10, b'PGDMP' + b'\0' * 64, 0, 1, 'failed', 'sending the file'),
}
failed = []
for name, (fmt, min_b, content, code, send, status, phrase) in CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        out, log = os.path.join(tmp, 'export.out'), os.path.join(tmp, 'log', 'runs.json')
        write = f'open({out!r}, "wb").write({content!r})' if content is not None else 'pass'
        argv = ['--job', 't', '--file', out, '--format', fmt, '--min-bytes', str(min_b), '--log', log]
        if send is not None:
            argv += ['--send', f'"{PY}" -c "import sys; sys.exit({send})"']
        rc = verify_export.main(argv + ['--', PY, '-c', f'{write}; import sys; sys.exit({code})'])
        event = json.loads(open(log, encoding='utf-8').read().splitlines()[-1])
    ok = event['status'] == status and (rc == 0) == (status == 'succeeded') and (phrase is None or phrase in event.get('reason', ''))
    failed += [] if ok else [name]
    print(f"{'ok' if ok else 'WRONG'}: {name}" + ('' if ok else f' {event}'))
if failed:
    sys.exit(f'{len(failed)} cases gave the wrong result')
print(f'{len(CASES)} cases, each judged correctly')
