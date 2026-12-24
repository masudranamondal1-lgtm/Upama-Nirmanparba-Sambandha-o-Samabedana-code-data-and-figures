"""Analysis 3 & 5: simile/metaphor markers, explicit identity statements, and river<->human cross-domain mapping with direction."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd, numpy as np
from common import *
from plotkit import *
def dom(toks, d): return sum(in_domain(t, d) for t in toks)
MARK = {'মতো': r'মতো?(?:ই|ন)?', 'যেন': r'যেন', 'যেমন': r'যেমন', 'সমান': r'সমান', 'তুল্য': r'তুল্য', 'ইক্যুয়াল টু': r'ই(?:ক্যু|কু)য়াল টু', 'উপমা': r'উপমা\w*'}
TOK_MATO = re.compile(r'(\S+)\s+(মতো|মতোই|মতন|মত)(?=[\s,।?!—\'’]|$)')
IDENT = re.compile(r'(আমরা সকলেই (?:তো )?নদী|নদী (?:আমার|আমাদের) মা|নদীও মানুষ|নদী (?:মানে|ইকুয়াল টু|ইক্যুয়াল টু)|(?:নারী|মানুষ|জীবন)\s?(?:ইকুয়াল টু|ইক্যুয়াল টু|মানে)\s?\S*নদী|নদীর (?:মতো|মত)ই? (?:মানুষ|জীবন|জীবনযাপন))')
rows = []; srows = []; idrows = []
for i, p in enumerate(PARAS, 1):
    for s in sentences(p):
        toks = tokens(s)
        hits = {k: len(re.findall(r'(?:^|(?<=[\s\'‘(—]))' + v + r'(?=[\s,।?!—\'’)]|$)', s)) for k, v in MARK.items()}
        r = dom(toks, RIVER) > 0; h = dom(toks, HUMAN) > 0
        for m in TOK_MATO.finditer(s):
            src = m.group(1).strip('\'‘’"(')
            stoks = tokens(src)
            sd = 'river' if stoks and dom(stoks, RIVER) else ('human' if stoks and dom(stoks, HUMAN) else 'other')
            # target domain: the rest of the sentence minus the source word
            rest = tokens(s.replace(m.group(0), ' '))
            td = ('river' if dom(rest, RIVER) else '') + ('human' if dom(rest, HUMAN) else '')
            srows.append(dict(para=i, section=SECTIONS[section_of(i)][2], source_word=src, source_domain=sd, other_domains=td or 'none', sentence=s.strip()[:220]))
        for m in IDENT.finditer(s): idrows.append(dict(para=i, section=SECTIONS[section_of(i)][2], phrase=m.group(0), sentence=s.strip()[:220]))
        rows.append(dict(para=i, river=r, human=h, both=r and h, **{'m_' + k: v for k, v in hits.items()}))
D = pd.DataFrame(rows); S = pd.DataFrame(srows); I = pd.DataFrame(idrows)
S.to_csv('../out/data/A3_simile_mato_instances.csv', index=False); I.to_csv('../out/data/A3_identity_statements.csv', index=False)
print('sentences', len(D), 'river', D.river.sum(), 'human', D.human.sum(), 'both', D.both.sum())
print('markers', D.filter(like='m_').sum().to_dict())
print(S.source_domain.value_counts().to_dict())
X = S[S.source_domain != 'other']
print(pd.crosstab(X.source_domain, X.other_domains))
print(I.to_string())
# per section cross-domain density
P = D.groupby('para').agg(sent=('both', 'size'), both=('both', 'sum'), river=('river', 'sum'), human=('human', 'sum'), sim=('m_মতো', 'sum')).reset_index()
P['level'] = [SECTIONS[section_of(i)][3] for i in P.para]; P['section'] = [SECTIONS[section_of(i)][2] for i in P.para]
sec = P.groupby('section', sort=False).agg(sent=('sent', 'sum'), river=('river', 'sum'), human=('human', 'sum'), both=('both', 'sum'), mato=('sim', 'sum')).reset_index()
sec['both_per_100_sent'] = (100 * sec.both / sec.sent).round(1); sec['river_per_100'] = (100 * sec.river / sec.sent).round(1)
# expected co-occurrence if independent
sec['expected_both'] = (sec.river * sec.human / sec.sent).round(1); sec['lift'] = (sec.both / sec.expected_both).round(2)
sec.to_csv('../out/data/A5_crossdomain_by_section.csv', index=False); print(sec.to_string())
P.to_csv('../out/data/A5_crossdomain_by_paragraph.csv', index=False)
tot = D.both.sum() / (D.river.sum() * D.human.sum() / len(D)); print('overall lift', round(tot, 2))
