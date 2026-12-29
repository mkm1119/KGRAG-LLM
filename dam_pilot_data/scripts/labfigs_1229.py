#!/usr/bin/env python3
"""랩미팅 자료(2026.12.29)의 그림. 문서 안의 도형으로 그린다(docdraw). 수치는 부르는 쪽에서 넘긴다.
글자는 본문 8.5pt 이상, 제목 10pt 이상."""
from docdraw import Fig

NAVY, INK, GRAY, RED, GREEN = '1F4E79', '262626', '595959', 'C00000', '385723'
WHO = {'연구자': ('FFF2CC', 'BF9000', '7F6000'), 'LLM': ('DDEBF7', '2E75B6', '1F4E79'), '코드': ('E2F0D9', '548235', '385723'),
       '없음': ('F2F2F2', 'A6A6A6', '7F7F7F'), '바탕': ('FFFFFF', '1F4E79', '1F4E79')}
W = 172
T, B_, S = 10, 8.5, 8      # 제목, 본문, 작은 글자(pt)


def L(t, sz=B_, b=False, c=INK):
    return [(t, sz, b, c)]


def lines(t, sz=B_, b=False, c=INK):
    return [L(x, sz, b, c) for x in t.split('\n')]


def tag(f, x, y, who, w=15):
    fill, line, col = WHO[who]
    f.box(x, y - 0.8, w, 6.8, [L(who, 8, True, 'FFFFFF')], fill=line, line=line, adj=40000, inset=0.2)


def legend(f, x, y):
    f.text(x, y - 0.8, 12, 6.8, [L('누가', 8, False, GRAY)], align='right')
    for i, k in enumerate(('연구자', 'LLM', '코드')):
        tag(f, x + 14 + i * 17, y, k)


# ---------------------------------------------------------------- 요약
STAT = {'함': ('E2F0D9', '548235', '385723'), '다음 주': ('FFF2CC', 'BF9000', '7F6000'), '향후': ('F2F2F2', 'A6A6A6', '7F7F7F'), '검토 전': ('E2F0D9', '548235', '385723')}
STEPS = ['온톨로지·\n지식그래프', '기초\n질의응답', 'LLM\n질의 확장', '답변', '전문가\n자문·검토', '평가 DB', '답변 가능\n여부 점검', '온톨로지·\n지식그래프 보완']


def stat_tag(f, x, y, st, w=15):
    c = STAT[st][1]
    f.box(x, y - 0.8, w, 6.8, [L('한 것' if st == '함' else st, 8, True, 'FFFFFF')], fill=c, line=c, adj=40000, inset=0.2)


def fig_summary(last, this, nxt, status):
    """요약: 지난주, 이번 주, 다음 주 + 환류 구조에서 어디까지 했는지."""
    f = Fig(W, 114); cw, g, ch = 54.6, 4.1, 62
    cols = [('지난주', '7F7F7F', last), ('이번 주', '2E75B6', this), ('다음 주', 'BF9000', nxt)]
    for i, (h, col, ps) in enumerate(cols):
        x = i * (cw + g)
        f.box(x, 0, cw, ch, fill='FFFFFF', line=col, lw=1.5 if i == 1 else 1.0, adj=4000)
        f.box(x, 0, cw, 9, [L(h, 11.5, True, 'FFFFFF')], fill=col, line=col, adj=20000)
        f.text(x + 2.5, 11.5, cw - 5, ch - 13, [[('·  ' + p, 9.5, False, INK)] for p in ps], align='left', anchor='t', lh=15.5)
    f.text(0, ch + 5, W, 7, [L('검증 환류 구조에서 어디까지 했나', T + 0.5, True, NAVY)], align='left')
    bw = 19; gap = (W - 8 * bw) / 7; y = ch + 14
    for i, (nm, st) in enumerate(zip(STEPS, status)):
        x = i * (bw + gap); fill, line, col = STAT[st]
        f.box(x, y, bw, 19, [L('%02d' % (i + 1), 9, True, line)] + lines(nm, 8, st == '함', col if st != '함' else INK), fill=fill, line=line, lw=1.0, dash=(st == '향후'), lh=11.5, inset=0.2)
        if i < 7:
            f.arrow(x + bw + 0.3, y + 9.5, x + bw + gap - 0.3, y + 9.5, color=NAVY, lw=1.0)
    for i, st in enumerate(('함', '다음 주', '향후')):
        stat_tag(f, W - 51 + i * 17, y + 22, st)
    return f.xml('요약')


# ---------------------------------------------------------------- 구조
def fig_given():
    f = Fig(W, 19); names = ['온톨로지·\n지식그래프', '연구자 기초\n질의응답', '범용 LLM\n질의 확장', '연구자\n답변', '전문가\n검토', '평가 DB', '답변 가능\n여부 점검', '지식그래프\n보완']
    bw = 19; gap = (W - 8 * bw) / 7
    for i, nm in enumerate(names):
        x = i * (bw + gap)
        f.box(x, 1, bw, 17, [L('%02d' % (i + 1), 9, True, '2E75B6')] + lines(nm, 8), fill='F2F7FC', line='9DC3E6', lw=0.75, lh=11.5, inset=0.2)
        if i < 7:
            f.arrow(x + bw + 0.3, 9.5, x + bw + gap - 0.3, 9.5, color=NAVY, lw=1.0)
    return f.xml('검증 환류 구조')


