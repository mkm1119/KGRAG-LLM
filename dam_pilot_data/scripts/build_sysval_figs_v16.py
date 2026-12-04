#!/usr/bin/env python3
"""랩미팅 16판 그림(15판에 예시를 더함): 문헌 세 편(u1 Kong 외, u2 Zhai 외, u3 Han 외)과 본 연구(u4)를 같은 네 칸
(1 평가 자료, 2 채점, 3 평가지표, 4 비교와 오류 분류)으로 그리고, 환류 구조(u5)를 그린다.
사용: python3 build_sysval_figs_v16.py <출력 폴더>  →  <폴더>/sysval_v16.html"""
import os, sys
_d = os.path.dirname(os.path.abspath(__file__))
_s9 = open(os.path.join(_d, 'build_sysval_figs_v9.py'), encoding='utf-8').read()
exec(compile(_s9[:_s9.index("\nopen(os.path.join(OUT, 'sysval_v9.html')")], 'v9', 'exec'))
_s14 = open(os.path.join(_d, 'build_sysval_figs_v14.py'), encoding='utf-8').read()
exec(_s14[_s14.index("QS = ['질문 해석'"):_s14.index("# ============================================================ t4.")])
del DIVS[:]; del o[:]
def cut(src, a, b): i = src.index(a); return src[i:src.index(b, i)]
WHO = {'프로그램': ('#eef2f8', '#44546a'), 'LLM': ('#f3e9f5', PUR), '사람': ('#f6e9ef', '#8a3b5c'), '전문가 3명': ('#f6e9ef', '#8a3b5c'), 'LLM, 사람': ('#f3e9f5', PUR)}
def shift(i0, dy): o[i0:] = ['<g transform="translate(0,%s)">' % dy] + o[i0:] + ['</g>']
def fracs(cx, y, num, den, sz=11.5):
    w = max(len(num), len(den)) * sz * 0.92 + 14
    text(cx, y, num, sz); o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#222" stroke-width="1.4"/>' % (cx - w / 2, y + 6, cx + w / 2, y + 6)); text(cx, y + 21, den, sz)
    return w
def bandB(n, sysname, rules, gold, ex=None, exttl=None, anshead='시스템의 답'):
    h0 = max(64 + 38 * len(rules), 156 + 15 * len(gold) + 10)
    h = h0 + (0 if not ex else 44 + 28 * len(ex))
    band(0, h); badge(n, 24, '질문을 %s에 넣고, 마지막 답을 채점한다' % sysname)
    chip(28, 56, 116, 36, '평가 자료의 질문', '#fdf5e2', 11, bold=True); arrow(144, 74, 172, 74)
    rect(176, 50, 130, 48, '#f4f5f7', rx=8); text(241, 79, sysname, 12, NAVY, bold=True); arrow(306, 74, 334, 74)
    chip(338, 56, 100, 36, '마지막 답', '#eef2f8', 11.5, col=NAVY, bold=True); arrow(438, 74, 470, 74)
    chip(28, 112, 116, 30, '정답', '#cfe6cb', 11.5, bold=True); arrow(144, 127, 470, 127, GRN)
    for j, t in enumerate(gold): text(28, 162 + j * 15, t, 10.5, '#555', 'start')
    for k, (typ, rule, who) in enumerate(rules):
        y = 50 + k * 38; rect(474, y, 400, 32, '#fff', '#9aa3b2', 6, 1.3); chip(480, y + 5, 104, 22, typ, '#eef2f8', 10.5, bold=True); text(592, y + 20, rule, 10.5, INK, 'start')
        f, c = WHO[who]; chip(798, y + 5, 70, 22, who, f, 10, c, c)
    if ex:
        X = [28, 318, 590, 778, 874]; y = h0 - 4
        chip(28, y, 30, 18, '예', '#f5a623', 10, '#b07a12', '#fff', True); text(66, y + 13, exttl, 10.5, '#555', 'start')
        for j, t in enumerate(['질문', anshead, '정답', '판정']): rect(X[j], y + 22, X[j + 1] - X[j], 18, '#eef2f8', '#9aa3b2', 0, 1); text((X[j] + X[j + 1]) / 2, y + 35, t, 10, NAVY, bold=True)
        for k, (q, a_, g, v, ok) in enumerate(ex):
            yy = y + 40 + k * 28
            for j in range(4): rect(X[j], yy, X[j + 1] - X[j], 28, ('#fff' if j < 3 else ('#cfe6cb' if ok else '#f6d5d5')), '#9aa3b2', 0, 1)
            text(X[0] + 8, yy + 18, q, 10, INK, 'start'); text(X[1] + 8, yy + 18, a_, 10, INK, 'start'); text(X[2] + 8, yy + 18, g, 10, INK, 'start'); text((X[3] + X[4]) / 2, yy + 18, v, 10, GRN if ok else RED, bold=True)
    return h
