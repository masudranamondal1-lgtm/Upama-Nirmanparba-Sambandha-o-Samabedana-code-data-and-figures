"""Analysis 1: map of relations — entity co-occurrence network + releta / ANT metrics.
Entity list = Masud's own ANVAYA annotation (upama_entities.csv) + a few added actants, marked 'added'."""
import sys, os, re, itertools, csv; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd, numpy as np, networkx as nx
from common import *
from plotkit import *
ENT = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else '../data/upama_entities.csv')  # Masud's ANVAYA entity list
DROP_CAT = {'Kinship term', 'Title / honorific', 'Language / dialect', 'Time / season / date', 'Profession / occupation'}
DROP = {'আম', 'পান', 'বট', 'উপমা নির্মাণপর্ব', 'সুরঞ্জন প্রামাণিক', 'অমিতকুমার বিশ্বাস', 'কথক'}
KIND = {  # ANT kinds
 'Person': 'human', 'Historical person': 'human', 'Social group / community': 'human',
 'River or hydrological feature': 'river/water', 'Landform / landscape feature': 'river/water', 'Natural phenomenon / weather': 'river/water',
 'Grass / creeper / aquatic plant': 'other living', 'Fish': 'other living', 'Bird': 'other living', 'Tree': 'other living', 'Crop / grain': 'other living',
 'Building / built structure': 'technical/built', 'Vehicle / boat': 'technical/built', 'Tool / implement': 'technical/built', 'Ghat / crossing / route': 'technical/built',
 'Text / book / newspaper': 'text/sign', 'Emotion / abstract concept': 'text/sign', 'Musical instrument / song genre': 'text/sign',
 'Organisation / movement': 'institution', 'Law / court / government office': 'institution', 'Event': 'institution',
 'Settlement (village / town)': 'place', 'Administrative region': 'place', 'Country': 'place',
 'Deity / mythological figure': 'text/sign', 'Festival / ritual': 'text/sign', 'Food / dish': 'other living', 'Fruit': 'other living', 'Vegetable / herb': 'other living'}
ents = []
for r in ENT.itertuples():
    if r.category in DROP_CAT or r.name in DROP: continue
    forms = [r.name] + ([a.strip() for a in str(r.aliases).split(';')] if isinstance(r.aliases, str) else [])
    forms = [f for f in forms if f and f != 'জেল']
    ents.append(dict(name=r.name, kind=KIND.get(r.category, 'other'), forms=forms, source='ANVAYA'))
ADDED = [('নদী (generic)', 'river/water', ['নদী']), ('পাঠক (reader)', 'human', ['পাঠক']), ('লেখক (writer-function)', 'human', ['লেখক', 'ঔপন্যাসিক', 'শ্রুতলিপিকার']),
         ('মিছিল', 'institution', ['মিছিল']), ('রেলব্রীজ', 'technical/built', ['রেলব্রীজ', 'রেলব্রিজ', 'রেলব্রীজের'])]
for n, k, f in ADDED: ents.append(dict(name=n, kind=k, forms=f, source='added'))
for e in ents:
    if e['name'] == 'মেধা': e['forms'] = ['মেধা']   # বৃষ্টি handled below (also means 'rain')
    if e['name'] == 'সুনীল চন্দ্র দাস': e['forms'] += ['সুনীলবাবু', 'সুনীল চন্দ্র', 'সুনীলচন্দ্র']
    if e['name'] == 'গৌতম': e['forms'] += ['গৌতমবাবু']
    if e['name'] == 'সুজন মিত্র': e['forms'] += ['সুজনস্যার', 'সুজনবাবু']
    if e['name'] == 'দেবব্রত': e['forms'] += ['ব্রতদা']
SUF = ['', 'র', 'ের', 'এর', 'কে', 'কেও', 'কেই', 'ও', 'ই', 'রা', 'দের', 'দেরও', 'তে', 'তেই', 'য়', 'য়ে', 'ে', 'েই', 'রই', 'রও', 'য়ও', 'টা', 'টি', 'টার', 'টির', 'টাকে', 'গুলো', 'গুলি', 'দা', 'দার', 'দাকে', 'দি', 'কাকু', 'বাবু', 'স্যার', 'রাও', 'দেরকে', '-র', '-এর']
def para_entities(i, ptxt):
    toks = tokens(ptxt); found = set()
    for e in ents:
        for f in e['forms']:
            if ' ' in f:
                if f in ptxt: found.add(e['name'])
            elif any(t.startswith(f) and t[len(f):] in SUF for t in toks):
                found.add(e['name'])
    if 61 <= i <= 234 and any(t in ('বৃষ্টি', 'বৃষ্টির', 'বৃষ্টিকে') for t in toks): found.add('মেধা')
    if 'সুনীলদা' in found and any(x in ptxt for x in ('সুনীল চন্দ্র', 'সুনীলবাবু')): found.discard('সুনীলদা')
    return found
