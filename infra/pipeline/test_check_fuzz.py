"""Tests for check_fuzz.py and scripts/fuzz_triage.py. AP-3.6.1 and AP-3.6.2.

The committed register must pass, and each broken copy must fail with the rule it breaks.
The triage cases group sanitizer and Jazzer reports into signatures.
Run from the repository root: python infra/pipeline/test_check_fuzz.py
"""
import copy, hashlib, os, shutil, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'scripts'))
import check_fuzz as c  # noqa: E402
import fuzz_triage as t  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'fuzz.yaml'), encoding='utf-8'))
CTX = c.context()
FINDING = {'id': 'AFZ-001', 'target': 'AF-03', 'signature': 'java.lang.StackOverflowError at partner.search.QueryParser.term',
           'kind': 'crash', 'found': '2099-01-10', 'reproducer': 'a' * 64, 'minimized': True,
           'exploitability': 'denial-of-service', 'assessed_by': 'Security Team (ISSO)', 'owner': 'Mission Team 2',
           'ticket': 'mt2/partner-api#1', 'tier': '14-day', 'deadline': '2099-01-24',
           'criticality': 'mission-essential', 'effort': 'under-a-week', 'status': 'open'}


def target(reg, tid):
    return next(x for x in reg['targets'] if x['id'] == tid)


def with_finding(**kw):
    r = copy.deepcopy(REG)
    r['findings'] = [dict(FINDING, **kw)]
    return r


CASES = {
    'a surface with no target': (lambda r: r.update(targets=[x for x in r['targets'] if x['surface'] != 'partner API']), None, 'partner API: no target'),
    'an app not in its spoke': (lambda r: target(r, 'AF-03').update(spokes=['mt1-prod']), None, 'does not run in mt1-prod'),
    'an unknown runner': (lambda r: target(r, 'AF-01').update(runner='fuzz'), None, 'not in runners.yaml'),
    'an engine that cannot instrument the language': (lambda r: target(r, 'AF-03').update(engines=['libFuzzer']), None, 'must instrument Java'),
    'a vendor format fuzzed in CI': (lambda r: target(r, 'AF-04').update(runs_in='CI'), None, 'Platform Dev/Test from synthetic'),
    'a vendor format from real samples': (lambda r: target(r, 'AF-05').update(seeds='Captures from the data lake'), None, 'synthetic samples'),
    'a waiting target with no task': (lambda r: target(r, 'AF-02').update(status='paused'), None, 'waits on a named task'),
    'the namespace opened': (None, lambda x: x['flows']['plat-devtest']['apps'][0].update(egress=[{'to': 'workloads', 'ports': ['ssl']}]), 'allows no traffic'),
    'the fuzzed build pushed': (None, lambda x: x.update(template=x['template'] + '\nx:\n  script:\n    - oras push artifactory.kestrel.mil/fuzz fuzz-build/\n'), 'never pushed'),
    'no triage in the template': (None, lambda x: x.update(template=x['template'].replace('fuzz_triage.py group', 'triage')), 'fuzz_triage.py group'),
    'a campaign inside a pipeline timeout': (lambda r: r['runs'].update(campaign_seconds=3000), None, 'at least three hours'),
    'the tool rating exploitability': (lambda r: r['triage'].update(assessed_by=[]), None, 'people assess'),
    'a finding with the wrong tier': (None, None, 'the VPMP model gives 14-day'),
    'a finding with no reproducer': (None, None, 'minimized reproducer'),
    'a finding sent to the wrong team': (None, None, "target's owner"),
    'a closed finding with no replay': (None, None, 'clean replay'),
    'a duplicate signature': (None, None, 'duplicate'),
    'a finding the ranking cannot place': (None, None, 'cannot be ranked'),
    'the ASP without the register': (None, lambda x: x.update(asp=x['asp'].replace('infra/pipeline/fuzz.yaml', 'elsewhere')), 'ASP Section 5'),
}
FINDING_CASES = {
    'a finding with the wrong tier': lambda: with_finding(tier='60-day'),
    'a finding with no reproducer': lambda: with_finding(reproducer='crash-1'),
    'a finding sent to the wrong team': lambda: with_finding(owner='Data Team'),
    'a closed finding with no replay': lambda: with_finding(status='closed', closed='2099-01-20', fix='abc123'),
    'a duplicate signature': lambda: dict(with_finding(), findings=[FINDING, dict(FINDING, id='AFZ-002')]),
    'a finding the ranking cannot place': lambda: with_finding(criticality='vital'),
}

