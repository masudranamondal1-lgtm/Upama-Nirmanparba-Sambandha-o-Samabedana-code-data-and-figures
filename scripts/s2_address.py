"""Analysis 2: 'তুমি' and shifts of address (pronoun & discourse)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd, numpy as np, re
from common import *
from plotkit import *
F = pd.read_csv('../out/data/paragraph_features.csv')
NAMED = re.compile(r'(মেধা|বৃষ্টি|দেব|গৌতম|সুজাতা|সুজন|কাকু|কাকিমা|সাবর্ণ|মা[!,]|বাবা|ঠাম্মা|নারানবাবু|সুনীলদা)')
F['tumi_any'] = F.tumi_out + F.tumi_in + F.tomra_out + F.tomra_in
F['addr_named'] = [bool(NAMED.search(p)) for p in PARAS]
# an address in narration (outside quotes) with no named addressee anywhere in the paragraph
F['unanchored_tumi'] = ((F.tumi_out + F.tomra_out > 0) & (~F.addr_named)).astype(int)
F['reader_address'] = ((F.apni_out > 0) | (F.reader_vocative > 0)).astype(int)
def dominant(r):
    c = {'আপনি(reader)': r.apni_out + 3 * r.reader_vocative, 'তুমি': r.tumi_out + r.tomra_out,
         'তুই': r.tui_out, 'আমি': r.ami_out, 'আমরা': r.amra_out}
    k = max(c, key=c.get)
    return k if c[k] > 0 else ''
F['dominant_person_narration'] = F.apply(dominant, axis=1)
# address shifts: change of addressee mode (তুমি/আপনি/তুই) between successive paragraphs that carry one
modes = []
for r in F.itertuples():
    m = ''
    if r.apni_out + r.reader_vocative > 0: m = 'apni'
    elif r.tumi_out + r.tomra_out > 0: m = 'tumi'
    elif r.tui_out > 0: m = 'tui'
    modes.append(m)
F['addr_mode'] = modes
last, shifts = '', []
for m in modes:
    s = 0
    if m:
        if last and m != last: s = 1
        last = m
    shifts.append(s)
F['addr_shift'] = shifts
F.to_csv('../out/data/paragraph_features.csv', index=False)
# per-section table (narration only, per 1000 tokens)
rows = []
for k, s in enumerate(SECTIONS):
    g = F[F.section == k]; T = g.tokens.sum()
    rows.append({'section': s[2], 'paras': f'{s[0]}-{s[1]}', 'level': s[3], 'tokens': T,
                 'আমি_narr': round(1000 * g.ami_out.sum() / T, 1), 'আমরা_all': round(1000 * (g.amra_out + g.amra_in).sum() / T, 1),
                 'তুমি_narr': round(1000 * (g.tumi_out + g.tomra_out).sum() / T, 1), 'তুমি_dialogue': round(1000 * (g.tumi_in + g.tomra_in).sum() / T, 1),
                 'আপনি_narr': round(1000 * g.apni_out.sum() / T, 1), 'reader_vocatives': int(g.reader_vocative.sum()),
                 'unanchored_তুমি_paras': int(g.unanchored_tumi.sum()), 'address_shifts': int(g.addr_shift.sum()),
                 'quote_share': round((g.quote_share * g.chars).sum() / g.chars.sum(), 2)})
T = pd.DataFrame(rows); T.to_csv('../out/data/A2_address_by_section.csv', index=False)
print(T.to_string())
acts = F.groupby('act').agg(ami=('ami_out', 'sum'), ami_in=('ami_in', 'sum'), amra=('amra_out', 'sum'), amra_in=('amra_in', 'sum'), tok=('tokens', 'sum'))
acts['amra_per_ami'] = ((acts.amra + acts.amra_in) / (acts.ami + acts.ami_in)).round(2)
acts = acts.reindex(['I', 'II', 'III', 'IV', 'V', 'VI']); acts.to_csv('../out/data/A2_we_vs_i_by_act.csv'); print(acts)
# figure: rolling rates
W = 41
fig, ax = plt.subplots(figsize=(11, 3.6))
def roll(col): return (F[col].rolling(W, center=True, min_periods=5).sum() / F.tokens.rolling(W, center=True, min_periods=5).sum() * 1000)
F['tumi_n'] = F.tumi_out + F.tomra_out; F['apni_n'] = F.apni_out + F.reader_vocative; F['amra_all'] = F.amra_out + F.amra_in
for i, (col, lab, c) in enumerate([('ami_out', 'আমি (I) in narration', '#333333'), ('tumi_n', 'tumi (you, intimate) in narration', '#d1495b'),
                    ('apni_n', 'apni / "pathak" (reader address)', '#7a5195'), ('amra_all', 'amra (we), all', '#2f6690')]):
    st = line_style(i, c); st.setdefault('lw', 1.4)
    ax.plot(F.para, roll(col), label=lab.replace('আমি', 'ami'), **st)
level_band(ax)
ax.set_xlim(1, N); ax.set_xlabel('paragraph (¶)'); ax.set_ylabel('per 1,000 tokens (41-¶ window)')
ax.set_title('Who speaks to whom: pronouns of address across Upama Nirmanparba')
if BW:
    h0 = ax.legend(handles=level_legend(ax), loc='upper left', bbox_to_anchor=(1.01, 1), fontsize=7, frameon=False, title='frame level (bottom band)', title_fontsize=7)
    ax.add_artist(h0); ax.legend(*ax.get_legend_handles_labels(), loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=4, frameon=False, fontsize=8)
else:
    h1 = ax.legend(loc='upper left', ncol=2, frameon=False, fontsize=8)
    ax.add_artist(h1); ax.legend(handles=level_legend(ax), loc='upper right', fontsize=7, frameon=False, title='frame level (bottom band)', title_fontsize=7)
os.makedirs('../out/figures', exist_ok=True)
fig.savefig(figpath('F2_address_pronouns'), bbox_extra_artists=([h0, ax.get_legend()] if BW else None)); print('fig ok')
