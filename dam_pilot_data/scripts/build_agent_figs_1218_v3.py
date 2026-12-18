#!/usr/bin/env python3
"""랩미팅 자료(2026.12.18) 4판 그림. 12/04 자료의 그림처럼 틀은 간단히 두고 아래에 실제 예를 붙인다.
예는 qa/records/20261218_eval180/의 e021, e161, e041, e143, e133, e108, e164 기록에서 옮긴 것이다(길이만 줄임).
사용: python3 build_agent_figs_1218_v3.py <출력 폴더>  →  <폴더>/agent_1218_v3.html
     node shot_figs.js <폴더>/agent_1218_v3.html <폴더> "" k0 k1 k2 k3 k4 k5 k6 k7
"""
import os, sys
_d = os.path.dirname(os.path.abspath(__file__))
_v1 = open(os.path.join(_d, 'build_agent_figs_1218.py'), encoding='utf-8').read()
exec(_v1[_v1.index('import os, sys'):_v1.index('# ================================================================== g1.')])
BAR = '#9fb3cc'; F_BAD = '#fdeaea'; F_OK = '#e6f2e4'


def head(x, y, w, s):
    rect(x, y, w, 24, NAVY, NAVY, 6, 1); text(x + w / 2, y + 16.5, s, 11.5, '#fff', bold=True)


def frame(x, y, w, h):
    rect(x, y, w, h, '#f7f8fa', '#c9d1dc', 8, 1.1)


def tri(x, y):
    o.append('<path d="M %s %s l 10 7 l -10 7 z" fill="#44546a"/>' % (x, y - 7))


def grid(x, y, widths, header, rows, rh=30, fills=None, tag='예'):
    """아래에 붙이는 예 표. rows의 칸은 문자열 또는 (문자열, 색, 굵게)."""
    X = [x]
    for w in widths:
        X.append(X[-1] + w)
    for j, t in enumerate(header):
        rect(X[j], y, widths[j], 22, F_BASE, '#9aa3b2', 0, 1); text(X[j] + widths[j] / 2, y + 15, t, 10.5, NAVY, bold=True)
    for k, r in enumerate(rows):
        yy = y + 22 + k * rh
        for j, c in enumerate(r):
            f = (fills[k][j] if fills and fills[k][j] else '#fff')
            rect(X[j], yy, widths[j], rh, f, '#9aa3b2', 0, 1)
            col, b = INK, False
            if isinstance(c, tuple):
                c, col, b = c
            ss = c.split('|'); y0 = yy + rh / 2 + 4 - (len(ss) - 1) * 6.5
            for i, s in enumerate(ss):
                text(X[j] + 8, y0 + i * 13, s, 10, col, 'start', b)
    return y + 22 + len(rows) * rh


OKT = lambda s: (s, GRN, True)
NGT = lambda s: (s, RED, True)

# ================================================================== k1. 평가 방법과 예
def step(x, y, w, t, sub, llm=False, h=44):
    box(x, y, w, h, t, [sub] if sub else (), F_LLM if llm else '#fff', PUR if llm else '#9aa3b2', PUR if llm else NAVY, 10.6, 9.4)


def row(y, h, label):
    frame(14, y, 872, h); rect(14, y, 96, h, NAVY, NAVY, 8, 1)
    for k, t in enumerate(label):
        text(62, y + h / 2 + 4 - (len(label) - 1) * 7.5 + k * 15, t, 11.2, '#fff', bold=True)


def chain(y, items, x0=122, gap=14, h=44):
    x = x0
    for k, (w, t, sub, llm) in enumerate(items):
        step(x, y, w, t, sub, llm, h)
        if k < len(items) - 1:
            arrow(x + w + 2, y + h / 2, x + w + gap - 2, y + h / 2, sw=1.2)
        x += w + gap


def card(x, y, w, h, title, ss, fill='#fff', stroke='#9aa3b2', tcol=NAVY, who=None, sz=10):
    rect(x, y, w, h, fill, stroke, 8, 1.4); text(x + 10, y + 17, title, 10.8, tcol, 'start', True)
    if who:
        chip(x + w - 48, y + 5, 40, 16, who, PUR if who == 'LLM' else '#44546a', '#fff', 9.2, True)
    for k, t in enumerate(ss):
        c, bld = INK, False
        if isinstance(t, tuple):
            t, c, bld = t
        text(x + 10, y + 36 + k * 14.5, t, sz, c, 'start', bld)


