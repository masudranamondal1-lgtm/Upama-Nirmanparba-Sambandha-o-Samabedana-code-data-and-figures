"""Robustness: chain results with the documents section (প্রতিবেদন ১-৩, level L4) removed."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd, numpy as np
from common import *
S = pd.read_csv('../out/data/A9_stage_indicators.csv'); S['level'] = [SECTIONS[section_of(i)][3] for i in S.para]
T = S[S.level != 'L4'].reset_index(drop=True); n = len(T); rows = []
for k in ['R', 'C', 'H_shared', 'E']: rows.append(dict(measure='centre_' + k, value=round(T.para[T[k] == 1].mean())))
a = T.H_shared.values; b = T.E.values
fut = np.array([b[t + 1:t + 4].max() if t + 1 < n else 0 for t in range(n)])
rows.append(dict(measure='lift_H_shared_to_E_w3', value=round(fut[a == 1].mean() / fut.mean(), 2)))
rows.append(dict(measure='paragraphs_where_H_shared_is_followed_by_E_within_3', value=';'.join(str(int(T.para[t])) for t in range(n) if a[t] and fut[t])))
pd.DataFrame(rows).to_csv('../out/data/A9_robustness_without_documents.csv', index=False); print(pd.DataFrame(rows))
