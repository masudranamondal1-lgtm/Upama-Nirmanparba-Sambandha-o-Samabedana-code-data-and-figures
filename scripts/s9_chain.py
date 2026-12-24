"""The four-stage chain as a testable model: R (relation) -> C (compassion/sorrow) -> H (shared helplessness) -> E (duty/action), plus feedback E -> R and the essay's reversal H -> R."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd, numpy as np
from common import *
rng = np.random.default_rng(42)
F = pd.read_csv('../out/data/paragraph_features.csv')
# shared helplessness at sentence level: helplessness word + (collective marker or river word or 2nd person) in the same sentence
Hj = np.zeros(N, int)
for i, p in enumerate(PARAS):
    for s in sentences(p):
        h, toks = lex_hits(s)
        if h['helplessness'] and (any(t in COLLECTIVE for t in toks) or any(in_domain(t, RIVER) for t in toks) or any(t in ('তুমি', 'তোমার', 'তোমাকে', 'আপনি', 'আপনার') for t in toks)):
            Hj[i] = 1
S = pd.DataFrame({'para': F.para,
    'R': (F.lx_relation > 0).astype(int),
    'C': ((F.lx_compassion + F.lx_sorrow) > 0).astype(int),
    'C_narrow': (F.lx_compassion > 0).astype(int),
    'H': (F.lx_helplessness > 0).astype(int),
    'H_shared': Hj,
    'E': ((F.lx_duty + F.lx_action) > 0).astype(int),
    'E_duty': (F.lx_duty > 0).astype(int)})
S.to_csv('../out/data/A9_stage_indicators.csv', index=False)
STG = ['R', 'C', 'H_shared', 'E']
base = S[STG + ['C_narrow', 'H', 'E_duty']].mean().round(3); print('base rates', base.to_dict())
# 1. centres of mass with bootstrap
com = []
for k in STG + ['C_narrow', 'H', 'E_duty']:
    pos = S.para[S[k] == 1].values
    boots = [rng.choice(pos, len(pos)).mean() for _ in range(2000)]
    com.append(dict(stage=k, paragraphs=len(pos), centre=round(pos.mean()), ci_low=round(np.percentile(boots, 2.5)), ci_high=round(np.percentile(boots, 97.5)), first=pos.min(), median=int(np.median(pos))))
COM = pd.DataFrame(com); COM.to_csv('../out/data/A9_centres_of_mass.csv', index=False); print(COM.to_string())
# 2. lagged directional lift with circular-shift null
def lagged(a, b, w):
    a = S[a].values; b = S[b].values
    fut = np.array([b[t + 1:t + 1 + w].max() if t + 1 < N else 0 for t in range(N)])
    pa = fut[a == 1].mean(); p0 = fut.mean()
    return pa / p0 if p0 else np.nan
def null(a, b, w, n=1000):
    orig = S[b].values.copy(); out = []
    for _ in range(n):
        S[b] = np.roll(orig, rng.integers(20, N - 20)); out.append(lagged(a, b, w))
    S[b] = orig; return np.array(out)
pairs = [('R', 'C'), ('C', 'H_shared'), ('H_shared', 'E'), ('R', 'E'), ('E', 'R'), ('H_shared', 'R'), ('C', 'R'), ('E', 'H_shared'), ('H_shared', 'C'), ('C', 'E'), ('E', 'C')]
rows = []
for w in (3, 10):
    for a, b in pairs:
        L = lagged(a, b, w); nl = null(a, b, w, 500)
        rows.append(dict(window=w, from_=a, to=b, lift=round(L, 2), null_mean=round(nl.mean(), 2), p_greater=round((nl >= L).mean(), 3)))
LAG = pd.DataFrame(rows); LAG.to_csv('../out/data/A9_lagged_lift.csv', index=False); print(LAG.to_string())
# same-paragraph co-occurrence lift
co = pd.DataFrame(index=STG, columns=STG, dtype=float)
for a in STG:
    for b in STG:
        co.loc[a, b] = round(((S[a] & S[b]).mean()) / (S[a].mean() * S[b].mean()), 2)
co.to_csv('../out/data/A9_same_paragraph_lift.csv'); print(co)
# 3. window-level dominant stage and transitions
W = 20; wins = []
Z = S[STG].copy()
for st in range(0, N, W):
    seg = Z.iloc[st:st + W].mean()
    z = (seg - Z.mean()) / Z.std()
    wins.append(dict(start=st + 1, end=min(st + W, N), dominant=z.idxmax() if z.max() > 0 else 'none', **{k: round(v, 2) for k, v in z.items()}))
WIN = pd.DataFrame(wins); WIN.to_csv('../out/data/A9_window_dominant_stage.csv', index=False)
order = {k: i for i, k in enumerate(STG)}
def fwd_share(seq):
    seq = [x for x in seq if x != 'none']; tr = [(a, b) for a, b in zip(seq, seq[1:]) if a != b]
    f = sum(order[b] == order[a] + 1 for a, b in tr); bk = sum(order[b] == order[a] - 1 for a, b in tr); fb = sum(a == 'E' and b == 'R' for a, b in tr)
    return f, bk, fb, len(tr)
f, bk, fb, n = fwd_share(WIN.dominant.tolist())
perm = [fwd_share(list(rng.permutation(WIN.dominant.values)))[0] for _ in range(2000)]
T = pd.crosstab(WIN.dominant.iloc[:-1].values, WIN.dominant.iloc[1:].values)
T.to_csv('../out/data/A9_window_transition_matrix.csv')
res = dict(windows=len(WIN), changes=n, forward_steps=f, backward_steps=bk, E_to_R_feedback=fb, perm_mean_forward=round(np.mean(perm), 2), p_forward_ge=round(np.mean(np.array(perm) >= f), 3))
pd.Series(res).to_csv('../out/data/A9_window_transition_test.csv'); print(T); print(res)
print(WIN.dominant.tolist())
import matplotlib.pyplot as plt
from plotkit import *
fig, axs = plt.subplots(2, 1, figsize=(13, 7.5), gridspec_kw=dict(height_ratios=[3, 1.3]), sharex=True)
cols = dict(R='#2f6690', C='#d1495b', H_shared='#edae49', E='#66a182')
lab = dict(R='R relation', C='C compassion/sorrow', H_shared='H shared helplessness', E='E duty/action')
for i, k in enumerate(STG):
    st = line_style(i, cols[k]); st.setdefault('lw', 2)
    axs[0].plot(S.para, S[k].rolling(61, center=True, min_periods=15).mean() / S[k].mean(), label=lab[k], **st)
axs[0].axhline(1, color='k', lw=0.6, ls=':'); axs[0].set_ylabel('share of paragraphs / novel average'); axs[0].legend(frameon=False, ncol=4, fontsize=9)
axs[0].set_title('Four stages across the novel: relative density (61-paragraph window)'); level_band(axs[0])
for j, r in enumerate(COM[COM.stage.isin(STG)].itertuples()):
    axs[1].errorbar(r.centre, j, xerr=[[r.centre - r.ci_low], [r.ci_high - r.centre]], fmt=(MARK[STG.index(r.stage)] if BW else 'o'), color=('k' if BW else cols[r.stage]), mfc=('white' if BW and STG.index(r.stage) % 2 else None), capsize=4)
    axs[1].text(r.ci_high + 8, j, lab[r.stage] + f'  (n={r.paragraphs})', va='center', fontsize=9)
axs[1].set_yticks([]); axs[1].set_ylim(-0.7, 3.7); axs[1].set_xlabel('paragraph'); axs[1].set_title('Centre of mass of each stage, 95% bootstrap interval', fontsize=10)
fig.tight_layout(); fig.savefig(figpath('F9_chain_stages'), dpi=160)
