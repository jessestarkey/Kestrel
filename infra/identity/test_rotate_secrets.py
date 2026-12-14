"""Tests the secret rotator's timing and role choice, which need no vault or database.

Run from the repository root: python infra/identity/test_rotate_secrets.py
"""
import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rotate_secrets as r  # noqa: E402

now = datetime(2028, 2, 1, 3, 30, tzinfo=timezone.utc)
cases = [
    ('a credential with no expiry is due', r.due(None, now, 7), True),
    ('six days left is due', r.due(now + timedelta(days=6), now, 7), True),
    ('an expired credential is due', r.due(now - timedelta(days=1), now, 7), True),
    ('eight days left is not due', r.due(now + timedelta(days=8), now, 7), False),
    ('a pair alternates from its first role', r.other(['dtrack_a', 'dtrack_b'], 'dtrack_a'), 'dtrack_b'),
    ('a pair alternates back', r.other(['dtrack_a', 'dtrack_b'], 'dtrack_b'), 'dtrack_a'),
    ('an unknown role starts the pair over', r.other(['dtrack_a', 'dtrack_b'], 'dtrack'), 'dtrack_a'),
]
bad = [name for name, got, want in cases if got != want]
for name, got, want in cases:
    print(f"{'ok' if got == want else 'FAILED'}: {name}")
if bad:
    sys.exit(f'{len(bad)} rotator cases failed')
print(f'{len(cases)} rotator cases pass')
