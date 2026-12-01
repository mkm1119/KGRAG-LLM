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
                    for r_ in p_.runs: r_.font.size = Pt(pt - 1)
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


def full(field, num, name, head, checks, caption, rows, widths, size=12, src=None, csize=13, max_rh=640080, bold_cols=(), label=None):
    """상자 하나: 소제목, 체크 줄, 표 제목, 표(, 자료 줄)."""
    s = page(label or C2, field, name, num)
    yy = panel(s, L, PY, W, PH, head, checks, size=csize)
    tcap(s, L + 100584, yy + 9144, W - 201168, caption)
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
  "[말할 내용] 데이터의 적정 수집 경로(안)입니다. 한수원 내부 자료, 곧 통합 운영 시스템을 주 수집 경로로 하고 공개 자료를 연계해서 씁니다. 한수원 관리 댐의 수문 자료와 발전 운영 자료, 운영 절차서는 내부 자료에서 수집하고, 기상, 방류 승인 기록, 운영 규정, 다른 기관이 제공하는 댐의 수문 자료는 공개 경로에서 가져옵니다. 두 자료는 같은 식별 키로 정리하고, 공개 자료는 반입 승인 절차를 거쳐 폐쇄망으로 들입니다.\n[참고] 식별 키는 어느 댐의 어느 시점 값인지를 가리키는 대상 코드와 시점입니다.",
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


# ------------------------------------------------------------------ 1-1 수자원 분야 사례 조사
N11 = '수자원 분야 사례 조사'
full(F1, '1-1', N11, '조사 범위와 세 유형의 개념', [
    '수자원 분야에 직접 적용한 국내외 사례와 국내 타 분야(금융, 법률, 국방, 시설 안전) 사례를 세 유형으로 나누어 조사'],
    '세 유형의 개념', [
    ['유형', '개념', '구성 방식'],
    ['RAG 기반 질의응답\n(검색 증강 생성)', '문서, 지식그래프(KG), DB에서 찾은 근거를 대규모 언어모델(LLM)의 입력에 넣어 응답을 생성하는 방식', '문서 검색형, KG 결합형, 정형 자료 조회형, 에이전트형'],
    ['도메인 특화 LLM\n(분야 특화 언어모델)', '분야의 문헌과 질의응답 자료로 모델을 추가 학습(미세조정)시켜 전문 용어와 지식을 모델의 가중치(학습으로 정해진 값)에 반영하는 방식', '추가 사전학습, 경량 미세조정, 미세조정과 검색의 결합'],
    ['운영지식 구조화\n(온톨로지·지식그래프)', '분야의 개념과 관계를 온톨로지로 정의하고, 문서와 DB에서 개체와 관계를 추출하여 지식그래프(KG)로 정리하는 방식', '온톨로지 설계, KG 구축, 저장과 활용']], [20, 50, 30])
full(F1, '1-1', N11, 'RAG 기반 질의응답: 조사한 사례', [
    '근거를 찾는 방법은 문서 검색, KG 조회와 문서 검색의 병행, DB·자료 API 호출, 여러 도구의 단계적 호출로 구분'],
    'RAG 기반 질의응답의 조사 사례', [
    ['구분', '조사한 사례(출처)', '다룬 내용'],
    ['수자원·물 관리', 'IWMS-LLM(He 외, 2025), WaterRAG(Zhai 외, 2026), WaterCopilot(Vickneswaran 외, 2026)', '유역 수자원 관리, 하수 처리'],
    ['수리시설·\n기술기준', 'KGL 수리시설 점검 QA(Yang 외, 2024), LSM-KG 제방 안전 QA(Zhang 외, 2025), 수리 지식 QA 라우팅(Han 외, 2026), MAAR(Yang 외, 2025), 하천사방 기술기준 QA(Yasuno, 2026)', '시설 점검, 위험 대응, 제방 안전, 기술기준'],
    ['홍수·재난', 'FKG-RAG(Karimanzira 외, 2025), R2RAG-Flood(Huang 외, 2026), FloodBrain(Colverd 외, 2023), FloodSQL-Bench(Liu 외, 2025), CrisiSense-RAG(Xiao 외, 2026), H–J 도시 홍수 다중 에이전트(Ji 외, 2025), CHA-Flood(Yang 외, 2026)', '위험 소통, 피해 추정, 비상 대응, 홍수 예보'],
    ['수문 모형\n에이전트', 'AQUAH(Yan 외, 2025), HydroAgent(Li 외, 2026)', '수문 모의 자동화, 모형 보정'],
    ['국내 타 분야', '금융 RAG 검색 최적화(Kim 외, 2025), 국내 기업용 RAG 질의응답(이광우·김수균, 2024), 개인정보보호법 RAG 챗봇(민기단 외, 2025), 대학 학사행정 RAG 질의응답(오재광·김수균, 2025)', '금융, 기업 문서, 법률, 학사 행정']], [14, 68, 18])
full(F1, '1-1', N11, '도메인 특화 LLM: 조사한 사례', [
    '분야 지식을 모델에 반영하는 방식은 추가 사전학습, 경량 미세조정, 미세조정과 검색·KG의 결합으로 구분'],
    '도메인 특화 LLM의 조사 사례', [
    ['구분', '조사한 사례(출처)', '방식'],
    ['추가 사전학습과 미세조정', 'WaterGPT(Ren 외, 2024), ClimateGPT(Thulke 외, 2024), OceanGPT(Bi 외, 2024)', '분야 문헌으로 추가 사전학습한 뒤 질의응답 자료로 미세조정'],
    ['경량 미세조정', 'HydroLLM(Kizilkaya 외, 2025), 수리시설 안전 위험 식별 모델(Liu 외, 2025), EnvGPT(Zhang 외, 2025)', '가중치는 그대로 두고 소수의 추가 매개변수만 학습(LoRA 계열)'],
    ['미세조정과 검색·KG의 결합', 'CSKR-LLM-HWCEC(Chen 외, 2026), GSI Agent(Wang, 2026)', '모델에 문서 검색과 KG를 결합하여 근거를 보강'],
    ['검색용 임베딩 모델 학습', 'HydroEmbed(Sajja 외, 2025)', '생성 모델은 그대로 두고 검색 모델만 학습'],
    ['모델 비교·평가', '수력 인허가 문서 정보 추출 비교(Yoon 외, 2026), Hydro-SE Bench(Hu 외, 2025), AtmosSci-Bench(Li 외, 2025)', '미세조정 없이 여러 모델의 분야 과업 성능을 비교'],
    ['국내 타 분야', 'Mistral 7B 보험 미세조정(정천수, 2024), Fact_Gen 고소장 범죄사실 생성(박지원 외, 2024), 전장 분석 RAG 선호 정렬 sLLM(Lee 외, 2025)', '금융, 법률, 국방 분야의 미세조정']], [19, 53, 28])
full(F1, '1-1', N11, '운영지식 구조화: 조사한 사례', [
    '온톨로지 설계, KG 구축, 저장과 활용의 단계로 구성되며, KG 구축 방식은 자료의 유형에 따라 다름'],
    '운영지식 구조화의 조사 사례', [
    ['구분', '조사한 사례(출처)', '구축·활용 방식'],
    ['서술형 보고서의 구조화', 'DDKG(Huang 외, 2026), 중력댐 결함 진단 KG(Pei 외, 2026), 홍수 온톨로지 반자동 구축(Li 외, 2025)', 'LLM 추출과 온톨로지 제약, 전문가 검토'],
    ['정형 자료(DB, 건축 정보 모델)의 통합', 'OntoDSMS(Zhou 외, 2023), DSAS 댐 안전 평가 시스템(Shu 외, 2025)', '대응 규칙으로 온톨로지에 연결'],
    ['기준·규정 문장의 구조화', '수리 시공 안전관리 기준 KG(Chen 외, 2024), 수문 기준 적합성 검토 KG(Ding 외, 2026)', '개체 인식 모델과 규칙으로 추출'],
    ['KG의 운영·예측 활용', 'KG 기반 저수지 최적 운영(Tang 외, 2024), LLM-KG-LSTM(Wang·Xu, 2025)', '최적 운영 모형의 구성, 수위 예측의 입력 구성'],
    ['타 분야 사례와 일반 방법', '옹벽 점검보고서 위험도 정량화(성지연 외, 2025), 국방 지휘통제 데이터 통합(김건영 외, 2025), 민감정보 유출 방지 KG 챗봇(유기동, 2024), GraphRAG(Edge 외, 2025), RailMain-KG(Papadakis 외, 2023), GraphAide(Purohit 외, 2024), Ontology Development 101(Noy·McGuinness, 2001) 등', '온톨로지 설계 절차, KG 구축과 질의응답 연결']], [19, 55, 26])