P = {i: para_entities(i, p) for i, p in enumerate(PARAS, 1)}
kind = {e['name']: e['kind'] for e in ents}
mentions = pd.Series([n for s in P.values() for n in s]).value_counts()
keep = set(mentions[mentions >= 3].index)
G = nx.Graph()
for n in keep: G.add_node(n, kind=kind[n], mentions=int(mentions[n]))
for i, s in P.items():
    for a, b in itertools.combinations(sorted(s & keep), 2):
        w = G[a][b]['weight'] + 1 if G.has_edge(a, b) else 1
        G.add_edge(a, b, weight=w)
for u, v, d in G.edges(data=True): d['dist'] = 1 / d['weight']
btw = nx.betweenness_centrality(G, weight='dist', normalized=True)
eig = nx.eigenvector_centrality(G, weight='weight', max_iter=2000) if G.number_of_edges() else {}
# per-act ego neighbourhoods for 'becoming' (drift)
act_nb = {}
for a0, a1, an in ACTS:
    H = nx.Graph()
    for i in range(a0, a1 + 1):
        for a, b in itertools.combinations(sorted(P[i] & keep), 2): H.add_edge(a, b)
    act_nb[an] = {n: set(H[n]) for n in H}
def drift(n):
    seq = [act_nb[a][n] for a in ['I', 'II', 'III', 'IV', 'V', 'VI'] if n in act_nb[a] and act_nb[a][n]]
    if len(seq) < 2: return np.nan
    return np.mean([1 - len(x & y) / len(x | y) for x, y in zip(seq, seq[1:])])
# human-human shortest paths through nonhumans (ANT mediation)
def mediation(Gx):
    """tie-aware: for each connected human pair, the share of its (weighted) shortest paths that pass
    through a nonhuman; every tied path counts equally, so the result does not depend on node order"""
    hs = sorted(n for n in Gx if kind[n] == 'human' and Gx.degree(n) > 0)
    credit = {n: 0.0 for n in Gx}; pairs = 0; thr = 0.0
    for a, b in itertools.combinations(hs, 2):
        try: paths = list(nx.all_shortest_paths(Gx, a, b, weight='dist'))
        except nx.NetworkXNoPath: continue
        pairs += 1
        thr += np.mean([any(kind[x] != 'human' for x in pth[1:-1]) for pth in paths])
        for pth in paths:
            for x in pth[1:-1]: credit[x] += 1 / len(paths)
    return pairs, thr, credit, hs
npaths, through_nonhuman, via, humans = mediation(G)
via = {n: round(v, 1) for n, v in via.items()}
rows = []
for n in G:
    ps = [i for i, s in P.items() if n in s]
    rel = np.mean([len(P[i] & keep) > 1 for i in ps])
    nbw = {m: G[n][m]['weight'] for m in G[n]}; tw = sum(nbw.values())
    het = 1 - sum(w for m, w in nbw.items() if kind[m] == kind[n]) / tw if tw else np.nan
    rows.append(dict(entity=n, kind=kind[n], paragraphs=len(ps), first_para=min(ps), last_para=max(ps),
                     acts_present=len({act_of(i) for i in ps}), relational_ratio=round(rel, 2), degree=G.degree(n),
                     weighted_degree=int(tw), betweenness=round(btw[n], 3), eigenvector=round(eig.get(n, 0), 3),
                     heterogeneity=round(het, 2), drift_between_acts=round(drift(n), 2), human_paths_mediated=via[n]))
