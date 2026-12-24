import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import SECTIONS, N
LEVEL_COL = {'L0': '#7a5195', 'L1': '#2f6690', 'L2': '#d1495b', 'L3': '#edae49', 'L4': '#66a182'}
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False,
                     'figure.dpi': 150, 'savefig.bbox': 'tight'})
def level_band(ax, y0=0, h=1):
    for s in SECTIONS:
        ax.axvspan(s[0] - .5, s[1] + .5, ymin=0, ymax=0.04, color=LEVEL_COL[s[3]], lw=0)
def level_legend(ax, loc='upper right'):
    from matplotlib.patches import Patch
    from common import LEVEL_NAMES
    return [Patch(color=LEVEL_COL[k], label=v) for k, v in LEVEL_NAMES.items()]
# --- black-and-white print mode: run with BW=1; figures get the suffix _bw
import os
BW = os.environ.get('BW') == '1'
SUF = '_bw' if BW else ''
def figpath(name): return f'../out/figures/{name}{SUF}.png'
LS = ['-', '--', ':', '-.', (0, (6, 2, 1, 2, 1, 2)), (0, (1, 1)), (0, (8, 3))]
LW = [1.8, 1.6, 2.0, 1.6, 1.6, 1.4, 1.6]
MARK = ['o', 's', '^', 'D', 'v', 'p', 'h']
if BW:
    LEVEL_COL = {'L0': '#1a1a1a', 'L1': '#4d4d4d', 'L2': '#808080', 'L3': '#b3b3b3', 'L4': '#dcdcdc'}
    LEVEL_HATCH = {'L0': '', 'L1': '', 'L2': '////', 'L3': '', 'L4': '....'}
    def level_band(ax, y0=0, h=1):
        for s in SECTIONS:
            ax.axvspan(s[0] - .5, s[1] + .5, ymin=0, ymax=0.05, facecolor=LEVEL_COL[s[3]], edgecolor='k', lw=0.3, hatch=LEVEL_HATCH[s[3]])
    def level_legend(ax, loc='upper right'):
        from matplotlib.patches import Patch
        from common import LEVEL_NAMES
        return [Patch(facecolor=LEVEL_COL[k], edgecolor='k', lw=0.4, hatch=LEVEL_HATCH[k], label=v) for k, v in LEVEL_NAMES.items()]
def line_style(i, colour):
    """colour mode: the given colour; BW mode: black with a distinct dash and width"""
    if BW: return dict(color='k', ls=LS[i % len(LS)], lw=LW[i % len(LW)])
    return dict(color=colour)