def fig_loop(n_q, n_keep, status):
    """구체화한 구조. 한 단계는 누가 했는지, 안 한 단계는 다음 주·향후로 표시."""
    f = Fig(W, 86); bw, bh, gap = 38.5, 28, 6
    xs = [i * (bw + gap) for i in range(4)]; y1, y2 = 4, 47
    top = [('01', '온톨로지·지식그래프', '개념 6개, 관계 6개\n자료를 보충해 다시 만듦', '바탕', []),
           ('02', '기초 질의응답', '유형 12개와\n유형마다 대표 질문 1개', '연구자', ['연구자']),
           ('03', 'LLM 질의 확장', 'LLM이 새 질문\n%d개를 씀' % n_q, 'LLM', ['LLM']),
           ('04', '답변', '검토해 %d개를 남김\n정답은 원자료에서 계산' % n_keep, '연구자', ['연구자', '코드'])]
    bot = [('05', '실무 전문가 검토', '질문의 실무 적합성과\n답변의 정확성', None, []),
           ('06', '평가용 질의응답 DB', '%d문항\n전문가 검토를 거쳐 확정' % n_keep, None, []),
           ('07', '답변 가능 여부 점검', '기준 답변과 대조해\n누락된 것을 파악', None, []),
           ('08', '보완', '부족한 곳을 보완하고\n다시 점검', None, [])]

    def card(i, x, y, no, name, sub, who, tags):
        st = status[i]
        if st == '함':
            fill, line, col = WHO[who]; tc = INK
        else:
            fill, line, col = ('FFFFFF', STAT[st][1], STAT[st][2]); tc = GRAY
        f.box(x, y, bw, bh, [[(no + ' ', T, True, line), (name, T if len(name) < 10 else 9, True, col)]] + lines(sub, 8.5, False, tc), fill=fill, line=line, lw=1.0, dash=(st == '향후'), lh=13, inset=0.6)
        if st == '함':
            for k, tg in enumerate(tags):
                tag(f, x + bw - 16.5 - k * 16, y - 2.6, tg)
        else:
            stat_tag(f, x + bw - 16.5, y - 2.6, st)
    for i, (x, c) in enumerate(zip(xs, top)):
        card(i, x, y1, *c)
    for i, (x, c) in enumerate(zip(reversed(xs), bot)):
        card(4 + i, x, y2, *c)
    for i in range(3):
        f.arrow(xs[i] + bw + 0.5, y1 + bh / 2, xs[i + 1] - 0.5, y1 + bh / 2, color=NAVY, lw=1.25)
        f.arrow(xs[i + 1] - 0.5, y2 + bh / 2, xs[i] + bw + 0.5, y2 + bh / 2, color='A6A6A6', lw=1.25)
    f.arrow(xs[3] + bw / 2, y1 + bh + 0.5, xs[3] + bw / 2, y2 - 3.2, color='A6A6A6', lw=1.25)
    f.arrow(xs[0] + bw / 2, y2 - 0.5, xs[0] + bw / 2, y1 + bh + 0.7, color='A6A6A6', lw=1.25, dash=True)
    f.text(xs[0] + bw / 2 + 2, y1 + bh + 4.4, 70, 6, [L('보완한 뒤 다시 점검', 8.5, False, GRAY)], align='left')
    f.text(0, 79.2, 26, 6.8, [L('한 단계를 한 쪽', 8, False, GRAY)], align='left')
    for i, k in enumerate(('연구자', 'LLM', '코드')):
        tag(f, 27 + i * 17, 80, k)
    f.text(W - 96, 79.2, 27, 6.8, [L('남은 단계', 8, False, GRAY)], align='right')
    for i, st in enumerate(('검토 전', '다음 주', '향후')):
        stat_tag(f, W - 50 + (i - 1) * 17, 80, st)
    return f.xml('구체화한 검증 환류 구조')


# ---------------------------------------------------------------- 평가 자료를 만드는 순서
def fig_pipeline(n_seed, n_q, n_keep, n_fix, n_ver):
    f = Fig(W, 52); n = 5; gap = 4.5; bw = (W - (n - 1) * gap) / n
    st = [('연구자', '① 대표 질문', '유형을 나누고\n유형마다 하나씩\n정함', '대표 질문 %d개' % n_seed),
          ('LLM', '② 질문 확장', '대표 질문과\n다른 것을 묻는\n새 질문을 씀', '질문 %d개' % n_q),
          ('연구자', '③ 검토', '남길 것을 정하고\n기준에 따라\n고침', '%d개 남김' % n_keep),
          ('코드', '④ 정답 계산', '질문마다 정한\n계산 조건대로\n원자료에서 계산', '정답 %d개' % n_keep),
          ('연구자', '⑤ 확인', '계산의 약속을 확인\n표본을 다른 코드로\n다시 계산', '%d문항 모두 일치' % n_ver)]
    for i, (who, name, body, out) in enumerate(st):
        x = i * (bw + gap); fill, line, col = WHO[who]
        f.box(x, 4, bw, 34, fill=fill, line=line, lw=1.0, adj=7000)
        tag(f, x + bw - 16.5, 1.4, who)
        f.text(x + 1, 8.5, bw - 2, 6.5, [L(name, 9.5, True, col)])
        f.text(x + 1, 16, bw - 2, 20, lines(body, 8.5), lh=13)
        f.box(x + 1.5, 41, bw - 3, 9, [L(out, 9, True, col)], fill='FFFFFF', line=line, lw=1.0, adj=20000, inset=0.3)
        f.arrow(x + bw / 2, 38.4, x + bw / 2, 40.6, color=line, lw=1.0)
        if i < n - 1:
            f.arrow(x + bw + 0.4, 21, x + bw + gap - 0.4, 21, color=NAVY, lw=1.5)
    return f.xml('평가 자료를 만드는 순서')


def fig_prompt(n_types, n_per, n_new_types, n_total):
    f = Fig(W, 88); B, L_, G_ = WHO['LLM'], WHO['연구자'], WHO['없음']
    f.text(0, 0, 58, 6, [L('준 것', T + 0.5, True, NAVY)], align='left')
    given = [('범위', '묻는 사람: 댐 운영 담당자\n대상: 네 댐, 운영에 쓰이는 사실'), ('온톨로지', '개념 6개와 속성, 관계 6개\n참고용. 이 안에만 묶지 않음'), ('유형 %d개와 대표 질문' % n_types, '유형마다 대표 질문 1개\n연구자가 정한 것')]
    for i, (h, s_) in enumerate(given):
        f.box(0, 7 + i * 27.5, 58, 25, [L(h, 10.5, True, L_[2])] + lines(s_, 9.5), fill=L_[0], line=L_[1], lw=1.0, align='left', lh=15, inset=2)
    f.box(65, 25, 21, 18, [L('LLM', 14, True, 'FFFFFF')], fill=B[1], line=B[1], adj=22000)
    f.arrow(58.6, 34, 64.4, 34, color=NAVY, lw=1.5); f.arrow(86.6, 34, 92.4, 34, color=NAVY, lw=1.5)
    x = 93; w = W - x
    f.text(x, 0, w, 6, [L('시킨 일', T + 0.5, True, NAVY)], align='left')
    f.box(x, 7, w, 53.8, fill=B[0], line=B[1], lw=1.0, adj=4000)
    f.text(x + 2.5, 9, w - 5, 6.4, [L('① 유형마다 새 질문 %d개' % n_per, 9.5, True, B[2])], align='left')
    for i, t in enumerate(('대표 질문과 다른 것을 물을 것', '댐·날짜·표현만 바꾼 것은 안 됨', '담당자가 실제로 물을 만한 것', '댐·시각·대상을 구체적으로', '정답은 쓰지 않음')):
        f.text(x + 5, 16.4 + i * 6.3, w - 7, 6, [L('·  ' + t, 8.5, i in (0, 4))], align='left')
    f.text(x + 2.5, 50.4, w - 5, 6.4, [L('② 빠져 있는 새 유형을 제안', 9.5, True, B[2])], align='left')
    f.arrow(x + w / 2, 61.4, x + w / 2, 69.4, color=NAVY, lw=1.5)
    f.text(x, 63, 30, 6, [L('나온 것', T + 0.5, True, NAVY)], align='left')
    f.box(x, 70, w, 17, [L('질문 %d개' % n_total, 12, True, NAVY), L('유형 %d개 × %d개  +  새 유형 %d개 × 3개' % (n_types, n_per, n_new_types), 8.5)], fill='FFFFFF', line=NAVY, lw=1.25, lh=15)
    return f.xml('LLM의 질문 확장')


