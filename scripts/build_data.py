import json, os
root = os.path.join(os.path.dirname(__file__), '..')
raw = json.load(open(os.path.join(root, 'data', 'questions_raw.json'), encoding='utf-8'))
ocr = json.load(open(os.path.join(root, 'data', 'ocr.json'), encoding='utf-8-sig'))
for q in raw:
    if q['questionImage']:
        q['questionText'] = ' '.join(ocr.get('q%03d' % q['id'], '').split())
json.dump(raw, open(os.path.join(root, 'data', 'questions.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(raw), 'questions;', sum(1 for q in raw if not q['questionText']), 'without OCR text')