analysis(F1, '1-1', N11, 'RAG 기반 질의응답: 주요 사례의 비교 분석', [
    '수자원 운영 자료를 근거로 답하는 사례 가운데 구조가 서로 다른 세 사례를 주요 사례로 선정'],
    'RAG 기반 질의응답 주요 사례의 비교', [
    ['항목', 'KGL 수리시설 점검 QA\n(Yang 외, 2024)', '수리 지식 QA 라우팅\n(Han 외, 2026)', 'WaterCopilot\n(Vickneswaran 외, 2026)'],
    ['풀려는 문제', '점검 질의에 위험 유형이나 발생 부위가 빠진 경우가 많음', 'KG나 문서 한 가지 출처만 쓰면 답변 범위가 불완전', '유역 자료가 흩어져 있고 실시간 접근이 어려움'],
    ['기술 원리', '질의와 가까운 KG 경로를 LLM에 예시로 주어 질의를 단계적으로 명확화', '의도에 따라 KG 조회, 문서 검색, LLM 단독의 세 경로로 나누고, 운영·안전 질의는 근거가 없으면 응답을 보류', '정책 문서는 색인하여 검색하고, 실시간 수문 자료는 API를 호출하여 출처와 함께 응답'],
    ['보고된 결과', 'MRR(정답 순위 지표) 0.783(KG 기반 0.617, LLM 기반 0.604)', '정확도 86.4%(KG만 48.4%, LLM만 73.5%)', '질문 30개의 RAGAS(응답 품질 평가) 점수 약 0.80']], [13, 29, 29, 29], [
    '근거를 입력에 넣어 응답하는 구성은 같고, 근거를 찾는 대상(KG, 문서, 실시간 자료)이 다름',
    '문서는 검색으로, 수문 자료는 조회로 근거를 찾고, 근거가 없으면 응답을 보류하는 구성이 적합'])
analysis(F1, '1-1', N11, '도메인 특화 LLM: 주요 사례의 비교 분석', [
    '분야 지식을 모델에 반영하는 방식이 서로 다른 세 사례를 주요 사례로 선정'],
    '도메인 특화 LLM 주요 사례의 비교', [
    ['항목', 'WaterGPT\n(Ren 외, 2024)', 'HydroLLM\n(Kizilkaya 외, 2025)', 'CSKR-LLM-HWCEC\n(Chen 외, 2026)'],
    ['풀려는 문제', '범용 LLM의 수문·수자원 전문 지식과 용어 부족', '자료가 적은 조건에 맞는 모델 규모와 미세조정 방법', '시공 안전 기준 질의에서 문서 검색만으로는 오답이 발생'],
    ['기술 원리', '분야 문헌 약 11억 토큰으로 추가 사전학습한 뒤 질의응답 자료로 모델 전체를 미세조정', '규모가 다른 공개 모델 6종(매개변수 15억~320억 개)에 경량 미세조정(LoRA)을 적용하여 비교', '문서 검색으로 만든 1차 답변을 KG와 대조하고, KG의 개체·관계를 입력에 넣어 최종 답변을 생성'],
    ['보고된 결과', '분야 평가 83.09점(원본 모델 66.18점), 일반 평가는 약 8점 하락', '80억 개 규모 모델이 평균 75.7%로 가장 높고, 320억 개 규모 모델은 과적합', 'LLM, 검색, KG를 모두 쓴 구성이 가장 높음']], [13, 29, 29, 29], [
    '학습 자료가 적으면 큰 모델이 유리하지 않고, 검색과 KG를 결합한 구성이 가장 높은 결과',
    '댐 운영 문서의 규모에서는 경량 미세조정이 현실적이며, 검색 근거의 보완 수단으로 사용'])
analysis(F1, '1-1', N11, '운영지식 구조화: 주요 사례의 비교 분석', [
    '댐 분야에서 온톨로지와 KG를 구축한 세 사례를 주요 사례로 선정'],
    '운영지식 구조화 주요 사례의 비교', [
    ['항목', 'DDKG\n(Huang 외, 2026)', 'OntoDSMS\n(Zhou 외, 2023)', '중력댐 결함 진단 KG\n(Pei 외, 2026)'],
    ['풀려는 문제', '댐 결함 정보가 보고서에 흩어져 있어 재사용이 어려움', '여러 출처의 감시 자료를 통합하는 방법이 없음', '결함 진단이 전문가 판단에 의존하고 결함 사이의 전파 관계가 드러나지 않음'],
    ['기술 원리', 'LLM이 보고서에서 추출·분류한 결과를 온톨로지 제약으로 점검하고, 어긋난 것은 전문가 검토로 넘김', '계측 자료는 원래의 DB에 두고 표, 열, 행을 온톨로지에 대응시켜 연결', '온톨로지에 맞춘 프롬프트로 LLM이 개체·관계를 추출하고, 그래프의 경로를 따라 결함의 원인을 추론'],
    ['보고된 결과', '분류 평가 지표(F1) 92.87%, 90.76%', 'DB 질의와 같은 건수의 결과를 조회(응답 0.26초, DB 질의 2.72초)', '프롬프트 제약으로 추출 정밀도 약 12% 향상']], [13, 29, 29, 29], [
    '전문가가 온톨로지를 먼저 설계하는 점은 같고, 자료의 유형에 따라 구축 방식이 다름',
    '대상이 결함과 안전 감시이므로, 방류 승인, 운영 기준, 수문 상태의 온톨로지는 별도 설계가 필요'])
st(3)
full(F1, '1-1', N11, '댐 운영 적용 시사점', [
    '검색 근거에 기반한 응답을 기본으로 하고 운영지식 KG와 수문 자료 조회를 결합한 구성이 적합'],
    '사례에서 확인한 사항과 댐 운영 적용 방향', [
    ['구성요소', '사례에서 확인한 사항', '댐 운영 적용 방향', '근거 사례'],
    ['응답 구조', '검색 근거를 넣은 구성이 LLM 단독 구성보다 높은 결과를 보이고, KG만 쓰면 답변 범위가 좁아짐', '검색한 근거에 기반하여 응답하고, 근거가 없으면 답하지 않음', '수리 지식 QA 라우팅, WaterRAG'],
    ['운영지식', '댐 분야의 온톨로지와 KG는 결함 진단, 안전 평가, 계측 감시를 주로 다룸', '댐 운영을 대상으로 한 온톨로지와 KG를 설계하고, 온톨로지 제약과 전문가 검토로 점검', 'DDKG'],
    ['수문 자료', '계측값을 KG에 복제하지 않고 DB에 둔 채 연결한 구성이 응답 시간에서 유리', '측정자료 저장소에 두고 조회 도구로 연결', 'OntoDSMS, WaterCopilot'],
    ['생성 모델', '자료가 적을 때에는 큰 모델이 유리하지 않고, 학습된 지식은 내용이 바뀌면 다시 학습이 필요', '가중치가 공개된 모델을 기관 내부에서 구동하고, 경량 미세조정은 보완 수단으로 사용', 'HydroLLM, 하천사방 기술기준 QA'],
    ['운영자 역할', '출력을 전문가가 승인한 뒤 내보내는 단계를 둔 사례가 확인', '근거를 제시하고 최종 판단은 운영자가 수행', 'FKG-RAG']], [13, 36.4, 31.5, 19.2])
