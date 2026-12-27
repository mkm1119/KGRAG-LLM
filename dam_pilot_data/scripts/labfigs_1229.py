#!/usr/bin/env python3
"""랩미팅 자료(2026.12.29)의 그림 다섯 개. 도형으로 그린다(docdraw). 수치는 부르는 쪽에서 넘긴다."""
from docdraw import Fig

NAVY, INK, GRAY = '1F4E79', '262626', '595959'
WHO = {'연구자': ('FFF2CC', 'BF9000', '7F6000'), 'LLM': ('DDEBF7', '2E75B6', '1F4E79'), '코드': ('E2F0D9', '548235', '385723'),
       '없음': ('F2F2F2', 'A6A6A6', '7F7F7F'), '바탕': ('FFFFFF', '1F4E79', '1F4E79')}
W = 172


def tag(f, x, y, who, w=14):
    fill, line, col = WHO[who]
    f.box(x, y, w, 4.6, [[(who, 7.5, True, 'FFFFFF')]], fill=line, line=line, adj=40000, inset=0.2)


def legend(f, x, y, items=('연구자', 'LLM', '코드')):
    f.text(x, y, 16, 4.6, [[('누가', 7.5, False, GRAY)]], align='right')
    for i, k in enumerate(items):
        tag(f, x + 18 + i * 16, y, k)


def fig_loop(n_q, n_keep, n_na):
    """그림 1. 검증 환류 구조와 단계마다 한 일."""
    f = Fig(W, 76); bw, bh, gap = 38, 24, 6.67
    xs = [i * (bw + gap) for i in range(4)]; y1, y2 = 7, 45
    top = [('01', '온톨로지·지식그래프', '개념 6개, 관계 6개\n자료를 보충해 다시 만듦', '바탕', None),
           ('02', '기초 질의응답', '유형 12개와\n유형마다 대표 질문 1개', '연구자', '연구자'),
           ('03', 'LLM 질의 확장', '자료를 모르는 LLM이\n새 질문 %d개를 씀' % n_q, 'LLM', 'LLM'),
           ('04', '답변', '검토해 %d개를 남김\n정답은 원자료에서 계산' % n_keep, '연구자', '연구자'), ]
    bot = [('05', '전문가 검토', '아직 하지 못함', '없음', None),
           ('06', '평가 DB', '%d문항\n(답이 없는 %d문항 포함)' % (n_keep, n_na), '코드', '코드'),
           ('07', '답변 가능 여부 점검', '지식그래프의 답을\n원자료의 정답과 견줌', '코드', '코드'),
           ('08', '보완', '드러난 빈 곳 네 가지를\n보완하고 다시 점검', '연구자', '연구자')]

    def card(x, y, no, name, sub, who, tg):
        fill, line, col = WHO[who]
        f.box(x, y, bw, bh, [[(no + '  ', 9, True, line), (name, 9, True, col if who != '없음' else GRAY)]] + [[(s, 7.5, False, INK if who != '없음' else GRAY)] for s in sub.split('\n')],
              fill=fill, line=line, lw=1.0, dash=(who == '없음'), lh=11.5)
        if tg:
            tag(f, x + bw - 15.5, y - 2.3, tg)
        if no == '04':
            tag(f, x + bw - 31, y - 2.3, '코드')
    for x, c in zip(xs, top):
        card(x, y1, *c)
    for x, c in zip(reversed(xs), bot):
        card(x, y2, *c)
    for i in range(3):
        f.arrow(xs[i] + bw + 0.6, y1 + bh / 2, xs[i + 1] - 0.6, y1 + bh / 2, color=NAVY, lw=1.25)
        f.arrow(xs[i + 1] - 0.6, y2 + bh / 2, xs[i] + bw + 0.6, y2 + bh / 2, color=NAVY, lw=1.25)
    f.arrow(xs[3] + bw / 2, y1 + bh + 0.6, xs[3] + bw / 2, y2 - 3.2, color=NAVY, lw=1.25)
    f.arrow(xs[0] + bw / 2, y2 - 0.6, xs[0] + bw / 2, y1 + bh + 0.8, color='C00000', lw=1.5)
    f.text(xs[0] + bw / 2 + 1.5, y1 + bh + 3.5, 44, 7, [[('보완한 뒤 같은 질문으로 다시 점검', 7.5, True, 'C00000')]], align='left')
    legend(f, W - 68, 71.2)
    return f.xml('그림 1 검증 환류 구조')


