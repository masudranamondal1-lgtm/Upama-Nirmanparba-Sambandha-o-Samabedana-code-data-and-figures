"""Analyses 6 & 7: narrative levels and boundaries (metalepsis), and who speaks, who writes, who is asked to act (agency)."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd, numpy as np
from common import *
from plotkit import *
F = pd.read_csv('../out/data/paragraph_features.csv')
IMP = re.compile(r'(?:^|(?<=[\s,!—‘\']))(পড়ুন|লিখুন|বলুন|ভাবুন|দেখুন|আসুন|শুনুন|জানুন|নিন|করুন|রাখুন|চলুন|খুঁজুন|বুঝুন|পারেন)(?=[\s,।?!—\'’]|$)')
WITHDRAW = re.compile(r'শ্রুত(?:ি)?লিপিকার|আমাকে দিয়ে লেখায়|লেখক হিসা?েবে|আমার পক্ষে[^।]{0,40}অসম্ভব|আমি তাকে লিখছি|কথক-কিন্তু আমি নই')
ev = []
for i, p in enumerate(PARAS, 1):
    sec = SECTIONS[section_of(i)]; out, inn = split_quotes(p)
    if F.reader_vocative[i - 1]: ev.append(dict(para=i, section=sec[2], level=sec[3], type='reader addressed by name (পাঠক)'))
    for m in IMP.finditer(out):
        if F.apni_out[i - 1] or F.reader_vocative[i - 1] or 'পাঠক' in p: ev.append(dict(para=i, section=sec[2], level=sec[3], type='imperative / invitation to the reader', cue=m.group(1)))
    if sec[3] in ('L2', 'L3') and F.paren_1st2nd[i - 1]: ev.append(dict(para=i, section=sec[2], level=sec[3], type='scribe intrudes in brackets inside a told story'))
    for m in WITHDRAW.finditer(p): ev.append(dict(para=i, section=sec[2], level=sec[3], type='author withdraws / shares authorship', cue=m.group(0)))
ev.append(dict(para=61, section='[scribe frame 1]', level='L1', type='deferred frame: listener of ¶8 named only at ¶61', cue='53 paragraphs'))
ev.append(dict(para=754, section='নির্মাণপর্ব-২', level='L1', type='character meets a reader of the author\'s earlier book (metalepsis)', cue='নারায়ণ মণ্ডল'))
ev.append(dict(para=815, section='নির্মাণপর্ব-৩', level='L1', type='character questions the writer\'s identity (metalepsis)', cue='সুজন মিত্র কে?'))
EV = pd.DataFrame(ev).drop_duplicates(['para', 'type'])
EV = EV[~((EV.para.isin([766, 949])) & EV.type.str.startswith('imperative'))]  # hand check: addressed to a character, not the reader
EV.to_csv('../out/data/A6_boundary_events.csv', index=False)
print(EV.groupby(['type']).size()); print(EV.groupby('level').size())
crossings = sum(1 for a, b in zip(SECTIONS, SECTIONS[1:]) if a[3] != b[3]); print('section boundaries', len(SECTIONS) - 1, 'level changes', crossings)
pd.DataFrame([dict(start=s[0], end=s[1], section=s[2], level=s[3], paragraphs=s[1] - s[0] + 1) for s in SECTIONS]).to_csv('../out/data/A6_section_levels_handcoded.csv', index=False)
# agency: speech/thought attributions
NAMES = {'Medha': ['মেধা', 'বৃষ্টি'], 'Debabrata': ['দেবব্রত', 'দেব'], 'Gautam': ['গৌতম', 'কাকু', 'গৌতমকাকু'], 'Sujata': ['সুজাতা', 'কাকিমা', 'সুজাতাকাকিমা'], 'Sujan (scribe)': ['সুজন', 'আমি'], 'river': ['নদী', 'ইছামতী', 'ইছামতি', 'মরালী', 'যমুনা']}
VERB = r'(বলল|বললেন|বলেন|বলে উঠল|বলে উঠলাম|বললাম|জানাল|জানালেন|জানতে চাইল|জিজ্ঞেস করল|প্রশ্ন করল|ভাবল|ভাবলাম|লিখল|লিখলাম|লিখেছিল|হাসল|থামল|কাঁদল|ডাকল|ডাকছে|কাঁদছে|বলছে|চাইছে|চায়)'
rows = []
for i, p in enumerate(PARAS, 1):
    out, _ = split_quotes(p)
    for who, forms in NAMES.items():
        for f in forms:
            for m in re.finditer(r'(?:^|(?<=[\s,—(]))' + f + r'(?:র|কে|ও|ই|রা)?(?:\s+\S+){0,3}?\s+' + VERB + r'(?=[\s,।?!—\'’]|$)', out):
                rows.append(dict(para=i, act=act_of(i), who=who, form=f, verb=m.group(1)))
A = pd.DataFrame(rows).drop_duplicates(['para', 'who', 'verb'])
A.to_csv('../out/data/A7_speech_attributions.csv', index=False)
t = pd.crosstab(A.who, A.act); t.to_csv('../out/data/A7_speakers_by_act.csv'); print(t)
print(A[A.who == 'river'].to_string())
import matplotlib.pyplot as plt
LV = {'L0': 0, 'L1': 1, 'L2': 2, 'L3': 3, 'L4': 2.5}
NAMEL = {'L0': 'L0 paratext / author to reader', 'L1': 'L1 scribe-writer (Sujan) frame', 'L2': 'L2 oral telling (Gautam, Sujata to Medha)', 'L3': 'L3 written story inside the novel', 'L4': 'L4 documents: reports, posts, news'}
fig, ax = plt.subplots(figsize=(13, 4.8))
for s in SECTIONS:
    ax.barh(LV[s[3]], s[1] - s[0] + 1, left=s[0], height=0.42, color=LEVEL_COL[s[3]], alpha=(1 if BW else 0.85), edgecolor=('k' if BW else None), lw=(0.4 if BW else 0), hatch=(LEVEL_HATCH[s[3]] if BW else None))
MK = {'reader addressed by name (পাঠক)': ('v', 'reader addressed (পাঠক)'), 'imperative / invitation to the reader': ('^', 'reader asked to read/write/name'),
      'scribe intrudes in brackets inside a told story': ('s', 'scribe intrudes in brackets'), 'author withdraws / shares authorship': ('D', 'author withdraws / shares authorship')}
for t, (m, l) in MK.items():
    e = EV[EV.type == t]; ax.scatter(e.para, [LV[x] + 0.33 for x in e.level], marker=m, s=36, color='k', label=l.replace('(পাঠক)', ''), zorder=3)
ax.annotate('', xy=(61, 2.0), xytext=(8, 2.0), arrowprops=dict(arrowstyle='->', color=('k' if BW else '#d1495b')))
ax.text(10, 2.27, 'listener named only at ¶61', fontsize=8, color=('k' if BW else '#d1495b'))
for p, t, dx in ((754, 'a reader of the writer\'s\nearlier book enters (¶754)', -230), (815, '"who is Sujan Mitra?" (¶815)', 60)):
    ax.annotate(t, xy=(p, 0.8), xytext=(p + dx, -0.7), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.7))
ax.set_yticks(list(LV.values())); ax.set_yticklabels([NAMEL[k] for k in LV], fontsize=8); ax.set_ylim(-1, 3.7); ax.set_xlim(0, 1120)
ax.set_xlabel('paragraph'); ax.legend(frameon=False, fontsize=8, loc='upper right', ncol=2); ax.set_title('Narrative levels (hand-coded sections) and boundary crossings (detected, then hand-checked)')
fig.tight_layout(); fig.savefig(figpath('F6_narrative_levels'), dpi=160)
