"""Shared loading, segmentation and lexicons for the *Upama Nirmanparba* analyses.
Paragraph numbers (¶) = non-empty DOCX paragraphs counted from 1 (same as .notes/inputs.md)."""
import json, re, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# work from the scripts folder, wherever the file is run from, and make the output folders
os.chdir(os.path.join(BASE, 'scripts'))
os.makedirs(os.path.join(BASE, 'out', 'data'), exist_ok=True)
os.makedirs(os.path.join(BASE, 'out', 'figures'), exist_ok=True)
PARAS = json.load(open(os.path.join(BASE, 'data', 'novel.json'), encoding='utf-8'))
N = len(PARAS)

# ---- Hand-coded section map (from the novel's own headings; levels are my reading) ----
# (start¶, end¶, title, frame_level, mode)
SECTIONS = [
 (1, 6, 'Paratext & welcome', 'L0', 'author→reader'),
 (7, 60, 'ভালো মানুষের গল্প', 'L2', 'oral telling (kathak→Medha)'),
 (61, 87, '[scribe frame 1]', 'L1', 'scribe narrates'),
 (88, 117, 'আলোমাখা হৃৎপিণ্ডের কথা', 'L2', 'oral telling (Gautam & Sujata→Medha)'),
 (118, 129, '[scribe frame 2]', 'L1', 'scribe narrates'),
 (130, 208, 'স্বপ্নবীজ', 'L3', 'embedded printed story'),
 (209, 234, '[scribe frame 3]', 'L1', 'scribe narrates / reader address'),
 (235, 415, 'ব্রীজের উপর থেকে নদীজলে দেখা বিষাদ', 'L3', 'third-person novel-in-progress'),
 (416, 470, 'যত্নশীল নির্মাণের গল্প', 'L2', 'oral telling (kathak→Medha)'),
 (471, 497, '[scribe frame 4]', 'L1', 'scribe narrates / reader address'),
 (498, 537, 'প্রতিবেদন-১', 'L4', 'report outside the story'),
 (538, 594, 'প্রতিবেদন-২', 'L4', 'report outside the story'),
 (595, 650, 'প্রতিবেদন-৩', 'L4', 'report outside the story'),
 (651, 713, 'নির্মাণপর্ব-১', 'L1', 'collective construction scenes'),
 (714, 771, 'নির্মাণপর্ব-২', 'L1', 'collective construction scenes'),
 (772, 910, 'নির্মাণপর্ব-৩', 'L1', 'collective construction scenes'),
 (911, 926, 'নির্মাণপর্ব-৪', 'L1', 'collective construction scenes'),
 (927, 963, 'ভালো মানুষের গল্প-২', 'L2', 'oral telling (kathak→Medha/Debabrata)'),
 (964, 989, 'নির্মাণপর্ব-৫', 'L1', 'collective construction scenes'),
 (990, 1024, 'নির্মাণপর্ব-৬', 'L1', 'collective construction scenes'),
 (1025, 1039, 'অন্তিম পর্বের পূর্ব কথন', 'L1', 'scribe narrates / reader address'),
 (1040, 1111, 'স্বপ্নবীজ-দুই', 'L3', 'embedded story 2'),
 (1112, 1114, 'Closing address', 'L0', 'author→reader'),
]
LEVEL_NAMES = {'L0': 'L0 author↔reader', 'L1': 'L1 scribe frame', 'L2': 'L2 oral telling',
               'L3': 'L3 embedded story/novel', 'L4': 'L4 reports/documents'}

def section_of(i):  # i = 1-based paragraph
    for k, s in enumerate(SECTIONS):
        if s[0] <= i <= s[1]:
            return k
    return None

ACTS = [(1, 129, 'I'), (130, 234, 'II'), (235, 497, 'III'), (498, 650, 'IV'), (651, 1024, 'V'), (1025, 1114, 'VI')]
def act_of(i):
    for a in ACTS:
        if a[0] <= i <= a[1]:
            return a[2]