def fig_item():
    """그림 2. 문항 하나가 만들어지는 과정(실제 문항 E01-10)."""
    lw_, x0, cw, rh, gap = 40, 44, W - 44, 13.5, 6.5
    rows = [('① 대표 질문', '유형 1. 특정 시각의 값', '연구자', [[('2020년 6월 11일 0시에 충주댐 유입량이 얼마였어?', 9, False, INK)]], None),
            ('② 새 질문', '범위·온톨로지·대표 질문만 받음', 'LLM', [[('소양강댐 2017년 6월 21일 0시 저수량이 ', 9, False, INK), ('20억 톤', 9, True, 'C00000'), ('을 넘었어?', 9, False, INK)]], '대표 질문과 다른 것을 묻는 질문. 정답은 쓰지 않음'),
            ('③ 검토', '남길지 정하고 문장을 고침', '연구자', [[('소양강댐 2017년 6월 21일 0시 저수량이 ', 9, False, INK), ('1,000백만㎥', 9, True, '385723'), ('를 넘었어?', 9, False, INK)]], '단위를 자료의 단위로 바꿈'),
            ('④ 계산 조건', '질문을 계산할 말로 옮김', 'LLM', [[('소양강댐', 9, True, INK), ('  ·  ', 9, False, GRAY), ('저수량', 9, True, INK), ('  ·  ', 9, False, GRAY), ('2017-06-21 00:00', 9, True, INK), ('  ·  ', 9, False, GRAY), ('1,000백만㎥와 견줌', 9, True, INK)]], None),
            ('⑤ 원자료에서 찾음', '지식그래프를 쓰지 않음', '코드', None, None),
            ('⑥ 정답', '', '코드', [[('예', 10, True, '385723'), ('  (1,109.053 백만㎥)', 9, False, INK)]], None)]
    f = Fig(W, len(rows) * rh + (len(rows) - 1) * gap + 1)
    for i, (name, sub, who, body, note) in enumerate(rows):
        y = i * (rh + gap); fill, line, col = WHO[who]
        f.box(0, y, lw_, rh, [[(name, 9, True, col)]] + ([[(sub, 7, False, GRAY)]] if sub else []), fill=fill, line=line, lw=1.0, lh=11.5)
        tag(f, lw_ - 15, y - 2.3, who)
        f.box(x0, y, cw, rh, fill='FFFFFF', line=line, lw=1.0, adj=6000)
        if body:
            f.text(x0 + 3, y + (0.8 if note else 0), cw - 6, rh - (5.2 if note else 0), body, align='left')
            if note:
                f.text(x0 + 3, y + rh - 5.6, cw - 6, 4.8, [[(note, 7.5, False, GRAY)]], align='left')
        else:
            cx = [x0 + 3, x0 + 26, x0 + 54]; cwid = [22, 27, 28]
            for (h, v), xx, ww in zip((('댐 코드', '1012110'), ('시각 표기', '2017062024'), ('저수량(백만㎥)', '1109.053')), cx, cwid):
                f.box(xx, y + 1.6, ww, 5, [[(h, 7.5, True, '385723')]], fill='E2F0D9', line='A9D18E', lw=0.5, shape='rect', inset=0.2)
                f.box(xx, y + 6.6, ww, 5.2, [[(v, 8.5, v == '1109.053', INK)]], fill='FFFFFF', line='A9D18E', lw=0.5, shape='rect', inset=0.2)
            f.text(x0 + 86, y, cw - 88, rh, [[('2017062024 = 6월 20일의 24시', 7.5, False, GRAY)], [('= 6월 21일 0시', 7.5, False, GRAY)]], align='left', lh=10.5)
        if i < len(rows) - 1:
            f.arrow(12, y + rh + 0.5, 12, y + rh + gap - 0.5, color=NAVY, lw=1.5)
    return f.xml('그림 2 문항 하나가 만들어지는 과정')


