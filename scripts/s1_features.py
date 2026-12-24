"""Per-paragraph features: pronoun/address counts (inside vs outside quotes), affect & chain lexicon hits."""
import sys, csv, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

PRON = {
 'ami': {'আমি','আমার','আমাকে','আমায়','আমারও','আমিও','আমিই','আমারই','আমাকেও'},
 'amra': {'আমরা','আমাদের','আমাদেরকে','আমরাও','আমরাই','আমাদেরও','আমাদেরই'},
 'tumi': {'তুমি','তোমার','তোমাকে','তোমায়','তুমিও','তোমারও','তোমাকেও','তুমিই','তোমারই'},
 'tomra': {'তোমরা','তোমাদের','তোমাদেরকে','তোমরাও'},
 'apni': {'আপনি','আপনার','আপনাকে','আপনারা','আপনাদের','আপনিও','আপনারও','আপনাকেও'},
 'tui': {'তুই','তোর','তোকে','তোরা','তোদের','তুইও','তোরও'},
 'se3': {'সে','তার','তাকে','তারা','তাদের','তিনি','তাঁর','তাঁকে','তাঁরা','তাঁদের','ও','ওর','ওকে','ওরা'},
}
READER_VOC = re.compile(r'(শ্রদ্ধেয় পাঠক|প্রিয় পাঠক|পাঠক[!,]|পাঠক,|পাঠক!)')
rows = []
for i, ptxt in enumerate(PARAS, 1):
    out_txt, in_txt = split_quotes(ptxt)
    r = {'para': i, 'section': section_of(i), 'act': act_of(i), 'level': SECTIONS[section_of(i)][3],
         'chars': len(ptxt), 'quote_share': round(len(in_txt) / max(1, len(ptxt)), 3)}
    to, ti = tokens(out_txt), tokens(in_txt)
    for k, forms in PRON.items():
        r[k + '_out'] = sum(t in forms for t in to)
        r[k + '_in'] = sum(t in forms for t in ti)
    r['reader_vocative'] = len(READER_VOC.findall(ptxt))
    r['paren_1st2nd'] = sum(1 for m in re.finditer(r'\(([^()]{3,400})\)', ptxt)
                            if any(t in PRON['ami'] | PRON['tumi'] | PRON['apni'] for t in tokens(m.group(1))))
    hits, toks = lex_hits(ptxt)
    r['tokens'] = len(toks)
    r.update({'lx_' + k: v for k, v in hits.items()})
    # joint helplessness: helplessness cue and a collective marker in the same sentence
    jh = 0
    for s in sentences(ptxt):
        h, st = lex_hits(s)
        if h['helplessness'] and any(t in COLLECTIVE for t in st):
            jh += 1
    r['lx_joint_helpless'] = jh
    rows.append(r)
os.makedirs('../out/data', exist_ok=True)
with open('../out/data/paragraph_features.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows), 'rows')
tot = {k: sum(r[k] for r in rows) for k in rows[0] if k.startswith(('lx_', 'ami', 'amra', 'tumi', 'tomra', 'apni', 'tui', 'reader', 'paren'))}
print(tot)
