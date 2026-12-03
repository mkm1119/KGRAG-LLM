#!/usr/bin/env python3
"""최종보고회 발표자료(pptx): 템플릿의 틀에 과업 1·2의 수행 내용과 적용성 검토(시연)를 채운다.
(원래 설명) 최종보고회 발표자료 템플릿(pptx). 11/26 한강수력본부 발표자료의 디자인(글꼴, 색, 머리글 배치)을 그대로 쓰고,
구성은 표지 → 목차 → Ⅰ 과업개요 → Ⅱ 사업수행 결과(과업 세부 항목 12개) → Ⅲ 향후 추진계획 → 맺음으로 잡는다.
새 슬라이드는 기준 발표자료의 도형을 복사해 만들므로 서식이 같다.
사용: python3 -I dam_pilot_data/scripts/build_final_deck.py <기준 발표자료.pptx> <출력.pptx>
"""
import copy, sys, os
from pptx.enum.dml import MSO_LINE
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

BASE, OUT = sys.argv[1], sys.argv[2]
prs = Presentation(BASE)
S = list(prs.slides)
NAVY, BLUE, PALE, GRAY, INK, HEAD = '003B71', '0070C0', 'EEF5FC', '6B7280', '2B2B2B', 'E5E7EB'
FONT = '한컴산뜻돋움'
L, W = 502920, 11183112                      # 본문 왼쪽 끝과 폭


def el(slide_idx, name):
    return [sh for sh in S[slide_idx - 1].shapes if sh.name == name][0]._element


P = {  # 본보기 도형(기준 발표자료에서 가져옴)
    'label': el(20, 'Text 2'), 'title': el(20, 'Text 3'), 'sub': el(20, 'Text 4'), 'num': el(20, 'Slide Number'),
    'card': el(20, 'Shape 5'), 'navy': el(2, 'Shape 5'), 'big': el(20, 'Text 6'), 'head': el(20, 'Text 7'), 'body': el(20, 'Text 8'),
    'bold14': el(3, 'Text 5'), 'end1': el(25, 'Text 2'), 'end2': el(25, 'Text 3'),
}
NS = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
_n = [100]


import json as _json, re
_OVF = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'project_khnp', '_deck_overrides.json')
OVT = _json.load(open(_OVF, encoding='utf-8'))['texts'] if os.path.exists(_OVF) else {}      # 사용자가 넣은 줄바꿈(공백을 뺀 글이 같을 때만 적용)
_ovn = lambda s_: re.sub(r'\s+', '', s_)


def put(slide, proto, x, y, w, h, text=None, size=None, color=None, bold=None, align=None):
    if text is not None: text = OVT.get(_ovn(text), text)
    e = copy.deepcopy(P[proto]); slide.shapes._spTree.append(e)
    sh = slide.shapes[-1]
    _n[0] += 1
    e.nvSpPr.cNvPr.set('id', str(_n[0]))
    sh.left, sh.top, sh.width, sh.height = Emu(x), Emu(y), Emu(w), Emu(h)
    if text is not None:
        lines = text.split('\n')
        tx = sh.text_frame._txBody
        ps = tx.findall(NS + 'p')
        p0 = ps[0]
        for p in ps[1:]:
            tx.remove(p)
        rs = p0.findall(NS + 'r')
        if not rs:                                   # 쪽 번호처럼 필드로 된 글
            t = tx.find('.//' + NS + 't')
            if t is not None: t.text = lines[0]
            return sh
        for r in rs[1:]:
            p0.remove(r)
        for br in p0.findall(NS + 'br'):
            p0.remove(br)
        rs[0].find(NS + 't').text = lines[0]
        for ln in lines[1:]:
            q = copy.deepcopy(p0); q.find(NS + 'r').find(NS + 't').text = ln; tx.append(q)
        for para in sh.text_frame.paragraphs:
            if align is not None:
                para.alignment = align
            for r in para.runs:
                if size: r.font.size = Pt(size)
                if color: r.font.color.rgb = RGBColor.from_string(color)
                if bold is not None: r.font.bold = bold
    return sh


def new(layout=1):
    return prs.slides.add_slide(prs.slide_layouts[layout])


GOLD = 'FFD166'
BAND_H, BAR_Y, BAR_H, TOP = 667512, 1005840, 393192, 1554480          # 제목 띠 높이, 세부 항목 띠 위치·높이, 본문 시작


def rect(slide_or_layout, x, y, w, h, fill, line=None, round_=False, prst=None, dash=False):
    e = copy.deepcopy(P['card']); slide_or_layout.shapes._spTree.append(e)
    sh = slide_or_layout.shapes[-1]
    _n[0] += 1; e.nvSpPr.cNvPr.set('id', str(_n[0]))
    sh.left, sh.top, sh.width, sh.height = Emu(x), Emu(y), Emu(w), Emu(h)
    if not round_:
        e.spPr.find(NS + 'prstGeom').set('prst', 'rect')
        for av in e.spPr.find(NS + 'prstGeom').findall(NS + 'avLst'):
            for g in list(av): av.remove(g)
    if prst:
        e.spPr.find(NS + 'prstGeom').set('prst', prst)
    sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string(fill)
    if line:
        sh.line.color.rgb = RGBColor.from_string(line); sh.line.width = Pt(0.75 if dash else 1.25)
        if dash:
            sh.line.dash_style = MSO_LINE.DASH
    else:
        sh.line.fill.background()
    return sh


# 본문 레이아웃에 제목 띠와 아래 선을 넣는다(슬라이드마다 그리지 않고 바탕에 둠)
_lay = prs.slide_layouts[1]
_b1 = rect(_lay, 0, 0, 12192000, BAND_H, PALE); _b2 = rect(_lay, 0, BAND_H, 12192000, 36576, NAVY); _b3 = rect(_lay, L, 6373368, W, 12700, 'B6BCC6')
for _b in (_b3, _b2, _b1):                               # 로고보다 뒤로 보낸다
    _lay.shapes._spTree.remove(_b._element); _lay.shapes._spTree.insert(2, _b._element)


def _clear_white(pic):
    """로고 그림의 흰 바탕을 투명하게 바꾼다(띠의 색 위에 흰 네모가 보이지 않게)."""
    import io
    from PIL import Image
    im = Image.open(io.BytesIO(pic.image.blob)).convert('RGBA')
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            m = min(r, g, b)
            if m >= 250: px[x, y] = (r, g, b, 0)
            elif m >= 215: px[x, y] = (r, g, b, int(a * (250 - m) / 35))     # 가장자리는 서서히
    buf = io.BytesIO(); im.save(buf, 'PNG'); buf.seek(0)
    part, rid = pic.part.get_or_add_image_part(buf)
    pic._element.blipFill.blip.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed', rid)


_pics = sorted([sh for sh in _lay.shapes if sh.shape_type == 13], key=lambda sh: sh.left)
print('레이아웃 로고', [(sh.name, sh.left, sh.top, sh.width, sh.height) for sh in _pics])
for _pc in _pics:
    _clear_white(_pc)
