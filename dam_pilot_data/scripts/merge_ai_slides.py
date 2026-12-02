#!/usr/bin/env python3
"""최종보고회 발표자료에 인공지능학과 작성분(과업 3·4)을 합친다.
사용: python3 merge_ai_slides.py <본 발표자료.pptx> <인공지능학과.pptx> <출력.pptx>
- 본 발표자료의 과업 3·4 빈 쪽(상자 머리가 'ㅇ'인 쪽)을 빼고, 그 자리에 인공지능학과 파일의 과업 3·4 쪽을 넣는다.
- 합친 뒤 쪽 번호와 표·그림 번호를 처음부터 다시 매긴다. 메모(말풍선)는 빈 쪽과 함께 빠진다."""
import sys, re, copy
from pptx import Presentation
MAIN, AI, OUT = sys.argv[1:4]
NS = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
main = Presentation(MAIN); ai = Presentation(AI)
txt = lambda s: [sh.text_frame.text.strip() for sh in s.shapes if sh.has_text_frame]
is34 = lambda s: any(re.match(r'^[34]-[123]$', t) for t in txt(s))
ph = [i for i, s in enumerate(main.slides) if is34(s) and 'ㅇ' in txt(s)]             # 빈 쪽
src = [s for s in ai.slides if is34(s)]
assert ph and ph == list(range(ph[0], ph[-1] + 1)) and src, (ph, len(src))
layout = main.slides[ph[0]].slide_layout
lst = main.slides._sldIdLst; ids = list(lst)
new_ids = []
for s in src:
    n = main.slides.add_slide(layout)
    tree = n.shapes._spTree
    for el in list(tree)[2:]: tree.remove(el)
    blob = s.part.blob.decode('utf8')
    assert not re.search(r'r:(embed|id|link)="', blob), '그림·링크가 든 쪽은 이 방식으로 옮길 수 없음'
    for el in list(s.shapes._spTree)[2:]: tree.append(copy.deepcopy(el))
    new_ids.append(list(lst)[-1])
ttl = lambda s_: [sh for sh in s_.shapes if sh.has_text_frame and sh.top < 450000 and re.match(r'^\d\.\s', sh.text_frame.text.strip())]
ref = ttl(main.slides[ph[0] - 1])[0]                                                 # 쪽 제목 위치를 본 발표자료에 맞춘다
for n in list(main.slides)[-len(src):]:
    for sh in ttl(n): sh.left, sh.top = ref.left, ref.top
for e in new_ids: lst.remove(e)
for k, e in enumerate(new_ids): lst.insert(ph[0] + k, e)
for i in ph:                                                                          # 빈 쪽 삭제
    e = ids[i]; main.part.drop_rel(e.rId); lst.remove(e)

def set_num(par, new, pat):
    """문단 안에서 pat에 맞는 번호를 new로 바꾼다(번호가 한 run 안에 있을 때)."""
    runs = par.runs; full = ''.join(r.text for r in runs); m = re.match(pat, full)
    if not m: return False
    a, b = m.span(1); pos = 0
    for r in runs:
        if pos <= a and b <= pos + len(r.text):
            r.text = r.text[:a - pos] + str(new) + r.text[b - pos:]; return True
        pos += len(r.text)
    raise SystemExit('번호가 여러 run에 나뉘어 있음: ' + full)

cnt = {'표': 0, '그림': 0}
for i, s in enumerate(main.slides, 1):
    for sh in s.shapes:
        if not sh.has_text_frame: continue
        t = sh.text_frame.text.strip()
        if re.fullmatch(r'\d{1,2}', t) and sh.top > 6000000:                          # 쪽 번호
            r = [r for p in sh.text_frame.paragraphs for r in p.runs]
            if r: r[0].text = str(i)
            else:
                for f in sh.text_frame._txBody.iter(NS + 't'): f.text = str(i)
            continue
        for p in sh.text_frame.paragraphs:
            m = re.match(r'^(표|그림)\s*\d+\.', ''.join(r.text for r in p.runs))
            if m:
                cnt[m.group(1)] += 1; set_num(p, cnt[m.group(1)], r'^(?:표|그림)\s*(\d+)\.')
main.save(OUT)
print('빈 쪽', len(ph), '→ 넣은 쪽', len(src), '| 전체', len(main.slides), '쪽 | 표', cnt['표'], '그림', cnt['그림'])