TOK = re.compile(r'[ঀ-৿‌‍]+|[A-Za-z]+')
def tokens(s):
    return TOK.findall(s)

SENT = re.compile(r'[^।?!\n]+[।?!]*')
def sentences(s):
    return [x.strip() for x in re.split(r'(?<=[।?!])\s+|—\s*(?=\S)', s) if x.strip()]

QUOTE = re.compile(r"(?:^|(?<=[\s(—]))['‘]([^'’]*?)['’](?=[\s।?!,—)]|$)")
def split_quotes(s):
    """Return (outside_text, inside_text). Heuristic: '...' and ‘...’ spans are dialogue."""
    inside = ' '.join(m.group(1) for m in QUOTE.finditer(s))
    outside = QUOTE.sub(' ', s)
    return outside, inside

# ---- lexicons (token-prefix stems unless in EXACT sets) ----
def stem_hit(tok, stems, exact=()):
    if tok in exact:
        return True
    return any(tok.startswith(st) for st in stems)

LEX = {
 'relation': dict(stems=['সম্পর্ক','সম্বন্ধ','বন্ধুত্ব','বন্ধন','সংযোগ','যোগাযোগ','সংযুক্ত','জড়িয়ে','জড়িত','জড়াজড়ি','ভালোবাস','ভালবাস','প্রেম','আত্মীয়','পরিবার','বিয়ে','দাম্পত্য','মিলেমিশে','মেলামেশা','আড্ডা','সঙ্গী','সহমর্মী','একাত্ম','আলাপ','অংশীদার'],
                  exact={'বন্ধু','বন্ধুর','বন্ধুরা','বন্ধুকে','মিলন','মিশে','মিশলাম','মিশবে','যোগ','মিল'}),
 'compassion': dict(stems=['সমবেদন','সহানুভূতি','সমব্যথ','সমমর্মী','সহমর্মিতা','করুণ','দয়া','দয়ালু','মমতা','মায়া','যত্ন','শুশ্রূষা','সুশ্রুষা','শুশ্রুষা','দরদ','স্নেহ','মমত্ব','সেবা','চিকিৎসা','সান্ত্বনা','পাশে দাঁড়া'],
                    exact={'আদর','আদরে','আদরের'}),
 'sorrow': dict(stems=['দুঃখ','দুখ','কষ্ট','বেদনা','ব্যথা','যন্ত্রণা','বিষাদ','বিষণ্ণ','বিষণ্ন','কান্না','কাঁদ','শোক','দীর্ঘশ্বাস','হাহাকার','অশ্রু','আর্তি','মনখারাপ','অভিমান'],
                exact=set()),
 'decay': dict(stems=['ক্ষয়','মৃত্যু','মৃত','মৃতপ্রায়','মরন্ত','শীর্ণ','শুকি','শুকনো','ভাঙন','ধ্বংস','বিলুপ্ত','অবলুপ্ত','হত্যা','খুন','দূষ','দুষণ','জরা','হারিয়ে','হারানো','নষ্ট','বিপর্যয়','অবক্ষয়','মজে','নিথর'],
               exact={'মরা','মরে','মরব','মরবে','মরছে','মরেছে','মরল','মরার','মরতে','মরি','মারা','মারার','মারতে','মেরে','খরা','খালে','খাল'}),
 'helplessness': dict(stems=['অসহায়','নিরুপায়','পরাধীন','বিপন্ন','বিপদ','আশঙ্কা','বিচ্ছিন্ন','নিঃসঙ্গ','অসুখ','অসুস্থ','অক্ষম','দুর্বল','ব্যর্থ','হতাশ','অনিশ্চ','অস্থির','আক্রান্ত','আহত','ক্ষত','ভয়','ভীত','অসাড়','শূন্য','লজ্জিত','অপারগ','অসম্ভব'],
                      exact={'একা','একলা'}),
 'duty': dict(stems=['দায়','কর্তব্য','অধিকার','ন্যায়','বিচার','নৈতিক','উচিত','অঙ্গীকার','প্রতিশ্রুতি','মর্যাদা','মানবাধিকার'],
              exact=set()),
 'action': dict(stems=['আন্দোলন','প্রতিবাদ','বাঁচাও','বাঁচানো','বাঁচাতে','রক্ষা','সংস্কার','মিছিল','রাজনীতি','রাজনৈতিক','সংগঠন','দাবি','মামলা','সমিতি','স্বেচ্ছাসেব','লড়াই','সংগ্রাম','কর্মসূচি','সত্যাগ্রহ','অনশন','পদযাত্রা'],
                exact={'সভা','পথসভা'}),
}
PHRASES = {  # multi-word cues matched on raw text
 'sorrow': ['মন খারাপ','চোখের জল','চোখে জল'],
 'helplessness': ['ভালো না লাগ','ভালো লাগে না','ভালো লাগছে না','কিছু করার নেই','পারছি না','পারি না','পারব না','বাঁচতে ভালো না'],
 'compassion': ['অন্যের দুঃখ','পাশে থাক','পাশে দাঁড়া','সকলের সুখ-দুঃখ'],
 'duty': ['কিছু করতে হবে'],
}
EXCLUDE = {'মরালী','মরালীর','মরালীকে','মরালীতে','মরশুম','দায়েরকা'}
COLLECTIVE = {'আমরা','আমাদের','আমাদেরও','আমাদেরই','আমাদেরকে','সকলে','সকলের','সবাই','সবার','সবারই','সকলেই','সবাইকে','তোমরা','তোমাদের','আমরাও','আমরাই','যৌথ','সমষ্টি','জনগণ','মানুষজন'}