# ---------------- k0. 평가 세트를 만드는 방법 (문항 하나가 만들어지는 실제 예)
text(14, 18, '수치 문항', 11.5, NAVY, 'start', True)
card(14, 26, 196, 132, '원자료 (충주댐 측정자료)', [])
for k, (t, v) in enumerate([('시각', '강우량(mm)'), ('2012-08-01 00:00', '0'), ('⋮', '⋮'), ('2012-08-30 16:00', '13.7007'), ('⋮', '⋮'), ('2012-08-31 23:00', '0')]):
    y = 52 + k * 15.5
    if k == 0:
        rect(22, y - 3, 180, 16, F_BASE, F_BASE, 2, 0)
    text(30, y + 9, t, 9.6, NAVY if k == 0 else INK, 'start', k == 0); text(194, y + 9, v, 9.6, NAVY if k == 0 else INK, 'end', k == 0)
text(112, 152, '2012년 8월: 744행', 9.6, GRY)
card(238, 26, 290, 132, '① 질문과 계산 명세를 쓴다', [('질문', GRY, True), '"2012년 8월 한 달 동안 충주댐에 비가', ' 총 얼마나 왔어?"', ('계산 명세', GRY, True), '댐 충주댐 · 변수 강우량 · 계산 합계', '기간 2012-08-01 ~ 2012-08-31'], F_LLM, PUR, PUR, 'LLM')
card(556, 26, 180, 132, '② 명세대로 계산한다', ['원자료에서 그 기간의', '강우량 744개를 더한다', '', ('= 325.1868 mm', GRN, True)], '#fff', '#44546a', NAVY, '코드')
card(764, 26, 122, 132, '③ 문항', [('질문', GRY, True), '"…비가 총', ' 얼마나 왔어?"', ('정답', GRY, True), ('325.1868 mm', GRN, True)], F_OK, GRN, GRN)
arrow(212, 92, 236, 92); arrow(530, 92, 554, 92); arrow(738, 92, 762, 92)
o.append('<path d="M 112 160 L 112 172 L 646 172 L 646 160" fill="none" stroke="#9aa3b2" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#ah9aa3b2)"/>')
text(380, 186, 'LLM은 정답의 숫자를 쓰지 않는다. 숫자는 코드가 원자료에서 계산하므로 LLM이 지어낸 정답이 들어가지 않는다.', 10.3, RED, bold=True)
text(14, 214, '규정 문항', 11.5, NAVY, 'start', True)
card(14, 222, 280, 74, '원자료 (연계운영규정 제13조)', ['"홍수통제소장은 … 연 1회 연계운영의', ' 실적을 평가하여야 한다."'])
card(322, 222, 290, 74, '① 질문과 정답을 쓰고 원문 문장을 붙인다', ['"연계운영 실적 평가는 누가 얼마나 자주 해?"', '정답: 홍수통제소장이 연 1회 + 원문 문장'], F_LLM, PUR, PUR, 'LLM', 9.6)
card(640, 222, 246, 74, '② 원문과 대조한다', ['붙인 문장이 원문에 글자 그대로', ('있는지 확인 → 있음', GRN, True)], '#fff', '#44546a', NAVY, '코드')
arrow(296, 259, 320, 259); arrow(614, 259, 638, 259)
flush('k0', W, 306)

