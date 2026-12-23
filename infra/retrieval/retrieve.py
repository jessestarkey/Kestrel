"""The report index's retrieval service: filter by the analyst's entitlements before the
query runs, check each result with the decision service, and mark every passage as data
in the prompt. AI-8.4.1 and AI-8.4.3, under AISP Section 2 and infra/retrieval/corpora.yaml.

prefilter() builds the OData filter from the subject's attributes, mirroring the data
access policy's rules, so the search service never returns a chunk the analyst could not
read. The decision service still decides each result through pep.decide, since the
filter is a copy of the policy and the policy is the authority. A chunk the policy denies
after the filter admitted it is dropped and logged, since it means the two have drifted.
A chunk whose content no longer matches the digest written at ingest is dropped too.

Use: from retrieve import Retriever
     passages = Retriever(search, decide, log).passages(subject, query, trace_id)
"""
import hashlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from ingest import load_corpora  # noqa: E402

NATION = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ')


def quoted(value):
    return "'" + str(value).replace("'", "''") + "'"


def prefilter(subject):
    """The OData filter for one subject, or None when the subject may read nothing."""
    if subject.get('eligibility') != 'eligible':
        return None
    parts = ["screen eq 'admitted'"]
    rights = [v for v in subject.get('vendor_rights') or [] if '|' not in v]
    parts.append("(vendor eq 'none'" + (f" or search.in(vendor, {quoted('|'.join(rights))}, '|')" if rights else '') + ')')
    controls = []
    if subject.get('citizenship') == 'USA':
        controls += ["control eq 'NOFORN'", "control eq 'REL TO'"]
    else:
        nation = str(subject.get('partner_nation') or '')
        if len(nation) == 3 and set(nation) <= NATION:
            controls.append(f"(control eq 'REL TO' and rel_to/any(n: n eq {quoted(nation)}))")
    if subject.get('affiliation') in ('government', 'performer'):
        controls.append("control eq 'FEDCON'")
    if not controls:
        return None
    parts.append('(' + ' or '.join(controls) + ')')
    if subject.get('team') != 'Data Team':
        parts.append(f"(owner eq {quoted(subject.get('team', ''))} or search.in(info_type, '3,4', ','))")
    return ' and '.join(parts)


class Retriever:
    def __init__(self, search, decide, log, corpora=None, top=8):
        c = corpora or load_corpora()
        self.fields, self.markers, self.top = c['labels']['fields'], c['markers'], top
        self.search, self.decide, self.log = search, decide, log

    def labels(self, hit):
        out = {k: hit.get(f) for k, f in self.fields.items() if hit.get(f) not in (None, '')}
        return out

    def passages(self, subject, query, trace_id):
        """The prompt text of every passage the subject may read, each marked as data."""
        f = prefilter(subject)
        if f is None:
            return []
        kept = []
        for hit in self.search(query, f, self.top):
            content = hit.get('content') or ''
            user = subject.get('upn', 'anonymous')
            if hashlib.sha256(content.encode('utf-8')).hexdigest() != hit.get('content_sha256'):
                self.log.security('input-rejected', 'denied', user=user, src='report-retrieval', trace_id=trace_id,
                                  object=hit.get('id'), reason='the chunk no longer matches its ingest digest')
                continue
            d = self.decide(subject, self.labels(hit), 'read')
            if not d.get('allow'):
                self.log.security('authorization-denial', 'denied', user=user, src='report-retrieval', trace_id=trace_id,
                                  object=hit.get('id'), reason='filter drift: ' + '; '.join(d.get('reasons') or [])[:400])
                continue
            kept.append(self.wrap(hit, d.get('obligations') or []))
        return kept

    def wrap(self, hit, obligations):
        """One passage between the markers, with its citation, marking, and trust."""
        b, e = self.markers['begin'], self.markers['end']
        body = (hit.get('content') or '').replace(b, '[marker removed]').replace(e, '[marker removed]')
        notes = [f"report {hit.get('report_id')}", f"marking {hit.get('dissemination')}",
                 'source untrusted' if hit.get('trust') != 'trusted' else 'source trusted']
        if 'flag-unverified-provenance' in obligations:
            notes.append('provenance unverified')
        return f"{b} ({', '.join(notes)})\n{body}\n{e}"
