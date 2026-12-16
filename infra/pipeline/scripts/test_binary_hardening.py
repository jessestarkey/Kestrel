"""Prove binary_hardening.py finds each missing property and honors only live waivers. AP-2.2.3.

The fixtures are a C program built with the c profile's flags and the same program built
with every protection off (fixtures/hardening/build.sh). Each broken copy takes the
hardened binary and removes one property by editing its bytes, so the check must notice
the one change. Run from the repository root: python infra/pipeline/scripts/test_binary_hardening.py
"""
import datetime as dt, io, os, shutil, struct, sys, tempfile
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
FIX = os.path.join(HERE, 'fixtures', 'hardening')
sys.path.insert(0, HERE)
import binary_hardening as bh  # noqa: E402

HARD = open(os.path.join(FIX, 'hardened.elf'), 'rb').read()
BARE = open(os.path.join(FIX, 'bare.elf'), 'rb').read()


def props(data):
    return bh.properties(bh.Elf(bytes(data)))


def dynamic_offset(elf, tag):
    """File offset of one dynamic entry's value."""
    for _, _, off, _, _, size, _, _ in elf.segment(bh.PT_DYNAMIC):
        for i in range(0, size, 16):
            if struct.unpack_from('<q', elf.data, off + i)[0] == tag:
                return off + i + 8
    raise AssertionError(f'no dynamic tag {tag:#x}')


def clear_flag(tag, bit):
    def edit(data):
        at = dynamic_offset(bh.Elf(bytes(data)), tag)
        struct.pack_into('<Q', data, at, struct.unpack_from('<Q', data, at)[0] & ~bit)
    return edit


def exec_stack(data):
    elf = bh.Elf(bytes(data))
    phoff, phentsize = struct.unpack_from('<Q', data, 32)[0], struct.unpack_from('<H', data, 54)[0]
    i = elf.segments.index(elf.segment(bh.PT_GNU_STACK)[0])
    struct.pack_into('<I', data, phoff + i * phentsize + 4, elf.segments[i][1] | 0x1)


def rename(old, new):
    def edit(data):
        at = data.index(old + b'\0')
        data[at:at + len(old)] = new.ljust(len(old), b'\0')
    return edit


def clear_ibt(data):
    at = data.index(struct.pack('<II', bh.GNU_PROPERTY_X86_FEATURE_1_AND, 4))
    struct.pack_into('<I', data, at + 8, struct.unpack_from('<I', data, at + 8)[0] & ~bh.X86_IBT)


BROKEN = {
    'pie': ('an executable that is not position independent', clear_flag(bh.DT_FLAGS_1, bh.DF_1_PIE)),
    'relro': ('lazy binding, so relocations stay writable', lambda d: (clear_flag(bh.DT_FLAGS, bh.DF_BIND_NOW)(d), clear_flag(bh.DT_FLAGS_1, bh.DF_1_NOW)(d))),
    'nx': ('an executable stack', exec_stack),
    'stack-protector': ('no stack protector', rename(b'__stack_chk_fail', b'__stack_chk_xxxx')),
    'fortify': ('an unfortified strcpy', rename(b'__strcpy_chk', b'strcpy')),
    'cfi': ('no indirect branch tracking', clear_ibt),
}


def run(paths, profile='c', root=ROOT, today=None):
    argv = ['--profile', profile, '--project', 'platform/tracker', '--root', root] + (['--today', today] if today else []) + paths
    with redirect_stdout(io.StringIO()):
        return bh.main(argv)


failed = []
assert all(props(HARD)[p] for p in bh.PROPERTIES), f'the hardened fixture lacks {[p for p in bh.PROPERTIES if not props(HARD)[p]]}'
assert not any(props(BARE)[p] for p in bh.PROPERTIES), 'the bare fixture carries a property it should not'
with tempfile.TemporaryDirectory() as tmp:
    hard, bare = os.path.join(tmp, 'hardened.elf'), os.path.join(tmp, 'bare.elf')
    shutil.copy(os.path.join(FIX, 'hardened.elf'), hard)
    shutil.copy(os.path.join(FIX, 'bare.elf'), bare)
    assert run([hard]) == 0, 'the hardened fixture fails the c profile'
    assert run([hard], profile='rust') == 0, 'the hardened fixture fails the rust profile'

    for prop, (name, edit) in BROKEN.items():
        data = bytearray(HARD)
        edit(data)
        got = props(data)
        others = [p for p in bh.PROPERTIES if p != prop and not got[p]]
        path = os.path.join(tmp, f'{prop}.elf')
        open(path, 'wb').write(data)
        ok = not got[prop] and not others and run([path]) == 1
        print(f"{'rejected' if ok else 'MISSED  '}: {name}")
        if not ok:
            failed.append(name)

    notelf = os.path.join(tmp, 'script.sh')
    open(notelf, 'w').write('#!/bin/sh\n')
    if run([notelf]) != 1:
        failed.append('a file that is not ELF')
    print(f"{'rejected' if 'a file that is not ELF' not in failed else 'MISSED  '}: a file that is not ELF")

    # Waivers: a live one lets the bare binary pass, an expired one or one for another
    # project does not.
    for name, project, expires, want in (('a live waiver', 'platform/tracker', '2099-01-01', 0),
                                         ('an expired waiver', 'platform/tracker', '2020-01-01', 1),
                                         ("another project's waiver", 'platform/portal', '2099-01-01', 1)):
        root = os.path.join(tmp, name.replace(' ', '-').replace("'", ''))
        for sub in ('coding-standard', 'hardening'):
            os.makedirs(os.path.join(root, 'infra', 'policy', sub))
        shutil.copy(os.path.join(ROOT, 'infra', 'policy', 'coding-standard', 'standard.yaml'), os.path.join(root, 'infra', 'policy', 'coding-standard'))
        open(os.path.join(root, 'infra', 'policy', 'hardening', 'waivers.yaml'), 'w').write(
            f'waivers:\n  - {{id: HW-900, kind: binary, project: {project}, subject: "*/bare.elf", '
            f'rules: [{", ".join(bh.PROPERTIES)}], expires: {expires}}}\n')
        got = run([bare.replace(os.sep, '/')], root=root, today=dt.date(2028, 3, 1).isoformat())
        print(f"{'held' if got == want else 'WRONG'}: {name}")
        if got != want:
            failed.append(name)

if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(BROKEN) + 1} broken binaries rejected, and waivers honored only while live and for their project')