# ------------------------------------------------------------------ 1-2 국내 운영 여건 조사
N12 = '국내 운영 여건 조사'
full(F1, '1-2', N12, '한강수력본부 현장방문 조사에서 확인한 내용', [
    '댐 운영 실무자와의 질의응답으로 업무 절차, 자료 활용 방식, 의사결정 구조, 시스템 운영 환경을 조사'],
    '현장방문 조사에서 확인한 내용', [
    ['구분', '확인한 내용'],
    ['업무 절차', '• 발전 계획을 미리 세워 전력거래소에 제출하고, 실제 발전은 급전 지시(발전기의 가동·정지 지시), 지방자치단체의 요청, 수위 여건에 따라 관제원이 실시간으로 조정\n• 한강수계의 댐은 상류와 하류가 이어져 있어 한 댐의 방류가 하류 댐의 수위에 영향을 주며, 홍수기의 수문 방류는 홍수통제소와의 협의와 승인을 거쳐 수행'],
    ['자료 활용 방식', '• 수문 자료와 발전 운영 자료는 통합 운영 시스템(WIOS)에서 관리하고 조회\n• 운영 절차서는 사업소별로 작성되어 왔으며 통합 절차서로 정비하는 단계이고, 발전 계획을 변경한 사유와 같은 판단의 경위는 운영 자료에 남지 않음'],
    ['의사결정 구조', '• 규정에 정한 기준과 관계기관 협의에 따른 실제 운영이 다른 경우가 있음\n• 같은 조건에서 택할 수 있는 방안이 여럿이며(물을 아껴 발전 효율을 높이는 방안, 수문 방류를 피하려고 발전 방류를 늘리는 방안), 판단을 대신하는 기능보다 방안과 유의사항을 제시하는 기능이 필요하다는 의견'],
    ['시스템 운영 환경', '• 업무 시스템은 외부망과 분리된 폐쇄망에서 운영되어 LLM은 기관 내부에 설치하여 운영\n• 통합 운영 시스템은 댐 운영 모의 모델(물리 모델)을 갖추고 있으며 LLM 기능을 더하는 방안을 준비']], [13.3, 86.7])
full(F1, '1-2', N12, '현장 조사 결과에서 도출한 기술 적용 시 고려사항', [
    '답할 수 있는 범위를 정하고 그 범위 안에서 근거와 함께 정확하게 응답하는 구성이 필요'],
    '현장방문 조사 결과와 기술 적용 시 고려사항', [
    ['현장 조사에서 확인한 사항', '기술 적용 시 고려사항'],
    ['실제 운영은 급전 지시와 관계기관의 요청에 따라 관제원이 실시간으로 판단', '자료의 정리와 근거 제시를 1단계 범위로 설정'],
    ['규정의 기준과 실제 운영이 다르고 택할 수 있는 방안이 여럿', '규정 조문과 과거 운영 사례를 함께 근거로 제시하고 판단은 운영자가 수행'],
    ['운영 절차서를 통합 절차서로 정비하는 단계로 문서가 바뀌고 있음', '변동이 적은 기준은 KG로, 변동이 잦은 문서는 문서 검색 경로로 나누어 관리'],
    ['실무자의 질의는 짧고 표현이 다양', '짧은 질의로 근거가 자동으로 구성되도록 하고, 임베딩 모델(글을 의미 검색에 쓰는 수치로 바꾸는 모델)로 표현이 다른 질의를 해석'],
    ['폐쇄망에서 운영되며 통합 운영 시스템이 물리 모델을 갖춤', '기관 내부에 설치하고, 계산과 예측은 기존 물리 모델을 호출하여 결과를 근거에 포함']], [48, 52])
# ------------------------------------------------------------------ 1-3 적용 기술요소 및 모델 제안
N13 = '적용 기술요소 및 모델 제안'
full(F1, '1-3', N13, '사례 조사와 운영 여건 조사에서 도출한 핵심 기술요소', [
    '운영 기준과 운영 이력의 관계를 따라 근거를 찾는 지식기반, 갱신되는 수치의 연계, 근거를 제시하고 운영자가 판단하는 지원체계가 필요'],
    '핵심 기술요소와 근거가 된 조사 결과', [
    ['기술요소', '사례 조사 결과', '현장 조사 결과', '적용 방향'],
    ['지식기반 구성', 'KG에 답이 있는 질의는 KG 조회의 정확도가 가장 높고, 댐 분야 온톨로지는 결함과 안전 감시가 대상', '규정의 기준과 실제 운영이 달라 규정과 과거 운영 사례를 함께 확인할 필요', '댐을 중심으로 상태, 운영, 승인, 운영기준, 근거자료를 연결한 운영지식 KG'],
    ['수문자료 연계', '계측값을 DB에 둔 채 온톨로지와 연결하거나 실시간 수문 자료를 API로 조회', '수문 자료와 발전 운영 자료는 통합 운영 시스템에서 관리', '수치는 측정자료 저장소에 두고 KG의 식별 키로 연결'],
    ['운영자 지원체계', '근거가 없는 운영 질의에는 응답을 보류하고, 출력을 전문가가 확인하는 단계를 둠', '방안과 유의사항을 제시하고 최종 판단은 운영자가 하는 기능이 필요하다는 의견', '질의 해석, 근거 조회, 근거 묶음 구성, 소형 언어모델(sLLM)의 근거 기반 응답']], [14, 28.7, 28.7, 28.7])
split_fig(F1, '1-3', N13, '기술요소와 구성 방향을 반영한 \nRAG-sLLM 아키텍처(안)', [
    '지식기반 계층: KG에 개체 간 관계와 근거 출처를 구조화하고, 수치와 규정 원문은 외부 저장소에 두어 연계',
    '검색 계층: 질의의 의도와 대상을 파악하고 근거를 검색하여 근거 묶음으로 구성',
    '응답 계층: 근거 묶음을 입력으로 sLLM이 근거 중심으로 응답'],
    '계층의 구성', 's13_fig_arch', 'RAG-sLLM 아키텍처(안) 구성 계층', lw=0.40, ltall=True)
# ------------------------------------------------------------------ 2-1 수집 경로 조사
N21 = '수집 경로 조사'
full(F2, '2-1', N21, '공개 자료의 제공 경로와 제공 내용', [
    '수문, 기상, 방류 승인 기록, 운영 규정은 공개 경로로 제공되며, 기관마다 제공 방식과 자료 단위, 식별 체계가 다름'],
    '자료별 공개 수집 경로와 확인한 사항', [
    ['자료', '조사한 공개 경로', '확인한 사항'],
    ['수문', 'OpenAPI(10분·시간·일 자료), 웹 화면 조회, 파일', '기관마다 조회 키와 제공 기간이 다르고, 한수원 댐의 과거 이력은 제공 범위가 제한'],
    ['기상', '지상 기상 시간자료 OpenAPI', '지점별 시간자료의 이력을 제공'],
    ['방류 승인', '승인 건별 파일(CSV)', '승인일자, 방류 시작시간, 접수 방류량을 제공'],
    ['운영 규정', '법령 정보 OpenAPI, 첨부파일', '현행과 연혁을 제공'],
    ['시설 식별', '기관별 댐·관측소 코드', '기관마다 코드 체계가 달라 대응표가 필요']], [13.3, 36.7, 50])
