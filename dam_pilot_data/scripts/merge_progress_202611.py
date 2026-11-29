#!/usr/bin/env python3
"""11월 공정보고 취합: 인공지능학과 작성본(B)을 바탕으로 우리 작성본(A)의 2.3 본문·부록·추진현황·참고문헌을 옮기고,
현장방문 꼭지를 채운다. 두 파일의 글자·문단·테두리 모양 번호가 달라, 옮기는 문단이 쓰는 모양을 B의 header에서 찾거나 추가해 번호를 바꾼다.
사용: python3 -I merge_progress_202611.py <A.hwpx> <B.hwpx> <출력.hwpx>
"""
import re, sys, os, zipfile, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from final_report_lib import _top_paragraphs, text_of
from xml.sax.saxutils import escape

PA, PB, OUT = sys.argv[1:4]
ZA, ZB = zipfile.ZipFile(PA), zipfile.ZipFile(PB)
ha, hb = ZA.read('Contents/header.xml').decode(), ZB.read('Contents/header.xml').decode()
xa, xb = ZA.read('Contents/section0.xml').decode(), ZB.read('Contents/section0.xml').decode()
spa, spb = _top_paragraphs(xa), _top_paragraphs(xb)
A = [xa[a:b] for a, b in spa]; B = [xb[a:b] for a, b in spb]
headB, tailB = xb[:spb[0][0]], xb[spb[-1][1]:]
LANGS = ['HANGUL', 'LATIN', 'HANJA', 'JAPANESE', 'OTHER', 'SYMBOL', 'USER']


def defs(h, tag):
    return {int(m.group(1)): m.group(0) for m in re.finditer(r'<hh:%s id="(\d+)".*?</hh:%s>' % (tag, tag), h, flags=re.S)}


def noid(d):
    return re.sub(r'^(<hh:\w+) id="\d+"', r'\1', d)


# ---- 글꼴: 언어별로 A의 글꼴 번호를 B의 번호로(이름 기준). B에 없으면 추가
def fonts(h):
    out = {}
    for m in re.finditer(r'<hh:fontface lang="(\w+)" fontCnt="(\d+)">(.*?)</hh:fontface>', h, flags=re.S):
        out[m.group(1)] = [(int(f.group(1)), f.group(2), f.group(0)) for f in re.finditer(r'<hh:font id="(\d+)" face="([^"]*)".*?(?:/>|</hh:font>)', m.group(3), flags=re.S)]
    return out


fA, fB = fonts(ha), fonts(hb)
fontmap = {}
for lang in LANGS:
    byname = {n: i for i, n, _ in fB[lang]}
    for i, n, xml in fA[lang]:
        if n not in byname:
            ni = len(fB[lang]); fB[lang].append((ni, n, re.sub(r'id="\d+"', 'id="%d"' % ni, xml, count=1))); byname[n] = ni
            block = re.search(r'<hh:fontface lang="%s" fontCnt="\d+">.*?</hh:fontface>' % lang, hb, flags=re.S).group(0)
            nb = re.sub(r'fontCnt="\d+"', 'fontCnt="%d"' % (ni + 1), block, count=1).replace('</hh:fontface>', fB[lang][-1][2] + '</hh:fontface>')
            hb = hb.replace(block, nb); print('글꼴 추가', lang, n)
        fontmap[(lang, i)] = byname[n]

dA = {t: defs(ha, t) for t in ('borderFill', 'charPr', 'paraPr')}
dB = {t: defs(hb, t) for t in ('borderFill', 'charPr', 'paraPr')}
look = {t: {noid(v): k for k, v in dB[t].items()} for t in dB}
added = {t: [] for t in dB}
maps = {t: {} for t in dB}


def conv(tag, i):
    """A의 모양 번호 i를 B의 번호로 바꾼다(같은 정의가 없으면 B에 추가)."""
    if i in maps[tag]:
        return maps[tag][i]
    d = dA[tag][i]
    if tag in ('charPr', 'paraPr'):
        d = re.sub(r'borderFillIDRef="(\d+)"', lambda m: 'borderFillIDRef="%d"' % conv('borderFill', int(m.group(1))), d)
    if tag == 'charPr':
        def fr(m):
            vals = re.findall(r'(\w+)="(\d+)"', m.group(0))
            return '<hh:fontRef ' + ' '.join('%s="%d"' % (k, fontmap[(k.upper(), int(v))]) for k, v in vals) + '/>'
        d = re.sub(r'<hh:fontRef [^>]*/>', fr, d)
    key = noid(d)
    if key not in look[tag]:
        ni = max(dB[tag]) + 1 + len(added[tag])
        nd = re.sub(r'^(<hh:\w+) id="\d+"', r'\1 id="%d"' % ni, d)
        added[tag].append(nd); look[tag][key] = ni
    maps[tag][i] = look[tag][key]
    return maps[tag][i]


