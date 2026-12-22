"""Group fuzzing crashes into defects and draft a finding for each new one. AP-3.6.2, under
infra/pipeline/fuzz.yaml and ASP Section 5.

A campaign leaves one report per crashing input. Many inputs reach the same defect, and a
queue of raw crashes is abandoned within a week, so each report is reduced to a signature:
the error kind and the top frames inside the project. AddressSanitizer and
UndefinedBehaviorSanitizer reports give the kind on their ERROR or runtime error line and
the frames as "#N 0x... in func file:line". Jazzer reports give the Java exception class
and the frames as "at pkg.Class.method(File.java:N)". Frames from the runtime, the
sanitizer, or the fuzzing engine are skipped, so two crashes that differ only below the
project's code group together.

Each signature already in the register's findings is a duplicate. Each new one becomes a
draft finding naming its target, its smallest reproducer by sha256, and the count of
inputs behind it. The draft leaves exploitability, tier, owner's ticket, and deadline to
the people who assess it, since exploitability stays human judgment.

Usage:
  fuzz_triage.py group TARGET REPORT_DIR [register]   prints the draft findings as JSON
Each report in REPORT_DIR is NAME.log beside its input NAME (the minimized reproducer). A
campaign in Platform Dev/Test cannot copy its inputs out, so its run.sh writes one log
holding every report, each opened by a "=== REPORT name ===" line and carrying a
"REPRODUCER_SHA256: hex" line, and the reproducers stay on the campaign's volume.
"""
import hashlib, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTER = os.path.join(os.path.dirname(HERE), 'fuzz.yaml')
NATIVE_KIND = re.compile(r'ERROR: (AddressSanitizer|LeakSanitizer|MemorySanitizer): ([\w-]+)|runtime error: ([a-z][\w -]+?)(?: of| in|:|$)|ERROR: libFuzzer: ([\w-]+)')
NATIVE_FRAME = re.compile(r'^\s*#\d+ 0x[0-9a-f]+ in (\S+)(?: (\S+))?')
JAVA_KIND = re.compile(r'== Java Exception: ([\w.$]+)')
JAVA_FRAME = re.compile(r'^\s*at ([\w.$<>]+)\(([^)]*)\)')
SKIP = re.compile(r'^(__asan|__ubsan|__lsan|__msan|__sanitizer|__interceptor|fuzzer::|LLVMFuzzer|libc_|__libc|_start|main$|malloc$|calloc$|realloc$|free$|operator new|operator delete|'
                  r'java\.|jdk\.|sun\.|com\.code_intelligence\.jazzer|atheris)')


def signature(text, frames=3):
    """(kind, [frames]) for one report, or None when the report shows no crash."""
    kind, stack = None, []
    m = JAVA_KIND.search(text)
    if m:
        kind = m.group(1)
        stack = [f.group(1) for f in map(JAVA_FRAME.match, text.splitlines()) if f]
    else:
        m = NATIVE_KIND.search(text)
        if m:
            kind = next(g for g in m.groups()[1:] if g)
            if m.group(1) == 'LeakSanitizer':
                kind = 'memory-leak'
            if m.group(4):
                kind = 'libFuzzer ' + m.group(4)
            stack = [f.group(1) for f in map(NATIVE_FRAME.match, text.splitlines()) if f]
    if not kind:
        return None
    own = [s for s in stack if not SKIP.match(s)]
    return kind.strip(), own[:frames]


def key(sig):
    kind, frames = sig
    return kind + ' at ' + ' > '.join(frames or ['no project frame'])


MARK = re.compile(r'^=== REPORT (\S+) ===$', re.M)
DIGEST = re.compile(r'^REPRODUCER_SHA256: ([0-9a-f]{64})$', re.M)


def reports(report_dir):
    """(text, reproducer size, reproducer sha256) for every report in the directory."""
    for name in sorted(os.listdir(report_dir)):
        if not name.endswith('.log'):
            continue
        text = open(os.path.join(report_dir, name), encoding='utf-8', errors='replace').read()
        parts = MARK.split(text)
        if len(parts) > 1:
            for i in range(1, len(parts), 2):
                d = DIGEST.search(parts[i + 1])
                yield parts[i + 1], 0, d.group(1) if d else None
            continue
        inp = os.path.join(report_dir, name[:-4])
        data = open(inp, 'rb').read() if os.path.exists(inp) else None
        yield text, len(data or b''), hashlib.sha256(data).hexdigest() if data is not None else None


def group(target, report_dir, register):
    frames = register['triage']['signature_frames']
    known = {f['signature'] for f in register.get('findings') or []}
    groups = {}
    for text, size, digest in reports(report_dir):
        sig = signature(text, frames)
        if not sig:
            continue
        g = groups.setdefault(key(sig), {'kind': sig[0], 'inputs': [], 'count': 0})
        g['count'] += 1
        if digest:
            g['inputs'].append((size, digest))
    drafts, duplicates = [], {}
    for sig, g in sorted(groups.items()):
        if sig in known:
            duplicates[sig] = g['count']
            continue
        k = g['kind']
        kind = ('hang' if 'timeout' in k else 'leak' if 'leak' in k else
                'crash' if k.startswith('libFuzzer') or '.' in k else 'sanitizer')
        drafts.append({'target': target, 'signature': sig, 'kind': kind,
                       'reproducer': min(g['inputs'])[1] if g['inputs'] else None,
                       'minimized': True, 'inputs': g['count'], 'exploitability': None, 'status': 'open'})
    return drafts, duplicates


if __name__ == '__main__':
    if len(sys.argv) < 4 or sys.argv[1] != 'group':
        sys.exit(__doc__)
    reg = yaml.safe_load(open(sys.argv[4] if len(sys.argv) > 4 else REGISTER, encoding='utf-8'))
    if sys.argv[2] not in {t['id'] for t in reg['targets']}:
        sys.exit(f'{sys.argv[2]}: not a target in the fuzz register')
    drafts, dups = group(sys.argv[2], sys.argv[3], reg)
    json.dump({'new': drafts, 'duplicates': dups}, sys.stdout, indent=2)
    print()