ASAN = """==12==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x602000000011
READ of size 1 at 0x602000000011 thread T0
    #0 0x55d1 in __asan_memcpy /src/llvm/asan_interceptors.cpp:22
    #1 0x55d2 in rf_read_header /src/ingest/rf/capture.c:88:9
    #2 0x55d3 in rf_open /src/ingest/rf/capture.c:140:5
    #3 0x55d4 in LLVMFuzzerTestOneInput /src/fuzz/fuzz_capture.c:12:3
    #4 0x55d5 in fuzzer::Fuzzer::ExecuteCallback /src/libfuzzer/FuzzerLoop.cpp:611
SUMMARY: AddressSanitizer: heap-buffer-overflow /src/ingest/rf/capture.c:88:9 in rf_read_header
"""
ASAN_OTHER_INPUT = ASAN.replace('0x602000000011', '0x602000000099')
JAZZER = """== Java Exception: java.lang.StackOverflowError
\tat partner.search.QueryParser.term(QueryParser.java:51)
\tat partner.search.QueryParser.expr(QueryParser.java:33)
\tat partner.search.QueryParser.term(QueryParser.java:55)
\tat com.code_intelligence.jazzer.driver.FuzzTargetRunner.runOne(FuzzTargetRunner.java:1)
"""
LEAK = """==9==ERROR: LeakSanitizer: detected memory leaks
Direct leak of 64 byte(s) in 1 object(s) allocated from:
    #0 0x1 in malloc /src/llvm/asan_malloc_linux.cpp:69
    #1 0x2 in eo_frame_alloc /src/ingest/eo/frame.cpp:20
"""


def triage_cases():
    fails = []
    d = tempfile.mkdtemp()
    try:
        for name, text, data in (('crash-1', ASAN, b'\x01\x02\x03'), ('crash-2', ASAN_OTHER_INPUT, b'\x01'),
                                 ('crash-3', JAZZER, b'((((('), ('leak-1', LEAK, b'zz'), ('noise', 'INFO: seed corpus', b'')):
            open(os.path.join(d, name + '.log'), 'w', encoding='utf-8').write(text)
            open(os.path.join(d, name), 'wb').write(data)
        drafts, dups = t.group('AF-05', d, REG)
        sigs = {x['signature']: x for x in drafts}
        want = 'heap-buffer-overflow at rf_read_header > rf_open'
        if want not in sigs or sigs[want]['inputs'] != 2 or sigs[want]['reproducer'] != hashlib.sha256(b'\x01').hexdigest():
            fails.append(f'triage: two inputs of one overflow group under {want!r} with the smallest reproducer, got {sorted(sigs)}')
        if 'java.lang.StackOverflowError at partner.search.QueryParser.term > partner.search.QueryParser.expr > partner.search.QueryParser.term' not in sigs:
            fails.append('triage: a Jazzer finding groups by its exception and project frames')
        if sigs.get('memory-leak at eo_frame_alloc', {}).get('kind') != 'leak':
            fails.append('triage: a leak is a leak')
        if len(drafts) != 3:
            fails.append(f'triage: a log with no crash is ignored, got {len(drafts)} drafts')
        known = dict(REG, findings=[{'signature': want}])
        drafts, dups = t.group('AF-05', d, known)
        if dups != {want: 2} or any(x['signature'] == want for x in drafts):
            fails.append('triage: a recorded signature is a duplicate, not a new draft')
        open(os.path.join(d, 'campaign.log'), 'w', encoding='utf-8').write(
            '=== REPORT crash-9 ===\n' + ASAN.replace('rf_read_header', 'rf_seek') + 'REPRODUCER_SHA256: ' + 'b' * 64 + '\n')
        drafts, _ = t.group('AF-05', d, REG)
        if not any(x['reproducer'] == 'b' * 64 for x in drafts):
            fails.append('triage: a Platform Dev/Test log names its reproducer by digest')
    finally:
        shutil.rmtree(d)
    return fails


def main():
    fails = []
    base = c.check(REG, CTX)
    if base:
        fails.append('the committed register fails: ' + '; '.join(base))
    ok = c.check(with_finding(), CTX)
    if ok:
        fails.append('a correct finding fails: ' + '; '.join(ok))
    for name, (edit, ctx_edit, expect) in CASES.items():
        r = FINDING_CASES[name]() if name in FINDING_CASES else copy.deepcopy(REG)
        if edit:
            edit(r)
        x = copy.deepcopy(CTX)
        if ctx_edit:
            ctx_edit(x)
        errs = c.check(r, x)
        if not any(expect in e for e in errs):
            fails.append(f'{name}: expected an error containing {expect!r}, got {errs}')
    fails += triage_cases()
    if fails:
        sys.exit('\n'.join(fails))
    print(f'fuzz check: the register passes and {len(CASES)} broken copies fail, and the triage cases group correctly')


if __name__ == '__main__':
    main()
