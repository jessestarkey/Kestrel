"""Verify that each native binary a build produced carries the coding standard's hardening.
AP-2.2.3.

The check reads the ELF file itself rather than the build script, since vendored
subprojects, release paths, and toolchain upgrades drop flags without changing the script.
It knows six properties:
  pie              an executable is position independent (ET_DYN with DF_1_PIE)
  relro            full relocation read-only: a PT_GNU_RELRO segment and immediate binding
  nx               the PT_GNU_STACK segment is not executable
  stack-protector  the binary imports __stack_chk_fail
  fortify          it imports a fortified __*_chk function whenever it imports one that
                   _FORTIFY_SOURCE can replace
  cfi              the GNU property note marks IBT and SHSTK on x86_64, or BTI and PAC on AArch64
The profile for each language, in infra/policy/coding-standard/standard.yaml, names which
properties it requires. A shared library is not held to pie, which applies to executables.
A property a waiver in infra/policy/hardening/waivers.yaml grants for this project and path
is reported but does not fail.

Usage: binary_hardening.py --profile c|go|rust --project PATH [--root DIR] BINARY...
Exits 1 when any binary lacks a required property that no waiver covers.
"""
import argparse, datetime as dt, fnmatch, os, struct, sys
import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

PT_DYNAMIC, PT_INTERP, PT_NOTE = 2, 3, 4
PT_GNU_STACK, PT_GNU_RELRO, PT_GNU_PROPERTY = 0x6474E551, 0x6474E552, 0x6474E553
DT_NULL, DT_BIND_NOW, DT_FLAGS, DT_FLAGS_1 = 0, 24, 30, 0x6FFFFFFB
DF_BIND_NOW, DF_1_NOW, DF_1_PIE = 0x8, 0x1, 0x08000000
SHT_DYNSYM = 11
EM_X86_64, EM_AARCH64 = 62, 183
GNU_PROPERTY_X86_FEATURE_1_AND, X86_IBT, X86_SHSTK = 0xC0000002, 0x1, 0x2
GNU_PROPERTY_AARCH64_FEATURE_1_AND, AARCH64_BTI, AARCH64_PAC = 0xC0000000, 0x1, 0x2

# glibc functions _FORTIFY_SOURCE replaces with a checked __*_chk form when it can.
FORTIFIABLE = {
    'memcpy', 'memmove', 'mempcpy', 'memset', 'stpcpy', 'stpncpy', 'strcpy', 'strncpy', 'strcat',
    'strncat', 'sprintf', 'snprintf', 'vsprintf', 'vsnprintf', 'printf', 'fprintf', 'vprintf',
    'vfprintf', 'dprintf', 'vdprintf', 'asprintf', 'vasprintf', 'gets', 'fgets', 'fgets_unlocked',
    'fread', 'fread_unlocked', 'read', 'pread', 'pread64', 'recv', 'recvfrom', 'readlink', 'readlinkat',
    'getcwd', 'getwd', 'realpath', 'confstr', 'getgroups', 'ttyname_r', 'getlogin_r', 'gethostname',
    'getdomainname', 'wcscpy', 'wcsncpy', 'wcscat', 'wcsncat', 'wmemcpy', 'wmemmove', 'wmemset',
    'swprintf', 'vswprintf', 'fwprintf', 'wprintf', 'poll', 'ppoll', 'syslog', 'vsyslog',
}
PROPERTIES = ('pie', 'relro', 'nx', 'stack-protector', 'fortify', 'cfi')


class Elf:
    """The parts of a 64-bit little-endian ELF file the hardening properties depend on."""

    def __init__(self, data):
        if data[:4] != b'\x7fELF':
            raise ValueError('not an ELF file')
        if data[4] != 2 or data[5] != 1:
            raise ValueError('only 64-bit little-endian ELF is supported')
        self.data = data
        (self.type, self.machine, _, _, phoff, shoff, _, _, phentsize, phnum, shentsize, shnum,
         _) = struct.unpack_from('<HHIQQQIHHHHHH', data, 16)
        self.segments = [struct.unpack_from('<IIQQQQQQ', data, phoff + i * phentsize) for i in range(phnum)]
        self.sections = [struct.unpack_from('<IIQQQQIIQQ', data, shoff + i * shentsize) for i in range(shnum)] if shoff else []

    def segment(self, kind):
        return [s for s in self.segments if s[0] == kind]

    def dynamic(self):
        """Each (tag, value) in the dynamic segment, up to DT_NULL."""
        out = []
        for _, _, off, _, _, size, _, _ in self.segment(PT_DYNAMIC):
            for i in range(0, size, 16):
                tag, val = struct.unpack_from('<qQ', self.data, off + i)
                if tag == DT_NULL:
                    break
                out.append((tag, val))
        return out

    def imports(self):
        """Names of undefined dynamic symbols, the functions the binary calls from libraries."""
        names = set()
        for name, kind, _, _, off, size, link, _, _, entsize in self.sections:
            if kind != SHT_DYNSYM or not entsize:
                continue
            stroff = self.sections[link][4]
            for i in range(entsize, size, entsize):  # entry 0 is the null symbol
                st_name, _, _, st_shndx, _, _ = struct.unpack_from('<IBBHQQ', self.data, off + i)
                if st_shndx == 0 and st_name:
                    end = self.data.index(b'\0', stroff + st_name)
                    names.add(self.data[stroff + st_name:end].decode('ascii', 'replace').split('@')[0])
        return names

    def feature_bits(self, prop_type):
        """The value of one GNU property, from the property segment or a note segment."""
        segs = self.segment(PT_GNU_PROPERTY) or self.segment(PT_NOTE)
        for _, _, off, _, _, size, _, _ in segs:
            pos, end = off, off + size
            while pos + 12 <= end:
                namesz, descsz, ntype = struct.unpack_from('<III', self.data, pos)
                name_end = pos + 12 + ((namesz + 3) & ~3)
                desc_end = name_end + ((descsz + 7) & ~7)
                if ntype == 5 and self.data[pos + 12:pos + 12 + namesz] == b'GNU\0':
                    p = name_end
                    while p + 8 <= name_end + descsz:
                        ptype, datasz = struct.unpack_from('<II', self.data, p)
                        if ptype == prop_type and datasz >= 4:
                            return struct.unpack_from('<I', self.data, p + 8)[0]
                        p += 8 + ((datasz + 7) & ~7)
                pos = desc_end
        return 0