def bandC(n, metrics, extra=None):
    h = 136 if not extra else 158
    band(0, h); badge(n, 24, '평가지표')
    cw = 846 / len(metrics)
    for k, (nm, num, den, val) in enumerate(metrics):
        x0 = 28 + k * cw; rect(x0 + 2, 46, cw - 6, 78, '#fff', '#9aa3b2', 8, 1.3)
        text(x0 + 14, 66, nm, 12, NAVY, 'start', True)
        sz = 11.5 if len(metrics) < 3 else 10.5
        cx = x0 + cw * (.42 if val else .5); w = fracs(cx, 90, num, den, sz); text(cx - w / 2 - 12, 100, '=', 13)
        if val: text(x0 + cw - 16, 102, val, 15 if len(val) < 9 else 12.5, GRN, 'end', True)
    if extra: text(451, 146, extra, 11, '#555')
    return h
def bandD(n, title, bt, items, sc, err, bnote=None, hmin=176):
    hb = 44 + len(items) * 22 + (18 if bnote else 0); h = max(hb + 60, hmin)
    band(0, h); badge(n, 24, title)
    rect(28, 44, 420, h - 56, '#fff', '#9aa3b2', 10, 1.5); text(42, 64, bt, 12, NAVY, 'start', True)
    bars(36, 74, items, sc, 22, 176)
    if bnote: text(42, h - 20, bnote, 10, '#555', 'start')
    rect(460, 44, 414, h - 56, '#fff', RED, 10, 1.5); err(h)
    return h
def build(fid, a_code, a_bottom, parts):
    exec(a_code, globals()); y = a_bottom + 12
    for fn in parts:
        i0 = len(o); h = fn(); shift(i0, y); y += h + 12
    flush(fid, 900, y)

# ---------------------------------------------------------------- u1. Kong 외
def k_err(h):
    text(474, 64, '틀린 5개가 발생한 단계', 12, NAVY, 'start', True)
    for k, (t, c) in enumerate([('질문 해석', 4), ('질의 실행', 1), ('수치 계산', 0), ('답 작성', 0)]):
        x = 474 + k * 98; rect(x, 78, 86, 30, '#f6e9ef' if c else '#f4f5f7', rx=6); text(x + 43, 98, t, 11.5)
        for j in range(c): o.append('<circle cx="%s" cy="124" r="6" fill="%s"/>' % (x + 43 - (c - 1) * 8 + j * 16, RED))
        text(x + 43, 148, '%d개' % c, 12, RED if c else '#8a94a6', bold=bool(c))
    text(474, 172, '예: 질문 해석에서 평균을 내라는 지시를 빠뜨려', 10.5, INK, 'start'); text(474, 188, '55.2%를 답함(정답 57.1%)', 10.5, INK, 'start')
    text(667, h - 24, '실제 사용자 질문 80개의 정확도는 78.8%', 11, NAVY, bold=True)