VC = {'지식그래프로 답함': ('548235', 'FFFFFF'), '글을 풀어야 답함': ('A9D18E', INK), '지식그래프의 본문을 읽어 답함': ('A9D18E', INK),
      '밖의 자료가 있어야 함': ('BDD7EE', INK), '답 못 함': ('C00000', 'FFFFFF'), '범위 밖': ('D9D9D9', INK)}


def fig_check():
    """그림 3. 답변 가능 여부를 점검하는 원리."""
    f = Fig(W, 58)
    f.box(0, 21, 24, 16, [[('질문', 10, True, NAVY)], [('129문항', 7.5, False, GRAY)]], fill='FFFFFF', line=NAVY, lw=1.25, lh=12)
    f.box(34, 3, 44, 19, [[('원자료', 9, True, '385723')], [('측정자료, 승인 기록,', 7.5, False, INK)], [('규정의 조문', 7.5, False, INK)]], fill='E2F0D9', line='548235', lw=1.0, lh=11)
    f.box(34, 36, 44, 19, [[('지식그래프', 9, True, NAVY)], [('개체·속성·관계만 씀', 7.5, False, INK)], [('밖의 파일은 읽지 않음', 7.5, False, INK)]], fill='DDEBF7', line='2E75B6', lw=1.0, lh=11)
    f.box(88, 5, 30, 15, [[('정답', 9, True, '385723')], [('코드가 계산', 7.5, False, GRAY)]], fill='FFFFFF', line='548235', lw=1.0, lh=11.5)
    f.box(88, 38, 30, 15, [[('지식그래프의 답', 9, True, NAVY)], [('없을 수도 있음', 7.5, False, GRAY)]], fill='FFFFFF', line='2E75B6', lw=1.0, lh=11.5)
    f.path([(24.6, 26), (29, 26), (29, 12.5), (33.4, 12.5)], color=NAVY, lw=1.25); f.path([(24.6, 32), (29, 32), (29, 45.5), (33.4, 45.5)], color=NAVY, lw=1.25)
    f.arrow(78.6, 12.5, 87.4, 12.5, color=NAVY, lw=1.25); f.arrow(78.6, 45.5, 87.4, 45.5, color=NAVY, lw=1.25)
    f.box(124, 21, 16, 16, [[('견줌', 9.5, True, 'FFFFFF')]], fill=NAVY, line=NAVY, shape='ellipse')
    f.path([(118.6, 12.5), (132, 12.5), (132, 20.4)], color=NAVY, lw=1.25); f.path([(118.6, 45.5), (132, 45.5), (132, 37.6)], color=NAVY, lw=1.25)
    f.arrow(140.6, 29, 146.4, 29, color=NAVY, lw=1.25)
    f.text(147, 0, 25, 5, [[('판정', 8.5, True, NAVY)]])
    for i, (k, short) in enumerate((('지식그래프로 답함', '답함'), ('글을 풀어야 답함', '글을 풀어야 답함'), ('밖의 자료가 있어야 함', '밖의 자료가 필요'), ('답 못 함', '답 못 함'), ('범위 밖', '범위 밖'))):
        f.box(147, 6 + i * 10.4, 25, 8.4, [[(short, 8, True, VC[k][1])]], fill=VC[k][0], line=VC[k][0], adj=16000, inset=0.4)
    return f.xml('그림 3 답변 가능 여부 점검')