def port(p):
    """A의 문단 XML을 B의 모양 번호로 바꾼다."""
    p = re.sub(r'charPrIDRef="(\d+)"', lambda m: 'charPrIDRef="%d"' % conv('charPr', int(m.group(1))), p)
    p = re.sub(r'paraPrIDRef="(\d+)"', lambda m: 'paraPrIDRef="%d"' % conv('paraPr', int(m.group(1))), p)
    p = re.sub(r'borderFillIDRef="(\d+)"', lambda m: 'borderFillIDRef="%d"' % conv('borderFill', int(m.group(1))), p)
    return p


def find(ps, pat, after=0):
    return [i for i in range(after, len(ps)) if re.match(pat, text_of(ps[i]).strip())][0]


def retext(p, text):
    """문단의 글을 바꾼다(첫 run만 남기고 줄 배치 정보는 지워 한글이 다시 계산하게 한다)."""
    p = re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>', '', p, flags=re.S)
    runs = re.findall(r'<hp:run [^>]*>.*?</hp:run>|<hp:run [^>]*/>', p, flags=re.S)
    first = re.match(r'<hp:run [^>]*?/?>', runs[0]).group(0).rstrip('/>').rstrip() + '>'
    body = first + '<hp:t>' + escape(text) + '</hp:t></hp:run>'
    i = p.index(runs[0]); j = p.rindex(runs[-1]) + len(runs[-1])
    return p[:i] + body + p[j:]


# ---- 위치 찾기
a4 = find(A, r'^Ⅳ\. 세부 수행'); a23 = find(A, r'^2\.3 RAG', a4); a3 = find(A, r'^3\. sLLM', a23)
a_site = find(A, r'^□ 한수원 현장방문', a23)
a5 = find(A, r'^Ⅴ\. 부록'); a523 = find(A, r'^2\.3 RAG', a5); a6 = find(A, r'^Ⅵ\. 참고문헌')
b4 = find(B, r'^Ⅳ\. 세부 수행'); b23 = find(B, r'^2\.3 RAG', b4); b3 = find(B, r'^3\. sLLM', b23)
b5 = find(B, r'^Ⅴ\. 부록'); b523 = find(B, r'^2\.3 RAG', b5); b53 = find(B, r'^3\. sLLM', b523); b6 = find(B, r'^Ⅵ\. 참고문헌')

# ---- 현장방문 꼭지(최종보고서 1장 다절 3), 2장 나절의 내용을 줄여 적음)
P_SQ = A[a_site]
P_CI = [p for p in A[a23:a_site] if 'styleIDRef="29"' in p][0]
P_DS = [p for p in A[a23:a_site] if 'styleIDRef="30"' in p][0]
SITE = [('ci', '일정: 한수원 세미나 및 상황실 견학(10:30~12:30), 과업 수행 결과 발표 및 실무자 질의응답(13:30~15:30)'),
        ('ci', '현장방문 조사에서 확인한 사항'),
        ('ds', '업무 절차: 발전 계획을 미리 수립하여 제출하고, 실제 발전은 급전 지시와 관계기관의 요청, 수위 여건에 따라 조정'),
        ('ds', '자료 활용 방식: 수문 자료와 발전 운영 자료는 통합 운영 시스템(WEOS)에서 관리하며, 판단의 경위는 운영 자료에 함께 남지 않음'),
        ('ds', '의사결정 구조: 규정에 정한 기준과 실제 운영이 다른 경우가 있고, 택할 수 있는 운영 방안이 여럿임'),
        ('ds', '시스템 운영 환경: 업무 시스템은 외부망과 분리된 폐쇄망에서 운영되며, 통합 운영 시스템은 댐 운영 모의 모델(물리 모델)을 갖춤'),
        ('ci', '조사 결과에서 도출한 기술 적용 시 고려사항'),
        ('ds', '답할 수 있는 범위를 정하고 그 범위 안에서 근거와 함께 응답하는 구성'),
        ('ds', '규정 조문과 과거 운영 사례를 함께 근거로 제시하고, 택할 수 있는 방안이 여럿인 경우 여러 방안을 제시하여 판단은 운영자가 수행'),
        ('ds', '계산과 예측은 통합 운영 시스템의 물리 모델이 수행하고 LLM은 그 결과를 정리하여 전달하는 구성을 검토'),
        ('ds', '변동이 적은 운영 기준과 시설 정보는 KG로, 변동이 잦은 절차서는 문서 검색으로 나누어 관리하는 구성을 검토'),
        ('ci', '조사 결과는 최종 보고서의 국내 운영 여건 조사와 RAG-sLLM 아키텍처(안)에 반영')]
site = [P_SQ] + [retext(P_CI if k == 'ci' else P_DS, ('◦ ' if k == 'ci' else '- ') + t) for k, t in SITE]