if len(_pics) == 2:                                      # 두 로고의 높이를 띠 안에 맞추고 세로 가운데에 둔다
    _k, _u = _pics                                       # 왼쪽: 한국수력원자력, 오른쪽: 국민대학교
    _uh = 521208; _uw = int(_u.width * _uh / _u.height)
    _u.width, _u.height = Emu(_uw), Emu(_uh)
    _u.left, _u.top = Emu(12192000 - 228600 - _uw), Emu((BAND_H - _uh) // 2)
    _kh = 384048; _kw = int(_k.width * _kh / _k.height)
    _k.width, _k.height = Emu(_kw), Emu(_kh)
    _k.left, _k.top = Emu(int(_u.left) - 228600 - _kw), Emu((BAND_H - _kh) // 2)


def page(label, title, sub=None, num=None):
    """label: 장 이름(오른쪽 위 꼬리표), title: 제목 띠, sub: 번호 띠의 이름(없으면 띠를 그리지 않음), num: 번호"""
    s = new(1)
    put(s, 'title', 491700, 173736, 6400800, 466344, title, size=24)
    rect(s, 9601200, BAND_H + 36576, 2590800, 301752, NAVY)
    _mid(put(s, 'bold14', 9601200, BAND_H + 36576, 2590800, 301752, label, size=13, color='FFFFFF', align=PP_ALIGN.CENTER))
    if sub:
        rect(s, L, BAR_Y, W, BAR_H, 'DCE9F7', round_=True)
        if num:
            rect(s, L, BAR_Y, 960120, BAR_H, NAVY, round_=True)
            _mid(put(s, 'bold14', L, BAR_Y, 960120, BAR_H, num, size=15, color=GOLD, align=PP_ALIGN.CENTER))
        _mid(put(s, 'bold14', L + (1051560 if num else 182880), BAR_Y, W - 1234440, BAR_H, sub, size=15, color=NAVY))
    put(s, 'num', 11155680, 6446520, 548640, 274320, '0')
    return s


FRAME, INNER = 'A9BEDB', 'F6F9FD'


def fit_size(checks, w, h, sizes=(18, 17, 16, 15, 14, 13)):
    """체크 줄들이 상자(w, h)에 들어가는 가장 큰 글자 크기."""
    avail = h - 603504 - 109728; cw = w - 201168
    for sz in sizes:
        if sum(check_h(t, cw, sz) for t in checks) + CHECK_GAP * (len(checks) - 1) <= avail: break
    return sz


def panel(s, x, y, w, h, head=None, checks=None, size=12, fill=False, tall=False):
    """참고 발표자료의 상자: 바깥 틀 + 머리 칸(꼬리표와 소제목) + 안쪽 상자 + 체크 줄. 비우면 'ㅇ'만 둔다.
    fill=True이면 체크 줄만 있는 상자로 보고, 글자를 키우고 줄 높이를 늘려 상자를 아래까지 채운다.
    체크 줄 아래의 시작 높이를 돌려준다."""
    rect(s, x, y, w, h, FRAME, round_=True)
    if tall:
        rect(s, x + 54864, y + 38100, w - 109728, 483108, 'DCE9F7')
        rect(s, x + 146304, y, 301752, 448056, NAVY, prst='flowChartOffpageConnector')
        _mid(put(s, 'bold14', x + 502920, y + 87630, w - 640080, 384048, head or 'ㅇ', size=14, color=NAVY))
        rect(s, x + 45720, y + 557784, w - 91440, h - 603504, INNER, round_=True)
        yy = y + 640080
    else:
        rect(s, x + 54864, y + 64008, w - 109728, 384048, 'DCE9F7')
        rect(s, x + 146304, y, 301752, 448056, NAVY, prst='flowChartOffpageConnector')
        _mid(put(s, 'bold14', x + 521208, y + 64008, w - 640080, 384048, head or 'ㅇ', size=14, color=NAVY))
        rect(s, x + 45720, y + 521208, w - 91440, h - 566928, INNER, round_=True)
        yy = y + 603504
    if checks is None:
        yy += check(s, x + 100584, yy, min(w - 201168, 3840480), 'ㅇ')
    elif fill and checks:
        avail = y + h - 109728 - yy; cw = w - 201168; n = len(checks)
        for sz in (CHECK_PT,):                              # 글자 크기는 고정하고 줄 높이만 늘려 상자를 채운다
            hs = [check_h(t, cw, sz) for t in checks]
            if sum(hs) + CHECK_GAP * (n - 1) <= avail: break
        extra = max(0, (avail - sum(hs) - CHECK_GAP * (n - 1)) // n)
        for t, h0 in zip(checks, hs):
            yy += check(s, x + 100584, yy, cw, t, sz, h=h0 + extra)
    else:
        for t in checks:
            yy += check(s, x + 100584, yy, w - 201168, t, CHECK_PT)
    return yy


def _mid(sh):
    tf = sh.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_top = tf.margin_bottom = Emu(0)
    return sh


CHECK_GAP = 64008
CHECK_PT = 14                                        # 체크 줄 글자 크기(모든 쪽에서 같음)
TABLE_PT = 12                                        # 표 글자 크기(모든 쪽에서 같음)
DRAW_PT = 11                                         # 도형 그림 안 글자 크기


def check_h(text, w, size):
    """체크 줄 하나의 높이(글자 크기와 줄 수에 맞춤)."""
    import math
    wid = sum(1.0 if ord(c) > 0x2E7F else 0.55 for c in text) * size * 12700
    lines = max(1, math.ceil(wid / ((w - 457200) * 0.80)))
    return int((lines * size * 1.32 + 8) * 12700)


def check(s, x, y, w, text, size=12, h=None):
    """체크 줄 하나. 글이 길면 줄 수만큼 높이를 늘린다. 차지한 높이(간격 포함)를 돌려준다."""
    h = h or check_h(text, w, size)
    D = 265176
    rect(s, x, y, w, h, 'FFFFFF', line='B6BCC6', round_=True)
    rect(s, x + 27432, y + (h - D) // 2, D, D, NAVY, prst='ellipse')
    _mid(put(s, 'bold14', x + 27432, y + (h - D) // 2, D, D, '✓', size=10, color='FFFFFF', align=PP_ALIGN.CENTER))
    _mid(put(s, 'body', x + 347472 - 9144, y - 19304, w - 420624, h, text, size=size, color=INK))
    return h + CHECK_GAP


def dot(s, x, y, text, w=6400800):
    put(s, 'bold14', x, y, w, 301752, '● ' + text, size=14, color=NAVY)


def conclusion(s, text, y=5806440):
    rect(s, L, y, W, 466344, NAVY, round_=True)
    put(s, 'bold14', L + 182880, y + 82296, W - 365760, 301752, text, size=14, color='FFFFFF')


def divider(roman, name, desc):
    s = new(0)
    bg = S[24]._element.cSld.find('{http://schemas.openxmlformats.org/presentationml/2006/main}bg')      # 맺음 슬라이드와 같은 남색 바탕
    if bg is not None:
        s._element.cSld.insert(0, copy.deepcopy(bg))
    put(s, 'end1', L, 2286000, W, 822960, roman, color='9DBEDD')
    put(s, 'end1', L, 3108960, W, 822960, name)
    put(s, 'end2', L, 4023360, W, 457200, desc)
    return s


def tbl(slide, rows, widths, x=L, y=1737360, w=W, row_h=420000, size=12, head_fill=HEAD, first_col_bold=True, tight=False, bold_cols=()):
    n, m = len(rows), len(rows[0])
    short = [all(len(str(r[j]).replace('\n', '')) <= 8 for r in rows[1:]) for j in range(m)]
    gt = slide.shapes.add_table(n, m, Emu(x), Emu(y), Emu(w), Emu(row_h * n)).table
    tot = float(sum(widths))
    for j, wd in enumerate(widths):
        gt.columns[j].width = Emu(int(w * wd / tot))
    tblPr = gt._tbl.tblPr
    for a in ('bandRow', 'firstRow'):
        tblPr.set(a, '0')
    sid = tblPr.find(NS + 'tableStyleId')
    if sid is not None:
        sid.text = '{5940675A-B579-460E-94D1-54222C63F5DA}'       # 테두리만 있는 표 스타일
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            v = OVT.get(_ovn(str(v)), v)
            c = gt.cell(i, j); c.vertical_anchor = MSO_ANCHOR.MIDDLE
            if tight:
                c.margin_top = c.margin_bottom = Emu(18288)
            c.fill.solid(); c.fill.fore_color.rgb = RGBColor.from_string(head_fill if i == 0 else 'FFFFFF')
            tf = c.text_frame; tf.word_wrap = True
            for k, ln in enumerate(str(v).split('\n')):
                para = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                para.alignment = PP_ALIGN.CENTER if (i == 0 or (j == 0 and first_col_bold) or j in bold_cols or short[j]) else PP_ALIGN.LEFT
                r = para.add_run(); r.text = ln
                r.font.name = FONT; r.font.size = Pt(size); r.font.bold = (i == 0 or (j == 0 and first_col_bold) or j in bold_cols)
                r.font.color.rgb = RGBColor.from_string(NAVY if i == 0 else INK)
                rPr = r._r.get_or_add_rPr()
                for tag in ('ea', 'cs'):
                    f = rPr.find(NS + tag)
                    if f is None:
                        f = rPr.makeelement(NS + tag, {}); rPr.append(f)
                    f.set('typeface', FONT)
    return gt


def set_text(shape, text):
    rs = [r for p in shape.text_frame.paragraphs for r in p.runs]
    rs[0].text = text
    for r in rs[1:]:
        r.text = ''


# ------------------------------------------------------------------ 표지와 목차(기준 슬라이드를 고쳐 씀)
cover, toc, thanks = S[0], S[1], S[24]
for sh in cover.shapes:
    if sh.name == 'Text 5': set_text(sh, '최종보고회')
    if sh.name == 'Text 11': set_text(sh, '2026. 12. 9.')
T = {'Text 2': '발표 순서', 'Text 4': '과업개요, 과업 항목별 수행 결과, 향후 추진계획의 순서로 발표',
     'Text 7': '과업개요', 'Text 11': '사업수행 결과', 'Text 15': '향후 추진계획'}
for sh in toc.shapes:
    if sh.name in T: set_text(sh, T[sh.name])
MULTI = {'Text 8': ['목적 및 배경, 과업범위,', '추진 일정, 수행조직'], 'Text 12': ['과업 4개 분야,', '세부 항목 12개의 수행 결과'], 'Text 16': ['향후 연구개발 방향과', '추진 계획(안)']}
for sh in toc.shapes:
    if sh.name in MULTI:
        ps = sh.text_frame.paragraphs
        for p, t in zip(ps, MULTI[sh.name]):
            p.runs[0].text = t
            for r in p.runs[1:]: r.text = ''
        for p in ps[len(MULTI[sh.name]):]:
            for r in p.runs: r.text = ''

_t10 = [sh for sh in cover.shapes if sh.name == 'Text 10'][0]
_e = copy.deepcopy(_t10._element); _t10._element.addnext(_e)
_new = [sh for sh in cover.shapes if sh._element is _e][0]
for sh in cover.shapes:
    if sh.name == 'Text 9': set_text(sh, '발주기관  ┃  한국수력원자력(주)')
    if sh.name == 'Text 11': sh.top = Emu(5634000)
set_text(_t10, '수행기관  ┃  국민대학교 산학협력단')
_new.top = Emu(5132040); set_text(_new, '연구책임자  ┃  신주영')
for sh in list(cover.shapes):
    if sh.name == 'Text 7': sh._element.getparent().remove(sh._element)      # 표지의 '(작성 템플릿)' 글은 두지 않는다
order = [cover]
# 목차: 참고 발표자료와 같은 배치(왼쪽 색 면에 '목 차', 오른쪽에 장 목록)
s = new(0)
rect(s, 0, 0, 3767328, 6858000, NAVY)
rect(s, 0, 1143000, 3767328, 27432, '9DBEDD')
put(s, 'end1', 0, 1554480, 3767328, 822960, '목   차')
TOC = [('Ⅰ.', '과업개요', '목적 및 배경, 과업범위, 추진 경과, 수행조직'), ('Ⅱ.', '과업 수행 내용', '과업 4개 분야, 세부 항목 12개의 수행 내용'),
       ('Ⅲ.', '적용성 검토', '시범 구성과 현장 시연'), ('Ⅳ.', '연구개발 추진 방향', '후속 연구개발 방향과 로드맵(안)')]
for k, (ro, nm, ds) in enumerate(TOC):
    y = 1005840 + k * 1280160
    put(s, 'bold14', 4480560, y, 1005840, 548640, ro, size=30, color=BLUE)
    put(s, 'bold14', 5486400, y + 54864, 6000000, 457200, nm, size=24, color=NAVY)
    put(s, 'sub', 5486400, y + 548640, 6000000, 301752, ds, size=14)
    rect(s, 4480560, y + 969264, 7040880, 9144, 'B6BCC6')
order.append(s)

MEMO = {}                                            # 슬라이드 순번(0부터) -> 메모 글
# ================================================================== Ⅰ 과업개요
order.append(divider('Ⅰ', '과업개요', '목적 및 배경, 과업범위, 추진 경과, 수행조직'))
C1 = 'Ⅰ. 과업개요'
# --- 1. 목적 및 배경 (1): 과업 기본 정보 (이름표 + 내용 띠 + 점선)
s = page(C1, '1. 목적 및 배경')
INFO = [('과업명', '댐 운영 의사결정 프레임워크 구축 자문 용역', NAVY), ('발주기관', '한국수력원자력(주)', BLUE), ('수행기관', '국민대학교 산학협력단', NAVY),
        ('과업기간', '2026. 07. 23. ~ 2027. 01. 22. (착수 후 6개월, 12월 조기 준공 예정)', BLUE), ('책임연구원', '국민대학교 신주영 교수', NAVY)]
for k, (lab, val, col) in enumerate(INFO):
    y = 1234440 + k * 978408
    rect(s, 696000, y, 10800000, 476717, PALE, round_=True)
    rect(s, 681832, y - 9047, 1526573, 476717, col, round_=True)
    _mid(put(s, 'bold14', 681832, y - 9047, 1526573, 476717, lab, size=16, color='FFFFFF', align=PP_ALIGN.CENTER))
    _mid(put(s, 'bold14', 2208405, y, 9287595, 476717, val, size=16, color=INK, align=PP_ALIGN.CENTER))
    rect(s, 696000, y + 722376, 10800000, 9144, 'FFFFFF', line='9AA3AF', dash=True)
order.append(s)
# --- 1. 목적 및 배경 (2): 용역 규격서의 '현황 및 필요성'과 '최종목표'
s = page(C1, '1. 목적 및 배경', '목적 및 배경', '1.')
BG = [('댐 운영 판단에 쓰이는 비정형 자료를 의사결정에 연결하는 체계의 부재',
       ['댐 운영은 수문 데이터뿐만 아니라 과거의 운영 경험, 매뉴얼, 관련 법령 등 비정형 데이터에 대한 종합적 판단이 필수적',
        '이를 정형화해 의사결정에 연결하는 모델·시스템이 부재']),
      ('sLLM 기반 스마트 의사결정 체계에 대한 수요',
       ['sLLM 기반 스마트 의사결정 체계를 통해 비숙련 운영자를 보조',
        '방류 시점을 정밀하게 제어하여 수력발전 효율을 높이는 운영 효율화 기술에 대한 수요가 높음']),
      ('운영 매뉴얼과 수문 데이터의 통합 분석 필요',
       ['텍스트 형태의 운영 매뉴얼과 수치 기반의 수문 데이터를 통합 분석',
        '위기 상황 발생 시 담당자에게 즉각적인 가이드라인을 제시하여 인적 오류를 최소화'])]
y = TOP + 18288
for hd, subs in BG:
    put(s, 'bold14', L + 91440, y, W - 182880, 320040, '● ' + hd, size=16, color=NAVY); y += 384048
    for t in subs:
        put(s, 'body', L + 457200, y, W - 594360, 301752, '▪  ' + t, size=14, color=INK); y += 338328
    y += 118872
rect(s, L + 91440, 5285232, W - 182880, 822960, 'EEF1F5')
rect(s, L + 91440, 5230368, 1413050, 932688, BLUE, prst='homePlate')
_mid(put(s, 'bold14', L + 91440, 5230368, 1234440, 932688, '목 표', size=17, color='FFFFFF', align=PP_ALIGN.CENTER))
_mid(put(s, 'bold14', L + 1691640, 5285232, W - 1965960, 822960, 'sLLM 기반 댐 운영 의사결정 및 발전 최적화 프레임워크 구축을 위한 기술적 타당성 검토', size=15, color=INK))
order.append(s)
# --- 2. 과업범위: 번호 띠 + ● 과업범위 + 표(용역 규격서의 용역 적용범위)
s = page(C1, '2. 과업범위', '과업범위', '2.')
SC = [('과업 목표', ['댐 및 수력발전 운영을 위한 생성형 AI 기술 도입 방안의 연구개발 기획 방향 마련']),
      ('기술 역무', ['■ 국내외 기술 트렌드 조사', '수자원 분야 사례 조사, 국내 운영 여건 조사, 적용 기술요소 및 모델 제안', '',
                 '■ LLM 활용 데이터 파이프라인 조사', '수집 경로 조사, 온톨로지·메타데이터 설계방안 조사, RAG-LLM 통합 파이프라인(안) 제시', '',
                 '■ sLLM 후보군 평가 방향', '후보 모델 조사, 모델 구조 및 특성 검토, 후보군 적용방안 제시', '',
                 '■ 도메인 특화 성능 향상 전략', 'RAG 기반 적용방안 조사, 경량 미세조정 방식 검토, 성능 향상 전략 제시']),
      ('기타 역무', ['용역 공정관리 및 월간 진도보고, 각종 회의 및 보고서, 기술 및 학술자문'])]
g = tbl(s, [[a, '\n'.join(b)] for a, b in SC], [16, 84], y=TOP + 54864, row_h=700000, size=14, head_fill='FFFFFF')
for i, hh in enumerate((640080, 3246120, 640080)):
    g.rows[i].height = Emu(hh)
    c0 = g.cell(i, 0); c0.fill.solid(); c0.fill.fore_color.rgb = RGBColor.from_string(NAVY)
    for r in c0.text_frame.paragraphs[0].runs:
        r.font.size = Pt(16); r.font.bold = True; r.font.color.rgb = RGBColor.from_string('FFFFFF')
    c1 = g.cell(i, 1); c1.margin_left = Emu(228600)
    for pp in c1.text_frame.paragraphs:
        pp.alignment = PP_ALIGN.LEFT
        head = pp.runs[0].text.startswith('■')
        if i == 1 and not head: pp.runs[0].text = '      ' + pp.runs[0].text
        for r in pp.runs:
            r.font.bold = head; r.font.size = Pt(15 if head or i != 1 else 14)
            r.font.color.rgb = RGBColor.from_string(NAVY if head else INK)
order.append(s)
# --- 3. 공정률: ● 추진 계획 + 공정표(계획과 실적, 12월 조기 준공 반영)
s = page(C1, '3. 추진 경과')
dot(s, L, 859536, '추진 계획')
PLAN_C, ACT_C, RED = '8A94A3', BLUE, 'C0392B'
for k, (col, t) in enumerate(((PLAN_C, '계획'), (ACT_C, '실적(12월 조기 준공 반영)'), (RED, '최종보고회'))):
    x = 2272283 + (0, 1097280, 3566160)[k]
    rect(s, x, 888044, 384048, 118872, col)
    put(s, 'sub', x + 438912, 859536, 2377440, 283464, t, size=12)
M = ["'26.8", "'26.9", "'26.10", "'26.11", "'26.12", "'27.1"]
# (이름, 계획한 달, 실적 달) : 달은 1('26.8)~6('27.1). 분야 줄은 None
SCH = [('1. 국내외 기술 트렌드 조사', None, None), ('수자원 분야 사례 조사', [1], [1]), ('국내 운영 여건 조사', [1], [1]), ('적용 기술요소 및 모델 제안', [2, 3], [2, 3]),
       ('2. LLM 활용 데이터 파이프라인 조사', None, None), ('수집 경로 조사', [2], [2]), ('온톨로지·메타데이터 설계방안 조사', [2], [2]), ('RAG-LLM 통합 파이프라인(안) 제시', [3, 4], [3, 4]),
       ('3. sLLM 후보군 평가 방향', None, None), ('후보 모델 조사', [3], [3]), ('모델 구조 및 특성 검토', [3, 4], [3, 4]), ('후보군 적용방안 제시', [5], [5]),
       ('4. 도메인 특화 성능 향상 전략', None, None), ('RAG 기반 적용방안 조사', [4], [4]), ('경량 미세조정 방식 검토', [4, 5], [4, 5]), ('성능 향상 전략 제시', [6], [5]),
       ('5. 최종 보고서 작성', None, None), ('최종 보고서 작성', [5, 6], [4, 5]), ('최종보고회(12. 9.), 조기 준공(12월)', 'mark', None)]
GY, RH = 1179576, 259080                                        # 공정표는 표 대신 도형으로 그려 막대 위치가 어긋나지 않게 한다
NW = int(W * 0.40); CW = (W - NW) // 6; X0 = L + NW
GL = '9AA3AF'


def gcell(x, y, w, fill, text=None, bold=False, align=PP_ALIGN.CENTER, indent=0, color=INK):
    r = rect(s, x, y, w, RH, fill, line=GL); r.line.width = Pt(0.5)
    if text:
        _mid(put(s, 'bold14' if bold else 'body', x + 64008 + indent, y, w - 128016 - indent, RH, text, size=11, color=color, align=align, bold=bold))


gcell(L, GY, NW, 'C9D9EE', '과업 내용', bold=True, color=NAVY)
for j, m in enumerate(M):
    gcell(X0 + j * CW, GY, CW, 'C9D9EE', m, bold=True, color=NAVY)
span = lambda ms: (X0 + (min(ms) - 1) * CW, (max(ms) - min(ms) + 1) * CW)
for i, (n, pl, ac) in enumerate(SCH, 1):
    y = GY + i * RH
    grp = pl is None
    gcell(L, y, NW, PALE if grp else 'FFFFFF', n, bold=grp, align=PP_ALIGN.LEFT, indent=0 if grp else 274320)
    for j in range(6):
        gcell(X0 + j * CW, y, CW, 'E5E7EB' if j == 5 else (PALE if grp else 'FFFFFF'))
    if grp:
        kids = []
        for n2, pl2, ac2 in SCH[i:]:
            if pl2 is None: break
            if pl2 != 'mark': kids += ac2
        x, w = span(kids); rect(s, x, y + 91440, w, 76200, NAVY)
    elif pl == 'mark':
        rect(s, X0 + 4 * CW + 18288, y + 45720, CW - 36576, 82296, RED)
    else:
        x, w = span(pl); rect(s, x + 18288, y + 45720, w - 36576, 64008, PLAN_C)
        x, w = span(ac); rect(s, x + 18288, y + 128016, w - 36576, 91440, ACT_C)
order.append(s)
# --- 4. 수행조직: 번호 띠 + 조직도 + 분야별 표 2개
s = page(C1, '4. 수행조직', '사업수행 조직 구성', '4.')
CX, OW = L + W // 2, 3200400
y = TOP - 45720
for k, (hd, val) in enumerate([('발 주 처', '한국수력원자력(주)'), ('수 행 기 관', '국민대학교 산학협력단'), ('책임연구원(1인)', '신주영 교수')]):
    rect(s, CX - OW // 2, y, OW, 301752, NAVY)
    _mid(put(s, 'bold14', CX - OW // 2, y, OW, 301752, hd, size=14, color='FFFFFF', align=PP_ALIGN.CENTER))
    rect(s, CX - OW // 2, y + 301752, OW, 356616, 'E5E7EB')
    _mid(put(s, 'bold14', CX - OW // 2, y + 301752, OW, 356616, val, size=15, color=INK, align=PP_ALIGN.CENTER))
    y += 658368
    rect(s, CX - 6350, y, 12700, 118872, NAVY); y += 118872
TW = (W - 274320) // 2
XA, XB = L, L + W - TW
rect(s, XA + TW // 2, y - 6350, XB - XA, 12700, NAVY)
for x in (XA, XB):
    rect(s, x + TW // 2 - 6350, y, 12700, 146304, NAVY)
ty = y + 146304
for x, hd, rows in ((XA, '수자원 분야 (과업 1·2)', [['책임연구원', '신주영', '수공학 박사', '용역 총괄, 댐 운영 의사결정 및\n수자원 분야 기술 검토'], ['연구보조원', '문경민', '수공학 학사', '데이터 파이프라인·온톨로지\n조사 지원']]),
                    (XB, '인공지능 분야 (과업 3·4)', [['공동 책임연구원', '김장호', '인공지능 박사', 'sLLM 후보군 평가,\n모델 구조·특성 검토'], ['연구보조원', '황솔희', '인공지능 학사', 'sLLM 후보 모델 조사·비교 지원']])):
    g = tbl(s, [[hd, '', '', ''], ['구분', '성명', '전공 · 학위', '담당 업무']] + rows, [20, 14, 24, 42], x=x, y=ty, w=TW, row_h=420000, size=12, head_fill='C9D9EE')
    g.cell(0, 0).merge(g.cell(0, 3))
    for r in g.cell(0, 0).text_frame.paragraphs[0].runs: r.font.size = Pt(15)
    g.rows[2].height = g.rows[3].height = Emu(777240)
    for j in range(4):
        c = g.cell(1, j); c.fill.solid(); c.fill.fore_color.rgb = RGBColor.from_string(PALE)
        for pp in c.text_frame.paragraphs:
            pp.alignment = PP_ALIGN.CENTER
            for r in pp.runs: r.font.bold = True; r.font.color.rgb = RGBColor.from_string(NAVY)
    for i in (2, 3):
        for j in (1, 2, 3):
            for pp in g.cell(i, j).text_frame.paragraphs: pp.alignment = PP_ALIGN.CENTER
order.append(s)

# ================================================================== Ⅱ 과업 수행 내용
order.append(divider('Ⅱ', '과업 수행 내용', '과업 4개 분야, 세부 항목 12개의 수행 내용'))
ITEMS = [('1. 국내외 기술 트렌드 조사', ['1-1 수자원 분야 사례 조사', '1-2 국내 운영 여건 조사', '1-3 적용 기술요소 및 모델 제안']),
         ('2. LLM 활용 데이터 파이프라인 조사', ['2-1 수집 경로 조사', '2-2 온톨로지·메타데이터 설계방안 조사', '2-3 RAG-LLM 통합 파이프라인(안) 제시']),
         ('3. sLLM 후보군 평가 방향', ['3-1 후보 모델 조사', '3-2 모델 구조 및 특성 검토', '3-3 후보군 적용방안 제시']),
         ('4. 도메인 특화 성능 향상 전략', ['4-1 RAG 기반 적용방안 조사', '4-2 경량 미세조정 방식 검토', '4-3 성능 향상 전략 제시'])]
C2 = 'Ⅱ. 과업 수행 내용'
PY, PH = TOP - 45720, 4754880
HW = (W - 182880) // 2
XR = L + HW + 182880
HEADC = 'C9D9EE'
FIGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'project_khnp', 'final_report', 'figures')
KFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'project_khnp')
_tn, _fn = [0], [0]


def ftbl(s, rows, widths, x, y, w, avail, sizes=(15, 14, 13, 12, 11), bold_cols=()):
    """표를 높이 avail에 맞춰 채운다. 내용이 들어가는 가장 큰 글자 크기를 고르고 행 높이는 줄 수에 비례해 나눈다."""
    import math
    tot = float(sum(widths)); n = len(rows)
    def need(sz):
        out = []
        for r in rows:
            ln = 1
            for j, v in enumerate(r):
                cw = w * widths[j] / tot - 182880
                for part in str(v).split('\n'):
                    tw = sum(1.0 if ord(c) > 0x2E7F else 0.55 for c in part) * sz * 12700
                    ln = max(ln, sum(max(1, math.ceil(sum(1.0 if ord(c) > 0x2E7F else 0.55 for c in p) * sz * 12700 / (cw * 0.86))) for p in str(v).split('\n')))
            out.append(int((ln * sz * 1.25 + 5) * 12700))
        return out
    sz = TABLE_PT; hs = need(sz)                         # 글자 크기는 고정. 넘치면 내용을 줄여야 한다
    if sum(hs) > avail: print('  [넘침] 표가 상자보다 큼: %s (%d%%)' % (rows[0][0] + '/' + rows[1][0], 100 * sum(hs) // avail))
    g = tbl(s, rows, widths, x=x, y=y, w=w, row_h=avail // n, size=sz, head_fill=HEADC, tight=True, bold_cols=bold_cols)
    extra = max(0, avail - sum(hs)) // n
    for i, h0 in enumerate(hs):
        g.rows[i].height = Emu(h0 + extra)
    return g


def tcap(s, x, y, w, text):
    _tn[0] += 1
    put(s, 'bold14', x, y, w, 283464, '표 %d. %s' % (_tn[0], text), size=12, color=NAVY, align=PP_ALIGN.CENTER)


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from final_report_drawings import DRAWN                      # 최종보고서의 직접 그린 그림(도형 목록)을 슬라이드 도형으로 다시 그린다
from final_report_drawings6 import DRAWN6
DRAWN = dict(DRAWN); DRAWN.update(DRAWN6)
DRAWN['s23_pipeline'] = DRAWN6['s23_pipeline_deck']; DRAWN['s23_pipeline_demo'] = DRAWN6['s23_pipeline_demo']         # 사용자 질의가 질의응답 단계로 들어오도록 그린 판
from pptx.enum.shapes import MSO_CONNECTOR
LINE_C = '5B6B82'


def arrow(s, x1, y1, x2, y2, width=1.5, head=True, dash=False, color=None):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Emu(int(x1)), Emu(int(y1)), Emu(int(x2)), Emu(int(y2)))
    c.line.color.rgb = RGBColor.from_string(color or LINE_C); c.line.width = Pt(width if not color else 0.5)
    ln = c.line._get_or_add_ln()
    if dash: ln.append(ln.makeelement(NS + 'prstDash', {'val': 'dash'}))
    if head: ln.append(ln.makeelement(NS + 'tailEnd', {'type': 'triangle', 'w': 'med', 'len': 'med'}))
    return c


DSUB = {'⑤ 질문에 필요한 개체에 도달하지 못하면 부족한 관계·속성을 보완': '⑤ 질문과 자료의 범위가 넓어지면 필요한 Class·관계·속성을 추가하여 확장 및 보완'}


def draw(s, key, x, y, w, h):
    """도형 목록(DRAWN[key])을 상자 (x, y, w, h)에 비율대로 맞춰 그린다. 글자 크기는 축척에 맞춘다."""
    sh, DW, DH = DRAWN[key]
    k = min(w / DW, h / DH)
    pt = DRAW_PT
    if 10 * k / 127 < DRAW_PT - 1.2: print('  [주의] 도형 그림이 작아 글자가 찰 수 있음: %s (%.1f)' % (key, 10 * k / 127))
    ox, oy = x + (w - DW * k) / 2, y + (h - DH * k) / 2
    for it in sh:
        if it[0] in ('arrow', 'line'):
            ex = it[5:]; col = [e for e in ex if str(e).startswith('#')]
            arrow(s, ox + it[1] * k, oy + it[2] * k, ox + it[3] * k, oy + it[4] * k, head=it[0] == 'arrow', dash='DASH' in ex, color=col[0].lstrip('#') if col else None)
            continue
        X, Y, Wd, Ht = int(ox + it[1] * k), int(oy + it[2] * k), int(it[3] * k), int(it[4] * k)
        lines = [DSUB.get(l_, l_) for l_ in it[5]]
        if it[0] == 'box':
            r = rect(s, X, Y, Wd, Ht, it[6].lstrip('#'), line=LINE_C); r.line.width = Pt(0.75)
        if lines:
            t = _mid(put(s, 'body', X, Y, Wd, Ht, '\n'.join(lines), size=pt, color=INK, align=PP_ALIGN.CENTER))
            tf = t.text_frame; tf.margin_left = tf.margin_right = Emu(18288); tf.word_wrap = True
            ps = tf.paragraphs
            if it[0] == 'box' and len(ps) > 1:
                for r_ in ps[0].runs: r_.font.bold = True
                for p_ in ps[1:]:
                    for r_ in p_.runs: r_.font.size = Pt(pt)
            elif it[0] == 'text':
                for p_ in ps:
                    for r_ in p_.runs: r_.font.bold = True; r_.font.color.rgb = RGBColor.from_string(NAVY)
                if it[3] <= 10000:                       # 판 이름: 왼쪽 위에 붙인다
                    tf.vertical_anchor = MSO_ANCHOR.TOP; tf.margin_top = Emu(27432)
                    for p_ in ps: p_.alignment = PP_ALIGN.LEFT
    return pt


def fig(s, path, x, y, w, h, caption, src=None):
    """상자(x, y, w, h) 안에 그림을 비율대로 가운데에 놓고 아래에 그림 제목과 자료 줄을 둔다. path가 DRAWN의 이름이면 도형으로 그린다."""
    ch = 283464 + (256032 if src else 0)
    bh = h - ch - 45720
    if path in DRAWN:
        print('  도형 그림 %-14s 글자 %.1fpt' % (path, draw(s, path, x, y, w, bh)))
    else:
        from PIL import Image
        iw, ih = Image.open(path).size
        pw = w; ph = int(pw * ih / iw)
        if ph > bh: ph = bh; pw = int(ph * iw / ih)
        pic = s.shapes.add_picture(path, Emu(x + (w - pw) // 2), Emu(y + (bh - ph) // 2), Emu(pw), Emu(ph))
        pic.line.color.rgb = RGBColor.from_string('B6BCC6'); pic.line.width = Pt(0.75)
    _fn[0] += 1
    put(s, 'bold14', x, y + bh + 45720, w, 283464, '그림 %d. %s' % (_fn[0], caption), size=12, color=NAVY, align=PP_ALIGN.CENTER)
    if src:
        put(s, 'sub', x, y + bh + 45720 + 265176, w, 256032, '자료: ' + src, size=11, align=PP_ALIGN.CENTER)


def full(field, num, name, head, checks, caption, rows, widths, size=12, src=None, csize=13, max_rh=640080, bold_cols=(), label=None, cap_dy=0):
    """상자 하나: 소제목, 체크 줄, 표 제목, 표(, 자료 줄)."""
    s = page(label or C2, field, name, num)
    yy = panel(s, L, PY, W, PH, head, checks, size=csize)
    tcap(s, L + 100584, yy + 9144 + cap_dy, W - 201168, caption)
    ty = yy + 301752
    bottom = PY + PH - 91440 - (265176 if src else 0)
    ftbl(s, rows, widths, L + 100584, ty, W - 201168, bottom - ty, bold_cols=bold_cols)
    if src:
        put(s, 'sub', L + 100584, PY + PH - 338328, W - 201168, 256032, '자료: ' + src, size=11)
    order.append(s)
    return s


def analysis(field, num, name, head, lead, caption, rows, widths, concl):
    """상자 하나: 체크 줄(선정 이유) → 비교 표 → 체크 줄(분석 결과). 분석 결과는 표 아래에 둔다."""
    s = page(C2, field, name, num)
    yy = panel(s, L, PY, W, PH, head, lead)
    cw = W - 201168
    ch = sum(check_h(t, cw, CHECK_PT) + CHECK_GAP for t in concl)
    tcap(s, L + 100584, yy + 9144, cw, caption)
    ty = yy + 301752
    bottom = PY + PH - 91440 - ch
    ftbl(s, rows, widths, L + 100584, ty, cw, bottom - ty)
    y2 = bottom + CHECK_GAP
    for t in concl:
        y2 += check(s, L + 100584, y2, cw, t, CHECK_PT)
    order.append(s)
    return s


def split_fig(field, num, name, lhead, checks, rhead, path, caption, src=None, rows=None, widths=None, tcaption=None, size=12, csize=13, lw=0.5, label=None, ltall=False):
    """왼쪽 상자: 체크 줄(과 표), 오른쪽 상자: 그림. lw는 왼쪽 상자의 폭 비율."""
    s = page(label or C2, field, name, num)
    LW = int((W - 182880) * lw); RX = L + LW + 182880; RW = L + W - RX
    yy = panel(s, L, PY, LW, PH, lhead, checks, size=csize, fill=not rows, tall=ltall)
    if rows:
        tcap(s, L + 100584, yy + 9144, LW - 201168, tcaption)
        ty = yy + 301752
        ftbl(s, rows, widths, L + 100584, ty, LW - 201168, PY + PH - 91440 - ty, sizes=(14, 13, 12, 11))
    panel(s, RX, PY, RW, PH, rhead, [])
    fig(s, path, RX + 137160, PY + 594360, RW - 274320, PH - 685800, caption, src)
    order.append(s)
    return s


def split_chk(field, num, name, lhead, lchecks, rhead, rchecks, size=13):
    s = page(C2, field, name, num)
    panel(s, L, PY, HW, PH, lhead, lchecks, size=size)
    panel(s, XR, PY, HW, PH, rhead, rchecks, size=size)
    order.append(s)
    return s


def stack_fig(field, num, name, head, checks, path, caption, src=None, csize=13, label=None):
    """상자 하나: 체크 줄 아래에 그림을 상자 폭으로 둔다(가로로 긴 그림)."""
    s = page(label or C2, field, name, num)
    yy = panel(s, L, PY, W, PH, head, checks, size=csize)
    fig(s, path, L + 228600, yy + 45720, W - 457200, PY + PH - 91440 - yy - 45720, caption, src)
    order.append(s)
    return s


def mixed(field, num, name, head, checks, tcaption, rows, widths, path, caption, lw=0.42, size=12, csize=13, label=None, src=None):
    """상자 하나: 체크 줄 아래 왼쪽에 표, 오른쪽에 그림."""
    s = page(label or C2, field, name, num)
    yy = panel(s, L, PY, W, PH, head, checks, size=csize)
    TW1 = int((W - 201168) * lw)
    tcap(s, L + 100584, yy + 9144, TW1, tcaption)
    ty = yy + 301752
    ftbl(s, rows, widths, L + 100584, ty, TW1, PY + PH - 91440 - ty, sizes=(14, 13, 12, 11))
    fx = L + 100584 + TW1 + 137160
    fig(s, path, fx, yy + 9144, L + W - 100584 - fx, PY + PH - 91440 - yy - 9144, caption, src)
    order.append(s)
    return s


def quad(field, num, name, cells, size=13):
    """상자 네 개(2×2): cells = [(소제목, [체크 줄...]), ...]"""
    s = page(C2, field, name, num)
    QH = (PH - 137160) // 2
    for k_, (hd, chk) in enumerate(cells):
        panel(s, L if k_ % 2 == 0 else XR, PY + (k_ // 2) * (QH + 137160), HW, QH, hd, chk, size=size, fill=True)
    order.append(s)
    return s


F1, F2 = ITEMS[0][0], ITEMS[1][0]
# ---- 단계 표시: 번호 띠 오른쪽에 조사 → 비교 → 분석 → 도출 → 제시 가운데 지금 쪽의 단계를 진하게 표시
STEPS = ['조사', '비교', '분석', '도출', '제시']
STEP = [None]
_page0 = page


def page(label, title, sub=None, num=None):
    s = _page0(label, title, sub, num)
    _note(s, label)
    if False and STEP[0] is not None and sub:               # 단계 표시는 쓰지 않는다
        cw, ch, gap = 594360, BAR_H - 118872, 100584
        x0 = L + W - 91440 - (5 * cw + 4 * gap)
        for k_, nm_ in enumerate(STEPS):
            x_ = x0 + k_ * (cw + gap); on = k_ == STEP[0]
            rect(s, x_, BAR_Y + 59436, cw, ch, NAVY if on else 'FFFFFF', line=None if on else 'B6BCC6', round_=True)
            _mid(put(s, 'bold14', x_, BAR_Y + 59436, cw, ch, nm_, size=11, color='FFFFFF' if on else '9AA3AF', align=PP_ALIGN.CENTER))
            if k_ < 4:
                _mid(put(s, 'bold14', x_ + cw, BAR_Y + 59436, gap, ch, '›', size=11, color='9AA3AF', align=PP_ALIGN.CENTER))
    return s


def st(k):
    STEP[0] = k


# ---- 발표 노트(말할 내용과 예상 질문). 장 꼬리표별로 쪽이 만들어지는 순서대로 붙인다
NOTES = {
 'Ⅱ. 과업 수행 내용': [
  "[말할 내용] 사례는 세 유형으로 나누어 조사했습니다. RAG는 모델을 다시 학습시키지 않고 문서나 지식그래프, DB에서 찾은 근거를 입력에 넣어 답하게 하는 방식입니다. 도메인 특화 LLM은 분야 자료로 모델을 추가 학습시키는 방식이고, 운영지식 구조화는 분야의 개념과 관계를 온톨로지로 정의하고 자료를 지식그래프로 정리하는 방식입니다. 수자원 분야 사례와 함께 국내의 금융, 법률, 국방, 시설 안전 분야 사례도 조사했습니다.\n[참고] 온톨로지는 개념과 관계의 정의(설계도), 지식그래프(KG)는 그 정의를 실제 자료로 채운 것입니다.",
  "[말할 내용] RAG 유형에서 조사한 사례입니다. 수자원·물 관리, 수리시설과 기술기준, 홍수·재난, 수문 모형 에이전트, 국내 타 분야로 나누었습니다. 근거를 찾는 방법은 네 가지로 구분됩니다. 문서를 검색하는 방법, 지식그래프 조회와 문서 검색을 함께 쓰는 방법, 수위·유량 같은 수치를 DB나 자료 API에서 불러오는 방법, 여러 도구를 단계적으로 호출하는 방법입니다.\n[예상 질문] 댐 운영을 직접 다룬 사례가 있는가? → 방류 승인이나 운영 기준을 대상으로 한 질의응답 사례는 확인하지 못했습니다. 가까운 것은 수리시설 점검, 유역 수자원 관리, 홍수 예보 사례입니다.",
  "[말할 내용] 도메인 특화 LLM 유형에서 조사한 사례입니다. 분야 문헌으로 추가 사전학습을 한 사례, 가중치는 그대로 두고 일부만 학습하는 경량 미세조정 사례, 미세조정에 검색과 지식그래프를 결합한 사례, 검색용 임베딩 모델만 학습한 사례, 여러 모델을 비교·평가한 사례로 나누었습니다.\n[참고] 이 유형의 모델 선정과 미세조정 방식은 과업 3, 4에서 다룹니다.",
  "[말할 내용] 운영지식 구조화 유형에서 조사한 사례입니다. 자료의 유형에 따라 구축 방식이 달랐습니다. 서술형 보고서는 LLM으로 추출하고 온톨로지로 제약했고, DB나 BIM 같은 정형 자료는 대응 규칙으로 온톨로지에 연결했으며, 기준·규정 문장은 개체 인식 모델과 규칙으로 추출했습니다. 저수지 운영 최적화나 수위 예측에 지식그래프를 쓴 사례도 있었습니다.",
  "[말할 내용] RAG 유형에서 구조가 서로 다른 세 사례의 원리입니다. 첫째 사례는 점검자의 질문에 조건이 빠져 있을 때 지식그래프의 경로를 이용해 질문을 되물어 명확하게 만듭니다. 둘째 사례(Han 외, 2026)는 질의의 의도에 따라 지식그래프 조회, 문서 검색, LLM 단독의 세 경로로 나누고, 운영·안전에 관한 질의는 근거를 얻지 못하면 응답을 보류하게 했습니다. 질문 500개에 대한 정확도가 86.4%로 LLM만 쓴 경우의 73.5%보다 높았습니다. 셋째 사례는 정책 문서는 검색하고 실시간 수문 자료는 API로 불러와 함께 답합니다.\n[참고] MRR은 정답이 검색 결과의 몇 번째에 나오는지를 나타내는 지표, RAGAS는 검색 기반 응답의 품질을 재는 평가 틀입니다.",
  "[말할 내용] 도메인 특화 LLM 유형의 세 사례입니다. WaterGPT는 분야 문헌 약 11억 토큰으로 추가 사전학습을 했고 분야 평가 점수는 올랐지만 일반 평가 점수는 내려갔습니다. HydroLLM은 약 8,800쌍의 자료로 크기가 다른 모델 6종을 비교했는데 80억 개 규모 모델이 가장 높았고 320억 개 규모 모델은 과적합했습니다. 셋째 사례는 문서 검색으로 만든 1차 답변을 지식그래프와 대조해 최종 답변을 만들었습니다.\n[예상 질문] 우리도 추가 사전학습을 해야 하는가? → 추가 사전학습에는 10억 토큰 규모의 문서가 필요해 댐 운영 문서의 규모에서는 경량 미세조정이 현실적입니다.\n[참고] 토큰은 모델이 글을 나누어 읽는 단위입니다.",
  "[말할 내용] 운영지식 구조화 유형에서 댐을 다룬 세 사례입니다. DDKG(Huang 외, 2026)는 LLM이 보고서에서 추출·분류한 결과를 온톨로지의 제약으로 점검하고, 어긋난 것은 전문가 검토로 넘겼습니다. OntoDSMS(Zhou 외, 2023)는 계측 자료를 원래의 DB에 그대로 두고 표는 Class, 열은 속성, 행은 개체로 대응시켜 연결했습니다. 셋째 사례는 온톨로지에 맞춘 프롬프트로 보고서에서 개체와 관계를 추출하고 그래프 경로를 따라 결함의 원인을 추론했습니다.\n[예상 질문] 이 온톨로지를 그대로 쓸 수 있는가? → 세 사례의 대상은 결함 진단과 안전 감시입니다. 방류 승인, 운영 기준, 수문 상태는 들어 있지 않아 댐 운영용 온톨로지는 새로 설계했습니다. 설계 방법은 가져왔습니다.",
  "[말할 내용] 사례 조사의 결론입니다. 응답은 검색한 근거에 기반하고 근거가 없으면 답하지 않습니다. 운영지식은 댐 운영을 대상으로 한 온톨로지와 지식그래프로 정리하고, 수위나 방류량 같은 수치는 측정자료 저장소에 둔 채 연결합니다. 생성 모델은 가중치가 공개된 모델을 기관 내부에서 구동하고, 최종 판단은 운영자가 합니다.\n[예상 질문] 왜 문서 검색(일반적인 RAG)이 아니라 지식그래프를 기본으로 하는가? → 댐 운영 질의는 어느 댐의 어느 시점 값인지, 어떤 기준과 승인에 연결되는지처럼 대상과 관계가 분명한 질의가 많아 지식그래프 조회가 정확합니다. 절차서처럼 자주 바뀌는 문서는 문서 검색 경로를 결합하는 방향으로 검토했습니다.",
  "[말할 내용] 11월 26일 한강수력본부 현장방문에서 확인한 내용입니다. 발전은 계획을 세워 전력거래소에 제출하지만, 실제로는 급전 지시와 지방자치단체의 요청, 수위 여건에 따라 관제원이 실시간으로 조정합니다. 수문 자료와 발전 운영 자료는 통합 운영 시스템에서 관리되지만, 계획을 왜 바꿨는지와 같은 판단의 경위는 남지 않습니다. 규정과 실제 운영이 다른 경우가 있고 택할 수 있는 방안이 여럿이라, 판단을 대신하는 기능보다 방안과 유의사항을 제시하는 기능이 필요하다는 의견이 있었습니다. 업무 시스템은 폐쇄망에서 운영됩니다.\n[참고] 조사 내용은 실무자 의견을 정리한 것이므로 '~라는 의견이 있었습니다'로 말합니다. 급전 지시는 전력거래소가 발전기의 가동과 정지를 지시하는 것입니다.",
  "[말할 내용] 현장에서 확인한 사항별로 기술을 적용할 때 고려할 점입니다. 실제 운영은 관제원이 실시간으로 판단하므로, 자료의 정리와 근거 제시를 1단계 범위로 정했습니다. 규정과 실제 운영이 다르므로 규정 조문과 과거 운영 사례를 함께 보여줍니다. 문서가 바뀌고 있으므로 변동이 적은 기준은 지식그래프로, 변동이 잦은 문서는 문서 검색으로 나눕니다. 질의가 짧고 표현이 다양하므로 뜻이 가까운 정도를 계산하는 임베딩 모델을 질의 해석에 함께 쓰는 방향을 검토했습니다. 계산과 예측은 기존 물리 모델을 호출합니다.\n[예상 질문] 판단까지 해 주는 것은 언제 가능한가? → 현 단계는 자료의 정리와 근거 제시까지입니다.",
  "[말할 내용] 사례 조사와 현장 조사의 결과에서 세 가지 기술요소를 정했습니다. 표의 가운데 두 열이 근거가 된 조사 결과입니다. 지식기반 구성은 지식그래프 조회가 정확했다는 사례 결과와, 규정과 운영 사례를 함께 봐야 한다는 현장 조사 결과에서 나왔습니다. 수문자료 연계는 수치를 원래의 저장소에 두고 연결한 사례와, 수문 자료가 통합 운영 시스템에서 관리된다는 점에서 나왔습니다. 운영자 지원체계는 근거가 없으면 응답을 보류한 사례와, 판단은 운영자가 한다는 현장 의견에서 나왔습니다.",
  "[말할 내용] 세 기술요소와 앞의 구성 방향을 계층으로 구성한 아키텍처(안)입니다. 아래의 지식기반 계층에는 지식그래프와 측정자료 저장소, 문서 저장소가 있습니다. 가운데 검색 계층은 질문의 의도와 대상을 파악해 근거를 찾고 근거 묶음으로 정리합니다. 위의 응답 계층에서는 sLLM이 받은 근거 안에서만 답합니다.\n[예상 질문] 사내 LLM(문서 검색 방식)과 무엇이 다른가? → 문서를 찾아 답하는 방식에 더해, 댐·시점·기준·승인 사이의 관계를 지식그래프로 조회하고 수치를 저장소에서 직접 가져온다는 점이 다릅니다. 두 방식은 함께 쓸 수 있습니다.",
  "[말할 내용] 과업 2의 첫 항목입니다. 수문, 기상, 방류 승인 기록, 운영 규정의 공개 경로를 비교했습니다. 수문 자료는 기관마다 조회 조건과 제공 기간이 다르고, 한수원 댐의 과거 이력은 공개 경로에서 제공 범위가 제한됩니다. 또 기관마다 시설 코드 체계가 달라 같은 시설을 잇는 대응표가 필요합니다.",
  "[말할 내용] 한수원 내부 자료의 현황입니다. 11월 26일 현장방문에서 확인한 내용을 그대로 정리했습니다. 수문 자료와 발전 운영 자료는 통합 운영 시스템(WIOS)에서 관리되고, 운영 실적은 일 단위로 보고됩니다. 운영 절차서는 통합 절차서로 정비하는 단계이고, 판단의 경위는 운영 자료에 남지 않습니다. 업무 시스템은 폐쇄망에서 운영됩니다.",
  "[말할 내용] 데이터의 적정 수집 경로(안)입니다. 한수원 내부 자료, 곧 통합 운영 시스템을 주 수집 경로로 하고 공개 자료를 연계해서 씁니다. 한수원 관리 댐의 수문 자료와 발전 운영 자료, 운영 절차서는 내부 자료에서 수집하고, 기상, 방류 승인 기록, 운영 규정, 다른 기관이 제공하는 댐의 수문 자료는 공개 경로에서 가져옵니다. 두 자료는 같은 식별 키로 정리해 연계합니다.\n[참고] 식별 키는 어느 댐의 어느 시점 값인지를 가리키는 대상 코드와 시점입니다.",
  "[말할 내용] 온톨로지 설계를 설명하기 전에 구성요소를 먼저 말씀드립니다. Class는 개념의 종류로 댐, 방류 승인, 운영기준이 여기에 해당합니다. 관계는 Class 사이의 연결이고, 속성은 개체가 갖는 값입니다. Entity는 충주댐처럼 Class에 속하는 개별 대상입니다. 온톨로지가 설계도라면 지식그래프는 설계도대로 실제 자료를 채운 결과입니다.",
  "[말할 내용] 온톨로지를 어떻게 설계할지 세 가지 방법을 조사했습니다. 처음 만드는 절차를 7단계로 제시한 방법론(Noy·McGuinness, 2001), 댐 분야에 적용한 사례, 전문가가 정한 초기 온톨로지를 LLM과 전문가 검토로 넓힌 사례입니다. 표의 마지막 줄이 각 방법에서 우리 설계(안)에 가져온 내용입니다. 질문과 범위를 먼저 정하는 절차, 댐을 중심으로 자료를 연결하는 구조, 초기 온톨로지를 정한 뒤 전문가 검토를 거쳐 확장하는 방식입니다.\n[예상 질문] 기존 댐 온톨로지를 그대로 쓰면 안 되는가? → 기존 온톨로지의 대상은 구조, 계측, 결함입니다. 방류 승인, 운영 기준, 수문 상태에 해당하는 Class가 없어 새로 정의했습니다.",
  "[말할 내용] 댐 운영 온톨로지(안)입니다. Class는 여섯 가지이고 댐을 중심으로 연결됩니다. 수문·기상 상태, 운영행위, 방류 승인, 운영기준이 댐에 연결되고, 이들은 모두 근거자료에 연결되어 값이 어느 자료의 어디에 있는지 추적할 수 있습니다.\n[예상 질문] 한수원 자료에 그대로 쓸 수 있는가? → 공개 자료를 기준으로 만든 초기 판입니다. 내부 자료에 적용할 때에는 댐 사이의 상·하류 관계, 발전 계획과 실제 발전의 구분 같은 항목을 보완하는 방향을 보고서에 적었습니다.",
  "[말할 내용] 앞의 온톨로지(안)는 공개 자료와 운영자의 질문을 범위로 한 초기 온톨로지입니다. 한 번에 모든 개념을 넣지 않고, 질문과 자료의 범위가 넓어질 때 필요한 Class와 관계, 속성을 추가하고 전문가 검토를 거쳐 반영하는 절차로 확장합니다. 댐 사이의 상·하류 관계, 승인 기관과 시설 관리자, 발전 운영은 한수원 내부 자료를 적용하는 단계에서 추가할 대상으로 보았습니다.\n[예상 질문] Class가 여섯 개뿐인 이유는? → 공개 자료 3종과 그 자료로 답할 수 있는 질문을 범위로 정한 초기 판이기 때문입니다. 조사한 사례들도 초기 판을 만든 뒤 전문가 검토로 넓히는 절차를 썼습니다. 변경은 판(버전)으로 관리하고 사유를 기록합니다.",
  "[말할 내용] 메타데이터는 자료 한 건이 어느 대상의, 어느 시점의, 어느 출처의 값인지를 적은 정보입니다. 선행 사례가 무엇을 메타데이터로 두었는지를 식별·연결, 출처·위치, 시점, 값·단위·형식의 네 가지로 비교했습니다. 여러 출처를 통합한 사례는 같은 대상을 가리키는 식별자의 대응을 따로 관리했고, 문서를 다룬 사례는 발행 기관과 시행일 같은 정보를 내용과 구분해 두었습니다.",
  "[말할 내용] 메타데이터 설계요소(안)입니다. 수집 경로 조사에서 확인한 자료의 표기 현황과 선행 사례의 항목을 대조해 다섯 요소를 정했습니다. 표의 오른쪽 열은 각 요소가 온톨로지(안)의 어디에 들어가는지입니다. 식별 키는 개체의 식별 키와 저장소의 조회 키가 되고, 출처 정보는 근거자료 Class가 됩니다.",
  "[말할 내용] 메타데이터 설계요소(안)의 자료 유형에 따라 자료를 세 유형으로 나누어 처리합니다. 구조화 자료는 지식그래프의 개체와 속성으로 옮기고, 수치 시계열은 측정자료 저장소에 둔 채 식별 키로 연결하며, 문서 자료는 값은 지식그래프에, 원문은 문서 저장소에 둡니다. 원본은 고치지 않고 정리한 내용을 기록으로 남깁니다.",
  "[말할 내용] 통합 파이프라인(안)의 앞부분인 지식기반 구축 단계입니다. 앞에서 제시한 수집 경로(안)로 자료를 수집하고, 전처리 체계(안)와 메타데이터 설계요소(안)에 따라 정리한 뒤, 온톨로지 설계(안)에 맞춰 지식그래프를 구성합니다. 수치 시계열과 규정 원문은 외부 저장소에 두고 식별 키로 연결합니다.",
  "[말할 내용] 질의응답 단계입니다. 질문을 해석하고, 근거를 조회하고, 근거를 정리한 뒤 답합니다. sLLM이 맡는 것은 질문 해석과 답변 작성 두 단계뿐이고, 근거를 찾고 정리하는 단계는 정해진 규칙으로 처리합니다. 근거를 찾는 과정에 LLM의 추측이 들어가지 않게 하기 위한 구분입니다.\n[예상 질문] 왜 근거 조회를 LLM에 맡기지 않는가? → 선행 사례에서 LLM 출력의 안정성이 충분하지 않다는 보고가 있었고, 수치와 판정은 정해진 질의와 코드로 처리하고 LLM은 문장 작성만 맡긴 구성이 확인되었습니다.",
  "[말할 내용] 질의 해석과 근거 조회를 어떻게 구성했는지입니다. 질의 해석에서는 질문을 미리 정해 둔 질문 범주 가운데 하나로 정하고, 댐 이름과 기간을 뽑아 범위 안에 있는지 확인합니다. 근거 조회에서는 범주마다 정해 둔 질의 규칙으로 지식그래프를 조회하고, 그 결과의 식별 키로 측정값과 규정 원문을 저장소에서 가져옵니다.\n[예상 질문] 질문 범주에 없는 질문은? → 범위 밖의 질문으로 보고 답할 수 있는 범위를 안내합니다. 범주는 질문과 자료가 늘어나면 온톨로지와 함께 넓힙니다.",
  "[말할 내용] sLLM에 근거를 전달하는 형식과 답할 때의 원칙입니다. 근거는 현재 상태, 과거 이력, 운영 기준, 출처·위치의 구역으로 모으고 항목마다 출처 번호를 붙입니다. 원칙은 네 가지입니다. 받은 근거만 사실로 쓰고 출처 번호를 붙일 것, 비교나 해석은 판단임을 밝힐 것, 근거에 없는 내용은 자료에 없다고 답할 것, 이름이 다른 값으로 바꿔 답하지 않을 것입니다.\n[참고] 이 원칙이 다음 장의 시연 화면에서 '근거'와 '판단'으로 나뉘어 보입니다.",
  "[말할 내용] 앞의 두 부분을 하나로 연결한 통합 파이프라인(안)입니다. 위쪽은 지식기반을 만드는 세 단계이고 아래쪽은 질문에 답하는 네 단계입니다. 지식그래프와 외부 저장소가 두 부분을 잇는 접점입니다."],
 'Ⅲ. 적용성 검토': [
  "[말할 내용] 제시한 온톨로지(안)와 파이프라인(안)이 실제 자료에서 동작하는지 공개 자료로 확인한 시범 구성입니다. 공개 자료 3종으로 댐 4개에 대한 지식그래프와 저장소를 만들었습니다.\n[참고] 생성 모델은 범용 LLM을 썼고, '현재' 값은 저장해 둔 마지막 시각의 값입니다. 실시간 자료와는 연결되어 있지 않습니다.",
  "[말할 내용] 질문 하나가 처리되는 과정의 예입니다. 질문에서 범주와 대상, 기간을 뽑고, 지식그래프에서 운영행위와 방류 승인을 찾고, 그 시각의 측정값을 저장소에서 가져옵니다. 근거에 출처 번호를 붙여 정리한 뒤, 근거와 판단을 나누어 답합니다.",
  "[말할 내용] 시연에 쓸 질문입니다. 질문 범주 여섯 가지에 하나씩, 그리고 두 범주를 이어서 묻는 질문 두 개입니다. 범위는 충주댐 등 댐 4개입니다.",
  "[말할 내용] 지금부터 노트북으로 직접 시연하겠습니다. 화면 왼쪽에 대상 댐과 물어볼 수 있는 질문 종류가 있고, 답변의 출처 번호를 누르면 오른쪽에 근거 원문이 보입니다.\n[참고] 범위 밖의 질문에는 답할 수 있는 범위를 안내하도록 되어 있습니다. 접속이 되지 않으면 준비한 시연 영상으로 대신합니다."],
 'Ⅳ. 연구개발 추진 방향': [
  "[말할 내용] 후속 연구개발의 최종 목표와 추진 원칙입니다. 근거를 제시하는 정보 제공을 넘어, 정보의 확보와 검증, 계산, 모형 실행을 통제된 절차로 연결하는 지원체계를 목표로 합니다. 실제 방류 같은 운영 의사결정과 실행 승인은 운영자와 기존 승인체계에 그대로 둡니다. 원칙은 여섯 가지이며, 핵심은 AI가 스스로 권한을 넓히지 못하게 하고 검증된 범위만 단계적으로 넓힌다는 것입니다.",
  "[말할 내용] 목표 시스템의 구조입니다. 운영자 인터페이스와 Agent Harness 사이에 도메인 특화 LLM과 지식그래프 기반 Context Engineering 계층을 둡니다. 이 계층이 질문의 목적을 해석해 실행계획을 만들고, Agent Harness는 자료, 권한, 입력조건, 검증정책을 확인한 뒤 허용된 도구만 실행합니다.\n[참고] Agent Harness는 AI가 만든 계획을 그대로 수행하지 않고 실행 여부를 검증·통제하는 실행 관리 계층입니다. Context Engineering은 업무에 필요한 정보와 실행조건을 모델에 맞게 구성해 주는 일을 말합니다.",
  "[말할 내용] 지식그래프를 어떻게 확장하는지입니다. 얻으려는 변수·요구정보에서 출발해, 그 정보를 얻는 Action과 그것을 실행하는 Agent·Tool을 차례로 연결합니다. 복합 질문은 Action 사이의 의존관계로 나누고, 앞 단계의 출력이 검증을 통과해야 다음 단계를 실행합니다. WIOS와는 처음에 읽기 전용 또는 모의실행으로 연계합니다.",
  "[말할 내용] 7개년 로드맵입니다. 1단계(1~3년차)는 기반기술 확보, 2단계(4~5년차)는 시스템 지능화, 3단계(6~7년차)는 재귀 학습형 AI입니다. 앞 단계의 성과와 검증 결과가 다음 단계의 착수 근거가 되고, 3단계는 5년차 말 종합평가를 거쳐 조건부로 추진합니다.",
  "[말할 내용] 1단계의 연차별 내용입니다. 1~2년차에 RAG와 도메인 특화 LLM 기반 통합시스템을 개발·구축하고, 3년차에 실제 업무로 검증·고도화하면서 2단계를 위한 확장 Framework 설계와 제한 업무 PoC를 수행합니다.\n[참고] 이번 용역에서 제시한 RAG-sLLM 아키텍처(안)와 통합 파이프라인(안)이 1단계의 출발점입니다.",
  "[말할 내용] 2단계의 연차별 내용입니다. 4년차에 Action 메타모델과 Agent Harness를 개발하고 제한된 업무에 적용합니다. 5년차에 복합 실행경로와 WIOS 모형 연계를 검증하고, 1~5년차 성과를 종합평가하여 3단계 추진 여부와 범위를 정합니다.",
  "[말할 내용] 3단계는 조건부입니다. 5년차 말 종합평가에서 조건을 충족한 경우에만 착수합니다. 검증된 운영기록과 피드백을 학습자료로 만들고, 운영환경과 분리된 곳에서 학습·검증한 뒤 승인된 개선만 단계적으로 반영합니다. 조건을 충족하지 못하면 미추진이나 범위 축소를 검토합니다.",
  "[말할 내용] 기대효과입니다. 운영자의 판단을 대체하거나 인원을 줄이는 것이 아니라, 개인의 역량을 보완하고 반복 업무를 줄이는 데 목적이 있습니다. 신규자의 업무 적응, 야간·고부담 근무의 부담 완화, 의사결정 준비시간 단축, 상황보고와 인수인계 부담 완화, 운영 효율 향상과 위험 저감을 기대합니다. 실제 효과는 현장 실증으로 검증합니다."],
}
_nk = {}


def _note(s, label):
    k = _nk.get(label, 0); _nk[label] = k + 1
    lst = NOTES.get(label, [])
    if k < len(lst):
        s.notes_slide.notes_text_frame.text = lst[k]



NOTES = {}
order[:] = []
# ------------------------------------------------------------------ 1-1 수자원 분야 사례 조사 (이분절: 왼쪽 근거, 오른쪽 그림)
N11 = '수자원 분야 사례 조사'
FIGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'project_khnp', 'deck_figs')
G_, Y_, B_, P_ = '#EAF3E6', '#FDF5E2', '#E6ECF7', '#F5F5F5'


def two(head_l, head_r, name=None, num='1-1', field=None):
    s = page(C2, field or F1, name or N11, num)
    panel(s, L, PY, HW, PH, head_l, [])
    panel(s, XR, PY, HW, PH, head_r, [])
    order.append(s)
    return s, PY + 603504


def card(s, x, y, w, title, body, h=None):
    """사례 묶음 하나: 이름(굵게)과 사례 목록."""
    import math
    cw = (w - 182880) * 1.0
    n = sum(max(1, math.ceil(sum(1.0 if ord(c) > 0x2E7F else 0.55 for c in ln) * 11 * 12700 / cw)) for ln in body.split('\n'))
    h = h or (301752 + n * 204216 + 54864)
    rect(s, x, y, w, h, 'FFFFFF', line='B6BCC6', round_=True)
    put(s, 'bold14', x + 91440, y + 36576, w - 182880, 265176, title, size=13, color=NAVY)
    put(s, 'body', x + 91440, y + 292608, w - 182880, h - 310896, body, size=11, color=INK)
    return h + 45720


def note(s, x, y, w, text, size=11):
    n = text.count('\n') + 1
    put(s, 'body', x, y, w, n * 219456 + 36576, text, size=size, color=INK)
    return n * 219456 + 54864


IX, IW = L + 100584, HW - 201168            # 왼쪽 상자 안쪽
RX2, = (XR + 100584,)


T10 = 10                                              # 이분절 상자 안의 표 글자 크기(과업 3·4와 같음)


def ptbl(s, x, y, w, caption, rows, widths, row_h=205740):
    """상자 안의 표: 표 제목과 표. 차지한 높이를 돌려준다."""
    tcap(s, x, y, w, caption)
    tbl(s, rows, widths, x=x, y=y + 283464, w=w, row_h=row_h, size=T10, tight=True, head_fill='C9D9EE')
    return 283464 + row_h * len(rows) + 64008


def bottom_check(s, x, w, text, extra=0):
    h = check_h(text, w, 13) + extra
    check(s, x, PY + PH - 91440 - h, w, text, CHECK_PT, h=h)
    return PY + PH - 91440 - h - 64008                # 그 위에서 쓸 수 있는 아래 끝


RXI = XR + 100584


def pic(s, path, x, y, w, h):
    """상자(x, y, w, h) 안에 그림만 비율대로 가운데에 둔다(제목은 아래의 표 제목이 대신한다)."""
    from PIL import Image
    iw, ih = Image.open(path).size
    pw = w; ph = int(pw * ih / iw)
    if ph > h: ph = h; pw = int(ph * iw / ih)
    p_ = s.shapes.add_picture(path, Emu(x + (w - pw) // 2), Emu(y + (h - ph) // 2), Emu(pw), Emu(ph))
    p_.line.color.rgb = RGBColor.from_string('B6BCC6'); p_.line.width = Pt(0.75)
DRAWN['s11_rag_types'] = ([
    ('text', 0, 0, 7600, 1600, ['구성']), ('text', 9400, 0, 9800, 1600, ['근거를 찾는 곳']), ('text', 21000, 0, 5200, 1600, ['응답']),
    ('box', 0, 1900, 7600, 3600, ['문서 검색형'], B_), ('arrow', 7600, 3700, 9400, 3700), ('box', 9400, 1900, 9800, 3600, ['문서 저장소', '규정, 매뉴얼, 보고서'], G_), ('arrow', 19200, 3700, 21000, 3700), ('box', 21000, 1900, 5200, 3600, ['LLM'], P_),
    ('box', 0, 6300, 7600, 3600, ['KG 조회형'], B_), ('arrow', 7600, 8100, 9400, 8100), ('box', 9400, 6300, 9800, 3600, ['지식그래프(KG)', '개체와 관계'], Y_), ('arrow', 19200, 8100, 21000, 8100), ('box', 21000, 6300, 5200, 3600, ['LLM'], P_),
    ('box', 0, 10700, 7600, 3600, ['KG·문서 결합형'], B_), ('arrow', 7600, 12500, 9400, 12500), ('box', 9400, 10700, 4800, 3600, ['KG'], Y_), ('box', 14400, 10700, 4800, 3600, ['문서 저장소'], G_), ('arrow', 19200, 12500, 21000, 12500), ('box', 21000, 10700, 5200, 3600, ['LLM'], P_),
    ('box', 0, 15100, 7600, 3600, ['자료 조회형'], B_), ('arrow', 7600, 16900, 9400, 16900), ('box', 9400, 15100, 9800, 3600, ['DB, 실시간 자료', '수위, 유량 등 수치'], '#F8E9E9'), ('arrow', 19200, 16900, 21000, 16900), ('box', 21000, 15100, 5200, 3600, ['LLM'], P_),
], 26200, 18700)

def merge_groups(s):
    """쪽의 마지막 표에서 첫 열이 빈 행을 위 행과 합친다."""
    t = [sh for sh in s.shapes if sh.has_table][-1].table
    n = len(t.rows); i = 1
    while i < n:
        j = i
        while j + 1 < n and t.cell(j + 1, 0).text.strip('  ') == '': j += 1
        if j > i:
            for k in range(i + 1, j + 1): t.cell(k, 0).text = ''
            t.cell(i, 0).merge(t.cell(j, 0)); t.cell(i, 0).vertical_anchor = MSO_ANCHOR.MIDDLE
        i = j + 1



def survey(s, yy, caption, head, groups):
    """조사 사례 표: 한 줄에 사례 하나(출처, 적용 대상). 유형 칸에 편수를 적고, 다 적지 못한 사례는 '외 n편'으로 둔다."""
    rows = [[head, '사례(출처)', '적용 대상']]
    for g, n, cases in groups:
        for k, (c, d) in enumerate(cases):
            rows.append(['%s\n(%d편)' % (g, n) if k == 0 else ' ', c, d])
        if n > len(cases): rows.append([' ', '외 %d편' % (n - len(cases)), ' '])
    avail = PY + PH - 91440 - 45720 - (yy + 283464)
    ptbl(s, IX, yy, IW, caption, rows, [21, 47, 32], row_h=min(228600, (avail - 170000) // len(rows)))
    merge_groups(s)


# ---- RAG 기반 질의응답 (1/2)
s, y0 = two('RAG 기반 질의응답 조사 사례', 'RAG 구성 유형(4종)')
yy = y0 + check(s, IX, y0, IW, '21편을 조사한 결과, 근거를 찾는 곳에 따라 네 가지 구성으로 나뉨', 13)
survey(s, yy, 'RAG 기반 질의응답 조사 사례', '구성 유형', [
    ('문서 검색형', 8, [('WaterRAG(Zhai 외, 2026)', '하수 처리 문헌, 공학 자료'), ('FloodBrain(Colverd 외, 2023)', '홍수 피해 보고서 작성'), ('CrisiSense-RAG(Xiao 외, 2026)', '재난 피해 평가')]),
    ('KG 조회형', 3, [('LSM-KG(Zhang 외, 2025)', '제방 안전 관리'), ('KGL(Yang 외, 2024)', '수리시설 점검'), ('기술기준 QA(Yasuno, 2026)', '하천사방 기술기준')]),
    ('KG·문서 결합형', 5, [('수리 지식 QA(Han 외, 2026)', '저수지, 하천, 홍수 사례'), ('CSKR-LLM(Chen 외, 2026)', '수력·수리 시공 안전 기준'), ('FKG-RAG(Karimanzira 외, 2025)', '홍수 관리, 위험 소통')]),
    ('자료 조회형', 5, [('WaterCopilot(Vickneswaran 외, 2026)', '유역 수자원 관리'), ('IWMS-LLM(He 외, 2025)', '홍수 모의, 수문 자료 조회'), ('FloodSQL-Bench(Liu 외, 2025)', '홍수 자료 DB 질의')])])
fig(s, 's11_rag_types', XR + 137160, y0, HW - 274320, PY + PH - 91440 - y0, '근거를 찾는 곳에 따른 RAG의 구성 유형')

DRAWN['s11_llm_types'] = ([
    ('text', 0, 0, 8200, 1600, ['방식']), ('text', 10000, 0, 7600, 1600, ['학습에 쓰는 자료']), ('text', 19400, 0, 8600, 1600, ['모델에서 바뀌는 부분']),
    ('box', 0, 1900, 8200, 4000, ['추가 사전학습 후', '미세조정'], B_), ('arrow', 8200, 3900, 10000, 3900), ('box', 10000, 1900, 7600, 4000, ['분야 문헌', '질의응답 자료'], G_), ('arrow', 17600, 3900, 19400, 3900), ('box', 19400, 1900, 8600, 4000, ['모델 전체', '두 단계로 학습'], '#F8E9E9'),
    ('box', 0, 6900, 8200, 4000, ['전체 미세조정'], B_), ('arrow', 8200, 8900, 10000, 8900), ('box', 10000, 6900, 7600, 4000, ['질의응답 자료'], G_), ('arrow', 17600, 8900, 19400, 8900), ('box', 19400, 6900, 8600, 4000, ['모델 전체', '가중치를 모두 다시 학습'], '#F8E9E9'),
    ('box', 0, 11900, 8200, 4000, ['경량 미세조정'], B_), ('arrow', 8200, 13900, 10000, 13900), ('box', 10000, 11900, 7600, 4000, ['질의응답 자료'], G_), ('arrow', 17600, 13900, 19400, 13900), ('box', 19400, 11900, 8600, 4000, ['덧붙인 일부', '원래 가중치는 그대로'], Y_),
], 28000, 15900)

# ---- 도메인 특화 LLM (1/2)
s, y0 = two('도메인 특화 LLM 조사 사례', 'LLM 미세조정 방식 유형(3종)')
yy = y0 + check(s, IX, y0, IW, '17편을 조사한 결과, 미세조정 방식은 학습하는 단계와 범위에 따라 \n세 가지로 나뉨', 13)
survey(s, yy, '도메인 특화 LLM 조사 사례', '미세조정 방식', [
    ('추가 사전학습 후\n미세조정', 3, [('WaterGPT(Ren 외, 2024)', '수문·수자원'), ('ClimateGPT(Thulke 외, 2024)', '기후변화'), ('OceanGPT(Bi 외, 2024)', '해양 과학')]),
    ('전체 미세조정', 1, [('HydroAgent(Li 외, 2026)', '수문 모형의 매개변수 보정')]),
    ('경량 미세조정', 13, [('HydroLLM(Kizilkaya 외, 2025)', '수문학'), ('EnvGPT(Zhang 외, 2025)', '환경과학'), ('위험 식별 모델(Liu 외, 2025)', '수리시설 운영 안전'), ('GSI Agent(Wang, 2026)', '우수 관리 시설 점검'), ('보험 업무 모델(정천수, 2024)', '금융(국내)'), ('전장 분석 sLLM(Lee 외, 2025)', '국방(국내)')])])
fig(s, 's11_llm_types', XR + 137160, y0, HW - 274320, PY + PH - 91440 - y0, '학습하는 단계와 범위에 따른 미세조정 방식')

DRAWN['s11_kg_types'] = ([
    ('text', 0, 0, 8200, 1600, ['원자료의 형태']), ('text', 10000, 0, 9600, 1600, ['KG로 옮기는 방법']), ('text', 21400, 0, 6600, 1600, ['결과']),
    ('box', 0, 1900, 8200, 4400, ['DB 정형 자료', '계측·수문 DB'], B_), ('arrow', 8200, 4100, 10000, 4100), ('box', 10000, 1900, 9600, 4400, ['구조 대응', '표, 열, 행을 온톨로지에 대응'], G_), ('arrow', 19600, 4100, 21400, 4100), ('box', 21400, 1900, 6600, 4400, ['KG'], Y_),
    ('box', 0, 7300, 8200, 4400, ['서술형 비정형 자료', '보고서, 기준·규정'], B_), ('arrow', 8200, 9500, 10000, 9500), ('box', 10000, 7300, 9600, 4400, ['추출', '문장에서 대상과 관계를 추출'], G_), ('arrow', 19600, 9500, 21400, 9500), ('box', 21400, 7300, 6600, 4400, ['KG'], Y_),
    ('text', 0, 12500, 28000, 1500, ['지식그래프(KG): 대상을 점으로, 관계를 선으로 이어 둔 자료']),
    ('text', 0, 14000, 28000, 1500, ['온톨로지: 어떤 대상을 어떤 관계로 담을지 미리 정한 틀']),
], 28000, 15500)
DRAWN['s11_kg_concept'] = ([
    ('text', 0, 0, 26000, 1600, ['지식그래프(KG): 대상을 점으로, 관계를 선으로 이어 둔 자료']),
    ('box', 9500, 2600, 7000, 3200, ['댐', '충주댐'], B_),
    ('box', 0, 8200, 7000, 3200, ['운영기준', '홍수기 제한수위'], Y_), ('box', 9500, 8200, 7000, 3200, ['방류 승인', '승인 기록 한 건'], Y_), ('box', 19000, 8200, 7000, 3200, ['수문 상태', '수위, 유입량'], Y_),
    ('arrow', 3500, 8200, 11000, 5800), ('arrow', 13000, 8200, 13000, 5800), ('arrow', 22500, 8200, 15000, 5800),
    ('box', 4750, 13800, 16500, 3200, ['근거자료', '값이 적힌 규정, 승인 문서, 측정자료의 위치'], G_),
    ('arrow', 3500, 11400, 9000, 13800), ('arrow', 13000, 11400, 13000, 13800), ('arrow', 22500, 11400, 17000, 13800),
    ('text', 0, 18000, 26000, 1600, ['온톨로지: 어떤 대상을 어떤 관계로 담을지 미리 정한 틀']),
], 26000, 19600)

# ---- 운영지식 구조화 (1/2)
s, y0 = two('운영지식 구조화 조사 사례', '운영지식 구조화 유형(2종)')
yy = y0 + check(s, IX, y0, IW, '25편을 조사한 결과, 원자료의 형태에 따라 구조화 방식이 두 가지로 \n나뉨', 13)
survey(s, yy, '운영지식 구조화 조사 사례', '원자료의 형태', [
    ('DB 정형 자료', 6, [('OntoDSMS(Zhou 외, 2023)', '댐 계측 DB, 설계 모델'), ('DSAS(Shu 외, 2025)', '아치댐 계측 자료'), ('저수지 운영 KG(Tang 외, 2024)', '저수지 실시간 자료'), ('자료 통합(김건영 외, 2025)', '국방 지휘통제 DB(국내)')]),
    ('서술형 비정형 자료', 19, [('DDKG(Huang 외, 2026)', '결함 댐 안전평가 보고서'), ('결함 진단 KG(Pei 외, 2026)', '중력댐 점검 보고서'), ('KGL(Yang 외, 2024)', '수리시설 점검 보고서'), ('위험 식별 모델(Liu 외, 2025)', '수리시설 점검 기록'), ('홍수 온톨로지(Li 외, 2025)', '홍수 경보, 권고 문서'), ('안전 기준 KG(Chen 외, 2024)', '수리 시공 안전 규정'), ('적합성 검토 KG(Ding 외, 2026)', '수문 설계 기준'), ('위험도 정량화(성지연 외, 2025)', '옹벽 점검 보고서(국내)')])])
fig(s, 's11_kg_types', XR + 137160, y0, HW - 274320, PY + PH - 91440 - y0, '원자료의 형태에 따른 KG 구축 방식')


# ------------------------------------------------------------------ 1-2, 1-3: 칸마다 결론 한 문장과 비교표(과업 3·4와 같은 형태)
CK = 13
HI = 'FDF5E2'


def side(s, x, y0, ck, cap, rows, widths, hi=()):
    yy = y0 + check(s, x, y0, IW, ck, CK)
    avail = PY + PH - 91440 - 45720 - (yy + 283464)
    rh = min(avail // len(rows), 760000)
    hh = 265176; rb = min((avail - hh) // (len(rows) - 1), 780000)
    ptbl(s, x, yy, IW, cap, rows, widths, row_h=rb)
    t = [sh for sh in s.shapes if sh.has_table][-1].table
    t.rows[0].height = Emu(hh)
    for r in hi:
        for c in t.rows[r].cells: c.fill.solid(); c.fill.fore_color.rgb = RGBColor.from_string(HI)


def mapfig(key, heads, rows, lw=12500, rh=3300, hi=()):
    """왼쪽 상자 → 오른쪽 상자 대응 그림을 DRAWN에 넣는다."""
    rx = lw + 1900; rw = 28000 - rx; sh = [('text', 0, 0, lw, 1600, [heads[0]]), ('text', rx, 0, rw, 1600, [heads[1]])]
    y = 1900
    for k, (a_, b_) in enumerate(rows):
        sh += [('box', 0, y, lw, rh, a_ if isinstance(a_, list) else [a_], B_), ('arrow', lw, y + rh // 2, rx, y + rh // 2),
               ('box', rx, y, rw, rh, [b_], Y_ if k in hi else G_)]
        y += rh + 600
    DRAWN[key] = (sh, 28000, y - 600)


def cmp_page(num, name, hl, L_, hr, R_):
    s, y0 = two(hl, hr, name, num)
    side(s, IX, y0, *L_)
    ck, key, cap = R_
    yy = y0 + check(s, RXI, y0, IW, ck, CK)
    fig(s, key, RXI, yy, IW, PY + PH - 91440 - yy, cap)
    return s


mapfig('s12_map', ['현장방문에서 확인한 사항', '고려사항'], [('관제원이 실시간으로 판단', '자료의 정리와 근거 제시를 1단계 범위로 설정'), ('규정의 기준과 실제 운영이 다름', '규정 조문과 과거 운영 사례를 함께 근거로 제시'), ('절차서가 정비 단계로 문서가 바뀜', '변동이 적은 기준은 KG, 변동이 잦은 문서는 문서 검색으로 관리'), ('폐쇄망 운영', '기관 내부에 설치하는 소형 언어모델(sLLM)'), ('통합 운영 시스템이 물리 모델을 보유', '계산과 예측은 기존 물리 모델을 호출하여 근거에 포함')], lw=11000, rh=3000)
mapfig('s13_map_rag', ['댐 운영 자료의 특성', '적합 방식'], [(['서술형 문장', '운영 규정, 매뉴얼, 사후 보고서'], '문서 검색'), (['개체 간 관계', '댐, 운영기준, 방류 승인, 운영 이력'], 'KG 조회'), (['갱신되는 수치', '수위, 유입량, 방류량'], '자료 조회(DB)'), (['관계와 문장이 함께 필요한 질의', '방류 승인 이력과 근거 규정 조문'], 'KG·문서 결합')], lw=16500, rh=3800, hi=(3,))
mapfig('s13_map_kg', ['댐 운영 자료(형태)', '구조화 방식(안)'], [(['운영 규정, 운영기준', '기준·규정 문장'], '조건과 기준값을 대상, 조건, 값으로 구조화'), (['방류 승인, 운영 이력', '문서, 대장'], '댐, 승인, 운영행위의 관계로 연결'), (['수위, 유입량, 방류량', 'DB 정형 자료'], '저장소에 두고 KG의 식별 키로 연결'), (['매뉴얼, 사후 보고서', '서술형 문서'], '원문은 문서 저장소에 두고 KG에 출처를 연결')], lw=10500, rh=3800)
mapfig('s13_map_llm', ['현장 여건', '고려사항'], [('폐쇄망 운영', '기관 내부에 설치할 수 있는 소형 공개 모델(sLLM)'), ('절차서가 정비 단계로 문서가 바뀜', '바뀌는 내용은 검색 근거로 전달'), ('통합 운영 시스템이 물리 모델을 보유', '계산과 예측은 기존 물리 모델을 호출')], lw=11000, rh=3800)
N12 = '국내 운영 여건 조사'

CK = 13
GRAYB, NAVYB, GREENB = 'B8BEC8', '2F5F9E', '5E9C6B'


def bars(s, x, y, w, h, items, vmax, fmt='%s'):
    """막대그래프: items = [(이름, 값, 색)]. 값은 막대 위, 이름은 아래."""
    n = len(items); lab = 548640; top = 256032
    bh = h - lab - top; slot = w // n; bw = int(slot * 0.5)
    rect(s, x, y + top + bh, w, 9144, '6B7280')
    for k, (name, v, col) in enumerate(items):
        hh = int(bh * v / vmax); bx = x + k * slot + (slot - bw) // 2
        rect(s, bx, y + top + bh - hh, bw, hh, col)
        put(s, 'bold14', x + k * slot, y + top + bh - hh - 265176, slot, 256032, fmt % v, size=13, color=INK, align=PP_ALIGN.CENTER)
        put(s, 'body', x + k * slot, y + top + bh + 36576, slot, lab - 36576, name, size=11, color=INK, align=PP_ALIGN.CENTER)


def flow(key, names, hi=()):
    sh = []; n = len(names); bw = (28000 - 1500 * (n - 1)) // n
    for k, nm in enumerate(names):
        x0 = k * (bw + 1500)
        sh.append(('box', x0, 0, bw, 3000, nm if isinstance(nm, list) else [nm], Y_ if k in hi else B_))
        if k < n - 1: sh.append(('arrow', x0 + bw, 1500, x0 + bw + 1500, 1500))
    DRAWN[key] = (sh, 28000, 3000)


NT = 10


def notes(s, x, y, w, lines, draw_=True):
    """설명 줄(▪). 차지한 높이를 돌려준다."""
    import math
    n = sum(max(1, math.ceil(sum(1.08 if ord(c) > 0x2E7F else 0.6 for c in '▪ ' + ln) * NT * 12700 / (w - 36576))) for ln in lines)
    h = int(n * NT * 12700 * 1.55) + 36576
    if draw_: put(s, 'body', x, y, w, h, '\n'.join('▪ ' + ln for ln in lines), size=NT, color=INK)
    return h


def basis(s, x, y, w, rows):
    """선정 근거 줄: (구분, 내용)을 작은 글씨로 나열. 차지한 높이를 돌려준다."""
    h = 237744; tw = 868680
    for k, (tag, txt) in enumerate(rows):
        yy = y + k * (h + 18288)
        rect(s, x, yy, tw, h, B_.lstrip('#'), line='B6BCC6')
        _mid(put(s, 'bold14', x, yy, tw, h, tag, size=10, color=NAVY, align=PP_ALIGN.CENTER))
        _mid(put(s, 'body', x + tw + 54864, yy, w - tw - 54864, h, txt, size=10, color=INK))
    return len(rows) * (h + 18288) + 27432


def keybox(s, x, y, w, title, sub):
    """핵심 정의 상자(과업 3·4의 수식 상자와 같은 형태)."""
    h = 530352
    rect(s, x, y, w, h, 'FDF5E2', line='E3D3A4')
    put(s, 'bold14', x, y + 36576, w, 256032, title, size=13, color=NAVY, align=PP_ALIGN.CENTER)
    put(s, 'body', x, y + 283464, w, 219456, sub, size=10, color=INK, align=PP_ALIGN.CENTER)
    return h + 54864


def effect(hl, hr, how, key, kcap, kb, nl, claim, items, vmax, cap, src, nr, fmt='%s', sec=None):
    """한 쪽: 왼쪽 칸은 원리(핵심 정의, 도식, 용어 설명), 오른쪽 칸은 확인한 결과(막대그래프, 출처, 설명)와 제안."""
    s, y0 = two(hl, hr, *(sec or (N13, '1-3', None)))
    bot = PY + PH - 91440
    nh = notes(s, IX, 0, IW, nl, draw_=False) if nl else 0
    yy = y0
    if how:
        for h_ in how: yy = yy + check(s, IX, yy, IW, h_, CK)
    if kb: yy = yy + keybox(s, IX, yy, IW, *kb)
    fig(s, key, IX, yy, IW, bot - nh - 27432 - yy, kcap)
    if nl: notes(s, IX + 45720, bot - nh, IW - 45720, nl)
    found, propose = claim
    by = y0 + check(s, RXI, y0, IW, found, CK)
    by = by + check(s, RXI, by, IW, propose, CK) + 27432
    bot2 = bot
    SH = 384048
    nh = notes(s, RXI, 0, IW, nr, draw_=False) if nr else 0
    ny = bot2 - nh
    bh_ = ny - 283464 - SH - 27432 - by
    if isinstance(items[0], tuple) and len(items[0]) == 4:      # (작은 제목, 막대들, 최댓값, 표기) 여러 개
        by += 137160; bh_ -= 137160
        cw = IW // len(items); TH = 566928
        for k, (tt, its, vm, fm) in enumerate(items):
            put(s, 'bold14', RXI + k * cw, by, cw, TH, tt, size=10, color=NAVY, align=PP_ALIGN.CENTER)
            bars(s, RXI + k * cw + 91440, by + TH, cw - 182880, bh_ - TH, its, vm, fm)
    else:
        bars(s, RXI + 320040, by, IW - 640080, bh_, items, vmax, fmt)
    _fn[0] += 1
    put(s, 'bold14', RXI, ny - SH - 283464 - 27432, IW, 283464, '그림 %d. %s' % (_fn[0], cap), size=12, color=NAVY, align=PP_ALIGN.CENTER)
    put(s, 'body', RXI, ny - SH - 27432, IW, SH, src, size=10, color=GRAY, align=PP_ALIGN.CENTER)
    if nr: notes(s, RXI + 45720, ny, IW - 45720, nr)
    return s


def wide_fig(num, name, head, ck, key, cap, notes_=None, field=None):
    """한 칸 전체에 체크 한 문장과 그림(, 설명 줄)."""
    s = page(C2, field or F1, name, num)
    yy = panel(s, L, PY, W, PH, head, [ck], size=13)
    bot = PY + PH - 91440
    nh = 0
    if notes_:
        nh = notes(s, L, 0, W - 201168, notes_, draw_=False)
        notes(s, L + 146304, bot - nh, W - 292608, notes_)
    fig(s, key, L + 100584, yy, W - 201168, bot - nh - yy, cap)
    order.append(s)
    return s


Y0 = 1900
_r = []
for k, (g, a_, b_) in enumerate([
        ('업무 절차', ['급전 지시, 지자체 요청, 수위 여건에 따라 관제원이 실시간으로 조정', '홍수기 수문 방류는 홍수통제소와의 협의와 승인을 거쳐 수행'], '자료의 정리와 근거 제시를 1단계 범위로 설정'),
        ('자료 활용', ['수문·발전 운영 자료는 통합 운영 시스템(WIOS)에서 관리', '운영 절차서는 통합 절차서로 정비하는 단계'], '변동이 적은 기준은 KG, 변동이 잦은 문서는 문서 검색으로 관리'),
        ('의사결정', ['규정의 기준과 실제 운영이 다른 경우가 있음', '방안과 유의사항을 제시하는 기능이 필요하다는 의견'], '규정 조문과 과거 운영 사례를 함께 근거로 제시하고 판단은 운영자가 수행'),
        ('시스템 환경', ['업무 시스템은 외부망과 분리된 폐쇄망에서 운영', '통합 운영 시스템이 댐 운영 모의 모델(물리 모델)을 보유'], '기관 내부에 sLLM을 설치하고, 계산과 예측은 기존 물리 모델을 호출')]):
    y = Y0 + k * 3700
    _r += [('box', 0, y, 6000, 3100, [g], B_), ('box', 6600, y, 22400, 3100, a_, '#FFFFFF'), ('arrow', 29000, y + 1550, 30800, y + 1550), ('box', 30800, y, 17200, 3100, [b_], G_)]
DRAWN['s12_wide'] = ([('text', 0, 0, 6000, 1600, ['구분']), ('text', 6600, 0, 22400, 1600, ['현장방문에서 확인한 내용']), ('text', 30800, 0, 17200, 1600, ['기술 적용 시 고려사항'])] + _r, 48000, Y0 + 4 * 3700 - 600)
wide_fig('1-2', N12, '현장방문 조사 결과와 고려사항', '한강수력본부 댐 운영 실무자와의 질의응답으로 확인한 내용에서 기술 적용 시 고려사항을 도출', 's12_wide', '현장방문에서 확인한 내용과 고려사항')
N13 = '적용 기술요소 및 모델 제안'
W_ = '#FFFFFF'; PNL = '#F6F8FB'
DRAWN['f_rag'] = ([
    ('text', 0, 0, 28000, 1400, ['질문(예): 1톤 염소 용기는 어떻게 운반하고 보관해야 하는가']),
    ('text', 0, 1900, 3000, 2600, ['적용 전']),
    ('box', 3200, 1900, 2400, 2600, ['질문'], W_), ('arrow', 5600, 3200, 6600, 3200),
    ('box', 6600, 1900, 6800, 2600, ['LLM', '학습한 내용만 사용'], B_), ('arrow', 13400, 3200, 14400, 3200),
    ('box', 14400, 1900, 7400, 2600, ['응답', '세워서 운반(오답)'], P_),
    ('text', 0, 5200, 3000, 2600, ['적용 후']),
    ('box', 3200, 5200, 2400, 2600, ['질문'], W_), ('arrow', 5600, 6500, 6600, 6500),
    ('box', 6600, 5200, 6800, 2600, ['문서 검색', '임베딩, 재순위화'], Y_), ('arrow', 13400, 6500, 14400, 6500),
    ('box', 14400, 5200, 5800, 2600, ['LLM', '청크와 질문'], B_), ('arrow', 20200, 6500, 21200, 6500),
    ('box', 21200, 5200, 6800, 2600, ['응답', '눕혀서 운반(정답)'], G_),
    ('box', 0, 9200, 6200, 2600, ['문서', '운영 매뉴얼 등'], W_), ('arrow', 6200, 10500, 7400, 10500),
    ('box', 7400, 9200, 2600, 2600, ['청크'], W_), ('box', 10200, 9200, 2600, 2600, ['청크'], Y_), ('box', 13000, 9200, 2600, 2600, ['청크'], W_),
    ('arrow', 11500, 9200, 11500, 7800),
    ('text', 16400, 9200, 11600, 2600, ['청크 단위로 나누어 저장하고', '질문과 가까운 청크를 선별']),
], 28000, 11800)
DRAWN['f_kg'] = ([
    ('text', 0, 0, 28000, 1200, ['질문(예): 설비 조립 전에 주로 점검할 것은 무엇인가']),
    ('box', 0, 1600, 4600, 5300, ['기준 문서', '41종'], Y_), ('arrow', 4600, 4250, 5600, 4250),
    ('box', 5600, 1600, 8600, 1500, ['청크'], W_), ('box', 5600, 3500, 8600, 1500, ['질문과 가까운 청크'], G_), ('box', 5600, 5400, 8600, 1500, ['청크'], W_),
    ('text', 0, 7000, 14200, 1000, ['청크: 문서를 나눈 검색 단위']),
    ('arrow', 14200, 4250, 15400, 4250),
    ('box', 15400, 2750, 12600, 3000, ['LLM 1차 응답', '찾은 청크를 근거로 작성'], B_),
    ('arrow', 21700, 5750, 21700, 9600), ('text', 22000, 6900, 5000, 1000, ['개체 추출']),
    ('box', 8000, 8200, 20000, 6200, [], '#F7FAF5'), ('text', 8000, 8220, 20000, 1100, ['KG: 개체를 관계로 이은 자료']),
    ('box', 19000, 9600, 8500, 2000, ['설비 조립 전'], Y_), ('arrow', 19000, 10600, 16000, 10600), ('text', 16950, 9450, 2000, 1000, ['요구']),
    ('box', 8500, 9600, 7500, 2000, ['볼트와 너트의 맞춤'], G_),
    ('box', 8500, 12400, 5200, 1500, ['개체'], W_), ('box', 15400, 12400, 5200, 1500, ['개체'], W_), ('box', 22300, 12400, 5200, 1500, ['개체'], W_),
    ('line', 12600, 11600, 11100, 12400), ('line', 20000, 11600, 18000, 12400), ('line', 23150, 11600, 24900, 12400),
    ('arrow', 8000, 11200, 6600, 11200),
    ('box', 0, 9600, 6600, 3200, ['LLM 최종 응답', '청크 + KG 관계'], B_),
], 28000, 14400)
effect('검색 방식 선정 및 원리', '적용 효과',
    ('현장은 폐쇄망이고, 규정의 기준과 실제 운영이 다른 경우가 있음',
     '문서와 KG를 함께 쓰는 KG·문서 결합형을 선정'),
    'f_kg', 'KG·문서 결합형의 응답 과정(예: Chen 외, 2026)', None, [
    ],
    ('네 구성 가운데 KG·문서 결합형의 전문가 평점이 가장 높고, 문서 검색을 적용하면 소형 모델의 정답률이 오르는 것을 확인', '근거는 문서 검색과 KG 조회를 결합하여 찾는 구성을 고려'), [
    ('구성별 전문가 평점\n(5점 만점, Chen 외)', [('LLM\n단독', 3.13, GRAYB), ('문서\n검색', 4.32, NAVYB), ('KG\n조회', 4.15, NAVYB), ('KG·문서\n결합', 4.63, GREENB)], 5, '%.2f'),
    ('소형 모델의 정답률\n(%, Zhai 외)', [('단독', 38.8, GRAYB), ('문서 검색\n적용', 64.1, GREENB)], 100, '%.1f')], 0,
    '구성별 전문가 평점과 문서 검색 적용 전후의 정답률',
    '자료: Chen 외(2026), 수력·수리 시공 안전 분야 기준 41종\nZhai 외(2026), 하수 처리 분야 질문 370개, 소형 모델 Llama-3.1-8B', [
    '중간 난이도에서는 문서 검색(4.56)이 결합형(4.44)보다 높음'], '%.2f')

PNL = '#F6F8FB'
GX = '#E3E6EB'
DRAWN['f_llm3'] = ([
    ('text', 0, 0, 6400, 1500, ['방식']), ('text', 7400, 0, 6400, 1500, ['1단계']), ('text', 14800, 0, 6400, 1500, ['2단계']), ('text', 22200, 0, 5800, 1500, ['모델의 가중치']),
    ('box', 0, 1700, 6400, 3000, ['추가 사전학습 후', '미세조정'], B_),
    ('box', 7400, 1700, 6400, 3000, ['분야 문헌', '약 11억 토큰'], W_), ('arrow', 13800, 3200, 14800, 3200),
    ('box', 14800, 1700, 6400, 3000, ['질의응답 자료', '약 10만 쌍'], W_), ('arrow', 21200, 3200, 22200, 3200),
    ('box', 22200, 1700, 5800, 3000, ['전체', '모두 갱신'], Y_),
    ('box', 0, 5300, 6400, 3000, ['전체 미세조정'], B_),
    ('box', 14800, 5300, 6400, 3000, ['질의응답 자료', '답하는 법 학습'], W_), ('arrow', 21200, 6800, 22200, 6800),
    ('box', 22200, 5300, 5800, 3000, ['전체', '모두 갱신'], Y_),
    ('box', 0, 8900, 6400, 3000, ['경량 미세조정', '(LoRA)'], B_),
    ('box', 14800, 8900, 6400, 3000, ['질의응답 자료', '답하는 법 학습'], W_), ('arrow', 21200, 10400, 22200, 10400),
    ('box', 22200, 8900, 3000, 3000, ['W₀', '고정'], GX), ('box', 25200, 8900, 2800, 3000, ['A, B', '학습'], Y_),
], 28000, 11900)
DRAWN['f_kg3'] = ([
    ('text', 0, 1300, 4200, 2400, ['온톨로지', '(틀)']),
    ('box', 4400, 1300, 4500, 2400, ['상위 대상'], W_), ('arrow', 8900, 2500, 10800, 2500), ('text', 9000, 1250, 1900, 1100, ['포함']),
    ('box', 10800, 1300, 4500, 2400, ['대상'], W_), ('arrow', 15300, 2500, 17200, 2500), ('text', 15400, 1250, 1900, 1100, ['가짐']),
    ('box', 17200, 1300, 4500, 2400, ['속성'], W_), ('arrow', 21700, 2500, 23600, 2500), ('text', 21800, 1250, 1900, 1100, ['비교']),
    ('box', 23600, 1300, 4400, 2400, ['요구값'], W_),
    ('arrow', 6650, 3700, 6650, 5300), ('arrow', 13050, 3700, 13050, 5300), ('arrow', 19450, 3700, 19450, 5300), ('arrow', 25800, 3700, 25800, 5300),
    ('text', 0, 5300, 4200, 2400, ['KG', '(채운 내용)']),
    ('box', 4400, 5300, 4500, 2400, ['배수관'], G_), ('arrow', 8900, 6500, 10800, 6500), ('text', 9000, 5250, 1900, 1100, ['포함']),
    ('box', 10800, 5300, 4500, 2400, ['우물관'], G_), ('arrow', 15300, 6500, 17200, 6500), ('text', 15400, 5250, 1900, 1100, ['가짐']),
    ('box', 17200, 5300, 4500, 2400, ['내경'], G_), ('arrow', 21700, 6500, 23600, 6500), ('text', 21800, 5250, 1900, 1100, ['초과']),
    ('box', 23600, 5300, 4400, 2400, ['0.2m'], G_),
    ('arrow', 10700, 9300, 10700, 7700), ('arrow', 23100, 9300, 23100, 7700),
    ('text', 0, 9300, 4200, 3000, ['원자료']),
    ('box', 4400, 9300, 12600, 3000, ['서술형 비정형 자료', '"배수관 내경은 0.2m 초과"'], Y_),
    ('box', 18200, 9300, 9800, 3000, ['DB 정형 자료', '표의 열을 틀의 칸에 대응'], Y_),
], 28000, 12300)
effect('미세조정 방식 선정 및 원리', '적용 효과',
    ('현장은 폐쇄망이고, 운영 절차서는 통합 절차서로 정비하는 단계',
     '세 방식 가운데 다시 학습하는 부담이 작은 경량 미세조정을 선정'),
    'f_llm3', '미세조정 방식별 학습 단계와 가중치(Ren 외, 2024)', None, [
    '가중치: 학습으로 정해지는 모델 내부의 값',
    '경량 미세조정(LoRA): 출력 = W₀·x + B·A·x, A와 B만 학습'],
    ('추가 사전학습 후 미세조정은 분야 평가가 더 오르지만, 일반 평가의 하락 폭도 더 큰 것을 확인', '검색 근거 결합을 기본으로 하고, 경량 미세조정은 단계적으로 적용하는 방향을 고려'), [
    ('분야 평가 상승 폭(점)\n(클수록 좋음)', [('경량\n미세조정', 7.60, NAVYB), ('추가 사전학습\n후 미세조정', 16.91, GRAYB)], 20, '%.2f'),
    ('일반 평가 하락 폭(점)\n(작을수록 좋음)', [('경량\n미세조정', 4.90, NAVYB), ('추가 사전학습\n후 미세조정', 8.26, GRAYB)], 20, '%.2f')], 0,
    '미세조정 방식별 평가 점수의 변화',
    '자료: Ren 외(2024), Water\n분야 평가(EvalWater) 10,202문항, 일반 평가(C-Eval)', [
    '경량 미세조정: 분야 62.05 → 69.65, 일반 59.86 → 54.96',
    '추가 사전학습 후 미세조정: 분야 66.18 → 83.09, 일반 76.31 → 68.05'], '%.2f')
s8 = effect('구조화 방식 선정 및 원리', '적용 효과',
    ('수문·발전 자료는 통합 운영 시스템, 절차는 절차서로 관리',
     '두 형태를 하나의 온톨로지 틀에 채우는 구조화 방식을 선정'), 'f_kg3', '틀에 자료를 채워 KG를 만드는 과정(예: Ding 외, 2026)',
    None, [
    '온톨로지는 대상의 종류와 관계를 정한 틀, KG는 그 틀에 자료를 채운 것',
    'DB 자료는 표의 열을, 서술형 자료는 문장의 대상과 값을 틀에 채움'],
    ('형태별 구조화 방법을 적용하면 분류와 개체 인식 지표가 오르고 조회 시간이 줄어드는 것을 확인', '댐 운영 자료도 형태별로 나누어 KG로 구조화하는 방식을 고려'), [
    ('DB 정형 자료\n조회 시간(초)\n(짧을수록 빠름)', [('DB 질의', 2.72, GRAYB), ('KG 질의', 0.26, GREENB)], 3.2, '%.2f'),
    ('비정형 자료(보고서)\n분류 지표 F1(%)\n(높을수록 정확)', [('기본 모델', 55.65, GRAYB), ('전체 절차', 92.87, GREENB)], 100, '%.2f'),
    ('비정형 자료(기준·규정)\n개체 인식 F1(%)\n(높을수록 정확)', [('기본 모델', 77.6, GRAYB), ('제안 모델', 86.8, GREENB)], 100, '%.1f')], 0,
    '원자료 형태별 구조화 결과',
    '자료: Zhou 외(2023), Huang 외(2026), Ding 외(2026)\n댐 안전 모니터링 DB, 댐 안전 평가 보고서, 수리 사업 보고서의 기준 검토', [
    ], '%.2f')

for sh_ in s8.shapes:                               # 관계 이름은 10pt(사용자가 조정한 크기)
    if sh_.has_text_frame and sh_.text_frame.text.strip() in ('포함', '가짐', '비교', '초과'):
        for p_ in sh_.text_frame.paragraphs:
            for r_ in p_.runs: r_.font.size = Pt(10)
        sh_.top = sh_.top - 24576; sh_.left = sh_.left + 12119
PN_ = '#F6F8FB'
DRAWN['s13_arch_half'] = ([
    ('box', 0, 0, 28000, 4300, [], PN_), ('text', 200, 50, 9000, 1300, ['응답 계층(sLLM)']),
    ('box', 600, 1500, 7200, 2500, ['운영자 판단'], '#FFFFFF'), ('arrow', 9800, 2750, 7800, 2750),
    ('box', 9800, 1500, 7600, 2500, ['근거 기반 응답', '출처 제시'], G_), ('arrow', 19400, 2750, 17400, 2750),
    ('box', 19400, 1500, 8000, 2500, ['sLLM', '기관 내부에 설치'], B_),
    ('arrow', 23400, 7500, 23400, 4000),
    ('box', 0, 5700, 28000, 5300, [], PN_), ('text', 200, 5750, 9000, 1300, ['검색 계층(RAG)']),
    ('box', 600, 7500, 7000, 2500, ['질의 해석', '의도와 대상 파악'], B_), ('arrow', 7600, 8750, 9400, 8750),
    ('box', 9400, 7000, 7400, 1150, ['KG 조회'], G_), ('box', 9400, 8300, 7400, 1150, ['문서 검색'], Y_), ('box', 9400, 9600, 7400, 1150, ['자료 조회'], P_),
    ('arrow', 16800, 8750, 18600, 8750),
    ('box', 18600, 7500, 8800, 2500, ['근거 묶음 구성', '출처와 함께 정리'], B_),
    ('arrow', 13100, 12400, 13100, 11000),
    ('box', 0, 12400, 28000, 4300, [], PN_), ('text', 200, 12450, 9000, 1300, ['지식기반 계층']),
    ('box', 600, 13900, 8600, 2500, ['KG', '개체, 관계, 출처'], G_),
    ('box', 9800, 13900, 8600, 2500, ['문서 저장소', '규정, 매뉴얼, 보고서'], Y_),
    ('box', 19000, 13900, 8400, 2500, ['측정자료 저장소', '수위, 유입량, 방류량'], P_),
    ('text', 23800, 4400, 4000, 1100, ['근거 묶음']), ('text', 13500, 11100, 3000, 1100, ['근거']),
], 28000, 16700)
_d = [('text', 0, 0, 10500, 1300, ['조사 결과(1-1, 1-3)']), ('text', 11100, 0, 10500, 1300, ['현장 여건(1-2)']), ('text', 23400, 0, 10001, 1300, ['도출한 기술요소']), ('text', 35200, 0, 12800, 1300, ['RAG-sLLM 아키텍처(안)'])]
for k, (lay, a_, b_, t_, comp, col) in enumerate([
        ('검색 계층(RAG)', ['RAG 조사', 'KG·문서 결합형이 LLM 단독보다', '전문가 평점이 높음(3.13 → 4.63)'], ['의사결정', '규정의 기준과 실제 운영이', '다른 경우가 있음'],
         ['KG·문서 결합 검색', '문서 검색과 KG 조회로', '근거를 찾음'], ['문서 검색', 'KG 조회', '자료 조회'], Y_),
        ('응답 계층(sLLM)', ['미세조정 조사', '경량 미세조정이 추가 사전학습보다', '일반 평가 하락이 작음(4.90, 8.26)'], ['시스템 환경', '폐쇄망에서 운영', '절차서는 정비하는 단계'],
         ['검색 근거를 결합한 sLLM', '기관 내부에 설치', '경량 미세조정은 단계적 적용'], ['sLLM', '근거 기반 응답', '운영자 판단'], B_),
        ('지식기반 계층', ['운영지식 구조화 조사', 'KG 질의가 DB 질의보다 빠름', '(조회 2.72초 → 0.26초)'], ['자료 활용', '수문·발전 자료는 통합 운영 시스템', '절차는 절차서로 관리'],
         ['온톨로지 기반 지식기반', '문서와 DB 자료를', 'KG로 구조화'], ['KG', '문서 저장소', '측정자료 저장소'], G_)]):
    y = 1500 + k * 3700
    _d += [('box', 0, y, 10500, 3000, a_, '#FFFFFF'), ('box', 11100, y, 10500, 3000, b_, '#FFFFFF'), ('arrow', 21600, y + 1500, 23400, y + 1500),
           ('box', 23400, y, 10000, 3000, t_, col), ('arrow', 33400, y + 1500, 35200, y + 1500),
           ('box', 35200, y, 12800, 3000, [], PNL), ('text', 35400, y + 30, 9000, 1000, [lay])]
    _d += [('box', 35500 + j * 4150, y + 1100, 3900, 1750, [c_], '#FFFFFF') for j, c_ in enumerate(comp)]
DRAWN['s13_derive'] = (_d, 48000, 1500 + 3 * 3700 - 700)
wide_fig('1-3', N13, '조사 결과와 현장 여건에서 도출한 기술요소와 아키텍처(안)',
    '조사 결과와 현장 여건에서 KG·문서 결합 검색, 검색 근거를 결합한 sLLM, 온톨로지 기반 지식기반을 도출하여 세 계층으로 구성',
    's13_derive', '조사 결과와 현장 여건에서 도출한 기술요소와 RAG-sLLM 아키텍처(안)')


# ================================================================== 2장: 전체 흐름 한 쪽, 그 뒤는 단계별 설계의 이유
N21, N22, N23 = '수집 경로 조사', '온톨로지·메타데이터 설계방안 조사', 'RAG-LLM 통합 파이프라인(안) 제시'


def cards(s, x, y, w, bot, items, tw=1005840):
    """꼬리표(이름)와 한 줄 설명(, 작은 글)의 카드 묶음."""
    gap = 54864; ch = (bot - y - gap * (len(items) - 1)) // len(items)
    for k, it in enumerate(items):
        col, name, txt = it[0], it[1], it[2]; sub = it[3] if len(it) > 3 else None
        yy_ = y + k * (ch + gap)
        rect(s, x, yy_, w, ch, 'FFFFFF', line='B6BCC6', round_=True)
        rect(s, x + 45720, yy_ + 45720, tw, ch - 91440, col.lstrip('#'), line='B6BCC6', round_=True)
        _mid(put(s, 'bold14', x + 45720, yy_ + 45720, tw, ch - 91440, name, size=12, color=NAVY, align=PP_ALIGN.CENTER))
        if sub:
            put(s, 'bold14', x + tw + 137160, yy_ + (ch - 512064) // 2, w - tw - 182880, 265176, txt, size=13, color=INK)
            put(s, 'body', x + tw + 137160, yy_ + (ch - 512064) // 2 + 283464, w - tw - 182880, 219456, sub, size=10, color=GRAY)
        else:
            _mid(put(s, 'body', x + tw + 137160, yy_ + 27432, w - tw - 182880, ch - 54864, txt, size=12, color=INK))


# ---- 2장 첫머리: 큰 그림
DRAWN['s2_overview'] = ([
    ('box', 0, 0, 21000, 9200, [], PNL), ('text', 200, 50, 9000, 1400, ['지식기반 구축']),
    ('box', 600, 1900, 6000, 3800, ['① 수집', '자료별 경로로 수집'], B_), ('arrow', 6600, 3800, 7500, 3800),
    ('box', 7500, 1900, 6000, 3800, ['② 전처리', '표기 형식 통일'], B_), ('arrow', 13500, 3800, 14400, 3800),
    ('box', 14400, 1900, 6000, 3800, ['③ 지식기반 구성', '개체와 관계 생성'], B_),
    ('box', 600, 6500, 6000, 1900, ['2-1 수집 경로(안)'], '#FFFFFF'),
    ('box', 7500, 6500, 12900, 1900, ['2-2 온톨로지·메타데이터 설계(안)'], '#FFFFFF'),
    ('arrow', 21000, 3800, 22300, 3800),
    ('box', 22300, 1900, 4400, 3800, ['KG', '저장소'], Y_), ('arrow', 26700, 3800, 28000, 3800),
    ('box', 28000, 0, 20000, 9200, [], PNL), ('text', 28200, 50, 9000, 1400, ['질의응답']),
    ('box', 28500, 1900, 4400, 3800, ['④ 질의 해석', '의도와 대상'], G_), ('arrow', 32900, 3800, 33400, 3800),
    ('box', 33400, 1900, 4400, 3800, ['⑤ 근거 조회', 'KG, 저장소'], G_), ('arrow', 37800, 3800, 38300, 3800),
    ('box', 38300, 1900, 4400, 3800, ['⑥ 근거 정리', '근거 묶음'], G_), ('arrow', 42700, 3800, 43200, 3800),
    ('box', 43200, 1900, 4400, 3800, ['⑦ 응답', 'sLLM'], G_),
    ('box', 28500, 6500, 19100, 1900, ['2-3 질의응답 구성(안)'], '#FFFFFF'),
], 48000, 9200)
s = page(C2, F2, 'RAG-sLLM 통합 파이프라인', '2')
yy = panel(s, L, PY, W, PH, '통합 파이프라인(안)의 전체 흐름', ['수집부터 응답까지 일곱 단계로 구성하며, 지식기반 구축(①~③)에서 만든 KG와 저장소를 질의응답(④~⑦)이 사용'], size=13)
_nl = ['① 수집은 2-1, ② 전처리와 ③ 지식기반 구성은 2-2, ④~⑦ 질의응답은 2-3에서 단계별 설계(안)과 그 근거를 제시',
       '2-3의 끝에서 1장의 아키텍처(안)과 합쳐 단계 사이에 주고받는 내용까지 정리']
_nh = notes(s, L, 0, W - 201168, _nl, draw_=False)
notes(s, L + 146304, PY + PH - 91440 - _nh, W - 292608, _nl)
fig(s, 's2_overview', L + 100584, yy, W - 201168, PY + PH - 91440 - _nh - yy, 'RAG-sLLM 통합 파이프라인(안)의 전체 흐름')
order.append(s)

# ---- 2-1 ① 수집
DRAWN['s21_route'] = ([
    ('text', 0, 0, 13500, 1500, ['수집 경로']), ('text', 18700, 0, 6000, 1500, ['수집 결과']),
    ('box', 0, 1800, 13500, 2800, ['한수원 내부 자료(주 경로)', '수문, 발전 운영 자료, 절차서'], Y_),
    ('box', 0, 5200, 13500, 1700, ['공개 수문 자료(OpenAPI)'], '#FFFFFF'),
    ('box', 0, 7200, 13500, 1700, ['기상 시간자료(OpenAPI)'], '#FFFFFF'),
    ('box', 0, 9200, 13500, 1700, ['방류 승인 기록(파일)'], '#FFFFFF'),
    ('box', 0, 11200, 13500, 1700, ['운영 규정(법령 정보)'], '#FFFFFF'),
    ('arrow', 13500, 3200, 15300, 5900), ('arrow', 13500, 6050, 15300, 6500), ('arrow', 13500, 8050, 15300, 7000),
    ('arrow', 13500, 10050, 15300, 7500), ('arrow', 13500, 12050, 15300, 8000),
    ('box', 15300, 5000, 5400, 3600, ['식별 키로 정리', '댐 코드, 시점'], G_), ('arrow', 20700, 6800, 22000, 6800),
    ('box', 22000, 5000, 6000, 3600, ['원본 자료', '출처별 보관'], B_),
], 28000, 12900)
s, y0 = two('조사한 수집 경로', '적정 수집 경로(안)', N21, '2-1', F2)
yy = y0 + check(s, IX, y0, IW, '공개 자료는 기관마다 제공 방식과 코드 체계가 다르고, 한수원 댐의 과거 이력은 공개 범위가 제한', 13)
_rows = [['자료', '조사한 경로', '확인한 사항'],
    ['수문', 'OpenAPI(10분·시간·일), 웹 조회, 파일', '기관마다 조회 키와 제공 기간이 다름'],
    ['기상', '지상 기상 시간자료 OpenAPI', '지점별 시간자료의 이력을 제공'],
    ['방류 승인', '승인 건별 파일(CSV)', '승인일자, 방류 시작시간, 접수 방류량'],
    ['운영 규정', '법령 정보 OpenAPI, 첨부파일', '현행과 연혁을 제공'],
    ['한수원\n내부 자료', '통합 운영 시스템(WIOS)', '수문·발전 운영 자료를 관리. 반입과 반출은 승인 절차를 거침']]
_av = PY + PH - 91440 - 45720 - (yy + 283464)
_n1 = ['OpenAPI: 기관이 자료를 프로그램으로 받아 갈 수 있게 열어 둔 창구', '통합 운영 시스템(WIOS): 수문·발전 운영 자료를 관리하는 내부 시스템']
_h1 = notes(s, IX, 0, IW, _n1, draw_=False)
notes(s, IX + 45720, PY + PH - 91440 - _h1, IW - 45720, _n1)
ptbl(s, IX, yy, IW, '자료별 수집 경로와 확인한 사항', _rows, [18, 40, 42], row_h=min(520000, (_av - _h1) // len(_rows)))
ry = y0 + check(s, RXI, y0, IW, '한수원 내부 자료를 주 경로로 하고, 공개 자료를 같은 식별 키로 연계하는 구성을 고려', 13)
_n2 = ['식별 키: 서로 다른 자료에서 같은 대상과 시점을 가리키는 값(예: 댐 코드 1003110은 충주댐)']
_h2 = notes(s, RXI, 0, IW, _n2, draw_=False)
notes(s, RXI + 45720, PY + PH - 91440 - _h2, IW - 45720, _n2)
fig(s, 's21_route', RXI, ry, IW, PY + PH - 91440 - _h2 - ry, '데이터의 적정 수집 경로(안)')

# ---- 2-2 (1) 온톨로지 설계 방법 조사 사례
DRAWN['s22_types'] = ([
    ('text', 0, 0, 8200, 1600, ['설계의 출발점']), ('text', 10000, 0, 10200, 1600, ['Class와 관계를 정하는 방법']), ('text', 22000, 0, 6000, 1600, ['결과']),
    ('box', 0, 1900, 8200, 3800, ['질문에서 출발', '답해야 할 질문(역량 질문)'], B_), ('arrow', 8200, 3800, 10000, 3800), ('box', 10000, 1900, 10200, 3800, ['질문에 답하는 데', '필요한 것만 정의'], G_), ('arrow', 20200, 3800, 22000, 3800), ('box', 22000, 1900, 6000, 3800, ['온톨로지'], Y_),
    ('box', 0, 6500, 8200, 3800, ['자료 구조에서 출발', 'DB의 표와 열, 표준 온톨로지'], B_), ('arrow', 8200, 8400, 10000, 8400), ('box', 10000, 6500, 10200, 3800, ['자료의 구조를', '그대로 대응'], G_), ('arrow', 20200, 8400, 22000, 8400), ('box', 22000, 6500, 6000, 3800, ['온톨로지'], Y_),
    ('box', 0, 11100, 8200, 3800, ['분야 지식에서 출발', '전문가의 분류 체계'], B_), ('arrow', 8200, 13000, 10000, 13000), ('box', 10000, 11100, 10200, 3800, ['전문가가', '직접 정의'], G_), ('arrow', 20200, 13000, 22000, 13000), ('box', 22000, 11100, 6000, 3800, ['온톨로지'], Y_),
    ('text', 0, 15500, 28000, 1500, ['온톨로지: 어떤 대상(Class)을 어떤 관계로 담을지 미리 정한 틀']),
    ('text', 0, 17000, 28000, 1500, ['역량 질문: 온톨로지가 답할 수 있어야 하는 질문']),
], 28000, 18500)
s, y0 = two('온톨로지 설계 방안 조사', '온톨로지 설계 방법 유형(3종)', N22, '2-2', F2)
yy = y0 + check(s, IX, y0, IW, '14편을 조사한 결과, 온톨로지 설계 방법은 설계의 출발점에 따라 세 가지로 나뉨', 13)
survey(s, yy, '온톨로지 설계 방법 조사 사례', '설계의 출발점', [
    ('질문에서 출발', 3, [('Ontology Development 101(Noy·McGuinness, 2001)', '일반 방법론'), ('홍수 온톨로지(Li 외, 2025)', '홍수 경보, 권고 문서'), ('자동 KG 구축(Feng 외, 2024)', '일반 문서')]),
    ('자료 구조에서 출발', 4, [('OntoDSMS(Zhou 외, 2023)', '댐 계측 DB, 설계 모델'), ('DSAS(Shu 외, 2025)', '아치댐 계측 자료'), ('자료 통합(김건영 외, 2025)', '국방 지휘통제 DB(국내)'), ('GraphAide(Purohit 외, 2024)', '뉴스 기사')]),
    ('분야 지식에서 출발', 7, [('DDKG(Huang 외, 2026)', '결함 댐 안전평가 보고서'), ('결함 진단 KG(Pei 외, 2026)', '중력댐 점검 보고서'), ('LSM-KG(Zhang 외, 2025)', '제방 안전 관리'), ('KGL(Yang 외, 2024)', '수리시설 점검'), ('FKG-RAG(Karimanzira 외, 2025)', '홍수 관리, 위험 소통')])])
fig(s, 's22_types', XR + 137160, y0, HW - 274320, PY + PH - 91440 - y0, '설계의 출발점에 따른 온톨로지 설계 방법')

# ---- 2-2 (2) 질문에서 출발하는 설계의 선정과 원리
DRAWN['f_cq'] = ([
    ('box', 0, 0, 13500, 2500, ['① 답해야 할 질문을 정함', '(예) 충주댐의 홍수기 제한수위는?'], '#FFFFFF'), ('arrow', 13500, 1250, 14500, 1250),
    ('box', 14500, 0, 13500, 2500, ['② 질문에서 용어를 뽑음', '충주댐, 홍수기 제한수위, 값'], '#FFFFFF'), ('arrow', 21250, 2500, 21250, 3400),
    ('box', 0, 3400, 10800, 2600, ['③ Class: 댐', '속성: 댐 이름, 댐 코드'], B_), ('arrow', 10800, 4700, 17200, 4700),
    ('text', 11800, 3350, 4400, 1000, ['④ 관계']),
    ('box', 17200, 3400, 10800, 2600, ['③ Class: 운영기준', '속성: 기준값, 적용 기간'], B_),
    ('arrow', 14000, 6000, 14000, 6900),
    ('box', 0, 6900, 28000, 2500, ['⑤ 같은 질문으로 점검', 'KG를 조회하여 138.0 EL.m가 나오는지 확인'], G_),
], 28000, 9400)
_c = []
for k, (g, a_, b_) in enumerate([('목적', ['댐의 안전 관리', '감시, 평가, 결함 진단'], ['댐 운영 의사결정 지원']),
        ('다루는 대상', ['계측기, 구조물, 결함'], ['운영기준, 방류 승인', '운영행위, 수문·기상 상태']),
        ('조사 사례', ['OntoDSMS, DSAS', 'DDKG, 결함 진단 KG'], ['댐 운영을 다룬 사례는', '조사 범위에 없음'])]):
    y = 1800 + k * 3600
    _c += [('box', 0, y, 5600, 3000, [g], B_), ('box', 6200, y, 10400, 3000, a_, '#FFFFFF'), ('box', 17400, y, 10600, 3000, b_, Y_)]
DRAWN['s22_scope'] = ([('text', 6200, 0, 10400, 1500, ['기존 댐 분야 온톨로지']), ('text', 17400, 0, 10600, 1500, ['댐 운영 온톨로지(안)'])] + _c, 28000, 1800 + 3 * 3600 - 600)
s, y0 = two('온톨로지 설계 방안 선정 및 원리', '기존 온톨로지와의 비교', N22, '2-2', F2)
yy = y0 + check(s, IX, y0, IW, '기존 댐 분야 온톨로지는 댐의 안전 관리가 목적이고, 본 용역은 댐 운영 의사결정의 지원이 목적', 13)
yy = yy + check(s, IX, yy, IW, '세 방법 가운데 운영자의 질문에서 출발하는 설계를 선정', 13)
_nl = ['Class는 대상의 종류, 속성은 Class가 갖는 값, 관계는 Class 사이의 연결(Noy·McGuinness, 2001)']
_nh = notes(s, IX, 0, IW, _nl, draw_=False)
fig(s, 'f_cq', IX, yy, IW, PY + PH - 91440 - _nh - 27432 - yy, '질문에서 Class와 속성, 관계를 정하는 과정(예)')
notes(s, IX + 45720, PY + PH - 91440 - _nh, IW - 45720, _nl)
ry = y0 + check(s, RXI, y0, IW, '기존 댐 분야 온톨로지 4편에는 방류 승인, 운영기준, 수문 상태에 해당하는 Class가 없는 것을 확인', 13)
ry = ry + check(s, RXI, ry, IW, '운영자의 질문에서 출발하여 필요한 Class와 관계를 새로 정의하는 방법을 고려', 13)
fig(s, 's22_scope', RXI, ry, IW, PY + PH - 91440 - ry, '기존 댐 분야 온톨로지와 댐 운영 온톨로지(안)의 비교')

# ---- 2-2 (3) 댐 운영 온톨로지(안)의 설계와 확장: 큰 그림 하나
_A = [['① 질문을 정함', '(예) 홍수기 제한수위는?'], ['② 용어를 뽑음', '충주댐, 홍수기 제한수위'], ['③ Class와 속성, 관계 정의'], ['④ 질문으로 점검', '답이 없으면 ③ 보완']]
_C = [['⑤ 범위 확대', '새 질문, 내부 자료'], ['⑥ Class, 관계 추가', '(예) 상·하류 관계'], ['⑦ 전문가 검토'], ['⑧ 판(버전)으로 관리']]
_b = [('text', 0, 0, 9500, 1300, ['설계 절차']), ('text', 39000, 0, 9000, 1300, ['확장 절차'])]
for k in range(4):
    y = 1500 + k * 2400
    _b += [('box', 0, y, 9500, 1900, _A[k], [W_, W_, B_, G_][k]), ('box', 39000, y, 9000, 1900, _C[k], [W_, B_, W_, G_][k])]
    if k < 3: _b += [('arrow', 4750, y + 1900, 4750, y + 2400), ('arrow', 43500, y + 1900, 43500, y + 2400)]
DRAWN['s22_big'] = (_b + [
    ('arrow', 9500, 7250, 11000, 7250), ('arrow', 37500, 2450, 39000, 2450), ('arrow', 39000, 9650, 37500, 9650),
    ('box', 11000, 0, 26500, 10600, [], PNL), ('text', 11200, 30, 20000, 1300, ['댐 운영 온톨로지(안): Class 여섯 가지']),
    ('box', 11500, 1600, 8600, 2300, ['운영기준', '(예) 제한수위 138.0 EL.m'], Y_), ('box', 28400, 1600, 8600, 2300, ['방류 승인', '(예) 2020-09-02 승인'], Y_),
    ('box', 21000, 3100, 6500, 2300, ['댐', '(예) 충주댐'], B_),
    ('box', 11500, 4600, 8600, 2300, ['수문·기상 상태', '(예) 수위, 유입량, 방류량'], Y_), ('box', 28400, 4600, 8600, 2300, ['운영행위', '(예) 수문 방류'], Y_),
    ('arrow', 20100, 2750, 21000, 3700), ('arrow', 20100, 5750, 21000, 4800), ('arrow', 28400, 2750, 27500, 3700), ('arrow', 28400, 5750, 27500, 4800),
    ('arrow', 15800, 6900, 15800, 8000), ('arrow', 32700, 6900, 32700, 8000),
    ('box', 11500, 8000, 25500, 2000, ['근거자료', '값이 적힌 자료와 그 위치'], G_),
], 48000, 10600)
wide_fig('2-2', N22, '댐 운영 온톨로지(안)의 설계와 확장',
    '운영자의 질문에서 Class와 관계를 정하여 초기 온톨로지(안)을 만들고, 범위가 넓어지면 전문가 검토를 거쳐 확장',
    's22_big', '댐 운영 온톨로지(안)의 설계 절차, 구성, 확장 절차', [
    '운영기준, 방류 승인, 수문·기상 상태, 운영행위를 댐에 연결하고, 각 개체를 근거자료에 연결하여 출처를 추적',
    '확장 대상(예): 댐 사이의 상·하류 관계, 승인 기관과 시설 관리자, 발전 운영(한수원 내부 자료 적용 단계)'], field=F2)

# ---- 2-2 (4) 메타데이터: 조사 사례의 항목 → 선정과 원리
_v = ['관측소명: 충주', '승인일: 2020-09-02', '방류 시작: 2020-09-03 12:00', '접수 방류량: 2000']
_m = ['식별 키: 댐 코드 1003110', '출처: 한강홍수통제소 방류 승인 파일', '자료 안의 위치: 3771번째 행', '수집 시각: 2026-09-29']
DRAWN['f_meta'] = ([
    ('box', 0, 0, 12500, 7500, [], PNL), ('text', 200, 30, 9900, 1200, ['자료의 값']),
    ('box', 13500, 0, 14500, 7500, [], '#F7FAF5'), ('text', 13700, 30, 9900, 1200, ['함께 기록하는 메타데이터'])] +
    [('box', 500, 1400 + k * 1480, 11500, 1250, [_v[k]], W_) for k in range(4)] +
    [('box', 14000, 1400 + k * 1480, 13500, 1250, [_m[k]], B_) for k in range(4)] + [
    ('arrow', 17000, 7500, 17000, 8500), ('arrow', 24500, 7500, 24500, 8500),
    ('box', 13500, 8500, 7000, 2700, ['다른 자료와 연결', '같은 댐 코드와 시점'], G_),
    ('box', 21000, 8500, 7000, 2700, ['응답에 출처 표시', '자료와 위치를 제시'], G_),
    ('text', 0, 8900, 12500, 1900, ['자료 한 건(한 행)에 값과', '메타데이터를 함께 기록']),
], 28000, 11200)
s, y0 = two('메타데이터 설계 방안 조사', '메타데이터 설계 방안 선정 및 원리', N22, '2-2', F2)
yy = y0 + check(s, IX, y0, IW, '조사한 사례는 식별, 출처, 시점, 값의 형식을 메타데이터로 기록', 13)
_rows = [['사례', '식별·연결', '출처·위치', '시점', '값·형식'],
    ['OntoDSMS\n(Zhou 외, 2023)', 'DB의 행을 개체에 대응', '원본 DB를 유지', '관측 시각', '결과값, 표고'],
    ['DSAS\n(Shu 외, 2025)', '센서, 부재, 관측의 배치 관계', '원본 DB와 설계 모델', '관측 시각, 시간 간격', '결과값, 이상 점수'],
    ['DDKG\n(Huang 외, 2026)', '모든 자료를 댐 개체에 연결', '표와 보고서를 구분', '제시되지 않음', '제원, 안전평가 등급'],
    ['ForPKG\n(Sun·Luo, 2025)', '문서를 개체로 두고 문서 사이를 연결', '발행 기관', '발표일, 시행일', '키워드']]
_n1 = ['메타데이터: 자료 한 건에 붙이는 설명 정보(무엇의, 언제의, 어디에서 온 값인지)']
_h1 = notes(s, IX, 0, IW, _n1, draw_=False)
notes(s, IX + 45720, PY + PH - 91440 - _h1, IW - 45720, _n1)
_av = PY + PH - 91440 - 45720 - _h1 - (yy + 283464)
ptbl(s, IX, yy, IW, '조사 사례가 메타데이터로 둔 항목', _rows, [20, 24, 20, 18, 18], row_h=min(640000, _av // len(_rows)))
ry = y0 + check(s, RXI, y0, IW, '수집한 자료는 기관마다 코드, 명칭, 시각 표기가 다름', 13)
ry = ry + check(s, RXI, ry, IW, '자료를 서로 잇고 출처를 표시하는 데 필요한 항목을 메타데이터로 선정', 13)
fig(s, 'f_meta', RXI, ry, IW, PY + PH - 91440 - ry, '방류 승인 한 건의 값과 메타데이터(시범 자료의 예)')

# ---- 2-2 (5) 전처리: 메타데이터 설계요소(안) - 실제 자료의 예로
_e = ['식별 키: 코드와 명칭의 대응표 관리', '출처 정보: 자료 이름, 종류, 위치', '시점 정보: 승인일과 방류 시작 구분', '단위와 표기: 형식 통일, 원본 보존', '자료 유형: 개체·관계, 수치, 문서']
DRAWN['s22_meta'] = ([
    ('text', 0, 0, 14000, 1300, ['수집한 자료(원본)의 표기']), ('text', 17000, 0, 14000, 1300, ['메타데이터 설계요소(안)']), ('text', 34000, 0, 14000, 1300, ['정리한 결과']),
    ('box', 0, 1500, 14000, 2700, ['방류 승인 파일', '관측소명 "충주", 승인 2020-09-02'], '#FFFFFF'),
    ('box', 0, 4650, 14000, 2700, ['수문 자료(OpenAPI)', '명칭 "충주댐", 시각 표기 2021013023'], '#FFFFFF'),
    ('box', 0, 7800, 14000, 2500, ['운영 규정(법령 정보)', '홍수기 제한수위 138.0 EL.m'], '#FFFFFF'),
    ('arrow', 14000, 5900, 17000, 5900), ('arrow', 31000, 5900, 34000, 5900)] +
    [('box', 17000, 1500 + k * 1825, 14000, 1500, [_e[k]], B_) for k in range(5)] + [
    ('box', 34000, 1500, 14000, 3700, ['KG의 개체(예: 방류 승인)', '대상: 충주댐(1003110)', '승인일 2020-09-02, 출처: 방류 승인 파일'], G_),
    ('box', 34000, 5650, 14000, 2100, ['측정자료 저장소', '수위, 유입량, 방류량'], P_),
    ('box', 34000, 8200, 14000, 2100, ['문서 저장소', '규정 원문'], Y_),
], 48000, 10300)
wide_fig('2-2', N22, '메타데이터 설계요소(안)',
    '수집한 자료의 표기 차이를 다섯 설계요소로 정리하여, 같은 대상과 시점의 자료를 서로 잇고 출처를 남기는 구성을 고려',
    's22_meta', '수집한 자료의 표기와 메타데이터 설계요소(안), 정리한 결과(예)', [
    '같은 충주댐이 자료에 따라 "충주", "충주댐"으로 적혀 있어, 두 자료에 공통인 코드(1003110)를 식별 키로 사용',
    '수치와 규정 원문은 저장소에 두고, KG에는 개체와 관계, 저장소 안의 위치를 기록'], field=F2)

# ---- 2-3 (1) KG 근거 조회 방식 조사 사례
DRAWN['s23_types'] = ([
    ('text', 0, 0, 8200, 1600, ['조회 방식']), ('text', 10000, 0, 10200, 1600, ['질의를 만드는 방법']), ('text', 22000, 0, 6000, 1600, ['조회']),
    ('box', 0, 1900, 8200, 3800, ['질의문 생성형'], B_), ('arrow', 8200, 3800, 10000, 3800), ('box', 10000, 1900, 10200, 3800, ['LLM이 질의문을', '직접 작성'], P_), ('arrow', 20200, 3800, 22000, 3800), ('box', 22000, 1900, 6000, 3800, ['KG'], Y_),
    ('box', 0, 6500, 8200, 3800, ['규칙·틀 채움형'], B_), ('arrow', 8200, 8400, 10000, 8400), ('box', 10000, 6500, 10200, 3800, ['LLM은 의도와 대상만 추출', '정해 둔 질의 틀에 채움'], G_), ('arrow', 20200, 8400, 22000, 8400), ('box', 22000, 6500, 6000, 3800, ['KG'], Y_),
    ('box', 0, 11100, 8200, 3800, ['유사도 검색형'], B_), ('arrow', 8200, 13000, 10000, 13000), ('box', 10000, 11100, 10200, 3800, ['질문과 뜻이 가까운', '관계를 검색'], '#FFFFFF'), ('arrow', 20200, 13000, 22000, 13000), ('box', 22000, 11100, 6000, 3800, ['KG'], Y_),
    ('text', 0, 15500, 28000, 1500, ['질의문: KG에서 원하는 개체와 관계를 찾아오게 하는 명령문']),
], 28000, 17000)
s, y0 = two('근거 조회 방식 조사', '근거 조회 방식 유형(3종)', N23, '2-3', F2)
yy = y0 + check(s, IX, y0, IW, '질의응답 단계(④~⑦)를 위해 15편을 조사한 결과, KG에서 근거를 찾는 방식은 세 가지로 나뉨', 13)
survey(s, yy, 'KG 근거 조회 방식 조사 사례', '조회 방식', [
    ('질의문 생성형', 7, [('Text2Cypher 통합 자료(Ozsoy 외, 2024)', '분야 무관'), ('SyntheT2C(Zhong 외, 2024)', '의료 KG'), ('ORKG 질의응답(Taffa·Usbeck, 2023)', '학술 KG')]),
    ('규칙·틀 채움형', 4, [('HeriKGQA(Kong 외, 2026)', '문화유산 센서 자료'), ('LSM-KG(Zhang 외, 2025)', '제방 안전 관리'), ('기술기준 QA(Yasuno, 2026)', '하천사방 기술기준'), ('수리 지식 QA(Han 외, 2026)', '저수지, 하천, 홍수 사례')]),
    ('유사도 검색형', 4, [('KAPING(Baek 외, 2023)', '일반 KG'), ('KG-RAG(Sanmartín, 2024)', '일반 KG'), ('KG-to-Text KGQA(Wu 외, 2023)', '일반 KG')])])
fig(s, 's23_types', XR + 137160, y0, HW - 274320, PY + PH - 91440 - y0, '질의를 만드는 방법에 따른 KG 근거 조회 방식')

# ---- 2-3 (2) 규칙·틀 채움형의 원리와 효과
DRAWN['f_kong'] = ([
    ('box', 0, 0, 5200, 3000, ['질문'], '#FFFFFF'), ('arrow', 5200, 1500, 6600, 1500),
    ('box', 6600, 0, 9800, 3000, ['의도 추출(LLM)', '온톨로지 범위로 제약'], G_), ('arrow', 16400, 1500, 17800, 1500),
    ('box', 17800, 0, 10200, 3000, ['질의 변환(규칙)', '의도를 질의문으로 변환'], B_),
    ('arrow', 22900, 3000, 22900, 4200),
    ('box', 17800, 4200, 10200, 3000, ['조회와 계산', 'KG 조회, 계산은 코드'], Y_), ('arrow', 17800, 5700, 16400, 5700),
    ('box', 6600, 4200, 9800, 3000, ['응답(LLM)', '문장 작성, 검증'], G_), ('arrow', 6600, 5700, 5200, 5700),
    ('box', 0, 4200, 5200, 3000, ['응답'], '#FFFFFF'),
    ('text', 0, 7800, 28000, 1400, ['LLM은 질문 해석과 문장 작성만 맡고, 조회와 계산은 정해 둔 방식으로 수행']),
], 28000, 9200)
effect('근거 조회 방식 선정 및 원리', '적용 효과',
    ('수위와 방류량은 값이 틀리면 안 되는 수치 자료',
     '세 방식 가운데 조회와 계산을 정해 둔 방식으로 수행하는 규칙·틀 채움형을 선정'), 'f_kong', '의도를 제약하고 질의로 변환하는 응답 과정(예: Kong 외, 2026)',
    None, [
    '의도: 질문이 묻는 것의 종류(예: 특정 기간의 측정값 조회)',
    '온톨로지 제약: 온톨로지에 있는 대상과 관계만 의도로 허용',
    '검증: 응답이 조회 결과와 맞는지 확인'],
    ('수치 자료에 대한 질문에서, 의도를 제약하고 정해 둔 방식으로 조회한 구성의 정확도가 가장 높은 것을 확인', '수위, 방류량 같은 수치는 정해 둔 질의 규칙으로 조회하는 구성을 고려'), [
    ('문서 검색', 37.6, GRAYB), ('표에 코드 생성', 48.2, GRAYB), ('LLM이\n질의 작성', 80.8, NAVYB), ('의도 제약\n+ 질의 변환', 99.0, GREENB)], 100,
    '센서 자료 질의응답의 방식별 정확도(%)',
    '자료: Kong 외(2026)\n문화유산 5개소의 센서 자료에 대한 질문 500개, 같은 LLM 사용', [
    '정확도: 질문 500개 가운데 맞게 답한 비율'], '%.1f', sec=(N23, '2-3', F2))

# ---- 2-3 (3) ④~⑦ 질의응답 단계: 질문 한 건의 흐름
_q = [('text', 0, 0, 48000, 1400, ['질문(예): 2020년 8월 충주댐 방류 승인과 운영행위, 그때의 수문 상태를 알려줘'])]
for k, (nm, bx, how_) in enumerate([
        ('④ 질의 해석', [(['의도', '방류 승인, 운영행위, 수문 상태'], B_), (['대상', '충주댐'], B_), (['기간', '2020년 8월'], B_)], '정해 둔 범주에서 선택(sLLM)'),
        ('⑤ 근거 조회', [(['KG 조회', '방류 승인, 운영행위'], G_), (['측정자료 저장소 조회', '수위, 유입량, 방류량'], P_), (['문서 저장소 조회', '규정 원문'], Y_)], '의도별 질의 규칙으로 조회'),
        ('⑥ 근거 정리', [(['[1] 방류 승인 기록'], '#FFFFFF'), (['[2] 운영행위 기록'], '#FFFFFF'), (['[3] 수문 자료'], '#FFFFFF'), (['[4] 운영 규정 조문'], '#FFFFFF')], '구역별로 모아 출처 번호 부여'),
        ('⑦ 응답', [(['사실', '출처 번호를 표기'], '#FFFFFF'), (['판단', '사실과 구분하여 제시'], '#FFFFFF'), (['근거에 없는 내용', '자료에 없음으로 응답'], '#FFFFFF')], '근거 묶음만 사용(sLLM)')]):
    x = k * 12200
    _q += [('box', x, 1900, 11400, 10500, [], PNL), ('text', x + 200, 1950, 9000, 1300, [nm])]
    for j, (ln, col) in enumerate(bx):
        _h = (8300 - (len(bx) - 1) * 400) // len(bx)
        _q.append(('box', x + 500, 3500 + j * (_h + 400), 10400, _h, ln, col))
    _q.append(('text', x, 12700, 11400, 1400, [how_]))
    if k < 3: _q.append(('arrow', x + 11400, 7150, x + 12200, 7150))
DRAWN['s23_qa'] = (_q, 48000, 14100)
wide_fig('2-3', N23, '질의응답 단계의 구성(안)',
    '질문을 의도, 대상, 기간으로 해석하고, 정해 둔 규칙으로 조회한 근거에 출처 번호를 붙여 sLLM에 전달하도록 구성',
    's23_qa', '질문 한 건이 해석, 조회, 정리, 응답을 거치는 과정(예)', [
    '참고한 사례: 의도를 정해 둔 범주로 결정(Zhang 외, 2025), KG가 다루지 않는 질문은 거절(Kong 외, 2026), 정해 둔 질의를 실행(Yasuno, 2026)'], field=F2)

# ---- 2-3 마무리: 1장의 아키텍처(안)에 2장의 설계(안)을 결합한 통합 파이프라인(안)
_i = []
for k, nm in enumerate(['지식기반 계층', '검색 계층(RAG)', '응답 계층(sLLM)']):
    _i += [('box', 0, k * 4600, 48000, 4200, [], PNL), ('text', 200, 30 + k * 4600, 9900, 900, [nm])]
_i += [('box', 27600, 100, 9600, 900, ['1장 아키텍처(안)의 구성요소'], W_), ('box', 37600, 100, 10000, 900, ['2장에서 제시한 설계(안)'], B_)]
_y1, _y2, _y3 = 1200, 5800, 10400
DRAWN['s23_integrated'] = (_i + [
    ('box', 600, _y1, 8200, 2850, ['원자료', '내부 자료, 공개 자료'], GX), ('arrow', 8800, _y1 + 1425, 10200, _y1 + 1425),
    ('box', 10200, _y1, 7000, 2850, ['① 수집', '2-1 수집 경로(안)', '내부 자료 주 경로'], B_), ('arrow', 17200, _y1 + 1425, 18000, _y1 + 1425),
    ('box', 18000, _y1, 7000, 2850, ['② 전처리', '2-2 메타데이터(안)', '설계요소 5종'], B_), ('arrow', 25000, _y1 + 1425, 25800, _y1 + 1425),
    ('box', 25800, _y1, 7000, 2850, ['③ 지식기반 구성', '2-2 온톨로지(안)', 'Class 6종, 확장 절차'], B_), ('arrow', 32800, _y1 + 1425, 33800, _y1 + 1425),
    ('box', 33800, _y1, 4400, 2850, ['KG'], W_), ('box', 38500, _y1, 4400, 2850, ['문서', '저장소'], W_), ('box', 43200, _y1, 4400, 2850, ['측정자료', '저장소'], W_),
    ('arrow', 36000, _y1 + 2850, 36000, _y2),
    ('box', 600, _y2, 8200, 2850, ['운영자 질의'], GX), ('arrow', 8800, _y2 + 1425, 10200, _y2 + 1425),
    ('box', 10200, _y2, 7000, 2850, ['④ 질의 해석', '2-3 질의응답 구성(안)', '의도, 대상, 기간'], B_), ('arrow', 17200, _y2 + 1425, 18000, _y2 + 1425),
    ('box', 18000, _y2, 7000, 2850, ['⑤ 근거 조회', '2-3 규칙·틀 채움형', '의도별 질의 규칙'], B_), ('arrow', 25000, _y2 + 1425, 26000, _y2 + 1425),
    ('box', 26000, _y2, 3800, 2850, ['문서', '검색'], W_), ('box', 30100, _y2, 3800, 2850, ['KG', '조회'], W_), ('box', 34200, _y2, 3800, 2850, ['자료', '조회'], W_),
    ('arrow', 38000, _y2 + 1425, 40200, _y2 + 1425),
    ('box', 40200, _y2, 7000, 2850, ['⑥ 근거 정리', '2-3 질의응답 구성(안)', '출처 번호 부여'], B_), ('arrow', 43700, _y2 + 2850, 43700, _y3),
    ('box', 40200, _y3, 7000, 2850, ['⑦ 응답', '2-3 근거 사용 원칙', '근거 묶음만 사용'], B_), ('arrow', 40200, _y3 + 1425, 38000, _y3 + 1425),
    ('box', 31000, _y3, 7000, 2850, ['sLLM', '기관 내부에 설치'], W_), ('arrow', 31000, _y3 + 1425, 29000, _y3 + 1425),
    ('box', 20600, _y3, 8400, 2850, ['근거 기반 응답', '출처 번호 포함'], W_), ('arrow', 20600, _y3 + 1425, 8800, _y3 + 1425),
    ('box', 600, _y3, 8200, 2850, ['운영자 판단'], W_),
], 48000, 13400)
wide_fig('2-3', N23, 'RAG-sLLM 통합 파이프라인(안)',
    '1장 아키텍처(안)의 세 계층과 구성요소 위에, 2장에서 제시한 단계별 설계(안)을 결합하여 통합 파이프라인(안)을 제시',
    's23_integrated', 'RAG-sLLM 통합 파이프라인(안)', field=F2)

# ================================================================== Ⅲ, Ⅳ 축약 쪽
C3 = 'Ⅲ. 적용성 검토'; C4 = 'Ⅳ. 연구개발 추진 방향'; F4 = '연구개발 추진 방향 및 로드맵(안)'
def two2(label, title, sub, num, hl, hr):
    s = page(label, title, sub, num)
    panel(s, L, PY, HW, PH, hl, []); panel(s, XR, PY, HW, PH, hr, [])
    order.append(s)
    return s, PY + 603504
def wide2(label, title, sub, num, head, ck, key, cap, notes_=None):
    s = page(label, title, sub, num)
    yy = panel(s, L, PY, W, PH, head, [ck], size=13)
    bot = PY + PH - 91440; nh = 0
    if notes_:
        nh = notes(s, L, 0, W - 201168, notes_, draw_=False)
        notes(s, L + 146304, bot - nh, W - 292608, notes_)
    fig(s, key, L + 100584, yy, W - 201168, bot - nh - yy, cap)
    order.append(s)
    return s

# ---- Ⅲ 한 쪽
DRAWN['f_demo'] = ([
    ('box', 0, 0, 28000, 2800, ['공개 자료 3종', '시간 측정값, 방류 승인 기록, 운영 규정'], W_),
    ('arrow', 7000, 2800, 7000, 3900), ('arrow', 21000, 2800, 21000, 3900),
    ('box', 0, 3900, 13500, 3600, ['지식그래프(KG)', 'Class 6개, 관계 9개', 'Entity 264개, 관계 418개'], G_),
    ('box', 14500, 3900, 13500, 3600, ['외부 저장소', '측정값 약 87만 행', '규정 원문'], P_),
    ('arrow', 7000, 7500, 7000, 8600), ('arrow', 21000, 7500, 21000, 8600),
    ('box', 0, 8600, 28000, 2800, ['질의응답', '댐 4개, 질문 범주 6개, 생성 모델은 범용 LLM'], B_),
], 28000, 11400)
s, y0 = two2(C3, '시범 구성 및 현장 시연', '공개 자료로 구성한 시범 지식기반과 현장 시연', '1.', '시범 구성', '현장 시연')
yy = y0 + check(s, IX, y0, IW, '제시한 온톨로지(안)과 통합 파이프라인(안)이 실제 자료에서 동작하는지를 공개 자료로 확인', 13)
_nl = ['질문을 해석하고 KG와 저장소에서 근거를 찾아 출처 번호를 붙여 응답하는 흐름을 구성']
_nh = notes(s, IX, 0, IW, _nl, draw_=False)
fig(s, 'f_demo', IX, yy, IW, PY + PH - 91440 - _nh - 27432 - yy, '시범 구성의 규모')
notes(s, IX + 45720, PY + PH - 91440 - _nh, IW - 45720, _nl)
ry = y0 + check(s, RXI, y0, IW, '현장에서 노트북으로 직접 질문을 입력하고, 응답의 출처 번호를 눌러 근거 원문을 확인', 13)
_nl = ['질문 해석은 LLM이 수행하므로, 같은 의도라도 표현에 따라 응답하지 못하는 경우가 있음']
_nh = notes(s, RXI, 0, IW, _nl, draw_=False)
fig(s, os.path.join(KFIG, 'demo_screen.png'), RXI, ry, IW, PY + PH - 91440 - _nh - 27432 - ry, '시범 구성의 질의응답 화면')
notes(s, RXI + 45720, PY + PH - 91440 - _nh, IW - 45720, _nl)

# ---- Ⅳ-1 목표, 추진 원칙, 기대효과
_p = [['근거 기반의 정보 제공', '출처와 기준 시점을 제시'], ['기능과 실행 권한의 분리', '실행 여부는 정책과 Harness가 결정'],
      ['검증에 따른 단계적 확대', '조회에서 계산, 모의실행으로 확대'], ['실패 시 안전 확보', '오류 시 실행을 보류하고 사유 제시'],
      ['운영자 중심의 판단과 통제', '최종 판단과 예외 승인은 운영자'], ['평가와 학습·개선의 분리', '승인된 결과만 운영환경에 반영']]
DRAWN['f_princ'] = ([('box', (k % 2) * 14300, (k // 2) * 3300, 13700, 2800, _p[k], B_) for k in range(6)], 28000, 3 * 3300 - 500)
_e = [['신규자의 전문성 및 업무 수행역량 확보', '근거와 절차 안내로 업무 적응기간 단축'], ['야간·고부담 근무의 업무 부담 완화', '반복적인 자료 확인과 분석 준비를 보조'],
      ['의사결정 준비시간 단축', '자료 취합, 계산, 모형 실행 준비를 연계'], ['상황보고 및 인수인계 부담 완화', '현황과 검토사항을 기록·정리'],
      ['댐 운영 효율 향상과 운영위험 저감', '실제 효과는 현장 실증으로 검증']]
DRAWN['f_effect'] = ([('box', 0, k * 2900, 28000, 2400, _e[k], G_) for k in range(5)], 28000, 5 * 2900 - 500)
s, y0 = two2(C4, F4, '연구개발 목표, 추진 원칙과 기대효과', '1.', '최종 목표와 추진 원칙', '기대효과')
yy = y0 + check(s, IX, y0, IW, '정보의 확보·검증·계산·모형 실행을 통제된 절차로 연계하고, 전 과정을 추적·재현·감사할 수 있는 지원체계를 구축', 13)
yy = yy + check(s, IX, yy, IW, '운영 의사결정과 실행 승인은 운영자와 기존 승인체계에 두고, AI는 정의된 권한 범위에서 분석과 판단을 지원', 13)
fig(s, 'f_princ', IX, yy, IW, PY + PH - 91440 - yy, '추진 원칙')
ry = y0 + check(s, RXI, y0, IW, '운영자의 판단을 대체하거나 인원을 감축하기보다, 개인의 역량을 보완하고 반복적인 업무를 줄여 의사결정의 품질과 근무 여건을 함께 개선', 13)
fig(s, 'f_effect', RXI, ry, IW, PY + PH - 91440 - ry, '기대효과')

# ---- Ⅳ-3 7개년 로드맵 한눈에
_yr = [['1년차', '업무와 요구정보 분석', '자료 수집·정제', '통합시스템 설계', '핵심 기능 시제품'], ['2년차', '통합시스템 개발·구축', '검색·응답, 근거 제시', '성능평가', '사용자·운영 지침'],
       ['3년차', '현장 검증·고도화', '오류 유형과 한계 분석', 'Agentic AI 확장', 'Framework 설계'], ['4년차', 'KG Action 메타모델', 'Agent/Tool 연계 규격', 'Harness 시제품', 'WIOS 연계 모듈'],
       ['5년차', '복합 실행경로 검증', 'WIOS 모형 연계', '실행·중단 기준', '종합평가 보고서'], ['6년차', '운영기록 학습자료화', '오프라인 학습·검증', '개선 후보 비교평가', '변경관리·승인 절차'],
       ['7년차', '개선효과 독립 평가', '승인된 변경의 적용', '배포·복구 검증', '최종 성과보고서']]
_ph = [(0, 3, '1단계 기반기술 확보(1~3년차)', 'RAG·도메인 특화 LLM 기반 통합시스템', B_), (3, 2, '2단계 시스템 지능화(4~5년차)', 'Harness 기반의 제한적 Agentic AI', G_), (5, 2, '3단계 재귀 학습형 AI(6~7년차)', '검증된 운영기록을 활용한 자기개선', P_)]
_r = []
for a_, n_, nm, goal, col in _ph:
    x = a_ * 6900; w_ = n_ * 6900 - 500
    _r += [('box', x, 0, w_, 2400, [nm, goal], col)]
for k in range(7):
    _r += [('box', k * 6900, 3300, 6400, 6200, _yr[k], [B_, B_, B_, G_, G_, P_, P_][k] if False else W_), ('arrow', k * 6900 + 3200, 2400, k * 6900 + 3200, 3300)]
    if k < 6: _r += [('arrow', k * 6900 + 6400, 6400, k * 6900 + 6900, 6400)]
_r += [('text', 27600, 9800, 13800, 1200, ['5년차 말 종합평가 후 조건부 진입'])]
DRAWN['f_road'] = (_r, 47800, 11000)
wide2(C4, F4, '7개년 단계별 추진 로드맵', '3.', '단계별 목표와 연차별 주요 내용',
    '선행 단계의 성과를 다음 단계의 착수 근거로 하는 3단계 로드맵(3단계는 5차년도 말 종합평가 후 조건부 추진)',
    'f_road', '7개년 단계별 연구개발 로드맵', [
    '3단계는 5년차 말 종합평가에서 추진 조건을 충족한 경우에 착수하며, 충족하지 못하면 미추진, 범위 축소 또는 추진 시기 조정을 검토'])

# ------------------------------------------------------------------ 순서 정리: 기준 발표자료의 나머지 슬라이드는 뺀다
sldIdLst = prs.slides._sldIdLst
RID = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
key = lambda sl: str(sl.part.partname)                      # 슬라이드 객체는 매번 새로 만들어지므로 파일 이름으로 구분
keep = set(key(x) for x in order)
elems = {key(sl): e for sl, e in zip(list(prs.slides), list(sldIdLst))}
for sl, e in zip(list(prs.slides), list(sldIdLst)):
    if key(sl) not in keep:
        prs.part.drop_rel(e.get(RID)); sldIdLst.remove(e)
for e in list(sldIdLst):
    sldIdLst.remove(e)
for sl in order:
    sldIdLst.append(elems[key(sl)])
for i, sl in enumerate(prs.slides, 1):                      # 쪽 번호
    for sh in sl.shapes:
        if sh.name == 'Slide Number':
            t = sh._element.find('.//' + NS + 't')
            if t is not None: t.text = str(i)
prs.save(OUT)