def fig_answer(rows):
    """유형마다 정답을 구하는 법. rows = [(유형, 질문, 원자료에서 찾는 것, 계산, 정답, 답이 있나)]"""
    ws = [25, 45, 45, 30, 19]; gp = 2; hh, rh = 8, 20.5
    xs = [sum(ws[:i]) + gp * i for i in range(5)]
    f = Fig(W, hh + 2 + len(rows) * (rh + 2.5) - 2.5)
    for h, x, w in zip(('유형', '질문의 예', '원자료에서 찾는 것', '계산', '정답'), xs, ws):
        f.box(x, 0, w, hh, [L(h, 9, True, 'FFFFFF')], fill=NAVY, line=NAVY, adj=12000, inset=0.3)
    C = WHO['코드']
    for r, (typ, q, src, calc, ans, ok) in enumerate(rows):
        y = hh + 2 + r * (rh + 2.5)
        f.box(xs[0], y, ws[0], rh, lines(typ, 8.5, True, NAVY), fill='F2F7FC', line='9DC3E6', lw=1.0, lh=12.5, inset=0.5, adj=7000)
        f.box(xs[1], y, ws[1], rh, [L(q, 8)], fill='FFFFFF', line='9DC3E6', lw=1.0, align='left', lh=12, inset=1.4, adj=7000)
        f.box(xs[2], y, ws[2], rh, lines(src, 8), fill=C[0] if ok else 'F2F2F2', line=C[1] if ok else 'A6A6A6', lw=1.0, align='left', lh=12, inset=1.4, adj=7000)
        f.box(xs[3], y, ws[3], rh, lines(calc, 8), fill='FFFFFF', line=C[1] if ok else 'A6A6A6', lw=1.0, lh=12, inset=0.8, adj=7000, dash=not ok)
        f.box(xs[4], y, ws[4], rh, lines(ans, 9, True, 'FFFFFF'), fill=C[1] if ok else '7F7F7F', line=C[1] if ok else '7F7F7F', lh=13, inset=0.3, adj=9000)
        for i in range(1, 5):
            f.arrow(xs[i] - gp + 0.1, y + rh / 2, xs[i] - 0.1, y + rh / 2, color=NAVY, lw=1.0)
    return f.xml('유형마다 정답을 구하는 법')


# ---------------------------------------------------------------- 환류
CAUSE = {'스키마': ('ED7D31', '개념·속성·관계가 온톨로지에 없음'), '속성': ('BF9000', '속성은 있으나 값이 없음'), '개체': ('C00000', '필요한 개체가 지식그래프에 없음'), '연결': ('7030A0', '개체 사이가 이어져 있지 않음')}


def pill(f, x, y, w, t, col, h=6.4, sz=8.5):
    f.box(x, y, w, h, [L(t, sz, True, 'FFFFFF')], fill=col, line=col, adj=40000, inset=0.2)


def fig_method():
    """환류의 절차와 판정 기준."""
    f = Fig(W, 104)
    top = [(0, '① 시험을 정함', '질문 + 원자료에서\n계산한 정답'), (61, '② 답을 뽑음', '지식그래프의\n개체·속성·관계만 씀'), (122, '③ 판정', '답이 나왔는가,\n나왔다면 정답과 같은가')]
    for x, h, s in top:
        f.box(x, 0, 50, 21, [L(h, T, True, NAVY)] + lines(s, 8.5), fill='F2F7FC', line=NAVY, lw=1.25, lh=13)
    f.arrow(50.6, 10.5, 60.4, 10.5, color=NAVY, lw=1.5); f.arrow(111.6, 10.5, 121.4, 10.5, color=NAVY, lw=1.5)
    # 판정의 두 갈래
    f.box(0, 29, 62, 41, fill='FFFFFF', line='548235', lw=1.0, adj=4000)
    f.text(2, 30.5, 58, 6.5, [[('답이 나옴', 9.5, True, GREEN), ('  → 정확성', 9, True, GRAY)]], align='left')
    f.text(2, 37, 58, 5.5, [L('값이 실제 사실과 맞는가', 8.5, False, GRAY)], align='left')
    pill(f, 3, 45, 22, '정답과 같음', '548235'); f.text(27, 45, 33, 6.4, [L('→  답함', 9, True, GREEN)], align='left')
    pill(f, 3, 54.5, 22, '정답과 다름', RED); f.text(27, 54.5, 33, 6.4, [L('→  틀린 곳을 고침', 9, True, RED)], align='left')
    f.box(68, 29, W - 68, 41, fill='FFFFFF', line='ED7D31', lw=1.0, adj=4000)
    f.text(70, 30.5, 100, 6.5, [[('답이 안 나옴', 9.5, True, 'C55A11'), ('  → 완전성: 무엇이 없는가', 9, True, GRAY)]], align='left')
    for i, (k, (col, d)) in enumerate(CAUSE.items()):
        yy = 38.4 + i * 7.6
        pill(f, 71, yy, 17, k, col); f.text(90, yy, 80, 6.4, [L(d, 8.5)], align='left')
    f.path([(147, 21.6), (147, 25), (31, 25), (31, 28.4)], color=NAVY, lw=1.25); f.arrow(147, 25, 147, 28.4, color=NAVY, lw=1.25)
    # 보완과 다시 시험
    f.box(0, 78, 80, 26, [L('④ 보완', T, True, NAVY), L('가진 자료로 채울 수 있으면 채움', 8.5), L('없으면 "새 자료가 필요"로 남김', 8.5)], fill='FFF2CC', line='BF9000', lw=1.25, lh=13.5)
    f.box(92, 78, 80, 26, [L('⑤ 전체를 다시 시험', T, True, NAVY), L('고친 문항이 이제 답하는가', 8.5), L('전에 답하던 문항이 그대로인가', 8.5)], fill='E2F0D9', line='548235', lw=1.25, lh=13.5)
    f.arrow(31, 70.6, 31, 77.4, color=NAVY, lw=1.25); f.path([(120, 70.6), (120, 74), (48, 74), (48, 77.4)], color=NAVY, lw=1.25)
    f.arrow(80.6, 91, 91.4, 91, color=NAVY, lw=1.5)
    return f.xml('환류의 절차')


