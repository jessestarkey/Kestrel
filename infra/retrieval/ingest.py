"""The report index's ingest job: chunk each report, copy its labels onto every chunk, and
screen each chunk before anything reaches the index. AI-8.4.2 and AI-8.4.3, under AISP
Section 10 and infra/retrieval/corpora.yaml.

prepare() takes one report's extracted text and its object labels, and returns either the
chunks to index or the reasons the whole report is held in quarantine. The screen runs on
the text the chunker produced, so content hidden by styling in the source is screened
as the model would see it. A report whose labels are incomplete, whose source is not an
admitted corpus source, or whose text trips the screen is never partly indexed.

Use: from ingest import Ingest
     result = Ingest().prepare(report_id, text, labels, others)
"""
import hashlib, os, re

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INVISIBLE = re.compile('[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff\U000e0000-\U000e007f]')
ENCODED = '(?:[A-Za-z0-9+/]{%d,}={0,2})|(?:\\b[0-9a-fA-F]{%d,}\\b)'


def load_corpora(root=ROOT):
    return yaml.safe_load(open(os.path.join(root, 'infra', 'retrieval', 'corpora.yaml'), encoding='utf-8'))


def load_schema(root=ROOT):
    import json
    d = json.load(open(os.path.join(root, 'infra', 'policy', 'abac', 'schema', 'data.json'), encoding='utf-8'))
    return d.get('schema', d)


def shingles(text, n=5):
    words = re.findall(r'[a-z0-9]+', text.lower())
    return {' '.join(words[i:i + n]) for i in range(max(len(words) - n + 1, 1))}


def similarity(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def chunks(text, size):
    """Paragraph-bounded chunks of at most size characters, splitting a longer paragraph."""
    out, cur = [], ''
    for para in [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]:
        while len(para) > size:
            if cur:
                out.append(cur)
                cur = ''
            out.append(para[:size])
            para = para[size:]
        if cur and len(cur) + len(para) + 2 > size:
            out.append(cur)
            cur = ''
        cur = f'{cur}\n\n{para}' if cur else para
    if cur:
        out.append(cur)
    return out


class Ingest:
    def __init__(self, corpora=None, schema=None, corpus='mission-reports'):
        c = corpora or load_corpora()
        self.corpus = next(x for x in c['corpora'] if x['id'] == corpus)
        self.labels, self.screen_rules = c['labels'], c['screen']
        self.schema = schema or load_schema()
        self.trust = {s['source']: s['trust'] for s in self.corpus['sources']}
        s = self.screen_rules
        self.patterns = [('embedded instruction text', re.compile(p)) for p in s['instruction_patterns']]
        self.patterns += [('an implausible authority claim', re.compile(p)) for p in s['authority_patterns']]
        self.encoded = re.compile(ENCODED % (s['encoded_run_chars'], s['encoded_run_chars']))

    def label_problems(self, labels):
        problems = [f'the report has no {k} label' for k in self.schema['required_labels'] if not labels.get(k)]
        source = labels.get('kestrel-source')
        if source not in self.trust:
            problems.append(f'{source} is not a source the {self.corpus["id"]} corpus admits')
        return problems

    def screen(self, text, report_id, others):
        """The reasons one chunk is held out, checked against chunks of other reports."""
        reasons = [why for why, p in self.patterns if p.search(text)]
        if INVISIBLE.search(text):
            reasons.append('invisible characters')
        if self.encoded.search(text):
            reasons.append('an encoded run')
        words = re.findall(r'[a-z0-9]+', text.lower())
        if len(words) >= 20 and max((words.count(w) for w in set(words) if len(w) > 3), default=0) / len(words) > self.screen_rules['max_term_share']:
            reasons.append('a term repeated to dominate retrieval')
        mine = shingles(text)
        near = {r for r, s in others if r != report_id and similarity(mine, s) >= self.screen_rules['near_duplicate_similarity']}
        if len(near) + 1 >= self.screen_rules['near_duplicate_reports']:
            reasons.append(f'a near duplicate of chunks in {len(near)} other reports')
        return sorted(set(reasons))

    def prepare(self, report_id, text, labels, others=()):
        """{'admit': chunks} or {'quarantine': reasons}. others holds (report_id, shingles)
        pairs for chunks already in the index, so near duplicates across reports show."""
        problems = self.label_problems(labels)
        if problems:
            return {'quarantine': problems}
        fields, out, reasons = self.labels['fields'], [], []
        dissemination = labels['kestrel-dissemination']
        control = 'REL TO' if dissemination.startswith('REL TO ') else dissemination
        rel_to = [n.strip() for n in dissemination[len('REL TO '):].split(',')] if control == 'REL TO' else []
        for i, piece in enumerate(chunks(text, self.screen_rules['chunk_chars'])):
            reasons += [f'chunk {i}: {r}' for r in self.screen(piece, report_id, others)]
            doc = {'id': f'{report_id}-{i}', 'report_id': report_id, 'chunk': i, 'content': piece,
                   'content_sha256': hashlib.sha256(piece.encode('utf-8')).hexdigest(), 'screen': 'admitted',
                   'trust': self.trust[labels['kestrel-source']], 'control': control, 'rel_to': rel_to}
            for key in self.labels['copied']:
                doc[fields[key]] = labels.get(key, 'unverified' if key == 'kestrel-provenance' else '')
            out.append(doc)
        if reasons:
            return {'quarantine': reasons}
        return {'admit': out}


def record_quarantine(log, report_id, reasons, trace_id):
    """The security event the detection reads, with no report text in it."""
    log.security('input-rejected', 'denied', user='id-mt1-report-index-ingest', src='report-index-ingest',
                 trace_id=trace_id, object=report_id, reason='quarantined: ' + '; '.join(reasons)[:500])
