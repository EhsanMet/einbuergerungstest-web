import json, os, re
from PIL import Image

root = os.path.join(os.path.dirname(__file__), '..')
raw = json.load(open(os.path.join(root, 'data', 'questions_raw.json'), encoding='utf-8'))
ocr = json.load(open(os.path.join(root, 'data', 'ocr.json'), encoding='utf-8-sig'))

# OCR (Windows, German) systematically misreads some glyphs: fix the known ones.
WORDS = {
    'eovas': 'etwas', 'Veffassung': 'Verfassung', 'GeseZe': 'Gesetze', 'Geset': 'Gesetz',
    'Gesete': 'Gesetze', 'Gesetgebung': 'Gesetzgebung', 'Grundgesetes': 'Grundgesetzes',
    'Grundgeset': 'Grundgesetz', 'Gesetes': 'Gesetzes', 'Grundsat': 'Grundsatz',
    'Strafgesete': 'Strafgesetze', 'verlett': 'verletzt', 'letten': 'letzten',
    'Besatungs': 'Besatzungs', 'Markmärtschaft': 'Marktwirtschaft', 'derjeüige': 'derjenige',
    'diejeZige': 'diejenige', 'envachsene': 'erwachsene', 'normalenveise': 'normalerweise',
    'Vetträge': 'Verträge', 'VeHräge': 'Verträge', 'gefeieH': 'gefeiert', 'Hagge': 'Flagge',
    'Trennungsjaht': 'Trennungsjahr', 'gewähl': 'gewählt', 'bezeichne': 'bezeichnet',
    'hatjedes': 'hat jedes', 'darfjeder': 'darf jeder', 'Wennjemand': 'Wenn jemand',
    'odernicht': 'oder nicht', 'Wirtschaftsg emeinschaft': 'Wirtschaftsgemeinschaft',
    'SachseMnhalt': 'Sachsen-Anhalt', 'SachsenAnhalt': 'Sachsen-Anhalt', 'Sachsen -Anhalt': 'Sachsen-Anhalt',
    'Sachsen- Anhalt': 'Sachsen-Anhalt',
}


def clean(t, extra_ellipsis=True):
    t = ' '.join(t.split())
    for a, b in WORDS.items():
        t = t.replace(a, b)
    t = re.sub(r'Geset(?!z)', 'Gesetz', t)
    t = re.sub(r'Grundgeset(?!z)', 'Grundgesetz', t)
    t = re.sub(r'(?<=[a-z])geset(?!z)', 'gesetz', t)
    for a, b in (('Gesetzze', 'Gesetze'), ('Gesetzzes', 'Gesetzes'), ('gesetzzes', 'gesetzes'), ('gewähltt', 'gewählt'),
                 ('bezeichnett', 'bezeichnet'), ('Gesetzz ', 'Gesetz '), ('Grundsatzz', 'Grundsatz'),
                 ('Wirtschaftswunder“', '„Wirtschaftswunder“')):
        t = t.replace(a, b)
    t = re.sub(r'„\s*', '„', t)
    t = re.sub(r'\s*["\u201c\']([\s?.,!]|$)', r'“\1', t)       # closing quote
    t = re.sub(r'(\w)“\?', r'\1“?', t)
    t = re.sub(r'\s+([?!,;:])', r'\1', t)                       # no space before punctuation
    t = re.sub(r'\s+\.(\s*)$', r' …', t)                        # trailing " ." was an ellipsis
    t = re.sub(r'\s*\.\.\.$', ' …', t)
    t = re.sub(r'\s+\.\s+', '. ', t)
    t = re.sub(r'(?<=[a-zäöüß])\s\.(?=\s|$)', '.', t)
    return t.strip()


OVERRIDE = {
    2: 'In Deutschland können Eltern bis zum 14. Lebensjahr ihres Kindes entscheiden, ob es in der Schule am …',
    252: 'In Deutschland …',
    183: 'Wann war in der Bundesrepublik Deutschland das „Wirtschaftswunder“?',
    305: 'Welche Farben hat die Landesflagge von Sachsen-Anhalt?',
}

for q in raw:
    if q['questionImage']:
        w, h = Image.open(os.path.join(root, q['questionImage'])).size
        q['questionText'] = OVERRIDE.get(q['id']) or clean(ocr.get('q%03d' % q['id'], ''))
        if h < 200:
            # plain-text question: show as real text, drop the image file reference
            q['pictorial'] = False
        else:
            q['pictorial'] = True    # photo / ballot / coat of arms: keep the image
    else:
        q['questionText'] = clean(q['questionText'])
        q['pictorial'] = False

for q in raw:
    if not q['pictorial'] and q['questionImage']:
        q['questionImage'] = None
json.dump(raw, open(os.path.join(root, 'data', 'questions.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(raw), 'questions;', sum(q['pictorial'] for q in raw), 'keep image;', sum(1 for q in raw if not q['questionText']), 'empty text')