def properties(elf):
    """Which hardening properties the binary carries, as a dict of name to True or False."""
    dyn = dict(elf.dynamic())
    flags, flags1 = dyn.get(DT_FLAGS, 0), dyn.get(DT_FLAGS_1, 0)
    executable = bool(elf.segment(PT_INTERP)) or elf.type == 2 or bool(flags1 & DF_1_PIE)
    imports = elf.imports()
    stack = elf.segment(PT_GNU_STACK)
    if elf.machine == EM_X86_64:
        cfi = elf.feature_bits(GNU_PROPERTY_X86_FEATURE_1_AND) & (X86_IBT | X86_SHSTK) == (X86_IBT | X86_SHSTK)
    elif elf.machine == EM_AARCH64:
        cfi = elf.feature_bits(GNU_PROPERTY_AARCH64_FEATURE_1_AND) & (AARCH64_BTI | AARCH64_PAC) == (AARCH64_BTI | AARCH64_PAC)
    else:
        cfi = False
    fortified = any(n.startswith('__') and n.endswith('_chk') and n != '__stack_chk_fail' for n in imports)
    return {
        'executable': executable,
        'pie': elf.type == 3 and bool(flags1 & DF_1_PIE) if executable else True,
        'relro': bool(elf.segment(PT_GNU_RELRO)) and (DT_BIND_NOW in dyn or bool(flags & DF_BIND_NOW) or bool(flags1 & DF_1_NOW)),
        'nx': bool(stack) and not stack[0][1] & 0x1,
        'stack-protector': '__stack_chk_fail' in imports,
        'fortify': fortified or not (imports & FORTIFIABLE),
        'cfi': cfi,
    }


def waived(waivers, project, path, prop, today):
    for w in waivers:
        if (w.get('kind') == 'binary' and w.get('project') == project and fnmatch.fnmatch(path, w.get('subject', ''))
                and prop in w.get('rules', []) and isinstance(w.get('expires'), dt.date) and w['expires'] >= today):
            return w['id']
    return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--profile', required=True)
    ap.add_argument('--project', required=True)
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--today', type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument('binaries', nargs='+')
    a = ap.parse_args(argv)
    std = yaml.safe_load(open(os.path.join(a.root, 'infra', 'policy', 'coding-standard', 'standard.yaml'), encoding='utf-8'))
    profiles = std['build_hardening']['profiles']
    if a.profile not in profiles:
        sys.exit(f'unknown profile {a.profile}, expected one of {sorted(profiles)}')
    required = profiles[a.profile]['required']
    waivers = yaml.safe_load(open(os.path.join(a.root, 'infra', 'policy', 'hardening', 'waivers.yaml'), encoding='utf-8')).get('waivers') or []
    failed = 0
    for path in a.binaries:
        try:
            props = properties(Elf(open(path, 'rb').read()))
        except (ValueError, struct.error, IndexError) as e:
            print(f'FAIL {path}: {e}')
            failed += 1
            continue
        rel = path.replace(os.sep, '/')
        missing = [p for p in required if not props[p]]
        blocking = []
        for p in missing:
            w = waived(waivers, a.project, rel, p, a.today)
            print(f'  {rel}: lacks {p}' + (f', waived under {w}' if w else ''))
            if not w:
                blocking.append(p)
        print(f"{'FAIL' if blocking else 'ok  '} {rel}: {', '.join(p for p in required if props[p]) or 'none'} present")
        failed += bool(blocking)
    if failed:
        print(f'{failed} binaries lack required hardening. Fix the build flags, or record a waiver under ASP Section 3.')
        return 1
    print(f'{len(a.binaries)} binaries carry the {a.profile} profile: {", ".join(required)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
