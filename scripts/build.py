import subprocess, re, sys
from docx import Document
from docx.shared import Cm, Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def build(md_text, out):
    lines = md_text.split('\n')
    title, author = lines[0], lines[2]
    body = '\n'.join(lines[3:])
    md = f'---\ntitle: "{title}"\nauthor: "{author}"\nlang: bn\n---\n' + body
    open('/tmp/_b.md', 'w').write(md)
    subprocess.run(['pandoc', '/tmp/_b.md', '-f', 'markdown-implicit_figures+bracketed_spans',
                    '-o', out, '--resource-path=.'], check=True)
    d = Document(out)
    for s in d.sections:
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.2)
    def font(el):
        rpr = el.get_or_add_rPr()
        rf = rpr.find(qn('w:rFonts'))
        if rf is None:
            rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
        for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
            rf.set(qn(a), 'Nirmala UI')
        lang = rpr.find(qn('w:lang'))
        if lang is None:
            lang = OxmlElement('w:lang'); rpr.append(lang)
        lang.set(qn('w:bidi'), 'bn-IN')
    for st in d.styles:
        try:
            if st.type == 1:
                font(st.element)
                st.font.color.rgb = None
        except Exception:
            pass
    for st in ('Normal', 'Body Text', 'First Paragraph'):
        try:
            d.styles[st].font.size = Pt(11.5)
            d.styles[st].paragraph_format.line_spacing = 1.25
        except KeyError:
            pass
    for p in d.paragraphs:
        for r in p.runs:
            font(r._element)
        t = p.text.strip()
        if re.fullmatch(r'[০-৯]+\.', t):
            for r in p.runs:
                r.bold = True; r.font.size = Pt(13)
            p.paragraph_format.space_before = Pt(14)
    for shp in d.inline_shapes:
        ratio = shp.height / shp.width
        shp.width = Cm(16.4); shp.height = int(Cm(16.4) * ratio)
    d.save(out)

src = open('fused.md').read()
build(src, 'Sambandha_o_Samabedana_fused.docx')
m = open('fused_marked.md').read()
m = re.sub(r'«\+(.*?)\+»', lambda x: '[' + x.group(1) + ']{.underline}', m, flags=re.S)
build(m, 'Sambandha_o_Samabedana_fused_marked.docx')
print('built')