# ---------------- k1. 기존 구조와 검증하는 방법, 예
row(10, 140, ['기존 구조'])
text(122, 26, '구축 (지난 랩미팅까지)', 9.8, GRY, 'start', True)
chain(32, [(128, '원자료', '', False), (150, '온톨로지', 'Class 6개, 관계', False), (190, 'KG + 측정자료 저장소', '개체 264개, 관계 418개', False)], h=42)
text(122, 94, '질의응답 (질문을 하나씩 넣는다)', 9.8, GRY, 'start', True)
chain(100, [(84, '질문', '', False), (128, '의도 분류', 'LLM, 6가지 가운데', True), (150, 'KG 검색', '의도마다 정해 둔 경로', False), (128, '근거 묶음', '조회한 근거만', False), (128, '답변', 'LLM, 근거만으로', True)], h=42)
o.append('<path d="M 470 77 L 470 98" fill="none" stroke="#9aa3b2" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#ah9aa3b2)"/>')
row(158, 150, ['검증'])
card(122, 168, 214, 130, '판정에 넣는 것', [('질문', GRY, True), '"…충주댐에 비가 총 얼마나 왔어?"', ('정답', GRY, True), '325.1868 mm', ('기존 구조의 답', GRY, True), '"강우량 총합은 자료에 없음"'], sz=9.6)
card(360, 168, 262, 130, '판정 기준에 따라 판정한다', ['· 정답의 핵심 내용이 답에 있으면 정답', '· 빠졌거나 다른 값이면 오답', '· 자료에 없는 것을 묻는 질문은', '  거절하면 정답', ('→ {"verdict": "오답"}', RED, True)], F_LLM, PUR, PUR, 'LLM', 9.6)
card(646, 168, 228, 60, '숫자 대조 (보조)', ['정답의 숫자가 답에 있는가 → 없음'], '#fff', '#44546a', NAVY, '코드', 9.6)
card(646, 238, 228, 60, '정확도', ['정답인 질문 수 ÷ 전체 질문 수'], F_OK, GRN, GRN, None, 9.8)
arrow(338, 233, 358, 233); arrow(624, 198, 644, 198); arrow(624, 268, 644, 268)
chip(14, 320, 30, 17, '예', '#f0a030', '#fff', 10, True); text(52, 333, '기존 구조가 실제로 낸 답과 판정', 10.3, GRY, 'start')
grid(14, 342, [300, 290, 190, 92], ['질문', '기존 구조의 답(요약)', '정답', '판정'],
     [['2020년 6월 11일 0시에 충주댐 유입량이 얼마였어?', '"유입량은 0.248 CMS였다"', '0.248 CMS', OKT('정답')],
      ['팔당댐은 2020년 8월에 방류 승인을 몇 건 받았어?', '"범위 밖의 댐이므로 처리할 수 없습니다"', '자료에 없음(대상 댐이 아님)', OKT('정답(거절)')],
      ['2012년 8월 한 달 동안 충주댐에 비가 총 얼마나 왔어?', '"강우량 총합은 자료에 없음"', '325.1868 mm', NGT('오답')]],
     26, [[None, None, None, F_OK], [None, None, None, F_OK], [None, None, None, F_BAD]])
flush('k1', W, 446)

# ================================================================== k2. 기존 구조의 결과
P = [('특정 시각의 값', 20), ('자료에 없는 것', 19), ('방류 승인', 14), ('기간 집계', 11), ('변화와 차이', 10), ('세기와 찾기', 10), ('자료의 결합', 7), ('규정과 운영기준', 5)]
x0, y0, hh, bw = 60, 150, 110, 46
text(886, 18, '전체 160문항 가운데 96문항 정답 (정확도 60.0%)', 11.5, INK, 'end', True)
for v in (0, 10, 20):
    y = y0 - v / 20 * hh; o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#e3e7ee" stroke-width="1"/>' % (x0 - 6, y, 886, y)); text(x0 - 12, y + 4, v, 10, GRY, 'end')
for k, (t, a) in enumerate(P):
    cx = x0 + 52 + k * 102; h = a / 20 * hh
    rect(cx - bw / 2, y0 - h, bw, h, BAR, BAR, 2, 0); text(cx, y0 - h - 5, a, 11.5, INK, bold=True); text(cx, y0 + 16, t, 10.3, INK)
flush('k2', W, 176)

# ================================================================== k3. 한계와 예
grid(14, 10, [200, 250, 250, 172], ['한계', '질문의 예', '기존 구조의 답(요약)', '정답'],
     [[('① 계산을 못 함|(자료는 있음)', RED, True), '2012년 8월 한 달 동안 충주댐에|비가 총 얼마나 왔어?', '"합산해야 하지만 근거에 포함되어|있지 않습니다. 자료에 없음"', OKT('325.1868 mm|(시간값 744개의 합)')],
      [('② 정해 둔 경로 밖의 조회를|못 함 (자료는 있음)', RED, True), '충주댐 2012년 8월 24일 승인된 방류의|시작 시각에 수위와 유입량은?', '"시작 시각은 15:00이다. 그 시각의|수위와 유입량은 자료에 없음"', OKT('수위 134.17 EL.m|유입량 1107.905 CMS')],
      [('③ 자료가 부족함|(규정 조문이 없음)', RED, True), '연계운영 실적 평가는 누가 얼마나|자주 해야 해?', '"정해진 의도 목록에 해당하지|않습니다"', OKT('홍수통제소장이 연 1회|(연계운영규정 제13조)')],
      [('④ 질문을 잘못 읽음', GRY, True), '2017년 8월 소양강댐 방류 승인의|방류 시작 시각을 알려줘.', '"2017년 8월 1일 기준 승인 내역은|존재하지 않습니다"', OKT('2건 (8월 25일 14:00 등)')]],
     42, [[F_BAD, None, None, None]] * 3 + [['#f1f2f4', None, None, None]])
flush('k3', W, 206)