M = pd.DataFrame(rows).sort_values('weighted_degree', ascending=False)
M.to_csv('../out/data/A1_releta_metrics.csv', index=False)
pd.DataFrame([dict(source=u, target=v, weight=d['weight'], source_kind=kind[u], target_kind=kind[v]) for u, v, d in G.edges(data=True)]).sort_values('weight', ascending=False).to_csv('../out/data/A1_cooccurrence_edges.csv', index=False)
pd.DataFrame([dict(para=i, entities=';'.join(sorted(s))) for i, s in P.items() if s]).to_csv('../out/data/A1_entities_by_paragraph.csv', index=False)
nx.write_gexf(G, '../out/data/A1_cooccurrence_network.gexf')
summ = dict(nodes=G.number_of_nodes(), edges=G.number_of_edges(), density=round(nx.density(G), 3),
            human_pairs_with_path=npaths, share_paths_through_nonhuman=round(through_nonhuman / max(1, npaths), 2),
            edge_share_mixed_kind=round(np.mean([kind[u] != kind[v] for u, v in G.edges()]), 2),
            weight_share_human_human=round(sum(d['weight'] for u, v, d in G.edges(data=True) if kind[u] == kind[v] == 'human') / sum(d['weight'] for *_, d in G.edges(data=True)), 2))
pd.Series(summ).to_csv('../out/data/A1_network_summary.csv'); print(summ)
print(M.head(30).to_string())

# robustness: remove the generic river hub and recompute mediation
G2 = G.copy(); G2.remove_node('নদী (generic)')
for u, v, d in G2.edges(data=True): d['dist'] = 1 / d['weight']
tot, thr, via2, hp = mediation(G2); via2 = {n: round(v, 1) for n, v in via2.items() if v > 0}
print('without generic river: pairs', tot, 'through nonhuman', round(thr / max(tot, 1), 2), sorted(via2.items(), key=lambda x: -x[1])[:8])
print('humans:', hp)
pd.Series(dict(pairs=tot, share_through_nonhuman=round(thr / max(tot, 1), 2), top_mediators=str(sorted(via2.items(), key=lambda x: -x[1])[:8]))).to_csv('../out/data/A1_mediation_without_generic_river.csv')
# figure: network map (romanized labels)
import matplotlib.pyplot as plt
ROM = {'নদী (generic)': 'river (generic)', 'দেবব্রত': 'Debabrata', 'মেধা': 'Medha', 'গৌতম': 'Gautam', 'ইছামতী': 'Ichhamati', 'সুজাতা': 'Sujata', 'বাংলাদেশ': 'Bangladesh',
       'পাঠক (reader)': 'reader', 'কচুরিপানা': 'water hyacinth', 'মরালী': 'Morali', 'যমুনা': 'Yamuna', 'সুজন মিত্র': 'Sujan Mitra', 'আদালত': 'court', 'মিছিল': 'procession',
       'নদীর জীবন্ত সত্তা': 'river as living entity', 'সরকার': 'government', 'উপমা': 'Upama (work)', 'রেলব্রীজ': 'rail bridge', 'মাছ': 'fish', 'লেখক (writer-function)': 'writer',
       'আইন': 'law', 'খাল': 'canal', 'বন্যা': 'flood', 'গঙ্গা': 'Ganga', 'মাজদিয়া': 'Majdia', 'নদী বাঁচাও': 'Save the River', 'দত্তফুলিয়া': 'Duttaphulia', 'নদীয়া': 'Nadia',
       'ব্রীজ': 'bridge', 'পদ্মা': 'Padma', 'আনিস': 'Anis', 'তুরাগ': 'Turag', 'নারায়ণ মণ্ডল': 'Narayan Mondal', 'চূর্ণী': 'Churni', 'মাথাভাঙা': 'Mathabhanga', 'তিস্তা': 'Tista', 'বাঁওড়': 'baor (oxbow)', 'বিল': 'beel (wetland)', 'হাইকোর্ট': 'High Court', 'সুনীল চন্দ্র দাস': 'Sunil Chandra Das', 'সুন্দরবন': 'Sundarbans', 'এক ছিল ইছামতী': 'Ek Chhilo Ichhamati (book)', 'সুনীলদা': 'Sunilda (tea shop)', 'স্কুল': 'school', 'শ্রীমা মহিলা সমিতি': 'Shrima Mahila Samiti'}