def lex_hits(text):
    toks = tokens(text)
    out = {k: 0 for k in LEX}
    for t in toks:
        if t in EXCLUDE:
            continue
        for k, d in LEX.items():
            if stem_hit(t, d['stems'], d['exact']):
                out[k] += 1
    for k, phs in PHRASES.items():
        for ph in phs:
            out[k] += text.count(ph)
    return out, toks

# ---- domains for cross-domain (river ↔ human) analysis ----
RIVER = dict(stems=['নদী','নদ','জলধারা','স্রোত','ঢেউ','তরঙ্গ','মোহনা','উৎস','প্রবাহ','বহমান','ধাবমান','জোয়ার','ভাঁটা','ভাটি','পলি','বাঁওড়','অববাহিকা','উপনদী','শাখানদী','ইছামতী','ইছামতি','মরালী','যমুনা','তিস্তা','গঙ্গা','তুরাগ','মাথাভাঙা','চূর্ণি','পদ্মা','ভাগীরথী','সাগর','সমুদ্র','জলপথ','নাব্য','কূল','কিনারা','জলস্তর','বন্যা'],
             exact={'জল','জলে','জলের','জলটা','ঘাট','ঘাটে','ধারা','চর','চরে','চরের','বিল','বিলে','বিলের','খাল','খালে','খালের','বান','বানে','পাড়','পাড়ে','পাড়ের','বাঁধ','বাঁধের','বাঁধগুলো'})
HUMAN = dict(stems=['মানুষ','জীবন','সম্পর্ক','সম্বন্ধ','প্রেম','ভালোবাস','হৃদয়','হৃৎপিণ্ড','শরীর','দেহ','স্মৃতি','স্বপ্ন','নারী','পুরুষ','মেয়ে','সন্তান','পরিবার','বন্ধু','সমাজ','মৃত্যু','জন্ম','কৈশোর','যৌবন','বার্ধক্য','শৈশব','অসুখ','ব্যক্তি','নাগরিক','মর্যাদা','সংসার','রক্ত','শিরা','ধমনী','চেতনা'],
             exact={'মা','মায়ের','মাকে','বাবা','বাবার','মাগো','মন','মনের','মনটা'})
def in_domain(tok, d):
    if tok in EXCLUDE:
        return False
    return stem_hit(tok, d['stems'], d['exact'])