full(F2, '2-1', N21, '한수원 내부 자료의 현황', [
    '한강수력본부 현장방문에서 확인한 내부 자료의 관리 현황'],
    '현장방문에서 확인한 한수원 내부 자료의 현황', [
    ['구분', '확인한 내용'],
    ['자료의 관리', '수문 자료와 발전 운영 자료는 통합 운영 시스템(WIOS)에서 관리하고 조회'],
    ['운영 실적', '운영 실적은 일 단위로 보고되며, 사용한 물의 양에 대한 발전량의 비(전수비) 같은 지표로 분석'],
    ['문서 자료', '운영 절차서는 사업소별로 작성되어 왔으며 통합 절차서로 정비하는 단계'],
    ['판단의 경위', '발전 계획을 변경한 사유와 같은 판단의 경위는 운영 자료에 함께 남지 않음'],
    ['운영 환경', '업무 시스템은 외부망과 분리된 폐쇄망에서 운영되며, 자료의 반입과 반출은 승인 절차를 거침']], [15, 85])
full(F2, '2-1', N21, '데이터의 적정 수집 경로(안)', [
    '한수원 내부 자료(통합 운영 시스템)를 주 수집 경로로 하고, 공개 자료를 연계하여 사용',
    '내부 자료와 공개 자료는 같은 식별 키(대상 코드, 시점)로 정리하고, 공개 자료는 반입 승인 절차를 거쳐 폐쇄망으로 들임'],
    '데이터의 적정 수집 경로(안)', [
    ['구분', '수집 경로', '대상 자료', '제공 방식, 수집 단위'],
    ['주 경로\n(한수원 내부 자료)', '통합 운영 시스템(WIOS)', '한수원 관리 댐의 수문 자료, 발전 계획·실적과 전력 단가, 운영 절차서(통합 절차서)', '내부 시스템 조회, 시스템의 저장 주기'],
    ['연계\n(공개 자료)', '수문 운영 정보 OpenAPI', '공개 자료가 제공되는 댐의 수문 자료', 'OpenAPI, 10분·시간·일'],
    ['연계\n(공개 자료)', '지상 기상 시간자료 조회 서비스', '기상 자료', 'OpenAPI, 시간'],
    ['연계\n(공개 자료)', '방류 승인 기록 파일', '방류 승인 기록', '파일(CSV), 승인 건별'],
    ['연계\n(공개 자료)', '법령 정보(행정규칙), 첨부파일', '운영 규정', 'OpenAPI·파일, 개정 시']], [17, 27, 34, 22])
# ------------------------------------------------------------------ 2-2 온톨로지·메타데이터 설계방안 조사
N22 = '온톨로지·메타데이터 설계방안 조사'
full(F2, '2-2', N22, '온톨로지의 개념과 구성요소', [
    '온톨로지는 분야에서 다루는 개념(Class), 개념 사이의 관계, 개념이 갖는 속성을 미리 정의해 둔 틀',
    '지식그래프(KG)는 이 틀에 따라 실제 자료를 개체(Entity)와 관계로 채운 것으로, 온톨로지가 설계도라면 KG는 설계도대로 채운 결과',
    '질문을 받으면 어느 댐의 어떤 기준과 승인인지를 관계를 따라 찾고, 값이 적힌 자료의 위치까지 추적'],
    '온톨로지와 KG의 구성요소', [
    ['구성요소', '뜻', '댐 운영에서의 예'],
    ['Class', '개념의 종류', '댐, 방류 승인, 운영기준'],
    ['관계', 'Class 사이의 연결', '댐과 방류 승인의 연결, 운영기준과 근거자료의 연결'],
    ['속성', '개체가 갖는 값과 그 형식', '홍수기 제한수위(EL.m), 승인일자'],
    ['Entity(개체)', 'Class에 속하는 개별 대상', '충주댐, 방류 승인 기록 한 건'],
    ['지식그래프(KG)', '온톨로지에 따라 Entity와 관계를 채운 그래프', '충주댐과 그 댐의 방류 승인, 운영기준, 근거자료가 연결된 그래프']], [17, 35, 48])
analysis(F2, '2-2', N22, '온톨로지 설계 방법의 조사와 비교', [
    '방법론, 댐 분야 적용 사례, LLM을 쓴 반자동 방법의 세 가지 설계 방법을 조사'],
    '온톨로지 설계 방법의 비교와 설계(안)에의 반영', [
    ['항목', '단계적 설계\n(Noy·McGuinness, 2001)', '댐 분야 적용\n(Zhou 외, 2023; Huang 외, 2026)', 'LLM을 쓴 반자동 방법\n(Li 외, 2025)'],
    ['출발점', '분야·범위와 역량 질문(온톨로지가 답해야 할 질문)', '대상 댐의 구조·계측 자료', '전문가가 정한 초기 온톨로지'],
    ['자료와의 연결', '마지막 단계에서 인스턴스 생성', 'DB의 표, 열, 행을 온톨로지에 대응', '문서 분류 후 허용된 관계 범위에서 연결'],
    ['초기 판 이후', '초기 판을 반복하여 수정', '전문가 검토로 노드 추가', '자동 필터와 전문가 검토 후 반영'],
    ['설계(안)에 반영', '질문과 범위를 먼저 정하고 Class, 관계, 속성을 단계적으로 정의', '댐을 중심으로 여러 출처의 자료를 연결하고, 수치는 저장소에 두고 연결', '초기 온톨로지를 정한 뒤 전문가 검토를 거쳐 확장']], [15, 28, 30, 27], [
    '세 방법 모두 초기 판을 만든 뒤 전문가 검토를 거쳐 넓혀 가는 절차를 사용',
    '선행 온톨로지의 대상은 구조·계측·결함이므로, 방류 승인·운영 기준·수문 상태의 Class는 새로 정의'])
mixed(F2, '2-2', N22, '댐 운영 온톨로지 설계(안)', [
    '운영자의 질문에서 출발하여 필요한 Class와 관계를 정의한 초기 온톨로지(안)이며, 댐을 중심으로 상태, 운영행위, 방류 승인, 운영기준을 연결하고 각 개체는 근거자료에 연결'],
    '댐 운영 온톨로지(안)의 Class', [['Class', '나타내는 대상'],
          ['댐', '댐·보 등 운영 대상 시설'],
          ['수문·기상 상태', '댐별 수문·기상 관측 항목'],
          ['운영행위', '방류 등 운영행위'],
          ['방류 승인', '방류 승인 기록'],
          ['운영기준', '홍수기 제한수위 등 운영 기준값'],
          ['근거자료', '값이 적힌 자료와 그 위치']], [36, 64],
    's22_fig_onto', '댐 운영 온톨로지(안)의 Class와 관계', lw=0.36)
stack_fig(F2, '2-2', N22, '초기 온톨로지의 확장 및 보완 절차(안)', [
    '초기 온톨로지(안)는 질문과 범위를 정하고 필요한 Class, 관계, 속성을 정의한 뒤 KG를 구축하고 점검하는 절차로 작성',
    '질문과 자료의 범위가 넓어지면 Class, 관계, 속성을 추가하고, 전문가 검토를 거쳐 판(버전)으로 관리하며 확장',
    '댐 사이의 상·하류 관계, 승인 기관과 시설 관리자, 발전 운영은 한수원 내부 자료를 적용하는 단계의 확장 대상'],
    's22_fig_proc', '온톨로지 설계와 확장 및 보완 절차(안)')