KSTY = {'human': ('o', 'white'), 'river/water': ('s', '#303030'), 'other living': ('^', '#9a9a9a'), 'technical/built': ('D', '#606060'), 'institution': ('p', '#c8c8c8'), 'text/sign': ('h', 'white'), 'place': ('v', '#e0e0e0'), 'other': ('o', '#f0f0f0')}
KCOL = {'human': '#d1495b', 'river/water': '#2f6690', 'other living': '#66a182', 'technical/built': '#555555', 'institution': '#edae49', 'text/sign': '#7a5195', 'place': '#a0a0a0', 'other': '#cccccc'}
top = [n for n in M.entity.head(36)]
H = G.subgraph(top).copy()
pos = nx.spring_layout(H, weight='weight', seed=7, k=0.9)
fig, ax = plt.subplots(figsize=(13, 10))
ws = [H[u][v]['weight'] for u, v in H.edges()]
nx.draw_networkx_edges(H, pos, width=[0.3 + 2.5 * w / max(ws) for w in ws], alpha=0.25, ax=ax)
if BW:
    for kk in KSTY:
        ns = [n for n in H if kind[n] == kk]
        if ns: nx.draw_networkx_nodes(H, pos, nodelist=ns, node_shape=KSTY[kk][0], node_color=KSTY[kk][1], edgecolors='k', linewidths=0.9, node_size=[120 + 8 * G.nodes[n]['mentions'] for n in ns], ax=ax)
else:
    nx.draw_networkx_nodes(H, pos, node_color=[KCOL[kind[n]] for n in H], node_size=[60 + 8 * G.nodes[n]['mentions'] for n in H], alpha=0.9, ax=ax)
if BW:
    for n, (x, y) in pos.items():
        r = (120 + 8 * G.nodes[n]['mentions']) ** 0.5 / 2
        ax.annotate(ROM.get(n, n), (x, y), xytext=(0, r + 1), textcoords='offset points', ha='center', va='bottom', fontsize=9,
                    bbox=dict(boxstyle='round,pad=0.1', fc='white', ec='none', alpha=0.8), zorder=5)
else: nx.draw_networkx_labels(H, pos, labels={n: ROM.get(n, n) for n in H}, font_size=9, ax=ax); print('UNLABELLED', [n for n in H if n not in ROM])
from matplotlib.lines import Line2D
if BW: ax.legend(handles=[Line2D([0], [0], marker=m, ls='', mfc=fc, mec='k', color='k', label=k, markersize=9) for k, (m, fc) in KSTY.items() if k != 'other'], loc='lower left', frameon=False)
else: ax.legend(handles=[Line2D([0], [0], marker='o', ls='', color=c, label=k, markersize=9) for k, c in KCOL.items() if k != 'other'], loc='lower left', frameon=False)
ax.set_title('Map of relations: 36 most connected actants (paragraph co-occurrence; size = paragraphs mentioned)'); ax.axis('off')
fig.tight_layout(); fig.savefig(figpath('F1_relation_map'), dpi=160)
# figure: mediator scatter
fig, ax = plt.subplots(figsize=(9, 6.5))
for r in M.itertuples():
    if r.paragraphs < 5 or r.drift_between_acts != r.drift_between_acts: continue
    ax.scatter(r.heterogeneity, r.drift_between_acts if r.drift_between_acts == r.drift_between_acts else 0, s=20 + 2 * r.paragraphs, **(dict(marker=KSTY[r.kind][0], c=KSTY[r.kind][1], edgecolors='k', linewidths=0.7) if BW else dict(color=KCOL[r.kind], alpha=0.8)))
    if r.paragraphs >= 10: ax.annotate(ROM.get(r.entity, r.entity), (r.heterogeneity, r.drift_between_acts if r.drift_between_acts == r.drift_between_acts else 0), fontsize=8, xytext=(3, 3), textcoords='offset points')
ax.set_xlabel('heterogeneity: share of tie-weight to actants of another kind (ANT symmetry)'); ax.set_ylabel('drift: mean change of neighbours between acts (Jaccard distance)')
ax.set_title('Releta profile: who changes company, and across which kinds (actants present in 2+ acts)'); fig.tight_layout(); (ax.legend(handles=[Line2D([0], [0], marker=m, ls='', mfc=fc, mec='k', color='k', label=k, markersize=8) for k, (m, fc) in KSTY.items() if k != 'other'], loc='lower left', frameon=False, fontsize=8) if BW else None)
fig.savefig(figpath('F1b_releta_profile'), dpi=160)