KA = cut(_s9, "band(8, 232); badge(1, 32, '시험에 쓸 질문 500개를 만든다')", "# ================= 2.").replace("badge(1, 32, '시험에 쓸 질문 500개를 만든다')", "badge(1, 32, '평가 자료: 질문 틀로 질문 500개를 만든다')")
build('u1', KA, 240, [
    lambda: bandB(2, '제안 시스템', [('수치', '기준 답의 수치와 같으면 정답', '프로그램'), ('이상 여부', '기준 답의 판정과 같으면 정답', '프로그램'), ('답할 수 없는 질문', '답을 거절하면 정답', '프로그램')], ['정답은 시스템과 별도의 코드로 원자료에서 계산', '서로 다른 코드로 두 번 계산하여 대조(489개 일치)', '나머지 11개는 사람이 확인, 현장 담당자가 검토'],
        [('2026-07-01 Baltanas의 상대습도는?', '평균 55.2%', '57.1%', '오답', 0), ('"solar radiation"을 묻는 질문 (자료에 없는 양)', '조도 채널의 평균을 답함', '답할 수 없는 질문', '오답', 0)], '논문에 실린 오답의 예 (500개 가운데 틀린 5개 중 2개)'),
    lambda: bandC(3, [('정확도', '정답으로 판정된 질문 수', '전체 질문 수', '495 ÷ 500 = 99.0%')], '유형별 정확도는 모두 98% 이상. 그 밖에 답의 품질(LLM이 1~5점으로 채점)과 응답 시간을 제시'),
    lambda: bandD(4, '비교 대상과 오류의 분류', '같은 500개를 다른 방식에도 적용한 정확도(%)', [('제안 시스템', 99.0, 1), ('오류 보정을 뺌', 97.6, 0), ('수치 계산 계층을 뺌', 86.8, 0), ('LLM이 질의를 직접 작성', 80.8, 0), ('표에 LLM이 코드 작성', 48.2, 0), ('문서 검색', 37.6, 0)], 1.9, k_err, None, 268)])

# ---------------------------------------------------------------- u2. Zhai 외
def z_err(h):
    text(474, 64, '틀린 답의 원인', 12, NAVY, 'start', True); x = 474
    for t, v, c, tc in [('검색 실패 46%', 46, RED, '#fff'), ('자료 없음 38%', 38, '#e08a8a', INK), ('16%', 16, '#c9ced8', INK)]:
        w = 386 * v / 100; o.append('<rect x="%.1f" y="76" width="%.1f" height="24" rx="4" fill="%s"/>' % (x, w - 3, c)); text(x + w / 2, 93, t, 11.5, tc, bold=True); x += w
    for j, t in enumerate(['검색 실패: 답이 든 자료가 있으나 찾지 못함', '자료 없음: 저장소에 답이 든 자료가 없음', '16%: 추론을 잘못하거나 지어낸 답']): text(474, 120 + j * 16, t, 10.5, INK, 'start')
    rect(474, 172, 386, 52, '#fdf5e2', '#b08a2e', 6, 1); text(482, 188, '검색 실패의 예: 질문은 "폐수에서 자원을 회수한 고대의 방법",', 10, INK, 'start'); text(482, 203, '문헌의 문장은 "사람의 배설물을 비료로 사용"으로 적혀 있어', 10, INK, 'start'); text(482, 218, '표현이 달라 찾지 못함', 10, INK, 'start')
ZA = cut(_s9, "band(8, 206); badge(1, 32, '표준 답이 있는 문항 370개를 만든다')", "band(224, 344)").replace("badge(1, 32, '표준 답이 있는 문항 370개를 만든다')", "badge(1, 32, '평가 자료: LLM 생성과 문제집으로 370문항을 만든다')")
build('u2', ZA, 214, [
    lambda: bandB(2, '제안 시스템', [('객관식', '고른 선택지가 표준 답과 같으면 정답', '프로그램'), ('서술형', 'LLM 채점 점수가 0.5 이상이면 통과', 'LLM'), ('채점의 확인', '문항의 10%를 사람도 채점', '사람')], ['정답은 문항마다 붙어 있는 표준 답', 'LLM이 만든 문항은 전문가가 선별']),
    lambda: bandC(3, [('답의 정확성 통과율', '통과한 답의 수', '전체 문항 수', '80.5%'), ('LLM 채점의 일치도 κ', 'pₒ − pₑ', '1 − pₑ', '약 0.8')], '답의 관련성 통과율(기준값 0.9)도 함께 제시. pₒ: 두 채점이 일치한 비율, pₑ: 우연히 일치할 비율'),
    lambda: bandD(4, '비교 대상과 오류의 분류', '답의 정확성 통과율(%)', [('소형 모델만', 38.8, 0), ('소형 모델 + 제안 시스템', 64.1, 1), ('GPT-4.1만', 64.9, 0), ('GPT-4.1 + 제안 시스템', 80.5, 1)], 2.3, z_err, '소형 모델은 Llama-3.1-8B', 250)])

