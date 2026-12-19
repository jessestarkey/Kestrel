"""Prove client_code_gate.py refuses externally hosted client code that is not pinned and allowed.

Run from the repository root: python infra/pipeline/scripts/test_client_code_gate.py
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import client_code_gate as G  # noqa: E402

PIN = 'sha384-oqVuAfXRKap7fdgcCY5uykM6+R9GqQ8K/uxy9rx7HNQlGYl1kPzQho1wx4JwY8wC'
CDN = 'cdn.example.com'


def refused(name, text, allowed=()):
    return bool(G.findings(name, text, set(allowed)))


CASES = [
    ('a script the application serves itself passes', refused('index.html', '<script src="/assets/app.js"></script>'), False),
    ('a relative stylesheet passes', refused('index.html', '<link rel="stylesheet" href="assets/app.css">'), False),
    ('an external script with no digest is refused', refused('index.html', f'<script src="https://{CDN}/lib.js"></script>'), True),
    ('a pinned script from an origin the policy refuses is refused', refused('index.html', f'<script src="https://{CDN}/lib.js" integrity="{PIN}" crossorigin="anonymous"></script>'), True),
    ('a pinned script the policy allows passes', refused('index.html', f'<script src="https://{CDN}/lib.js" integrity="{PIN}" crossorigin="anonymous"></script>', [CDN]), False),
    ('an allowed script with no digest is refused', refused('index.html', f'<script src="https://{CDN}/lib.js"></script>', [CDN]), True),
    ('a sha256 digest is refused', refused('index.html', f'<script src="https://{CDN}/lib.js" integrity="sha256-abc=" crossorigin="anonymous"></script>', [CDN]), True),
    ('a digest without crossorigin is refused', refused('index.html', f'<script src="https://{CDN}/lib.js" integrity="{PIN}"></script>', [CDN]), True),
    ('a protocol-relative stylesheet is refused', refused('index.html', f'<link rel="stylesheet" href="//{CDN}/x.css">'), True),
    ('a canonical link is not client code', refused('index.html', f'<link rel="canonical" href="https://{CDN}/page">'), False),
    ('a dynamic import from another origin is refused', refused('app.js', f'const m = await import("https://{CDN}/mod.js")'), True),
    ('a static import from another origin is refused', refused('app.mjs', f'import x from "https://{CDN}/mod.js"'), True),
    ('a local import passes', refused('app.js', 'import x from "./mod.js"'), False),
    ('a web font from another origin is refused', refused('app.css', f'@font-face {{ src: url("https://{CDN}/f.woff2") }}'), True),
    ('a CSS import from another origin is refused', refused('app.css', f'@import url("https://{CDN}/theme.css");'), True),
]
failed = [n for n, got, want in CASES if got != want]
for n, got, want in CASES:
    print(f"{'ok' if got == want else 'FAIL'}: {n}")
if failed:
    sys.exit(f'{len(failed)} cases failed')
print(f'{len(CASES)} cases passed')