def fig_fix():
    """그림 4. 보완의 예: 방류 승인."""
    f = Fig(W, 56); cw = 74
    for x, ttl, col in ((0, '보완 앞', GRAY), (W - cw, '보완 뒤', '385723')):
        f.text(x, 0, cw, 5.5, [[(ttl, 9.5, True, col)]], align='left')
    f.box(0, 6.5, cw, 49, fill='FAFAFA', line='A6A6A6', lw=1.0, adj=4000)
    f.box(4, 10, 30, 8, [[('방류 승인', 9, True, NAVY)]], fill='DDEBF7', line='2E75B6', lw=1.0)
    f.text(4, 20.5, 66, 5, [[('승인일   ', 8, True, INK), ('2022-08-09', 8, False, INK)]], align='left')
    f.text(4, 26, 66, 5, [[('승인 내용', 8, True, 'C00000'), ('   한 덩어리 글', 7.5, False, 'C00000')]], align='left')
    f.box(4, 31.5, 66, 15.5, [[('방류시작 2022-08-03 16:00;', 7.5, False, INK)], [('방류종료 2022-08-16 18:00; 접수방류량 700㎥/s;', 7.5, False, INK)], [('비고: 횡성댐 수문방류 변경승인…', 7.5, False, INK)]], fill='FFFFFF', line='C00000', lw=0.75, dash=True, align='left', adj=5000, lh=11.5, inset=1.4)
    f.text(4, 48.2, 66, 5.4, [[('시각이나 방류량으로 고르거나 셀 수 없음', 7.5, True, 'C00000')]], align='left')
    f.arrow(cw + 3, 31, W - cw - 3, 31, color=NAVY, lw=2.0)
    x = W - cw
    f.box(x, 6.5, cw, 49, fill='F6FBF2', line='548235', lw=1.0, adj=4000)
    f.box(x + 4, 10, 30, 8, [[('방류 승인', 9, True, NAVY)]], fill='DDEBF7', line='2E75B6', lw=1.0)
    f.box(x + 44, 10, 26, 8, [[('앞의 승인', 8.5, True, NAVY)]], fill='FFFFFF', line='2E75B6', lw=1.0)
    f.arrow(x + 34.5, 14, x + 43.5, 14, color='385723', lw=1.5)
    f.text(x + 31, 18.2, 16, 4.5, [[('변경함', 7.5, True, '385723')]])
    for i, (k, v, new) in enumerate((('승인일', '2022-08-09', False), ('방류 시작 시각', '2022-08-03 16:00', True), ('방류 종료 시각', '2022-08-16 18:00', True), ('접수방류량', '700 ㎥/s', True), ('비고', '횡성댐 수문방류 변경승인…', True))):
        yy = 24.5 + i * 6
        f.text(x + 4, yy, 26, 5.4, [[(k, 8, True, '385723' if new else INK)]], align='left')
        f.text(x + 30, yy, 42, 5.4, [[(v, 8, False, INK)]], align='left')
    return f.xml('그림 4 보완의 예')


def fig_result(c5, c6, n):
    """그림 5. 보완 앞뒤의 답변 가능 여부."""
    order5 = ['지식그래프로 답함', '글을 풀어야 답함', '밖의 자료가 있어야 함', '답 못 함', '범위 밖']
    order6 = ['지식그래프로 답함', '지식그래프의 본문을 읽어 답함', '밖의 자료가 있어야 함', '답 못 함', '범위 밖']
    f = Fig(W, 44); x0, bw = 22, W - 22; sc = bw / n
    for y, lab, c, order in ((2, '보완 앞', c5, order5), (17, '보완 뒤', c6, order6)):
        f.text(0, y, 20, 10, [[(lab, 9.5, True, NAVY)]], align='left')
        x = x0
        for k in order:
            w = c[k] * sc
            if w <= 0:
                continue
            f.box(x, y, w, 10, [[(str(c[k]), 9.5 if w > 8 else 8, True, VC[k][1])]], fill=VC[k][0], line='FFFFFF', lw=0.75, shape='rect', inset=0.1)
            x += w
    f.text(x0, 11.9, 70, 5, [[('승인 내용을 속성으로 나눔 → %d문항' % c5['글을 풀어야 답함'], 7.5, True, '385723')]], align='left')
    f.text(x0 + 62, 11.9, 80, 5, [[('조문 본문을 넣음 → %d문항' % c6['지식그래프의 본문을 읽어 답함'], 7.5, True, '385723')]], align='left')
    items = [('지식그래프로 답함', '지식그래프로 답함'), ('글을 풀어야 답함', '글을 풀거나 본문을 읽어 답함'), ('밖의 자료가 있어야 함', '밖의 자료(측정값 파일)가 필요'), ('답 못 함', '답 못 함'), ('범위 밖', '범위 밖')]
    xs = [0, 34, 82, 132, 152]
    for (k, lab), x in zip(items, xs):
        f.box(x, 33.4, 4, 4, fill=VC[k][0], line=VC[k][0], shape='rect')
        f.text(x + 5, 32.6, min(48, W - x - 5), 5.6, [[(lab, 7.5, False, INK)]], align='left')
    f.text(0, 39, W, 5, [[('전에 답하던 %d문항은 보완 뒤에도 모두 그대로 답함.  답 못 하는 %d문항은 지금 자료로는 고칠 수 없음.' % (c5['지식그래프로 답함'], c6['답 못 함']), 7.5, False, GRAY)]], align='left')
    return f.xml('그림 5 보완 앞뒤')


