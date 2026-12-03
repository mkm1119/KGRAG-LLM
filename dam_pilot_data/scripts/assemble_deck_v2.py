import re, copy
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
NS = '{http://schemas.openxmlformats.org/drawingml/2006/main}'; RNS = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
main = Presentation('u.pptx'); parts = Presentation('parts.pptx')
src = list(parts.slides)[-3:]                      # Ⅲ 한 쪽, Ⅳ-1, Ⅳ-3
T = lambda s: [sh.text_frame.text.strip() for sh in s.shapes if sh.has_text_frame]
sl = list(main.slides)
assert '추론 GPU 메모리의 구성' in T(sl[29]) and '시범 구성의 범위' in T(sl[40]) and '최종 목표와 추진 원칙' in T(sl[45]) and '목표 시스템 구조' in T(sl[46]) and '목표 시스템 구조' in T(sl[47])
layout = sl[40].slide_layout
lst = main.slides._sldIdLst; ids = list(lst)
_k = [900]
def add(s):
    n = main.slides.add_slide(layout); tree = n.shapes._spTree
    from pptx.opc.packuri import PackURI
    _k[0] += 1; n.part.partname = PackURI('/ppt/slides/slide%d.xml' % _k[0])
    for el in list(tree)[2:]: tree.remove(el)
    for el in list(s.shapes._spTree)[2:]:
        e = copy.deepcopy(el)
        for b in e.iter(NS + 'blip'):
            rid = b.get(RNS + 'embed'); img = s.part.related_part(rid)
            import io
            _, new = n.part.get_or_add_image_part(io.BytesIO(img.blob)); b.set(RNS + 'embed', new)
        assert 'r:id=' not in __import__('lxml.etree', fromlist=['x']).tostring(e).decode()
        tree.append(e)
    e = list(lst)[-1]; lst.remove(e); return e
n3, n41, n43 = [add(s) for s in src]
_mx = max(int(e.get('id')) for e in ids)
for j, e in enumerate([n3, n41, n43]): e.set('id', str(_mx + 1 + j))
lst.insert(lst.index(ids[40]), n3)                 # 41쪽 자리
lst.insert(lst.index(ids[45]), n41)                # 46쪽 자리
lst.insert(lst.index(ids[46]) + 1, n43)            # 목표 시스템 구조(47쪽) 다음
for i in [29, 40, 41, 42, 43, 45] + list(range(47, 53)):
    e = ids[i]; main.part.drop_rel(e.rId); lst.remove(e)
def set_num(par, new, pat):
    runs = par.runs; full = ''.join(r.text for r in runs); m = re.match(pat, full); a_, b_ = m.span(1); pos = 0
    for r in runs:
        if pos <= a_ and b_ <= pos + len(r.text):
            r.text = r.text[:a_ - pos] + str(new) + r.text[b_ - pos:]; return
        pos += len(r.text)
    raise SystemExit('번호가 여러 run: ' + full)
cnt = {'표': 0, '그림': 0}
for i, s in enumerate(main.slides, 1):
    for sh in s.shapes:
        if not sh.has_text_frame: continue
        t = sh.text_frame.text.strip()
        if re.fullmatch(r'\d{1,2}', t) and sh.top > 6000000:
            r = [r for p in sh.text_frame.paragraphs for r in p.runs]
            if r: r[0].text = str(i)
            continue
        for p in sh.text_frame.paragraphs:
            m = re.match(r'^(표|그림)\s*(\d+)\.', ''.join(r.text for r in p.runs))
            if m:
                cnt[m.group(1)] += 1; set_num(p, cnt[m.group(1)], r'^(?:표|그림)\s*(\d+)\.')
for r in list(main.part.rels.values()):
    if r.reltype.endswith('/commentAuthors'): main.part.drop_rel(r.rId)
main.core_properties.author = ''; main.core_properties.last_modified_by = ''
main.save('out.pptx'); print(len(main.slides), cnt)
