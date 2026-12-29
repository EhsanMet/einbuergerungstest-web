import json, os, re, sys, time, html as H
from bamf import *

OUT = os.path.join(os.path.dirname(__file__), '..')
IMG = os.path.join(OUT, 'assets', 'images')
os.makedirs(IMG, exist_ok=True)

s, page = start('13')
questions = []
seen = set()
N = None


def parse(page):
    global N
    m = re.search(r'Aufgabe (\d+) von (\d+)', page)
    num, N = int(m.group(1)), int(m.group(2))
    imgs = re.findall(r'src="(f\?p=514:30::APPLICATION_PROCESS%3Dshow_pag_bild[^"]*)"', page)
    qimg = imgs[0] if imgs else None
    qid = re.search(r',(\d+)"?$', qimg.strip()).group(1) if qimg else None
    rows = re.findall(r'<tr>\s*<td headers="RICHTIGE_ANTWORT".*?</tr>', page, re.S)
    options = []
    correct = None
    for i, r in enumerate(rows):
        is_ok = 'richtige Antwort' in r and 'falsche Antwort' not in r
        txt = re.search(r'headers="ANTWORT"[^>]*>(.*?)</td>', r, re.S)
        cell = txt.group(1) if txt else ''
        aimg = re.search(r'src="([^"]+)"', cell)
        text = H.unescape(re.sub(r'<[^>]+>', '', cell)).strip()
        options.append({'text': text, 'img': aimg.group(1) if aimg else None})
        if is_ok:
            correct = i
    return num, qid, qimg, options, correct


def save_img(rel, name):
    d = s.get(rel, binary=True)
    p = os.path.join(IMG, name)
    open(p, 'wb').write(d)
    return 'assets/images/' + name


for step in range(1, 400):
    num, qid, qimg, options, correct = parse(page)
    if num in seen:
        break
    seen.add(num)
    q = {'id': num, 'category': 'allgemein' if num <= 300 else 'sachsen-anhalt',
         'label': ('Frage %d' % num) if num <= 300 else ('Sachsen-Anhalt %d' % (num - 300)),
         'questionImage': save_img(qimg, 'q%03d.png' % num) if qimg else None,
         'options': options, 'correctIndex': correct}
    for i, o in enumerate(options):
        if o['img']:
            o['img'] = save_img(o['img'], 'q%03d_a%d.png' % (num, i + 1))
    questions.append(q)
    print(num, qid, len(options), correct, flush=True)
    if num >= N:
        break
    page = submit_form(s, page, 30, 'GET_NEXT_ID', {})
    time.sleep(0.15)

json.dump(questions, open(os.path.join(OUT, 'data', 'questions_raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('done', len(questions))
