"""Refuse a web release that loads client code from another origin without a pinned digest. AP-2.9.2.

The client-code job runs this on a web application's built assets before the image is
built. It reads every HTML, JavaScript, and CSS file and finds each script, stylesheet,
font, module import, or CSS import whose URL names another origin. Each one fails the
build unless both of these hold:
  (1) its tag carries a subresource integrity digest, sha384 or sha512, and crossorigin
  (2) the content security policy the edge sets lets the browser load from that origin
KESTREL's own web applications serve all their client code themselves, so the edge's
policy names no other origin and any external reference fails. The rule still checks
the digest, so a later allowance in the policy cannot admit an unpinned script.

Run in a job: python3 client_code_gate.py <built assets dir> [--allow <origin>]... [--report client-code.json]
"""
import json, os, re, sys

TAG = re.compile(r'<(script|link)\b([^>]*)>', re.I)
ATTR = re.compile(r'([\w-]+)\s*=\s*("([^"]*)"|\'([^\']*)\')')
JS_IMPORT = re.compile(r'''(?:\bimport\s*\(\s*|\bimport\s+[^'"]*?from\s*|\bimport\s*)['"]((?:https?:)?//[^'"]+)['"]''')
CSS_URL = re.compile(r'''@import\s+(?:url\()?['"]?((?:https?:)?//[^'")\s]+)|url\(\s*['"]?((?:https?:)?//[^'")\s]+\.(?:woff2?|ttf|otf|css))''', re.I)
SRI = re.compile(r'^(sha384|sha512)-[A-Za-z0-9+/]+=*$')


def external(url):
    return url.startswith(('http://', 'https://', '//'))


def origin(url):
    m = re.match(r'(?:https?:)?//([^/?#]+)', url)
    return m.group(1).lower() if m else ''


def findings(name, text, allowed):
    out = []
    if name.endswith(('.html', '.htm')):
        for tag, attrs in TAG.findall(text):
            a = {m[0].lower(): (m[2] or m[3]) for m in ATTR.findall(attrs)}
            url = a.get('src') if tag.lower() == 'script' else a.get('href')
            if tag.lower() == 'link' and not set(a.get('rel', '').lower().split()) & {'stylesheet', 'modulepreload', 'preload', 'icon'}:
                continue
            if not url or not external(url):
                continue
            problems = []
            if not SRI.match(a.get('integrity', '').split()[0] if a.get('integrity') else ''):
                problems.append('no sha384 or sha512 integrity digest')
            if 'crossorigin' not in a:
                problems.append('no crossorigin attribute, so the browser cannot check the digest')
            if origin(url) not in allowed:
                problems.append("an origin the edge's content security policy does not allow")
            if problems:
                out.append({'file': name, 'url': url, 'problems': problems})
    if name.endswith(('.js', '.mjs', '.html', '.htm')):
        for url in JS_IMPORT.findall(text):
            out.append({'file': name, 'url': url, 'problems': ['a module import from another origin, which no digest can pin']})
    if name.endswith(('.css', '.html', '.htm')):
        for m in CSS_URL.findall(text):
            url = m[0] or m[1]
            if origin(url) not in allowed:
                out.append({'file': name, 'url': url, 'problems': ["a stylesheet or font from an origin the edge's policy does not allow"]})
    return out


def scan(root, allowed=()):
    allowed = {a.lower() for a in allowed}
    out = []
    for d, _, files in os.walk(root):
        for f in sorted(files):
            if f.endswith(('.html', '.htm', '.js', '.mjs', '.css')):
                path = os.path.join(d, f)
                out += findings(os.path.relpath(path, root).replace(os.sep, '/'), open(path, encoding='utf-8', errors='replace').read(), allowed)
    return out


def main():
    args = sys.argv[1:]
    root, allowed, report = args[0], [], 'client-code.json'
    for i, a in enumerate(args):
        if a == '--allow':
            allowed.append(args[i + 1])
        if a == '--report':
            report = args[i + 1]
    found = scan(root, allowed)
    json.dump(found, open(report, 'w', encoding='utf-8'), indent=2)
    for f in found:
        print(f"REFUSED {f['file']}: {f['url']}: {'; '.join(f['problems'])}")
    print(f'{len(found)} external client code references refused' if found else 'every script, stylesheet, and font is served from the application itself')
    sys.exit(1 if found else 0)


if __name__ == '__main__':
    main()