def fig_given():
    """그림: 주신 구조(여덟 단계)."""
    f = Fig(W, 15); names = ['온톨로지·\n지식그래프', '연구자\n기초 질의응답', '범용 LLM\n질의 확장', '연구자\n답변', '전문가\n검토', '평가 DB', '답변 가능\n여부 점검', '온톨로지·지식\n그래프 보완']
    bw = 18.4; gap = (W - 8 * bw) / 7
    for i, nm in enumerate(names):
        x = i * (bw + gap)
        f.box(x, 1, bw, 13, [[('%02d' % (i + 1), 8, True, '2E75B6')]] + [[(t, 7.5, False, INK)] for t in nm.split('\n')], fill='F2F7FC', line='9DC3E6', lw=0.75, lh=10.5, inset=0.3)
        if i < 7:
            f.arrow(x + bw + 0.4, 7.5, x + bw + gap - 0.4, 7.5, color=NAVY, lw=1.0)
    return f.xml('주신 구조')


def fig_prompt(n_types, n_per, n_new_types, n_new_q, n_total):
    """그림: LLM에게 준 것, 시킨 일, 나온 것."""
    f = Fig(W, 78); B, L_, G_ = WHO['LLM'], WHO['연구자'], WHO['없음']
    f.text(0, 0, 54, 5, [[('준 것', 9.5, True, NAVY)]], align='left')
    given = [('범위', '묻는 사람: 댐 운영 담당자 · 대상: 네 댐\n주제: 운영 의사결정에 쓰이는 사실'),
             ('온톨로지', '개념 6개와 속성, 관계 6개\n참고용. 이 안에만 묶지 않음'),
             ('유형 %d개와 대표 질문' % n_types, '유형마다 대표 질문 1개\n연구자가 정한 것')]
    for i, (h, s_) in enumerate(given):
        y = 6 + i * 16.4
        f.box(0, y, 56, 14.6, [[(h, 8.5, True, L_[2])]] + [[(t, 7, False, INK)] for t in s_.split('\n')], fill=L_[0], line=L_[1], lw=1.0, align='left', lh=10.5, inset=1.5)
    f.text(0, 55.4, 56, 5, [[('주지 않은 것', 9.5, True, GRAY)]], align='left')
    f.box(0, 61.4, 56, 15.6, [[('자료의 값과 기간', 8, True, GRAY)], [('이 연구의 대화, 코드, 지식그래프', 8, True, GRAY)], [('가진 자료에 맞춘 질문만 나오지 않게', 7, False, GRAY)]], fill=G_[0], line=G_[1], lw=1.0, dash=True, align='left', lh=10.5, inset=1.5)
    f.box(63, 18, 23, 22, [[('LLM', 11, True, 'FFFFFF')], [('자료를 모르는', 7, False, 'FFFFFF')], [('별도의 모델', 7, False, 'FFFFFF')]], fill=B[1], line=B[1], adj=20000, lh=11)
    f.arrow(56.6, 29, 62.4, 29, color=NAVY, lw=1.5); f.arrow(86.6, 29, 92.4, 29, color=NAVY, lw=1.5)
    x = 93; w = W - x
    f.text(x, 0, w, 5, [[('시킨 일', 9.5, True, NAVY)]], align='left')
    f.box(x, 6, w, 46, fill=B[0], line=B[1], lw=1.0, adj=4000)
    f.text(x + 2, 8, w - 4, 5.4, [[('① 유형마다 새 질문 %d개' % n_per, 8.5, True, B[2])]], align='left')
    for i, t in enumerate(('대표 질문과 다른 것을 물을 것', '댐·날짜·표현만 바꾼 것은 안 됨', '담당자가 실제로 물을 만한 것', '댐·시각·대상을 구체적으로 (답이 하나로)', '정답은 쓰지 않음')):
        f.text(x + 4, 14.4 + i * 5.2, w - 6, 5, [[('·  ' + t, 7.5, i in (0, 4), INK)]], align='left')
    f.text(x + 2, 43, w - 4, 5.4, [[('② 빠져 있는 새 유형을 제안 (유형마다 질문 3개)', 8.5, True, B[2])]], align='left')
    f.arrow(x + w / 2, 52.6, x + w / 2, 60.8, color=NAVY, lw=1.5)
    f.text(x, 55.4, 30, 5, [[('나온 것', 9.5, True, NAVY)]], align='left')
    f.box(x, 61.4, w, 15.6, [[('질문 %d개' % n_total, 10.5, True, NAVY)], [('유형 %d개 × %d개  +  새 유형 %d개 × 3개' % (n_types, n_per, n_new_types), 7.5, False, INK)]], fill='FFFFFF', line=NAVY, lw=1.25, lh=13)
    return f.xml('LLM의 질문 확장')