analysis(F2, '2-2', N22, '메타데이터의 개념과 선행 사례의 항목 비교', [
    '메타데이터는 자료 한 건이 어느 대상의, 어느 시점의, 어느 출처의 값인지를 적은 정보'],
    '선행 사례가 메타데이터로 둔 항목', [
    ['사례', '식별·연결', '출처·위치', '시점', '값·단위·형식'],
    ['Zhou 외(2023)', 'DB의 행을 개체에 대응', '원본 DB를 그대로 유지', '관측의 결과 시각', '결과값, 표고'],
    ['Shu 외(2025)', '센서, 부재, 관측의 배치 관계', '원본 DB와 BIM 자료', '결과 시각, 시간 간격', '결과값, 이상 점수'],
    ['Huang 외(2026)', '모든 자료를 댐 개체에 연결', '플랫폼의 표와 보고서를 구분', '논문에 제시되지 않음', '제원, 안전평가 등급'],
    ['Sun·Luo(2025)', '문서를 개체로 두고 문서 사이 관계 생성', '발행 기관', '발표일, 시행일', '키워드']], [16, 24, 22, 19, 19], [
    '여러 출처를 통합한 사례는 같은 대상을 가리키는 식별자의 대응을 따로 관리',
    '문서 자료를 다룬 사례는 발행 기관, 시행일과 같은 문서 단위의 정보를 내용과 구분하여 보관'])
full(F2, '2-2', N22, '메타데이터 설계요소(안)', [
    '수집 경로 조사에서 확인한 자료의 표기 현황과 선행 사례의 메타데이터 항목을 대조하여 설계요소를 도출'],
    '메타데이터 설계요소(안)와 온톨로지(안)에서의 반영', [
    ['설계요소', '자료의 현황', '설계(안)', '온톨로지(안)에서의 반영'],
    ['식별 키', '기관마다 코드 체계가 다름', '원자료의 키 값으로 식별 키를 구성, 기관별 코드·명칭 대응표 관리', '개체의 식별 키, 외부 저장소의 조회 키'],
    ['출처 정보', '제공 기관, 제공 방식이 자료마다 다름', '자료 이름, 종류, 자료 안의 위치를 기록', '근거자료 Class로 두고 각 개체에 연결'],
    ['시점 정보', '주기와 시각 표기가 자료마다 다름', '자료가 제공하는 정밀도를 유지, 승인일자와 방류 시작시간을 구분', '개체의 시각 속성, 측정값 조회의 시점 키'],
    ['단위·표기 형식', '쉼표가 든 문자열, 빈 값 등이 섞여 있음', '속성별 형식으로 통일, 원본 값은 보존', '속성마다 값의 유형과 단위를 정의'],
    ['자료 유형', '수치 시계열, 건별 기록, 규정 문서가 함께 있음', '유형별로 보관 위치를 지정', '개체·관계는 KG, 수치와 규정 원문은 외부 저장소']], [14, 26, 32, 28])
stack_fig(F2, '2-2', N22, '자료 유형별 전처리 체계(안)', [
    '메타데이터 설계요소(안)의 자료 유형과 표기 형식에 따라 자료를 구조화 자료, 수치 시계열, 문서 자료로 구분하여 처리',
    '표기 형식을 통일하고 출처·시점 정보를 유지하며, 원본 값은 그대로 두고 정리 내용을 기록'],
    's22_fig_prep', '자료 유형별 전처리 경로(안)')
# ------------------------------------------------------------------ 2-3 RAG-LLM 통합 파이프라인(안) 제시
N23 = 'RAG-LLM 통합 파이프라인(안) 제시'
full(F2, '2-3', N23, '지식기반 구축 단계(①~③)', [
    '수집 경로(안), 전처리 체계(안), 온톨로지 설계(안)를 수집, 전처리, 지식기반 구성의 세 단계로 연결',
    'KG에는 개체, 관계, 식별 키를 두고, 수치 시계열과 규정 원문은 외부 저장소에 두어 식별 키로 연결'],
    '지식기반 구축 단계의 입력·처리·산출', [
    ['단계', '입력', '처리', '산출', '적용한 (안)'],
    ['① 수집', '자료별 수집 경로', '수치 시계열은 식별 키 기준, 문서 자료는 문서 단위로 수집', '원본 자료', '수집 경로(안)'],
    ['② 전처리', '원본 자료', '자료 유형별 처리 경로 적용, 표기 형식 통일, 값은 원본 유지', '정리된 자료', '전처리 체계(안), 메타데이터 설계요소(안)'],
    ['③ 지식기반 구성', '정리된 자료, 온톨로지', '개체 생성, 관계 연결, 점검, 저장', 'KG, 외부 저장소', '온톨로지 설계(안)']], [15, 17, 34, 14, 20])
full(F2, '2-3', N23, '질의응답 단계(④~⑦)', [
    '질의 해석(④)과 응답(⑦)은 sLLM이 수행하고, 근거 조회(⑤)와 근거 정리(⑥)는 정해진 규칙에 따라 처리',
    '질의 해석의 출력은 정해 둔 질문 범주, 대상, 기간으로 제한하고, 범위 안에 있는지 확인한 뒤 근거를 조회'],
    '질의응답 단계의 처리와 산출', [
    ['단계', '처리', '산출', '처리 주체'],
    ['④ 질의 해석', '의도, 대상 댐, 기간을 추출하고 허용 범위 확인', '의도·대상·기간', 'sLLM'],
    ['⑤ 근거 조회', '의도별 질의 규칙으로 KG와 외부 저장소 조회', '개체·관계, 측정값, 규정 원문', '규칙'],
    ['⑥ 근거 정리', '의도별 구역으로 모으고 항목마다 출처 번호 부여', '근거 묶음', '규칙'],
    ['⑦ 응답', '근거와 판단을 구분하여 응답', '출처 번호가 포함된 응답', 'sLLM']], [18, 46, 24, 12])
full(F2, '2-3', N23, '질의 해석과 근거 조회의 구성(안)', [
    '질의 해석의 결과는 의도, 대상, 기간의 세 항목으로 한정하고, 정해 둔 범위 안에 있는지 확인한 뒤 근거 조회로 전달',
    'KG는 의도별로 정해 둔 질의 규칙으로 조회하고, 수치와 규정 원문은 KG의 식별 키로 외부 저장소에서 조회'],
    '질의 해석과 근거 조회의 구성(안)', [
    ['단계', '항목', '구성(안)', '참고한 사례'],
    ['④ 질의 해석', '의도', '미리 정해 둔 질문 범주 가운데 질의가 해당하는 범주를 선택', '의도를 정해 둔 범주로 결정한 사례(Zhang 외, 2025)'],
    ['④ 질의 해석', '대상, 기간', '댐 이름은 KG의 댐 개체 식별 키에 대응시키고, 시점·기간 표현은 조회 구간으로 변환', '온톨로지의 구조로 의도를 제약한 사례(Kong 외, 2026)'],
    ['④ 질의 해석', '범위 확인', '추출 결과가 정해 둔 범주와 KG에 있는 대상 안에 있는지 확인', '그래프가 다루지 않는 질문은 조회 없이 거절(Kong 외, 2026)'],
    ['⑤ 근거 조회', 'KG 조회', '의도마다 조회할 개체와 관계의 경로를 질의 규칙으로 정해 두고 대상과 기간을 넣어 조회', '정해 둔 그래프 질의를 실행한 사례(Yasuno, 2026)'],
    ['⑤ 근거 조회', '외부 저장소 조회', 'KG에서 조회한 개체의 식별 키로 측정값과 규정 원문을 조회하고 근거 출처를 함께 포함', '수치를 원래의 저장소에서 조회한 사례(Zhou 외, 2023)']], [13, 13, 42, 32])
mixed(F2, '2-3', N23, '근거 묶음과 근거 사용 원칙(안)', [
    '조회한 근거를 구역별로 모으고 항목마다 출처 번호를 부여하여 sLLM에 전달'],
    '근거 사용 원칙(안)', [['항목', '내용'],
          ['근거의 사용', '근거 묶음의 내용만 사실로 사용, 사실마다 출처 번호 표기'],
          ['판단의 구분', '비교·해석은 판단임을 밝히고 근거를 표기'],
          ['근거가 없는 경우', '근거에 없는 내용은 자료에 없음으로 응답'],
          ['항목 불일치', '그 이름의 항목이 근거에 없으면 다른 값으로 대체하지 않음']], [30, 70],
    's23_frame_fig', '표준 프롬프트 프레임을 통한 근거 전달', lw=0.40)
