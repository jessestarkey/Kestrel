"""Run a custom export, check what it produced, and report the result. RC-1.3.2.

A custom export job often breaks on an API change or a rotated credential and still exits
cleanly, and a scheduler cannot tell a zero-byte file from a good one. This wrapper runs
the export command, then judges the file it wrote, not the command's exit code alone:
  (1) the command exited 0
  (2) the file exists, was written by this run, and is at least the minimum size
  (3) its structure matches its format: a pg_dump custom archive starts with PGDMP, a zip
      archive such as StorageGRID's recovery package starts with its local file header and
      opens, and JSON parses
Only then does it send the file to its landing place. It writes one JSON line per run
to the log the Splunk forwarder reads into the backup index, in the shape the backup
health detections already read (RC-1.6.1), so a failed check alerts like a failed job.

Usage:
  verify_export.py --job ID --file PATH --format pgdump|zip|json --min-bytes N
                   [--send CMD] [--log PATH] -- EXPORT COMMAND ...
"""
import argparse
import json
import os
import shlex
import subprocess
import sys
import time
import zipfile

MAGIC = {'pgdump': b'PGDMP', 'zip': b'PK\x03\x04'}


def judge(path, fmt, min_bytes, started):
    """The reason the file is not a good export, or None if it is."""
    if not os.path.isfile(path):
        return 'the export wrote no file'
    st = os.stat(path)
    if st.st_mtime < started:
        return 'the file was not written by this run'
    if st.st_size < min_bytes:
        return f'the file is {st.st_size} bytes, under the {min_bytes}-byte minimum'
    with open(path, 'rb') as f:
        head = f.read(len(MAGIC.get(fmt, b'')) or 1)
        if fmt in MAGIC and head != MAGIC[fmt]:
            return f'the file does not start with the {fmt} header'
    if fmt == 'zip':
        try:
            with zipfile.ZipFile(path) as z:
                if z.testzip() is not None:
                    return 'a member of the zip archive fails its CRC check'
        except zipfile.BadZipFile:
            return 'the file is not a readable zip archive'
    if fmt == 'json':
        try:
            with open(path, encoding='utf-8') as f:
                json.load(f)
        except (ValueError, UnicodeDecodeError):
            return 'the file is not valid JSON'
    return None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if '--' not in argv:
        sys.exit('usage: verify_export.py [options] -- EXPORT COMMAND ...')
    split = argv.index('--')
    p = argparse.ArgumentParser()
    p.add_argument('--job', required=True)
    p.add_argument('--file', required=True)
    p.add_argument('--format', required=True, choices=['pgdump', 'zip', 'json'])
    p.add_argument('--min-bytes', type=int, required=True)
    p.add_argument('--send', default=None, help='a command, run with the file as its last argument')
    p.add_argument('--log', default='/var/log/kestrel/backup-exports.json')
    a = p.parse_args(argv[:split])
    command = argv[split + 1:]
    started = time.time()
    code = subprocess.run(command).returncode
    reason = f'the export exited {code}' if code else judge(a.file, a.format, a.min_bytes, started)
    if reason is None and a.send:
        sent = subprocess.run(shlex.split(a.send) + [a.file]).returncode
        reason = f'sending the file to the share exited {sent}' if sent else None
    event = {'time': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'job': a.job,
             'status': 'failed' if reason else 'succeeded', 'exit_code': code,
             'duration_seconds': int(time.time() - started),
             'bytes': os.path.getsize(a.file) if os.path.isfile(a.file) else 0}
    if reason:
        event['reason'] = reason
    os.makedirs(os.path.dirname(a.log) or '.', exist_ok=True)
    with open(a.log, 'a', encoding='utf-8') as f:
        f.write(json.dumps(event) + '\n')
    print(json.dumps(event))
    return 1 if reason else 0


if __name__ == '__main__':
    sys.exit(main())
