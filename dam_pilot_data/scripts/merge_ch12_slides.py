"""합본 발표자료의 과업 1·2 쪽을 확정본의 쪽으로 바꾼다. 사용: merge_ch12_slides.py <1·2장.pptx> <합본 초안.pptx> <출력.pptx>"""
import re, copy, sys
from pptx import Presentation
NS = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
a = Presentation(sys.argv[1]); main = Presentation(sys.argv[2])
txt = lambda s: [sh.text_frame.text.strip() for sh in s.shapes if sh.has_text_frame]
is12 = lambda s: any(re.match(r'^[12](-[123])?$', t) for t in txt(s)) and any(t.startswith(('1. 국내외', '2. LLM')) for t in txt(s))
ph = [i for i, s in enumerate(main.slides) if is12(s)]
assert ph == list(range(ph[0], ph[-1] + 1)), ph
print('바꿀 쪽', ph[0] + 1, '~', ph[-1] + 1, len(ph))
layout = main.slides[ph[0]].slide_layout
assert layout.name == a.slides[0].slide_layout.name
lst = main.slides._sldIdLst; ids = list(lst); new_ids = []
for s in a.slides:
    blob = s.part.blob.decode('utf8')
    assert not re.search(r'r:(embed|id|link)="', blob), '그림·링크가 든 쪽'
    n = main.slides.add_slide(layout)
    tree = n.shapes._spTree
    for el in list(tree)[2:]: tree.remove(el)
    for el in list(s.shapes._spTree)[2:]: tree.append(copy.deepcopy(el))
    new_ids.append(list(lst)[-1])
for e in new_ids: lst.remove(e)
for k, e in enumerate(new_ids): lst.insert(ph[0] + k, e)
for i in ph:
    e = ids[i]; main.part.drop_rel(e.rId); lst.remove(e)
def set_num(par, new, pat):
    runs = par.runs; full = ''.join(r.text for r in runs); m = re.match(pat, full)
    a_, b_ = m.span(1); pos = 0
    for r in runs:
        if pos <= a_ and b_ <= pos + len(r.text):
            r.text = r.text[:a_ - pos] + str(new) + r.text[b_ - pos:]; return
        pos += len(r.text)
    raise SystemExit('번호가 여러 run에 나뉘어 있음: ' + full)
cnt = {'표': 0, '그림': 0}; ch = []
for i, s in enumerate(main.slides, 1):
    for sh in s.shapes:
        if not sh.has_text_frame: continue
        t = sh.text_frame.text.strip()
        if re.fullmatch(r'\d{1,2}', t) and sh.top > 6000000:
            r = [r for p in sh.text_frame.paragraphs for r in p.runs]
            if r and r[0].text != str(i): r[0].text = str(i)
            continue
        for p in sh.text_frame.paragraphs:
            full = ''.join(r.text for r in p.runs)
            m = re.match(r'^(표|그림)\s*(\d+)\.', full)
            if m:
                cnt[m.group(1)] += 1
                if int(m.group(2)) != cnt[m.group(1)]:
                    ch.append((i, full[:12], cnt[m.group(1)])); set_num(p, cnt[m.group(1)], r'^(?:표|그림)\s*(\d+)\.')
main.core_properties.author = ''; main.core_properties.last_modified_by = ''
main.save(sys.argv[3])
print('전체', len(main.slides), cnt, '번호 바뀐 곳', len(ch), [c for c in ch if ph[0] < c[0] <= ph[0] + 19][:5], ch[:3])