stack_fig(F2, '2-3', N23, '지식기반 구축(①~③)과 질의응답(④~⑦)을 연결한 RAG-LLM 통합 파이프라인(안)', [
    '③의 산출인 KG와 외부 저장소가 지식기반 구축과 질의응답을 잇는 접점',
    '질의응답에서는 질의, 의도·대상·기간, 근거, 근거 묶음, 응답의 순서로 정보를 전달'],
    's23_pipeline', 'RAG-LLM 통합 파이프라인(안)')
st(None)
# ------------------------------------------------------------------ 과업 3·4: 인공지능학과 작성(항목마다 2장, 빈 상자)
for fi, (field, subs) in enumerate(ITEMS[2:], 2):
    for sub in subs:
        num, name = sub.split(' ', 1)
        for _ in range(2):
            s = page(C2, field, name, num)
            panel(s, L, PY, HW, PH)
            panel(s, XR, PY, HW, PH)
            MEMO[len(order)] = '[인공지능학과 작성] %s %s: 상자 머리(ㅇ)에 소제목, 체크 줄에 요지, 그 아래에 표나 그림을 넣어 작성. 과업 1·2의 쪽(글과 표, 글과 그림)을 참고. 상자 수와 크기는 내용에 맞게 조정하고, 장이 모자라면 슬라이드를 복제' % (num, name)
            order.append(s)

# ================================================================== Ⅲ 적용성 검토(시범 구성과 현장 시연)
order.append(divider('Ⅲ', '적용성 검토', '시범 구성과 현장 시연'))
C3 = 'Ⅲ. 적용성 검토'
mixed('1. 시범 구성', '1.', '공개 자료로 구성한 시범 지식기반과 질의응답', '시범 구성의 범위', [
    '제시한 온톨로지(안)와 통합 파이프라인(안)이 실제 자료에서 동작하는지를 공개 자료로 확인',
    '질문을 해석하고 KG와 저장소에서 근거를 찾아 출처 번호를 붙여 응답하는 흐름을 구성'],
    '시범 구성의 규모', [['구분', '내용'],
        ['자료', '공개 자료 3종(시간 측정값, 방류 승인 기록, 운영 규정)'],
        ['온톨로지', 'Class 6개, 관계 9개'],
        ['지식그래프(KG)', 'Entity 264개, 관계 418개'],
        ['외부 저장소', '측정값 약 87만 행, 규정 원문'],
        ['대상', '댐 4개, 질문 범주 6개'],
        ['생성 모델', '범용 LLM']], [32, 68],
    's23_pipeline', '시범 구성에 적용한 파이프라인(생성 모델은 범용 LLM)', lw=0.40, label=C3)
s = page(C3, '1. 시범 구성', '질문 하나의 처리 과정(예)', '1.')
panel(s, L, PY, W, PH, '질의 해석부터 응답까지의 처리 예', [])
QX, QY, QW = L + 137160, PY + 594360, W - 274320
rect(s, QX, QY, QW, 420624, 'FDF5E2', line='D9B44A', round_=True)
_mid(put(s, 'bold14', QX + 137160, QY, QW - 274320, 420624, '질문   "2020년 8월 충주댐 방류 승인과 운영행위, 그때의 수문 상태를 알려줘."', size=14, color=INK))
STEPS = [('④ 질의 해석', 'LLM', '질문 범주: 과거 상태, 운영행위, 방류 승인  /  대상: 충주댐  /  기간: 2020년 8월'),
         ('⑤ 근거 조회', '규칙', 'KG에서 운영행위 1건과 방류 승인 3건을 조회하고, 운영 시각(2020-08-02 18:00)의 측정값을 저장소에서 조회'),
         ('⑥ 근거 정리', '규칙', '질문 범주별 구역으로 근거를 모으고 항목마다 출처 번호를 부여'),
         ('⑦ 응답', 'LLM', '근거(출처 번호를 붙인 사실)와 판단(어느 근거에서 나온 판단인지 표기)으로 나누어 응답')]
SY = QY + 420624 + 137160; SH = (PY + PH - 137160 - SY - 3 * 109728) // 4
for k_, (nm_, who_, tx_) in enumerate(STEPS):
    y_ = SY + k_ * (SH + 109728)
    rect(s, QX, y_, 2011680, SH, NAVY, round_=True)
    _mid(put(s, 'bold14', QX, y_, 2011680, SH, nm_, size=15, color='FFFFFF', align=PP_ALIGN.CENTER))
    rect(s, QX + 2103120, y_, 1005840, SH, 'DCE9F7' if who_ == '규칙' else 'F9ECEC', line='B6BCC6', round_=True)
    _mid(put(s, 'bold14', QX + 2103120, y_, 1005840, SH, who_, size=13, color=NAVY, align=PP_ALIGN.CENTER))
    rect(s, QX + 3200400, y_, QW - 3200400, SH, 'FFFFFF', line='B6BCC6', round_=True)
    _mid(put(s, 'body', QX + 3337560, y_, QW - 3474720, SH, tx_, size=14, color=INK))
    if k_ < 3:
        arrow(s, QX + 1005840, y_ + SH, QX + 1005840, y_ + SH + 109728)
order.append(s)
s = page(C3, '2. 현장 시연', '시연 질문의 구성', '2.')
yy = panel(s, L, PY, W, PH, '질문 범주마다 대응하는 질문과 두 범주를 이어서 묻는 질문으로 구성', [
    '현장에서 노트북으로 직접 질문을 입력하고, 응답의 출처 번호를 눌러 근거 원문을 확인'], size=13)
tcap(s, L + 100584, yy + 9144, W - 201168, '시연 질문')
rows = [['질문 범주', '확인하는 내용', '시연 질문'],
        ['현재 상태', '대상 댐의 현재 수문·기상 상태', '충주댐 지금 상황 알려줘'],
        ['과거 상태', '과거 시점의 수문·기상 상태', '2020년 8월 2일 18시 충주댐 수위는?'],
        ['운영행위', '과거에 실제로 수행된 운영행위', '2011년 7월 충주댐 방류 조작 기록 알려줘'],
        ['방류 승인', '과거의 방류 승인과 승인 내용', '2020년 8월 충주댐 방류 승인이 어떻게 바뀌었는지 정리해줘'],
        ['운영기준', '현재 적용되는 운영기준과 기준값', '충주댐 홍수기 제한수위는 얼마야?'],
        ['근거', '기준을 확인할 수 있는 공식 근거', '충주댐 제한수위 근거 규정이 뭐야?'],
        ['현재 상태 + 운영기준', '현재 상태와 운영기준을 함께 확인', '충주댐 지금 수위가 홍수기 제한수위보다 높아?'],
        ['운영행위 → 과거 상태', '운영행위를 찾고 그 시점의 상태를 확인', '2011년 7월 충주댐 방류 조작 시점마다 수위와 유입량은?']]
ty = yy + 301752
ftbl(s, rows, [22, 34, 44], L + 100584, ty, W - 201168, PY + PH - 91440 - ty)
order.append(s)
s = page(C3, '2. 현장 시연', '시연 화면과 진행 순서', '2.')
LW3 = int(W * 0.44); RX3 = L + LW3 + 182880; RW3 = L + W - RX3
panel(s, L, PY, LW3, PH, '진행 순서', [
    '① 대상 댐과 물어볼 수 있는 질문 종류를 확인',
    '② 질문 범주별 질문을 입력하고 응답의 근거와 판단을 확인',
    '③ 출처 번호를 눌러 측정값, 승인 기록, 규정 원문을 확인',
    '④ 두 범주를 이어서 묻는 질문으로 근거 구성을 확인',
    '⑤ 참석자가 대상 댐과 질문 범주의 범위 안에서 질문을 입력',
    '질문 해석은 LLM이 수행하므로, 같은 의도라도 표현에 따라 응답하지 못하는 경우가 있음'], size=13, fill=True)