def fig_trace(rows):
    """그림: 질문 셋이 환류 한 바퀴를 도는 과정. rows = [(이름, 질문, 점검, 판정1, 빈 곳, 보완, 다시 점검, 판정2, 고쳐졌나)]"""
    qw, cw, gp, hh, rh = 36, 31, 3, 7, 25
    f = Fig(W, hh + 2 + len(rows) * (rh + 3) - 3)
    heads = ['질문', '① 점검 (보완 앞)', '② 드러난 빈 곳', '③ 보완', '④ 다시 점검']
    SV = {'지식그래프로 답함': '답함', '글을 풀어야 답함': '글을 풀어야 답함', '지식그래프의 본문을 읽어 답함': '본문을 읽어 답함', '밖의 자료가 있어야 함': '밖의 자료가 필요', '답 못 함': '답 못 함'}
    xs = [0] + [qw + gp + i * (cw + gp) for i in range(4)]; ws = [qw] + [cw] * 4
    for h, x, w in zip(heads, xs, ws):
        f.box(x, 0, w, hh, [[(h, 8, True, 'FFFFFF')]], fill=NAVY, line=NAVY, adj=12000, inset=0.3)
    for r, (name, q, chk, v1, gap_, fix, re, v2, ok) in enumerate(rows):
        y = hh + 2 + r * (rh + 3)
        col = '548235' if ok else 'C00000'
        f.box(xs[0], y, ws[0], rh, [[(name, 7.5, True, col)]] + [[(t, 7, False, INK)] for t in q.split('\n')], fill='FFFFFF', line=NAVY, lw=1.0, align='left', lh=10.5, inset=1.4, adj=6000)
        cells = [(chk, v1), (gap_, None), (fix, None), (re, v2)]
        for i, (t, v) in enumerate(cells):
            x = xs[i + 1]
            fill, line = ('FFFFFF', '9DC3E6')
            if i == 2:
                fill, line = (('E2F0D9', '548235') if ok else ('F2F2F2', 'A6A6A6'))
            if i == 1:
                fill, line = ('FFF2CC', 'BF9000')
            f.box(x, y, cw, rh, fill=fill, line=line, lw=1.0, adj=6000, dash=(i == 2 and not ok))
            f.text(x + 1.2, y + 0.8, cw - 2.4, rh - (8.2 if v else 1.6), [[(s, 7, False, INK)] for s in t.split('\n')], align='left', lh=10.5)
            if v:
                f.box(x + 1.5, y + rh - 7.3, cw - 3, 5.6, [[(SV[v], 7.5, True, VC[v][1])]], fill=VC[v][0], line=VC[v][0], adj=30000, inset=0.2)
            f.arrow(x - gp + 0.3, y + rh / 2, x - 0.3, y + rh / 2, color=NAVY, lw=1.25)
    return f.xml('환류 한 바퀴')