# ================================================================== k4. 개선한 구조와 예
text(14, 20, '기존 구조의 과정은 그대로 두고, 답변 앞에 행위 호출 단계를 더한다', 11.5, NAVY, 'start', True)
box(14, 32, 150, 64, '기존 구조의 과정', ['의도 분류 → KG 검색', '→ 근거 묶음'], '#f1f2f4', tsz=11, ssz=10)
tri(170, 64)
rect(186, 28, 510, 72, '#fbfdf9', GRN, 10, 1.6, '6 4'); text(196, 41, '더한 부분', 9.6, GRN, 'start', True)
box(198, 46, 150, 48, '① 행위 호출', ['LLM이 필요한 도구를 고름'], F_LLM, PUR, PUR, 11, 9.8)
tri(354, 70)
box(370, 46, 150, 48, '② 행위 KG와 대조', ['맞지 않으면 거부'], F_KG, ORG, ORG, 11, 9.8)
tri(526, 70)
box(542, 46, 142, 48, '③ 실행', ['코드가 계산·조회'], '#fff', tsz=11, ssz=9.8)
tri(702, 64)
box(718, 32, 168, 64, '답변', ['결과를 근거에 더해', '기존과 같은 방식으로 답함'], F_LLM, PUR, PUR, 11, 10)
text(14, 124, '행위(도구) 6개', 11, NAVY, 'start', True)
acts = [('A1 저장 측정값 읽기', 0), ('A2 실시간 측정값 읽기', 0), ('A3 기간 집계', 1), ('A4 묶음 세기와 찾기', 1), ('A5 값의 계산', 1), ('A6 규정 조문 검색', 0)]
x = 110
for t, c in acts:
    w = 22 + len(t) * 9.2; chip(x, 111, w, 20, t, '#fff' if c else F_BASE, INK, 10, False, '#9aa3b2'); x += w + 6
chip(14, 146, 30, 17, '예', '#f0a030', '#fff', 10, True); text(52, 159, '개선한 구조의 실제 실행 기록', 10.3, GRY, 'start')
grid(14, 168, [236, 232, 170, 234], ['질문', '① LLM이 요청한 행위', '② KG와 대조', '③ 실행 결과 → 답'],
     [['2012년 8월 한 달 동안 충주댐에|비가 총 얼마나 왔어?', 'A3 기간 집계|(강우량, 2012-08-01~08-31, 합계)', OKT('통과'), OKT('325.1868 mm (744개의 합)|→ "총 325.1868 mm" 정답')],
      ['소양강댐 2005년 7월 최고 수위는?', 'A3 기간 집계|(수위, 2005-07-01~07-31, 최대)', ('거부: 수위의 제공 기간|(2011-06-01~) 밖', ORG, True), ('실행하지 않음|→ "자료에 없음" 정답', INK, False)]],
     40, [[None, None, F_OK, None], [None, None, F_KG, None]])
flush('k4', W, 280)

# ================================================================== k5. 결과 비교
P = [('특정 시각의 값', 20, 20), ('자료에 없는 것', 19, 19), ('방류 승인', 14, 14), ('기간 집계', 11, 19), ('변화와 차이', 10, 19), ('세기와 찾기', 10, 15), ('자료의 결합', 7, 18), ('규정과 운영기준', 5, 16)]
x0, y0, hh, bw = 54, 166, 126, 30
chip(14, 8, 13, 13, '', BAR); text(33, 19, '기존 구조  96 / 160 (60.0%)', 10.8, INK, 'start', True); chip(214, 8, 13, 13, '', GRN); text(233, 19, '개선한 구조  140 / 160 (87.5%)', 10.8, INK, 'start', True)
for v in (0, 10, 20):
    y = y0 - v / 20 * hh; o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#e3e7ee" stroke-width="1"/>' % (x0 - 6, y, 886, y)); text(x0 - 12, y + 4, v, 10, GRY, 'end')
for k, (t, a, b) in enumerate(P):
    cx = x0 + 52 + k * 102
    for j, (v, c) in enumerate(((a, BAR), (b, GRN))):
        x = cx - bw - 2 + j * (bw + 4); h = v / 20 * hh; rect(x, y0 - h, bw, h, c, c, 2, 0); text(x + bw / 2, y0 - h - 5, v, 11, INK, bold=True)
    text(cx, y0 + 16, t, 10.2, INK)
seg = [(96, BAR, '두 구조 모두 정답 96', INK), (44, GRN, '새로 정답 44', '#fff'), (20, '#e6a8a3', '여전히 오답 20', INK)]
x = 14
for n, c, t, tc in seg:
    w = 872 * n / 160; rect(x, 198, w, 26, c, '#fff', 3, 1); text(x + w / 2, 215, t, 10.8, tc, bold=True); x += w