# ---------------------------------------------------------------- u3. Han 외
def h_err(h):
    text(474, 64, '실패 유형 (건수는 제시되어 있지 않음)', 12, NAVY, 'start', True)
    for k, (a_, b_) in enumerate([('개체명 인식', '표기가 다른 이름을 놓침'), ('개체 연결', '이름이 같은 다른 개체에 연결'), ('의도 인식', '다른 경로로 보냄'), ('문서 검색', '맞는 조각을 찾지 못함'), ('LLM 답변', '지어낸 답')]):
        y = 74 + k * 24; chip(474, y, 100, 20, a_, '#f6e9ef', 10.5); text(582, y + 14, b_, 10.5, INK, 'start')
    rect(474, 198, 386, 36, '#fdf5e2', '#b08a2e', 6, 1); text(482, 213, '예: "Three Gorges"를 "Sanxia"로 적은 질문에서', 10, INK, 'start'); text(482, 227, '개체명을 인식하지 못함', 10, INK, 'start')
HA_ = cut(_s9, "band(8, 176); badge(1, 32, '질문 500개를 모은다'", "band(194, 334)").replace("badge(1, 32, '질문 500개를 모은다'", "badge(1, 32, '평가 자료: 실제 질의와 질문 틀로 500개를 모은다'")
build('u3', HA_, 184, [
    lambda: bandB(2, '제안 시스템', [('모든 답', '답을 읽고 옳은지 틀린지 판정', '전문가 3명')], ['미리 만든 정답은 논문에 제시되어 있지 않음', '전문가가 답을 직접 읽고 판정', '답의 예: "Dujiangyan Irrigation System"의 건설자를', '묻는 질문에 KG를 조회하여 "Bing Li"를 답함']),
    lambda: bandC(3, [('정확도', '전문가가 옳다고 판정한 답의 수', '전체 질문 수', '86.4%')], '답하는 경로별 정확도: KG 94.2%, 문서 87.5%, LLM 77.0%, 혼합·모호 82.0%'),
    lambda: bandD(4, '비교 대상과 오류의 분류', '정확도(%)', [('제안 시스템', 86.4, 1), ('LLM만 사용', 73.5, 0), ('KG만 사용', 48.4, 0), ('틀로 만든 질의', 87.7, 0), ('실제 질의', 84.5, 0)], 2.2, h_err, None, 258)])

# ---------------------------------------------------------------- u4. 본 연구
OA = r"""
band(8, 266); badge(1, 32, '평가 자료: 원자료에서 질문과 정답을 만든다')
cyl(28, 62, 120, 74, '#fdf5e2', '원자료', None); text(88, 152, '별표3, 승인 기록,', 10.5); text(88, 166, '측정자료', 10.5)
arrow(148, 84, 174, 78); arrow(148, 112, 174, 120)
chip(178, 60, 196, 36, 'LLM이 원자료를 읽고 질문을 생성', '#f3e9f5', 11, col=PUR); chip(260, 98, 114, 18, 'Zhai 외', '#f4faf2', 9.5, GRN, GRN)
chip(178, 122, 196, 30, '질문 틀의 빈칸에 값을 채움', '#fdf5e2', 11); chip(260, 154, 114, 18, 'Kong 외, Han 외', '#f4faf2', 9.5, GRN, GRN)
arrow(374, 96, 398, 96)
rect(402, 54, 472, 20, '#eef2f8', '#9aa3b2', 0, 1); text(560, 68, '질문 (예)', 10.5, NAVY, bold=True); text(796, 68, '정답', 10.5, NAVY, bold=True)
for k, (q, a_, ok) in enumerate([('충주댐 제한수위 근거 규정이 뭐야?', '138.0 EL.m, 별표3', 1), ('2017년 8월 소양강댐 방류 승인 내역 알려줘', '2건 (08-24, 08-27)', 1), ('광동댐 홍수기 제한수위 알려줘', '자료에 없음', 0), ('충주댐 2020년이랑 2011년 홍수 운영 비교해줘', '글 (두 해의 운영 기록)', 1)]):
    y = 74 + k * 24; rect(402, y, 316, 24, '#fff', '#9aa3b2', 0, 1); rect(718, y, 156, 24, '#cfe6cb' if ok else '#f6e9ef', '#9aa3b2', 0, 1); text(412, y + 16, q, 10.5, INK, 'start'); text(796, y + 16, a_, 10.5, INK if ok else RED, bold=True)
text(638, 180, '예의 질문 네 개를 2~4번 칸에서 끝까지 따라간다', 10, NAVY, bold=True)
for k, (a_, bl, src) in enumerate([('정답은 원자료의 값', ['LLM이 쓴 답을 정답으로 쓰지 않고', '원자료에서 찾은 값을 붙인다'], 'Kong 외'), ('전문가의 선별', ['쉽거나 모호한 문항을 제외하고', '글로 쓴 정답을 확정한다'], 'Zhai 외'), ('포함하는 질문', ['자료에 없는 질문과', '실무자의 실제 질의를 넣는다'], 'Kong 외, Han 외')]):
    x = 28 + k * 286; rect(x, 192, 274, 72, '#fff'); rect(x, 192, 274, 22, '#eef2f8'); text(x + 100, 208, a_, 11.5, NAVY, bold=True); chip(x + 176, 195, 92, 16, src, '#f4faf2', 9, GRN, GRN)
    for j, t in enumerate(bl): text(x + 137, 232 + j * 16, t, 10.5)
"""
def o_err(h):
    text(474, 64, '틀린 답을 세 원인으로 분류 (Zhai 외)', 12, NAVY, 'start', True)
    for k, (a_, b_) in enumerate([('검색 실패', '답이 든 자료가 있으나 찾지 못함'), ('자료 없음', '답이 든 자료가 KG와 저장소에 없음'), ('추론 오류, 지어낸 답', '근거는 찾았으나 답이 틀림')]):
        y = 76 + k * 28; chip(474, y, 130, 22, a_, '#f6d5d5', 10.5, RED, RED, True); text(612, y + 15, b_, 10.5, INK, 'start')
    rect(474, 162, 386, 22, '#fdf5e2', '#b08a2e', 6, 1); text(482, 177, '예의 오답: 2020년 기록이 있는데 찾지 못함 → 검색 실패', 10.5, INK, 'start')
