"""Analysis 4: sorrow, decay, helplessness, compassion — trajectories and individual vs collective helplessness."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd, numpy as np
from common import *
from plotkit import *
F = pd.read_csv('../out/data/paragraph_features.csv')
K = ['relation', 'compassion', 'sorrow', 'decay', 'helplessness', 'duty', 'action']
sec = F.groupby('section', sort=False).agg(tokens=('tokens', 'sum'), **{k: ('lx_' + k, 'sum') for k in K}, joint_helpless=('lx_joint_helpless', 'sum')).reset_index()
for k in K + ['joint_helpless']: sec[k + '_per1k'] = (1000 * sec[k] / sec.tokens).round(2)
sec['level'] = [s[3] for s in SECTIONS]; sec['section'] = [s[2] for s in SECTIONS]
sec.to_csv('../out/data/A4_affect_by_section.csv', index=False)
print(sec[['section', 'tokens'] + [k + '_per1k' for k in K + ['joint_helpless']]].to_string())
# helplessness: individual vs collective, by sentence
rows = []
for i, p in enumerate(PARAS, 1):
    for s in sentences(p):
        h, toks = lex_hits(s)
        if h['helplessness']:
            coll = any(t in COLLECTIVE for t in toks)
            sing = any(t in ('আমি', 'আমার', 'আমাকে', 'আমায়') for t in toks)
            rv = any(in_domain(t, RIVER) for t in toks)
            rows.append(dict(para=i, act=act_of(i), section=SECTIONS[section_of(i)][2], collective=coll, first_singular=sing, river_in_sentence=rv, sentence=s[:200]))
Hs = pd.DataFrame(rows); Hs.to_csv('../out/data/A4_helplessness_sentences.csv', index=False)
t = Hs.groupby('act').agg(n=('para', 'size'), collective=('collective', 'mean'), first_singular=('first_singular', 'mean'), with_river=('river_in_sentence', 'mean')).round(2)
t.to_csv('../out/data/A4_helplessness_individual_vs_collective_by_act.csv'); print(t)
# figure: rolling rates
import matplotlib.pyplot as plt
w = 61; x = F.para
fig, axs = plt.subplots(2, 1, figsize=(13, 8), sharex=True)
COL = dict(relation='#2f6690', compassion='#d1495b', sorrow='#7a5195', decay='#555555', helplessness='#edae49', duty='#66a182', action='#1b998b')
for ax, ks in zip(axs, [['relation', 'compassion', 'sorrow', 'helplessness'], ['decay', 'duty', 'action']]):
    for i, k in enumerate(ks):
        r = 1000 * F['lx_' + k].rolling(w, center=True, min_periods=15).sum() / F.tokens.rolling(w, center=True, min_periods=15).sum()
        st = line_style(i, COL[k]); st.setdefault('lw', 1.8); ax.plot(x, r, label=k, **st)
    ax.legend(ncol=4, frameon=False, fontsize=9); ax.set_ylabel('hits per 1000 tokens (61-para window)')
    level_band(ax)
axs[1].set_xlabel('paragraph'); axs[0].set_title('Affect and stance vocabulary across the novel (lexicon-based, heuristic)')
level_legend(axs[1]); fig.tight_layout(); fig.savefig(figpath('F4_affect_trajectories'), dpi=160)
