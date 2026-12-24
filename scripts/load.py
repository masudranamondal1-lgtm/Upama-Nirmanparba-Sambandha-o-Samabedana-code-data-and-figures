import docx, html, json, sys
d = docx.Document(sys.argv[1])
paras = [html.unescape(p.text).strip() for p in d.paragraphs]
paras = [p for p in paras if p]
json.dump(paras, open(sys.argv[2],'w',encoding='utf-8'), ensure_ascii=False)
print(len(paras))