def fig_gaps(cards):
    """드러난 빈 곳. cards = [(없는 것, 빈 곳, 드러낸 질문, 보완, 결과, 고쳐졌나(True/False/None))]"""
    cw, ch, g = 84, 39, 4
    f = Fig(W, 3 * ch + 2 * g)
    for i, (cause, gap_, q, fix, res, ok) in enumerate(cards):
        x, y = (i % 2) * (cw + g), (i // 2) * (ch + g)
        col = CAUSE[cause][0]
        f.box(x, y, cw, ch, fill='FFFFFF', line=col, lw=1.25, adj=5000)
        pill(f, x + 2.5, y + 2.5, 16, cause, col)
        f.text(x + 20.5, y + 2.2, cw - 22, 7, [L(gap_, 9.5, True, INK)], align='left')
        f.text(x + 3, y + 10.6, 14, 6, [L('질문', 8, True, GRAY)], align='left'); f.text(x + 14, y + 10.6, cw - 16, 6, [L(q, 8.5)], align='left')
        f.text(x + 3, y + 17.6, 14, 6, [L('보완', 8, True, GRAY)], align='left'); f.text(x + 14, y + 17.6, cw - 16, 11.5, lines(fix, 8.5), align='left', anchor='t', lh=12.5)
        rc = '548235' if ok else (RED if ok is False else 'BF9000')
        f.box(x + 2.5, y + ch - 8.6, cw - 5, 6.4, [L(res, 8.5, True, 'FFFFFF')], fill=rc, line=rc, adj=30000, inset=0.2)
    return f.xml('드러난 빈 곳과 보완')


def fig_result(b5, b6, n):
    """보완 앞뒤. b = [(이름, 수, 색, 글자색)]"""
    f = Fig(W, 50); x0, bw = 21, W - 21; sc = bw / n
    for y, lab, segs in ((2, '보완 앞', b5), (20, '보완 뒤', b6)):
        f.text(0, y, 20, 12, [L(lab, T, True, NAVY)], align='left')
        x = x0
        for name, c, col, tc in segs:
            w = c * sc
            f.box(x, y, w, 12, [L(str(c), 10.5 if w > 9 else 8, True, tc)] if w > 4 else [], fill=col, line='FFFFFF', lw=0.75, shape='rect', inset=0.1)
            x += w
    seen = []
    for name, c, col, tc in b5 + b6:
        if name not in [s[0] for s in seen]:
            seen.append((name, col))
    pos = [0, 20, 63, 110, 130]
    for (name, col), x in zip(seen, pos):
        f.box(x, 38.2, 4.5, 4.5, fill=col, line=col, shape='rect'); f.text(x + 5.5, 37.4, min(46, W - x - 5.5), 6.2, [L(name, 8.5)], align='left')
    f.text(0, 44, W, 6, [L('보완 앞의 "못 답함" 가운데 스키마가 없어서인 것이 %d문항이었다.' % b5[1][1], 8.5, False, GRAY)], align='left')
    return f.xml('보완 앞뒤')


def fig_concrete(rows):
    """주신 체계의 단계마다 구체화한 내용. rows = [(번호, 이름, 주신 체계의 내용, 구체화한 내용, 산출, 누가 또는 진도)]"""
    ws = [29, 41, 74, 22]; gp = 2; hh, rh = 8, 14.5
    xs = [sum(ws[:i]) + gp * i for i in range(4)]
    f = Fig(W, hh + 2 + len(rows) * (rh + 2) - 2)
    for h, x, w in zip(('단계', '주신 체계의 내용', '구체화한 내용', '산출 · 진도'), xs, ws):
        f.box(x, 0, w, hh, [L(h, 9, True, 'FFFFFF')], fill=NAVY, line=NAVY, adj=12000, inset=0.3)
    for r, (no, name, given, ours, out, who) in enumerate(rows):
        y = hh + 2 + r * (rh + 2)
        done = who in WHO or '·' in who
        if done:
            k = who.split('·')[0]; fill, line, col = WHO[k]
        else:
            fill, line, col = ('FFFFFF', STAT[who][1], STAT[who][2])
        f.box(xs[0], y, ws[0], rh, [L(no, 9, True, line)] + lines(name, 8.5, True, col), fill=fill, line=line, lw=1.0, lh=12, inset=0.4, adj=7000, dash=(who == '향후'))
        f.box(xs[1], y, ws[1], rh, [L(given, 8, False, GRAY)], fill='FAFAFA', line='BFBFBF', lw=0.75, align='left', lh=12, inset=1.3, adj=7000)
        f.box(xs[2], y, ws[2], rh, [L(ours, 8.5, False, INK if done else GRAY)], fill='FFFFFF', line=line, lw=1.0, align='left', lh=12.5, inset=1.4, adj=7000, dash=(who == '향후'))
        f.arrow(xs[2] - gp + 0.1, y + rh / 2, xs[2] - 0.1, y + rh / 2, color=NAVY, lw=1.0)
        if done:
            f.text(xs[3], y, ws[3], rh - 6, [L(out, 9, True, col)])
            for i, t in enumerate(who.split('·')):
                tag(f, xs[3] + (ws[3] - 11 * len(who.split('·'))) / 2 + i * 11, y + rh - 6.4, t, w=10.6)
        else:
            f.text(xs[3], y, ws[3], rh - 6, [L(out, 8.5, True, col)])
            stat_tag(f, xs[3] + (ws[3] - 15) / 2, y + rh - 6.4, who if who != '초안' else '초안')
    return f.xml('단계마다 구체화한 내용')


def fig_kg(c4, c5, r5):
    """보충한 자료로 다시 만든 지식그래프. c4, c5 = 개념별 개체 수(이전, 지금), r5 = 관계별 수."""
    f = Fig(W, 82); bw, bh = 42, 17; xm, xr = 65, 130
    pos = {'Approval': (0, 5, '방류 승인'), 'Operation': (0, 43, '운영행위'), 'Dam': (xm, 24, '댐'), 'Criterion': (xr, 5, '운영기준'), 'HydrometeorologicalState': (xr, 43, '측정 변수'), 'EvidenceSource': (xm, 64, '근거 출처')}
    for k, (x, y, nm) in pos.items():
        up = c5[k] != c4[k]
        fill, line = ('E2F0D9', '548235') if up else ('F2F7FC', '2E75B6')
        if k == 'Dam':
            fill, line = NAVY, NAVY
        f.box(x, y, bw, bh, [L(nm, T, True, 'FFFFFF' if k == 'Dam' else NAVY), L('%d개' % c5[k] + ('  (이전 %d개)' % c4[k] if up else ''), 8.5, up, 'FFFFFF' if k == 'Dam' else (GREEN if up else INK))], fill=fill, line=line, lw=1.25, lh=13.5)
    A = lambda x1, y1, x2, y2, **kw: f.arrow(x1, y1, x2, y2, color=NAVY, lw=1.25, **kw)
    lab = lambda x, y, t, al: f.text(x, y, 22, 5.5, [L(t, 8, True, GRAY)], align=al)
    A(42.5, 17, xm - 0.5, 28); lab(43, 6.5, '대상 댐 %d' % r5['concernsDam'], 'left')
    A(42.5, 48, xm - 0.5, 37); f.text(43, 53, 23, 5.5, [L('수행 대상 댐', 8, True, GRAY)], align='left'); f.text(43, 57.5, 23, 5.5, [L('%d' % r5['performedOnDam'], 8, True, GRAY)], align='left')
    A(14, 22.5, 14, 42.5); f.text(15.5, 29.5, 26, 5.5, [L('허가함 %d' % r5['authorizes'], 8, True, GRAY)], align='left')
    A(xr - 0.5, 17, xm + bw + 0.5, 28); lab(xr - 22.5, 6.5, '적용 댐 %d' % r5['appliesToDam'], 'right')
    A(xm + bw + 0.5, 37, xr - 0.5, 48); f.text(xr - 23.5, 53, 23, 5.5, [L('측정 변수를', 8, True, GRAY)], align='right'); f.text(xr - 23.5, 57.5, 23, 5.5, [L('가짐 %d' % r5['hasHydrometeorologicalState'], 8, True, GRAY)], align='right')
    f.line(28, 60.5, 28, 72.5, color='7F7F7F', lw=1.0, head=False, dash=True); f.line(28, 72.5, xm - 0.5, 72.5, color='7F7F7F', lw=1.0, dash=True)
    f.line(151, 60.5, 151, 72.5, color='7F7F7F', lw=1.0, head=False, dash=True); f.line(151, 72.5, xm + bw + 0.5, 72.5, color='7F7F7F', lw=1.0, dash=True)
    f.text(30, 73.5, 34, 5.5, [L('근거 %d' % r5['supportedBy'], 8, True, GRAY)], align='left')
    f.text(xm + bw + 2, 73.5, 62, 5.5, [L('승인·운영행위·기준·측정 변수에서', 8, False, GRAY)], align='left')
    return f.xml('다시 만든 지식그래프')


def fig_data_kg(c4, c5, r4, r5):
    """수집한 자료와, 그 자료로 다시 만든 지식그래프. 늘어난 것을 초록과 +수로 표시."""
    f = Fig(W, 118); bw, bh = 38, 18; xm, xr = 67, 134; yA, yD, yB = 28, 48, 70; dw = 54

    def data(x, y, title, before, after):
        f.box(x, y, dw, 19, [L(title, 9, True, INK), [(before + '  →  ', 8, False, GRAY), (after, 8.5, True, GREEN)]], fill='FFFFFF', line='7F7F7F', lw=1.0, shape='rect', lh=13.5)
        f.box(x, y, dw, 1.6, fill='7F7F7F', line='7F7F7F', shape='rect')
    data(0, 0, '방류 승인 기록', '80건', '131건')
    data(W - dw, 0, '측정자료 (시간 자료, 변수 6개)', '9월 28일까지', '11월 30일까지')
    data(W - dw, 99, '댐과 보 등의 연계운영규정', '제한수위 3건', '조문 6건 추가')
    f.text(dw + 2, 3, W - 2 * dw - 4, 6, [L('수집한 자료', T, True, GRAY)]); f.text(dw + 2, 9, W - 2 * dw - 4, 6, [L('회색 상자는 자료, 그 아래는 지식그래프', 8, False, GRAY)])
    pos = {'Approval': (0, yA, '방류 승인'), 'HydrometeorologicalState': (xr, yA, '측정 변수'), 'Dam': (xm, yD, '댐'), 'Operation': (0, yB, '운영행위'), 'Criterion': (xr, yB, '운영기준'), 'EvidenceSource': (xm, yB + 5, '근거 출처')}
    for k, (x, y, nm) in pos.items():
        d = c5[k] - c4[k]
        fill, line = ('E2F0D9', '548235') if d else ('F2F7FC', '2E75B6')
        if k == 'Dam':
            fill, line = NAVY, NAVY
        f.box(x, y, bw, bh, [L(nm, T, True, 'FFFFFF' if k == 'Dam' else NAVY), L('%d개' % c5[k] + ('  (이전 %d)' % c4[k] if d else ''), 8.5, False, 'FFFFFF' if k == 'Dam' else INK)], fill=fill, line=line, lw=1.25, lh=13.5)
        if d:
            pill(f, x + 1.5, y - 3.2, 13, '+%d' % d, '548235', h=6, sz=8.5)
    G_ = lambda x1, y1, x2, y2: f.arrow(x1, y1, x2, y2, color='7F7F7F', lw=1.5)
    G_(26, 19.6, 26, yA - 0.6); G_(xr + 26, 19.6, xr + 26, yA - 0.6); G_(xr + 26, 98.4, xr + 26, yB + bh + 0.6)

    def edge(x1, y1, x2, y2, k, nm, lx=None, ly=None):
        f.arrow(x1, y1, x2, y2, color=NAVY, lw=1.25)
        d = r5[k] - r4[k]
        cx, cy = (lx if lx is not None else (x1 + x2) / 2), (ly if ly is not None else (y1 + y2) / 2)
        f.box(cx - 12, cy - 4.6, 24, 9.2, [L(nm, 7.5, True, GRAY), [('%d' % r5[k], 8, True, INK)] + ([(' (+%d)' % d, 8, True, GREEN)] if d else [])], fill='FFFFFF', line=None, shape='rect', lh=11, inset=0.1)
    edge(bw + 0.5, yA + 12, xm - 0.5, yD + 4, 'concernsDam', '대상 댐')
    edge(bw + 0.5, yB + 5, xm - 0.5, yD + 14, 'performedOnDam', '수행 대상 댐')
    edge(10, yA + bh + 0.5, 10, yB - 0.5, 'authorizes', '허가함', lx=23)
    edge(xm + bw + 0.5, yD + 4, xr - 0.5, yA + 12, 'hasHydrometeorologicalState', '측정 변수를 가짐')
    edge(xr - 0.5, yB + 5, xm + bw + 0.5, yD + 14, 'appliesToDam', '적용 댐')
    f.line(bw + 0.5, yB + 14, xm - 0.5, yB + 14, color='7F7F7F', lw=1.0, dash=True); f.line(xr - 0.5, yB + 14, xm + bw + 0.5, yB + 14, color='7F7F7F', lw=1.0, dash=True)
    d = r5['supportedBy'] - r4['supportedBy']
    f.text(xm - 16, yB + 24.5, bw + 32, 5.5, [[('근거 %d' % r5['supportedBy'], 8, True, GRAY), (' (+%d)' % d, 8, True, GREEN)]])
    pill(f, 0, 101, 13, '+수', '548235', h=6, sz=8.5); f.text(15, 101, 50, 6, [L('이전보다 늘어난 수', 8, False, GRAY)], align='left')
    return f.xml('수집한 자료와 지식그래프')


def fig_seeds(seed):
    """유형 12개와 대표 질문."""
    cw, ch, g = 84, 17.5, 3
    f = Fig(W, 6 * ch + 5 * g)
    for i, s in enumerate(seed):
        x, y = (i // 6) * (cw + 4), (i % 6) * (ch + g)
        new = s['번호'] in (8, 9, 10, 11)
        f.box(x, y, cw, ch, fill='FFFFFF', line='BF9000', lw=1.0, adj=7000)
        f.box(x, y, 9, ch, [L(str(s['번호']), 11, True, 'FFFFFF')], fill='BF9000', line='BF9000', adj=14000, inset=0.1)
        f.text(x + 11, y + 0.8, cw - 13, 6, [[(s['유형'], 9.5, True, '7F6000'), ('    ' + s['온톨로지의 어디'], 7.5, False, GRAY)]], align='left')
        f.text(x + 11, y + 6.6, cw - 12.5, ch - 7.4, [L(s['대표 질문'], 8.5)], align='left', anchor='t', lh=12)
    return f.xml('유형과 대표 질문')


def fig_expand(typ, seedq, news):
    """한 유형에서 질문이 넓혀진 예. news = [(질문, 달라진 점)]. Word에서 질문이 두 줄로 넘어가도 잘리지 않게 칸을 넉넉히 둔다."""
    rh, g = 25, 3; H_ = len(news) * rh + (len(news) - 1) * g
    f = Fig(W, H_); B, L_ = WHO['LLM'], WHO['연구자']
    f.box(0, H_ / 2 - 23, 50, 46, fill=L_[0], line=L_[1], lw=1.0, adj=6000)
    tag(f, 33.5, H_ / 2 - 25.6, '연구자')
    f.text(2, H_ / 2 - 20, 46, 6.5, [L('대표 질문', 11, True, L_[2])]); f.text(2, H_ / 2 - 13.5, 46, 5.5, [L(typ, 9, False, GRAY)])
    f.text(3, H_ / 2 - 6, 44, 27, [L(seedq, 10)], align='left', anchor='t', lh=15.5)
    f.box(56, H_ / 2 - 7, 17, 14, [L('LLM', 12, True, 'FFFFFF')], fill=B[1], line=B[1], adj=22000)
    f.arrow(50.5, H_ / 2, 55.5, H_ / 2, color=NAVY, lw=1.5)
    x = 80; w = W - x
    for i, (q, d) in enumerate(news):
        y = i * (rh + g)
        f.box(x, y, w, rh, fill=B[0], line=B[1], lw=1.0, adj=6000)
        f.text(x + 2.5, y + 1.2, w - 5, 15, [L(q, 10)], align='left', anchor='t', lh=15.5)
        f.text(x + 2.5, y + 16.8, w - 5, 7, [[('달라진 점  ', 9, True, B[2]), (d, 9.5, False, B[2])]], align='left')
        f.path([(73.5, H_ / 2), (76.5, H_ / 2), (76.5, y + rh / 2), (x - 0.5, y + rh / 2)], color=NAVY, lw=1.0)
    return f.xml('질문이 넓혀진 예')


def fig_review(n_all, cards, n_keep):
    """연구자 검토에서 한 일. cards = [(종류, 수, 기준, 예, 남기나)]"""
    ch, g = 19, 3; H_ = len(cards) * ch + (len(cards) - 1) * g
    f = Fig(W, H_); B = WHO['LLM']; R_ = WHO['연구자']
    f.box(0, H_ / 2 - 12, 27, 24, [L('LLM이 쓴', 8.5, False, B[2]), L('질문', 8.5, False, B[2]), L('%d개' % n_all, 12, True, B[2])], fill=B[0], line=B[1], lw=1.0, lh=14)
    x = 36; w = 100; keep_y = []
    for i, (kind, n, rule, ex, keep) in enumerate(cards):
        y = i * (ch + g)
        col = '548235' if keep else 'C00000'
        if kind.startswith('고침'):
            col = 'BF9000'
        f.box(x, y, w, ch, fill='FFFFFF', line=col, lw=1.0, adj=6000)
        f.box(x, y, 21, ch, [L(kind, 9, True, 'FFFFFF'), L('%d개' % n, 10.5, True, 'FFFFFF')], fill=col, line=col, adj=9000, lh=14, inset=0.2)
        f.text(x + 23, y + 1, w - 24, 8.4, [L(rule, 8.5, True, INK)], align='left')
        f.text(x + 23, y + 9.6, w - 25, 8, [[('예  ', 7.5, True, GRAY), (ex, 8, False, GRAY)]], align='left')
        f.path([(27.5, H_ / 2), (31.5, H_ / 2), (31.5, y + ch / 2), (x - 0.5, y + ch / 2)], color=NAVY, lw=1.0)
        if keep:
            keep_y.append(y + ch / 2)
    xr = 145
    for yy in keep_y:
        f.path([(x + w + 0.5, yy), (140, yy), (140, H_ / 2), (xr - 0.5, H_ / 2)], color='548235', lw=1.25)
    f.box(xr, H_ / 2 - 12, 27, 24, [L('남긴 질문', 8.5, False, GREEN), L('%d개' % n_keep, 12, True, GREEN)], fill='E2F0D9', line='548235', lw=1.25, lh=15)
    tag(f, xr + 11, H_ / 2 - 14.6, '연구자')
    return f.xml('연구자 검토')


def fig_review_cases(rows, n_all, n_keep):
    """연구자 검토에서 실제로 한 판단. rows = [(종류, 수, 기준, LLM이 쓴 질문, 판단, 결과 글, 결과 종류)]. 결과 종류: 버림/고침/남김"""
    ws = [21, 55, 45, 45]; gp = 2; hh, rh = 8.5, 28
    xs = [sum(ws[:i]) + gp * i for i in range(4)]
    f = Fig(W, hh + 2 + len(rows) * (rh + 2.5) - 2.5 + 9)
    for h, x, w in zip(('기준', 'LLM이 쓴 질문 (그중 한 예)', '연구자의 판단', '결과'), xs, ws):
        f.box(x, 0, w, hh, [L(h, 10, True, 'FFFFFF')], fill=NAVY, line=NAVY, adj=12000, inset=0.3)
    COL = {'버림': ('C00000', 'FBE5E5'), '고침': ('BF9000', 'FFF2CC'), '남김': ('548235', 'E2F0D9')}
    for r, (kind, n, rule, q, judge, res, rk) in enumerate(rows):
        y = hh + 2 + r * (rh + 2.5); col, pale = COL[kind]
        f.box(xs[0], y, ws[0], rh, [L(kind, 11, True, 'FFFFFF'), L(rule, 9.5, True, 'FFFFFF'), L('%d개' % n, 10.5, True, 'FFFFFF')], fill=col, line=col, adj=8000, lh=16, inset=0.2)
        f.box(xs[1], y, ws[1], rh, fill='FFFFFF', line='9DC3E6', lw=1.0, adj=6000)
        f.text(xs[1] + 2, y + 1.5, ws[1] - 4, rh - 3, [[('예  ', 8.5, True, GRAY), (q, 9.5, False, INK)]], align='left', anchor='t', lh=14.5)
        f.box(xs[2], y, ws[2], rh, fill='FFFFFF', line=col, lw=1.0, adj=6000)
        f.text(xs[2] + 2, y + 1.5, ws[2] - 4, rh - 3, [L(judge, 9.5)], align='left', anchor='t', lh=14.5)
        f.box(xs[3], y, ws[3], rh, fill=pale, line=col, lw=1.0, adj=6000)
        if rk == '고침':
            f.text(xs[3] + 2, y + 1.5, ws[3] - 4, rh - 3, [[(t, 9.5, b, GREEN if b else INK) for t, b in res]], align='left', anchor='t', lh=14.5)
        else:
            f.text(xs[3] + 2, y, ws[3] - 4, rh, [L(res, 12, True, col)])
        for i in (1, 2, 3):
            f.arrow(xs[i] - gp + 0.1, y + rh / 2, xs[i] - 0.1, y + rh / 2, color=NAVY, lw=1.0)
    yb = hh + 2 + len(rows) * (rh + 2.5) + 1
    f.text(0, yb, W, 6, [[('LLM이 쓴 질문 %d개' % n_all, 10.5, True, NAVY), ('   →   ', 10.5, False, GRAY), ('남긴 질문 %d개' % n_keep, 10.5, True, GREEN)]])
    return f.xml('연구자 검토에서 한 판단')


def fig_goldflow(q, cond, code, raw, ans):
    """정답을 구하는 세 단계를 실제 문항 하나로 보임."""
    ws = [34, 60, 74]; gp = 2; hh, rh, gy = 8.5, 23, 6
    xs = [0, ws[0] + gp, ws[0] + ws[1] + 2 * gp]
    rows = [('질문', '', 'LLM이 쓰고 연구자가 검토한 질문', [L(q, 9.5)], False),
            ('① 계산 조건', '한 줄로 적음', '정답을 원자료의 어디에서 찾아 어떻게 계산할지를 한 줄로 적음', [L(cond, 10, True, NAVY)], True),
            ('② 코드', 'LLM이 만듦', '계산 조건대로 계산하는 코드를 문항마다 만듦', [L(code, 9, False, INK)], True),
            ('③ 정답', '코드를 돌림', '코드를 돌려 원자료에서 값을 찾고 계산함', [L(raw, 9, False, GRAY), L('→  ' + ans, 11, True, GREEN)], True)]
    f = Fig(W, hh + 2 + len(rows) * rh + (len(rows) - 1) * gy)
    for h, x, w in zip(('단계', '하는 일', '실제 문항의 예'), xs, ws):
        f.box(x, 0, w, hh, [L(h, 10, True, 'FFFFFF')], fill=NAVY, line=NAVY, adj=12000, inset=0.3)
    for r, (name, sub, what, ex, step) in enumerate(rows):
        y = hh + 2 + r * (rh + gy)
        col = '2E75B6' if step else '7F7F7F'
        f.box(xs[0], y, ws[0], rh, [L(name, 11, True, 'FFFFFF')] + ([L(sub, 9, False, 'FFFFFF')] if sub else []), fill=col, line=col, adj=8000, lh=16, inset=0.2)
        f.box(xs[1], y, ws[1], rh, fill='FFFFFF', line=col, lw=1.0, adj=6000)
        f.text(xs[1] + 2, y + 1, ws[1] - 4, rh - 2, [L(what, 9.5)], align='left', lh=14.5)
        last = r == len(rows) - 1
        f.box(xs[2], y, ws[2], rh, fill='E2F0D9' if last else 'F2F2F2' if not step else 'DDEBF7', line='548235' if last else col, lw=1.25 if last else 1.0, adj=6000)
        f.text(xs[2] + 2, y + 1, ws[2] - 4, rh - 2, ex, align='left', lh=15)
        f.arrow(xs[1] - gp + 0.1, y + rh / 2, xs[1] - 0.1, y + rh / 2, color=NAVY, lw=1.0)
        f.arrow(xs[2] - gp + 0.1, y + rh / 2, xs[2] - 0.1, y + rh / 2, color=NAVY, lw=1.0)
        if not last:
            f.arrow(xs[0] + ws[0] / 2, y + rh + 0.4, xs[0] + ws[0] / 2, y + rh + gy - 0.4, color=NAVY, lw=1.5)
            f.arrow(xs[2] + ws[2] / 2, y + rh + 0.4, xs[2] + ws[2] / 2, y + rh + gy - 0.4, color=NAVY, lw=1.5)
    return f.xml('정답을 구하는 세 단계')


def fig_goldmacro(rows, n):
    """문항마다 계산 방법을 정하고, 코드가 원자료에서 정답을 구하는 것을 전체로 보임. rows = [(질문, 계산 방법, 원자료, 정답)]"""
    ws = [44, 40, 24, 23, 25]; gp = 4; hh, rh, g = 13, 22, 3
    xs = [sum(ws[:i]) + gp * i for i in range(5)]
    f = Fig(W, hh + 2 + len(rows) * (rh + g) + 9)
    B, C = WHO['LLM'], WHO['코드']
    heads = [('질문 %d개' % n, ''), ('계산 방법', '문항마다 한 줄'), ('코드', 'LLM이 만듦'), ('원자료', '코드가 읽음'), ('정답 %d개' % n, '')]
    for (h, s_), x, w in zip(heads, xs, ws):
        f.box(x, 0, w, hh, [L(h, 10.5, True, 'FFFFFF')] + ([L(s_, 8.5, False, 'FFFFFF')] if s_ else []), fill=NAVY, line=NAVY, adj=10000, inset=0.2, lh=14.5)
    for r, (q, cond, raw, ans) in enumerate(rows):
        y = hh + 2 + r * (rh + g)
        f.box(xs[0], y, ws[0], rh, fill='FFFFFF', line='7F7F7F', lw=1.0, adj=6000)
        f.text(xs[0] + 1.8, y + 1, ws[0] - 3.6, rh - 2, [L(q, 9)], align='left', lh=13.5)
        f.box(xs[1], y, ws[1], rh, fill=WHO['연구자'][0], line=WHO['연구자'][1], lw=1.0, adj=6000)
        f.text(xs[1] + 1.8, y + 1, ws[1] - 3.6, rh - 2, [L(cond, 9, True, INK)], align='left', lh=13.5)
        f.box(xs[2], y + 4, ws[2], rh - 8, [L('코드', 10, True, 'FFFFFF')], fill=B[1], line=B[1], adj=20000, inset=0.2)
        f.box(xs[3], y, ws[3], rh, [L(t, 9, True, INK) for t in raw.split('\n')], fill='F2F2F2', line='7F7F7F', lw=1.0, shape='rect', lh=13.5, inset=0.4)
        f.box(xs[4], y, ws[4], rh, [L(t, 10.5, True, GREEN) for t in ans.split('\n')], fill=C[0], line=C[1], lw=1.25, adj=6000, lh=15, inset=0.4)
        for i in (1, 2, 3, 4):
            f.arrow(xs[i] - gp + 0.3, y + rh / 2, xs[i] - 0.3, y + rh / 2, color=NAVY, lw=1.25)
    yb = hh + 2 + len(rows) * (rh + g)
    f.text(0, yb, W, 8, [[('⋮   ', 11, True, GRAY), ('%d문항 모두, 문항마다 계산 방법 한 줄과 코드 하나가 있다' % n, 9.5, True, NAVY)]])
    return f.xml('문항마다 계산 방법과 코드로 정답을 구함')


def fig_goldall(rows, n):
    """유형마다 실제 문항 하나씩: 질문 → 계산 방법 → 코드 → 원자료 → 정답. rows = [(유형, 질문, 계산 방법, 원자료, 정답)]"""
    ws = [21, 39, 38, 13, 27, 22]; gp = 2.4; hh, rh, g = 13, 27, 3
    xs = [sum(ws[:i]) + gp * i for i in range(6)]
    f = Fig(W, hh + 2 + len(rows) * (rh + g) + 8)
    B, C, R_ = WHO['LLM'], WHO['코드'], WHO['연구자']
    heads = [('유형', ''), ('질문 %d개' % n, '유형마다 한 예'), ('계산 방법', '문항마다 한 줄'), ('코드', ''), ('원자료', '코드가 읽음'), ('정답', '')]
    for (h, s_), x, w in zip(heads, xs, ws):
        f.box(x, 0, w, hh, [L(h, 10, True, 'FFFFFF')] + ([L(s_, 8, False, 'FFFFFF')] if s_ else []), fill=NAVY, line=NAVY, adj=10000, inset=0.2, lh=14)
    for r, (typ, q, cond, raw, ans) in enumerate(rows):
        y = hh + 2 + r * (rh + g)
        f.box(xs[0], y, ws[0], rh, [L(t, 9, True, NAVY) for t in typ.split('\n')], fill='DEEBF7', line='2E75B6', lw=1.0, adj=8000, lh=13.5, inset=0.3)
        f.box(xs[1], y, ws[1], rh, fill='FFFFFF', line='7F7F7F', lw=1.0, adj=6000)
        f.text(xs[1] + 1.6, y + 1, ws[1] - 3.2, rh - 2, [L(q, 9)], align='left', lh=13.5)
        f.box(xs[2], y, ws[2], rh, fill=R_[0], line=R_[1], lw=1.0, adj=6000)
        f.text(xs[2] + 1.6, y + 1, ws[2] - 3.2, rh - 2, [L(cond, 9, True, INK)], align='left', lh=13.5)
        f.box(xs[3], y + 7, ws[3], rh - 14, [L('코드', 9.5, True, 'FFFFFF')], fill=B[1], line=B[1], adj=20000, inset=0.1)
        f.box(xs[4], y, ws[4], rh, [L(t, 9, i == 0, INK) for i, t in enumerate(raw.split('\n'))], fill='F2F2F2', line='7F7F7F', lw=1.0, shape='rect', lh=13.5, inset=0.4)
        f.box(xs[5], y, ws[5], rh, [L(t, 10, True, GREEN) for t in ans.split('\n')], fill=C[0], line=C[1], lw=1.25, adj=6000, lh=14.5, inset=0.3)
        for i in (2, 3, 4, 5):
            f.arrow(xs[i] - gp + 0.2, y + rh / 2, xs[i] - 0.2, y + rh / 2, color=NAVY, lw=1.25)
    yb = hh + 2 + len(rows) * (rh + g)
    f.text(0, yb, W, 7, [[('⋮   ', 11, True, GRAY), ('%d문항 모두, 문항마다 계산 방법 한 줄과 코드 하나가 있다' % n, 9.5, True, NAVY)]])
    return f.xml('유형마다 본 정답 계산')


def fig_newtypes(rows):
    """LLM이 제안한 새 유형과 질문의 예. rows = [(번호, 유형, 설명, 질문)]"""
    ch, g = 17.5, 3; B = WHO['LLM']
    f = Fig(W, len(rows) * ch + (len(rows) - 1) * g)
    for i, (no, typ, desc, q) in enumerate(rows):
        y = i * (ch + g)
        f.box(0, y, W, ch, fill='FFFFFF', line=B[1], lw=1.0, adj=7000)
        f.box(0, y, 12, ch, [L(no, 11, True, 'FFFFFF')], fill=B[1], line=B[1], adj=14000, inset=0.1)
        f.text(14, y + 0.8, W - 16, 6, [[(typ, 10, True, B[2]), ('    ' + desc, 8.5, False, GRAY)]], align='left')
        f.text(14, y + 6.8, W - 16, ch - 7.6, [[('예  ', 9, True, B[2]), (q, 9.5, False, INK)]], align='left', anchor='t', lh=13)
    return f.xml('LLM이 제안한 새 유형')