def o_cmp():
    h = 200; band(0, h); badge(4, 24, '비교 대상과 오류의 분류')
    rect(28, 44, 420, h - 56, '#fff', '#9aa3b2', 10, 1.5); text(42, 64, '같은 평가 자료를 두 방식에 적용하여 비교', 12, NAVY, 'start', True)
    for k, (a_, b_, c) in enumerate([('본 연구의 시스템', 'KG와 저장소를 조회하여 답함', '#cfe6cb'), ('LLM만 사용', 'KG와 저장소 없이 LLM이 직접 답함', '#f4f5f7')]):
        y = 76 + k * 40; rect(42, y, 392, 34, c, '#9aa3b2', 6, 1.2); text(54, y + 22, a_, 11.5, NAVY, 'start', True); text(424, y + 22, b_, 10.5, INK, 'end')
    rect(460, 44, 414, h - 56, '#fff', RED, 10, 1.5); o_err(h); return h
build('u4', OA, 274, [
    lambda: bandB(2, '전체 시스템', [('값, 목록', '원자료의 값과 같으면 정답', '프로그램'), ('자료에 없는 질문', '답을 거절하면 정답', '프로그램'), ('글', 'LLM 채점 점수가 0.5 이상이면 통과', 'LLM'), ('채점의 확인', '글 문항의 10%를 사람도 채점', '사람')], ['전체 시스템: KG, 저장소, 질의응답 6단계', '채점의 대상은 마지막 답'],
        [('충주댐 제한수위 근거 규정이 뭐야?', '"홍수기 제한수위는 138.0 EL.m이다"', '138.0 EL.m, 별표3', '정답', 1), ('2017년 8월 소양강댐 방류 승인 내역 알려줘', '"두 건: 8월 24일, 8월 27일 승인"', '2건 (08-24, 08-27)', '정답', 1), ('광동댐 홍수기 제한수위 알려줘', '"자료는 시스템에 존재하지 않습니다"', '자료에 없음', '정답 (거절)', 1), ('충주댐 2020년이랑 2011년 홍수 운영 비교해줘', '"2020년의 운영 기록이 없어 비교 불가"', '2020년 기록은 자료에 있음', '오답', 0)],
        '네 질문에 시스템이 실제로 낸 답 (2026-11-13 실행 기록, 판정은 사람이 읽고 내린 것)', '시스템의 답 (요약)'),
    lambda: bandC(3, [('정확도', '정답으로 판정된 질문 수', '전체 질문 수', None), ('글의 통과율', '통과한 답의 수', '글로 답하는 질문 수', None), ('LLM 채점의 일치도 κ', 'pₒ − pₑ', '1 − pₑ', None)], '예의 네 질문으로 계산하면 정확도 = 3 ÷ 4 = 75%이다'),
    o_cmp])