panel(s, RX3, PY, RW3, PH, '시연 화면', [])
fig(s, os.path.join(KFIG, 'demo_screen.png'), RX3 + 137160, PY + 594360, RW3 - 274320, PH - 685800, '시범 구성의 질의응답 화면')
MEMO[len(order)] = '현장 시연: 노트북으로 직접 시연하는 것을 목표로 함. 접속 방식(연구실 서버 연결 또는 노트북 단독 구동)과 예비용 시연 영상 사용 여부를 정한 뒤 진행 순서를 확정'
order.append(s)

# ================================================================== Ⅳ 연구개발 추진 방향
order.append(divider('Ⅳ', '연구개발 추진 방향', '후속 연구개발 방향과 로드맵(안)'))
C4 = 'Ⅳ. 연구개발 추진 방향'; F4 = '연구개발 추진 방향 및 로드맵(안)'
full(F4, '1.', '연구개발 목표와 추진 원칙', '최종 목표와 추진 원칙', [
    '정보의 확보·검증·계산·모형 실행을 통제된 절차로 연계하고, 전 과정을 추적·재현·감사할 수 있는 지원체계를 구축',
    '운영 의사결정과 실행 승인은 운영자와 기존 승인체계에 두고, AI는 정의된 권한 범위에서 분석과 판단을 지원'],
    '추진 원칙', [
    ['추진 원칙', '내용'],
    ['근거 기반의 정보 제공', '응답과 실행 결과에 자료의 출처와 기준 시점을 제시하고, 계산·모의 결과에는 계산식, 입력자료, 버전, 검증 결과를 기록'],
    ['기능과 실행 권한의 분리', 'LLM은 업무 계획과 Agent·Tool 호출 요청을 생성하고, 실행 여부와 범위는 운영정책과 Agent Harness의 검증으로 결정'],
    ['검증에 따른 단계적 확대', '위험도가 낮은 조회·검색·설명 업무에서 시작하여 계산, 모의실행, 복합 실행경로로 확대'],
    ['실패 시 안전 확보', '자료 부족, 조건 누락, 권한 부재, 도구 오류, 결과 불일치가 발생하면 실행을 보류·중단하고 사유를 운영자에게 제시'],
    ['운영자 중심의 판단과 통제', '최종 판단, 예외 승인, 피드백의 반영 여부는 운영자가 결정'],
    ['평가와 학습·개선의 분리', '평가자료는 학습·개선 자료와 분리하여 관리하고, 검증을 거쳐 승인된 결과만 운영환경에 반영']], [21, 79], label=C4)
split_fig(F4, '2.', '목표 시스템 구조', '계층 구조', [
    '운영자 인터페이스와 Agent Harness 사이에 도메인 특화 LLM과 KG 기반 Context Engineering 계층을 둠',
    '이 계층은 질문의 목적을 해석하고 필요한 변수와 정보를 식별하며, KG에서 가능한 Action과 입력 의존관계를 찾아 실행계획을 구성',
    'Agent Harness는 자료 가용성, 권한, 입력조건, 검증정책을 확인한 뒤 허용된 Agent 또는 Tool만 실행',
    '실행 결과는 출력 검증과 근거 정리를 거쳐 운영자에게 제공하고, 계획·입력·호출·결과·검증 이력을 함께 기록'],
    'KG 기반 지능형 댐 운영 지원시스템', os.path.join(KFIG, 'roadmap_fig_target.png'), 'KG 기반 지능형 댐 운영 지원시스템의 목표 구조', lw=0.40, label=C4)
split_fig(F4, '2.', '목표 시스템 구조', 'KG 기반 Action 메타모델', [
    '변수·요구정보에서 출발하여 그 정보를 얻는 Action Class와 실행 Agent·Tool을 차례로 연결',
    '각 Action에 입력자료, 선행조건, 출력 형식, 실행 구현, 검증 규칙을 연결',
    '복합 질문은 Action 의존관계로 분해하고, 선행 Action의 출력이 검증을 통과한 경우에만 후속 Action을 실행',
    'WIOS는 초기에 읽기 전용 또는 모의실행 Adapter로 연계하고 버전·입력·출력·실행시간을 기록'],
    '변수·요구정보 중심의 Action 매핑', os.path.join(KFIG, 'roadmap_fig_action.png'), '변수·요구정보 중심의 Action 매핑과 실행 흐름', lw=0.40, label=C4)
s = page(C4, F4, '7개년 단계별 추진 로드맵', '3.')
yy = panel(s, L, PY, W, PH, '선행 단계의 성과를 다음 단계의 착수 근거로 하는 3단계 로드맵(3단계는 5차년도 말 종합평가 후 조건부 추진)', [])
FH = 1234440
fig(s, 's6_roadmap_bars', L + 228600, yy + 27432, W - 457200, FH, '단계별 연구개발 로드맵')
ty = yy + 27432 + FH + 45720
tcap(s, L + 100584, ty, W - 201168, '단계별 목표와 주요 내용'); ty += 301752
ftbl(s, [['단계', '기간', '목표', '주요 내용'],
         ['1단계 기반기술 확보', '1~3년차(3년)', 'RAG·도메인 특화 LLM 기반 통합시스템', '1~2년차 시스템 개발·구축, 3년차 현장 검증·고도화, 3년차 차기 단계 준비(Agentic AI 확장 Framework와 Feasibility·PoC)'],
         ['2단계 시스템 지능화', '4~5년차(2년)', 'Harness Engineering 기반 제한적 Agentic AI', 'KG Action 메타모델(변수·요구정보 → Action → Agent/Tool), 복합 실행경로·권한·검증, WIOS 연계 및 단계적 Context Engineering'],
         ['3단계 재귀 학습형 AI', '6~7년차(2년, 조건부)', '검증된 운영기록을 활용한 안전한 자기개선', '1~5년차 성과와 당시 기술 성숙도·실현가능성 평가 후 추진, 오프라인 학습 → 검증 → 승인 → 배포']],
     [15, 13, 24, 48], L + 100584, ty, W - 201168, PY + PH - 91440 - ty)
order.append(s)
full(F4, '4.', '단계별 연구내용과 핵심 성과물', '1단계 기반기술 확보(1~3년차)', [
    'RAG와 도메인 특화 LLM 기반의 댐 운영 지원 통합시스템을 개발·구축하고, 3년차에 현장 검증·고도화와 2단계 실현가능성 검토를 수행'],
    '1단계 연차별 연구내용과 핵심 성과물', [
    ['연차', '주요 연구내용', '핵심 성과물'],
    ['1년차', '댐 운영 업무와 요구정보 분석, 자료 수집·정제 및 품질 점검, 기존 KG 활용체계 정비, RAG와 도메인 특화 LLM의 적용방안 수립 및 핵심 기능 개발', '업무·요구사항 정의서, 정제 자료와 지식 기반, 통합시스템 설계서, 핵심 기능 시제품'],
    ['2년차', 'RAG·도메인 특화 LLM 기반 통합시스템 개발·구축, 검색·응답과 근거 제시 기능 통합, 사용자 인터페이스 및 접근권한 관리 구현, 업무 시나리오별 성능평가', '통합시스템, 업무별 평가자료와 성능평가 결과, 사용자·운영 지침'],
    ['3년차', '실제 업무 대상 검증·고도화, 오류 유형과 적용 한계 분석, Agentic AI 확장 Framework 설계, 제한 업무의 실현가능성 검토 및 PoC 수행', '검증·고도화된 통합시스템, 현장 검증보고서, 확장 Framework 설계서, 실현가능성·PoC 결과 및 2단계 전환 평가']], [9, 52, 39], label=C4)
