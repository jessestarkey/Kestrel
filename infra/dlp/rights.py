"""Choose the rights protection a release takes, and build the revocation call.
DA-1.6.2 and DA-1.6.3, under DMP Section 4 and infra/dlp/rights.yaml.

wrap_label() reads the record's own labels: a row 4 record whose releasability is REL TO
the receiving nation takes that nation's sensitivity label, and every other record, or
any format the binding does not accept, is refused rather than released unwrapped. The
nation's label must exist, which it does only once the nation has onboarded. revoke_call()
builds the AIPService command the Security Team runs, so the content ID and issuer are
never typed by hand.

Usage (from the repository root):
    python infra/dlp/rights.py wrap <labels.json> <file-name> <nation>
    python infra/dlp/rights.py revoke <content-id>
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'rights.yaml'), encoding='utf-8'))
sys.path.insert(0, HERE)
import decide as dlp  # noqa: E402


def label_name(nation):
    return REG['labels']['name_format'].format(nation=nation.upper())


def wrap_label(labels, file_name, nation, nations=None):
    """Return (label name, []) for a release, or (None, reasons) when it may not go."""
    reasons = []
    sc = REG['scope']
    if str(labels.get('kestrel-info-type')) not in sc['rows']:
        reasons.append('only released intelligence to partners, CCSD row 4, is wrapped for a partner')
    if not dlp.releasable_to(labels, nation):
        reasons.append(f"the record's releasability does not name {nation}")
    ext = os.path.splitext(file_name)[1].lower()
    if ext not in REG['binding']['formats']:
        reasons.append(f'{ext or "a file with no extension"} is not a format a partner can open wrapped and KESTREL can revoke')
    onboarded = REG['labels']['nations'] if nations is None else nations
    if nation and nation.upper() not in [n.upper() for n in onboarded]:
        reasons.append(f'{nation} has no label, since it has not onboarded under a memorandum of agreement')
    return (None, reasons) if reasons else (label_name(nation), [])


def revoke_call(content_id):
    """The AIPService command that revokes one tracked document."""
    if not re.fullmatch(r'[0-9a-fA-F-]{36}', content_id):
        raise ValueError('a content ID is the GUID Get-AipServiceDocumentLog returns')
    return f"Set-AipServiceDocumentRevoked -ContentId {content_id} -IssuerName '<issuer>'"


if __name__ == '__main__':
    if sys.argv[1:2] == ['wrap'] and len(sys.argv) == 5:
        name, reasons = wrap_label(json.load(open(sys.argv[2], encoding='utf-8')), sys.argv[3], sys.argv[4])
        if reasons:
            sys.exit('\n'.join(reasons))
        print(name)
    elif sys.argv[1:2] == ['revoke'] and len(sys.argv) == 3:
        print(revoke_call(sys.argv[2]))
    else:
        sys.exit(__doc__)