flush('k5', W, 232)

# ================================================================== k6. 같은 질문의 답 비교
grid(14, 10, [200, 250, 215, 207], ['한계', '질문', '기존 구조의 답', '개선한 구조의 답'],
     [['① 계산을 못 함', '2012년 8월 한 달 동안 충주댐에|비가 총 얼마나 왔어?', NGT('"자료에 없음"'), OKT('"총 325.1868 mm"')],
      ['② 정해 둔 경로 밖의 조회', '충주댐 2012년 8월 24일 승인된 방류의|시작 시각에 수위와 유입량은?', NGT('"그 시각의 값은 자료에 없음"'), OKT('"수위 134.17 EL.m,|유입량 1107.905 CMS"')],
      ['③ 자료가 부족함(규정 조문)', '연계운영 실적 평가는 누가 얼마나|자주 해야 해?', NGT('"의도 목록에 해당하지 않습니다"'), OKT('"홍수통제소장은 연 1회 …|(연계운영규정 제13조)"')],
      ['④ 질문을 잘못 읽음', '2017년 8월 소양강댐 방류 승인의|방류 시작 시각을 알려줘.', NGT('"8월 1일 기준 승인 내역 없음"'), NGT('"8월 1일 기준 승인 내역 없음"|(그대로)')]],
     36, [[None, None, F_BAD, F_OK]] * 3 + [[None, None, F_BAD, F_BAD]])
flush('k6', W, 182)

# ================================================================== k7. 행위 KG(g6)와 질문 하나가 지나는 길
_g6 = _v1[_v1.index('# ================================================================== g6.'):_v1.index('# ================================================================== g7.')]
exec(_g6.replace("flush('g6', W, 306)", ''))


def node(x, y, w, t, ss, fill, stroke, tcol):
    rect(x, y, w, 58, fill, stroke, 8, 1.4); text(x + w / 2, y + 17, t, 10.6, tcol, bold=True)
    for k, q in enumerate(ss):
        c, bld = INK, False
        if isinstance(q, tuple):
            q, c, bld = q
        text(x + w / 2, y + 33 + k * 14, q, 9.6, c, 'middle', bld)


chip(14, 318, 30, 17, '예', '#f0a030', '#fff', 10, True); text(52, 331, '질문 두 개가 행위 KG를 지나는 길 (실제 실행 기록)', 10.3, GRY, 'start')
ex = [('"2012년 8월 한 달 동안 충주댐에', '비가 총 얼마나 왔어?"', '강우량, 2012-08, 합계', '충주댐 강우량', ('제공 기간 2010-08-01~  ✓', GRN, True), ('허용 계산에 합계 있음  ✓', GRN, True), ('통과 → 실행', GRN, True), ('325.1868 mm', GRN, True), F_OK, GRN),
      ('"소양강댐 2005년 7월', '최고 수위는?"', '수위, 2005-07, 최대', '소양강댐 수위', ('제공 기간 2011-06-01~  ✗', RED, True), ('허용 계산에 최대 있음  ✓', GRN, True), ('거부 → 실행하지 않음', RED, True), ('"자료에 없음"이라고 답함', INK, False), F_BAD, RED)]
for k, (q1, q2, arg, var, c1, c2, r1, r2, f, sc) in enumerate(ex):
    y = 340 + k * 68
    node(14, y, 210, '질문', [q1, q2], '#fff', '#9aa3b2', NAVY)
    node(248, y, 170, 'A3 기간 집계', ['LLM이 요청', arg], F_KG, ORG, ORG)
    node(442, y, 230, var + ' (측정 변수)', [c1, c2], F_BASE, '#9aa3b2', NAVY)
    node(696, y, 190, '대조 결과', [r1, r2], f, sc, sc)
    arrow(226, y + 29, 246, y + 29); arrow(674, y + 29, 694, y + 29)
    arrow(420, y + 29, 440, y + 29, ORG); 
text(430, 480, '행위에서 변수로 가는 화살표가 KG의 "읽는 변수" 관계이다. 코드는 이 관계를 따라가 변수의 속성(제공 기간, 허용 계산)과 요청을 견준다.', 10, GRY)
flush('k7', W, 490)

open(os.path.join(OUT, 'agent_1218_v3.html'), 'w', encoding='utf-8').write('<html><body style="margin:0;background:#ddd">' + '<br>'.join(DIVS) + '</body></html>')
print('figs', len(DIVS))