full(F4, '4.', '단계별 연구내용과 핵심 성과물', '2단계 시스템 지능화(4~5년차)', [
    'Harness Engineering을 기반으로 계획 수립, 실행 승인, 도구 호출, 결과 검증을 하나의 체계로 연결하고, 제한된 업무부터 복합 업무로 확대'],
    '2단계 연차별 연구내용과 핵심 성과물', [
    ['연차', '주요 연구내용', '핵심 성과물'],
    ['4년차', '변수·요구정보 중심의 KG Action 메타모델 정의, Action별 입력·조건·출력 및 Agent/Tool 매핑, 입력 의존관계와 자료 가용성·권한·검증 조건을 확인하는 Agent Harness 개발, 제한 업무 실행 및 WIOS 연계 기능 구현', '확장 KG와 Action 명세, Agent/Tool 연계 규격, Agent Harness 시제품, WIOS 연계 모듈, 제한 업무 검증 결과'],
    ['5년차', '복합 실행경로와 WIOS 모형 연계 검증, 업무별 Context Engineering 고도화, 실행범위·중단조건 및 감사·재현 체계 확립, 1~5년차 성과와 기술 성숙도·실현가능성 종합평가', '지능화 통합시스템, 업무별 실행·중단 기준, 실행 이력·재현 체계, 종합평가 보고서 및 3단계 추진 여부·범위 결정안']], [9, 52, 39], label=C4)
full(F4, '4.', '단계별 연구내용과 핵심 성과물', '3단계 재귀 학습형 AI(6~7년차, 조건부)', [
    '5년차 말 종합평가에서 추진 조건을 충족한 경우에 착수하며, 조건을 충족하지 못하면 미추진, 범위 축소 또는 추진 시기 조정을 검토'],
    '3단계 연차별 연구내용과 핵심 성과물', [
    ['연차', '주요 연구내용', '핵심 성과물'],
    ['6년차', '검증된 운영기록과 피드백의 학습자료화, 오프라인 학습·검증체계 구축, 개선 후보의 성능·안전성 비교평가, 변경사항의 승인·배포 및 복구 절차 설계', '검증된 학습자료, 오프라인 학습·평가 환경, 개선 후보와 비교평가 결과, 변경관리·승인·배포 절차'],
    ['7년차', '개선효과와 안전성의 독립 평가, 승인된 변경사항의 단계적 적용, 운영환경에서의 성능 유지와 복구 가능성 검증, 지속적인 학습·개선 운영체계 정립', '독립 평가보고서, 검증·승인된 개선 결과, 배포·복구 검증 결과, 학습·개선 운영 지침 및 최종 성과보고서']], [9, 52, 39], label=C4)
full(F4, '5.', '기대효과', '운영자의 역량 보완과 반복 업무의 경감', [
    '운영자의 판단을 대체하거나 전체 인원을 감축하기보다, 개인의 역량을 보완하고 반복적인 업무를 줄여 의사결정의 품질과 근무 여건을 함께 개선'],
    '기대효과', [
    ['기대효과', '내용'],
    ['신규자의 전문성 및 업무 수행역량 확보', '운영지침, 수문자료, 과거 사례를 근거와 함께 확인하고 상황별 검토사항과 업무 절차를 안내받아 업무 적응기간을 단축'],
    ['야간·고부담 근무의 인력 투입 및 업무 부담 완화', '반복적인 자료 확인, 분석 준비, 정형적인 지원업무를 시스템이 보조하여 운영자가 상황 판단과 예외 대응에 집중'],
    ['의사결정 준비시간 단축', '자료의 검색·취합, 기준 시점과 누락 여부 확인, 계산 및 모형 실행 준비를 연계하여 준비업무를 줄이고 대안 비교를 신속하게 수행'],
    ['상황보고 및 인수인계 부담 완화', '근무 중 확인한 현황, 사용 자료, 분석 결과, 주요 검토사항을 기록·정리하여 상황보고와 인수인계 자료로 활용'],
    ['댐 운영 효율 향상과 발전량 증대 및 운영위험 저감', '필수 운영조건을 충족하는 범위에서 수자원의 활용 효율을 높이고 잠재적인 운영위험을 조기에 파악하며, 실제 효과는 현장 실증으로 검증']], [30, 70], label=C4)
order.append(thanks)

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


def add_memos(path, memos, author='Claude'):
    """저장한 pptx에 메모(댓글)를 단다. memos: {슬라이드 순번(0부터): 글}. 저장하면 슬라이드 파일 이름이 순서대로 매겨진다."""
    import zipfile, shutil, re
    from xml.sax.saxutils import escape
    tmp = path + '.tmp'; zi = zipfile.ZipFile(path); zo = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
    PNS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
    REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
    HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    _rel = {re.search(r'Id="([^"]+)"', m).group(1): re.search(r'Target="([^"]+)"', m).group(1) for m in re.findall(r'<Relationship [^>]*/>', zi.read('ppt/_rels/presentation.xml.rels').decode())}
    _ord = [_rel[r].split('/')[-1] for r in re.findall(r'<p:sldId [^>]*r:id="([^"]+)"', zi.read('ppt/presentation.xml').decode())]
    byfile = {_ord[i]: i for i in memos}                      # 슬라이드 파일 이름은 발표 순서와 다르므로 순서 목록에서 찾는다
    for it in zi.infolist():
        data = zi.read(it.filename)
        if it.filename == 'ppt/commentAuthors.xml':
            continue                                         # 기준 발표자료의 작성자 목록은 새로 쓴다
        if it.filename == '[Content_Types].xml':
            data = re.sub(r'<Override PartName="/ppt/commentAuthors.xml"[^>]*/>', '', data.decode()).encode()
            add = '<Override PartName="/ppt/commentAuthors.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.commentAuthors+xml"/>'
            add += ''.join('<Override PartName="/ppt/comments/comment%d.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.comments+xml"/>' % (k + 1) for k in range(len(memos)))
            data = data.decode().replace('</Types>', add + '</Types>').encode()
        elif it.filename == 'ppt/_rels/presentation.xml.rels':
            data = re.sub(r'<Relationship [^>]*commentAuthors[^>]*/>', '', data.decode()).encode()
            data = data.decode().replace('</Relationships>', '<Relationship Id="rIdCmAuth" Type="%scommentAuthors" Target="commentAuthors.xml"/></Relationships>' % REL).encode()
        else:
            m = re.match(r'ppt/slides/_rels/(slide[0-9]+[.]xml)[.]rels$', it.filename)
            if m and m.group(1) in byfile:
                k = sorted(memos).index(byfile[m.group(1)]) + 1
                data = data.decode().replace('</Relationships>', '<Relationship Id="rIdCm" Type="%scomments" Target="../comments/comment%d.xml"/></Relationships>' % (REL, k)).encode()
        zo.writestr(it, data)
    zo.writestr('ppt/commentAuthors.xml', HEAD + '<p:cmAuthorLst %s><p:cmAuthor id="1" name="%s" initials="C" lastIdx="%d" clrIdx="0"/></p:cmAuthorLst>' % (PNS, author, len(memos)))
    for k, i in enumerate(sorted(memos), 1):
        zo.writestr('ppt/comments/comment%d.xml' % k, HEAD + '<p:cmLst %s><p:cm authorId="1" dt="2026-11-23T21:00:00.000" idx="%d"><p:pos x="1745" y="663"/><p:text>%s</p:text></p:cm></p:cmLst>' % (PNS, k, escape(memos[i])))
    zo.close(); zi.close(); shutil.move(tmp, path)


add_memos(OUT, MEMO)
print('저장', OUT, '슬라이드', len(prs.slides))
