import json, os, re, html as H
from bamf import *

root = os.path.join(os.path.dirname(__file__), '..')
p = os.path.join(root, 'data', 'questions_raw.json')
raw = json.load(open(p, encoding='utf-8'))
s, page = start('13')
opts = dict((int(n), v) for v, n in re.findall(r'<option value="(\d+)">(\d+)</option>', page))
for q in raw:
    if q['questionImage'] is not None:
        continue
    pg = submit_form(s, page, 30, 'P30_ROWNUM', {'P30_ROWNUM': opts[q['id']]})
    m = re.search(r'id="P30_AUFGABENSTELLUNG"[^>]*>(.*?)</span>', pg, re.S)
    txt = H.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else ''
    n = re.search(r'Aufgabe (\d+) von', pg).group(1)
    print(q['id'], n, repr(txt))
    q['questionText'] = ' '.join(txt.split())
json.dump(raw, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