# ---------------------------------------------------------------- u5. 환류
T6 = cut(_s14, "# ============================================================ t6.", "# ============================================================ 수식").replace("card(800, 174, 74, 58, '#eef2f8', '채점', '그림 5')", "card(800, 174, 74, 58, '#eef2f8', '채점', '그림 4')").replace("flush('t6', W, H)", "flush('u5', W, H)")
exec(T6)

# ---------------------------------------------------------------- x1. 통과율의 예, x2. κ의 예
W, H = 620, 176
rect(4, 4, 612, 168, '#fbfbfc', '#c9ced8', 10, 1.2); chip(14, 12, 30, 18, '예', '#f5a623', 10, '#b07a12', '#fff', True); text(52, 25, '글로 답한 5개의 채점 점수 (가정한 값)', 11, '#555', 'start')
for k, v in enumerate([0.9, 0.7, 0.6, 0.4, 0.2]):
    x = 60 + k * 62; hh = v * 100; o.append('<rect x="%s" y="%.1f" width="36" height="%.1f" rx="3" fill="%s"/>' % (x, 142 - hh, hh, GRN if v >= .5 else '#b0b6c2')); text(x + 18, 136 - hh, '%.1f' % v, 11, INK, bold=True); text(x + 18, 158, '답 %d' % (k + 1), 10)
o.append('<line x1="44" y1="92" x2="372" y2="92" stroke="%s" stroke-width="1.6" stroke-dasharray="5 3"/>' % RED); text(376, 96, '기준값 0.5', 10.5, RED, 'start')
o.append('<line x1="44" y1="142" x2="372" y2="142" stroke="#44546a" stroke-width="1.4"/>')
text(530, 80, '0.5 이상인 답 3개', 11.5); text(530, 104, '통과율 = 3 ÷ 5 = 60%', 13, GRN, bold=True)
flush('x1', W, H)
W, H = 620, 176
rect(4, 4, 612, 168, '#fbfbfc', '#c9ced8', 10, 1.2); chip(14, 12, 30, 18, '예', '#f5a623', 10, '#b07a12', '#fff', True); text(52, 25, '20문항을 LLM과 사람이 함께 채점한 결과 (가정한 값)', 11, '#555', 'start')
text(176, 52, '사람: 통과', 10.5, NAVY, bold=True); text(248, 52, '사람: 불통과', 10.5, NAVY, bold=True); text(96, 84, 'LLM: 통과', 10.5, NAVY, bold=True); text(96, 124, 'LLM: 불통과', 10.5, NAVY, bold=True)
for (i, j), n in {(0, 0): 12, (0, 1): 2, (1, 0): 1, (1, 1): 5}.items():
    rect(140 + j * 72, 60 + i * 40, 72, 40, '#cfe6cb' if i == j else '#f6d5d5', '#9aa3b2', 0, 1); text(176 + j * 72, 86 + i * 40, str(n), 15, INK, bold=True)
text(212, 158, '초록 칸이 두 채점이 같은 문항', 10, '#555')
for k, t in enumerate(['pₒ = (12 + 5) ÷ 20 = 0.85', 'LLM의 통과 비율 14 ÷ 20 = 0.70, 사람 13 ÷ 20 = 0.65', 'pₑ = 0.70 × 0.65 + 0.30 × 0.35 = 0.56', 'κ = (0.85 − 0.56) ÷ (1 − 0.56) = 0.66']):
    text(306, 70 + k * 24, t, 11.5 if k != 3 else 13, GRN if k == 3 else INK, 'start', k == 3)
flush('x2', W, H)

open(os.path.join(OUT, 'sysval_v16.html'), 'w', encoding='utf-8').write(
    "<!doctype html><html><head><meta charset='utf-8'><style>body{margin:0;background:#fff}div{margin-bottom:30px}svg text{font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif}</style></head><body>%s</body></html>" % ''.join(DIVS))