body23 = [port(p) for p in A[a23 + 1:a_site] + site]
app23 = [port(p) for p in A[a523 + 1:a6]]

# ---- 참고문헌: 우리 8건을 앞에 두고 인공지능학과 목록을 뒤에 붙인다(같은 문헌은 하나로)
refA = [p for p in A[a6 + 1:] if re.match(r'^\d+\. ', text_of(p).strip())]
refB = [p for p in B[b6 + 1:] if re.match(r'^\d+\. ', text_of(p).strip())]
key = lambda p: re.sub(r'[^a-z가-힣]', '', re.search(r'["“]([^"”]+)["”]', text_of(p)).group(1).lower())[:40]
ka = {key(p): k for k, p in enumerate(refA, 1)}
newno, keep, n = {}, [], len(refA)
for k, p in enumerate(refB, 1):
    if key(p) in ka:
        newno[k] = ka[key(p)]
    else:
        n += 1; newno[k] = n; keep.append((n, p))
print('참고문헌: 우리 %d건 + 인공지능학과 %d건(중복 %d건 제외) = %d건' % (len(refA), len(keep), len(refB) - len(keep), n))


def renum_ref(p, no):
    done = [False]
    def f(m):
        if done[0]: return m.group(0)
        s = re.sub(r'^\s*\d+\.', '%d.' % no, m.group(1))
        if s != m.group(1): done[0] = True
        return '<hp:t>' + s + '</hp:t>'
    return re.sub(r'<hp:t>([^<]*)</hp:t>', f, p)


refs = [port(p) for p in refA] + [renum_ref(p, no) for no, p in keep]
tail_refs = [p for p in B[b6 + 1:] if not re.match(r'^\d+\. ', text_of(p).strip())]

# ---- 인공지능학과 본문·부록의 인용 번호를 새 번호로
cnt = [0]
def recite(p):
    def f(m):
        def g(c):
            cnt[0] += 1; return '[%d]' % newno[int(c.group(1))]
        return '<hp:t>' + re.sub(r'\[(\d+)\]', g, m.group(1)) + '</hp:t>'
    return re.sub(r'<hp:t>([^<]*)</hp:t>', f, p)


# ---- 추진현황 표: 우리 줄(2.)의 두 칸을 B의 같은 줄에 옮긴다
def cells_after(p, label):
    trs = list(re.finditer(r'<hp:tr>.*?</hp:tr>', p, flags=re.S))
    k = [i for i, m in enumerate(trs) if label in re.sub(r'<[^>]+>', '', m.group(0))][0]
    return trs[k + 1]


LAB = '2. LLM 활용 데이터 파이프라인 조사'
ta, tb = cells_after(A[a4 - 1], LAB), cells_after(B[b4 - 1], LAB)
subA = re.findall(r'(<hp:subList [^>]*>)(.*?)(</hp:subList>)', ta.group(0), flags=re.S)
k = [0]
def put_cell(m):
    inner = port(subA[k[0]][1]); k[0] += 1
    return m.group(1) + inner + m.group(3)
row_new = re.sub(r'(<hp:subList [^>]*>)(.*?)(</hp:subList>)', put_cell, tb.group(0), flags=re.S)
B[b4 - 1] = B[b4 - 1][:tb.start()] + row_new + B[b4 - 1][tb.end():]

# ---- 조립
out = (B[:b23 + 1] + body23 + [recite(p) for p in B[b3:b523 + 1]] + app23 + [recite(p) for p in B[b53:b6 + 1]] + refs + tail_refs)
sec = headB + ''.join(out) + tailB

# ---- header에 추가한 모양 넣기
for tag, cont in (('borderFill', 'borderFills'), ('charPr', 'charProperties'), ('paraPr', 'paraProperties')):
    if added[tag]:
        m = re.search(r'<hh:%s itemCnt="(\d+)">' % cont, hb)
        hb = hb.replace(m.group(0), '<hh:%s itemCnt="%d">' % (cont, int(m.group(1)) + len(added[tag])), 1)
        hb = hb.replace('</hh:%s>' % cont, ''.join(added[tag]) + '</hh:%s>' % cont, 1)
    print('모양', tag, '옮긴 종류', len(maps[tag]), '새로 추가', len(added[tag]))
print('인공지능학과 인용 번호 바꿈', cnt[0], '곳')

zo = zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED)
for it in ZB.infolist():
    data = ZB.read(it.filename)
    if it.filename == 'Contents/header.xml': data = hb.encode()
    elif it.filename == 'Contents/section0.xml': data = sec.encode()
    if it.filename == 'mimetype':
        zo.writestr(it, data, compress_type=zipfile.ZIP_STORED)
    else:
        zo.writestr(it, data)
zo.close()
print('저장', OUT, '문단', len(out))
