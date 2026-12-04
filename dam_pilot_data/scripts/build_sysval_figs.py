#!/usr/bin/env python3
"""랩미팅 자료(12/04 전체 시스템 검증 방법)의 그림을 HTML로 만든다. PNG는 shot_figs.js(Chromium)로 찍는다.
사용: python3 build_sysval_figs.py <출력 폴더>  →  <폴더>/sysval.html"""
import os, sys, html
OUT = sys.argv[1]
E = html.escape
CSS = '''
body{margin:0;background:#fff;font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif;color:#222}
.fig{width:880px;padding:10px;box-sizing:border-box;background:#fff}
.row{display:flex;align-items:stretch;gap:0}
.col{display:flex;flex-direction:column}
.bx{border:2px solid #44546a;border-radius:8px;padding:9px 10px;background:#fff;box-sizing:border-box;flex:1}
.bx h4{margin:0 0 5px 0;font-size:17px;color:#1f3a5f}
.bx p{margin:2px 0;font-size:14px;line-height:1.35}
.blue{background:#e8eef7}.green{background:#e9f3e6}.yellow{background:#fdf5e2}.gray{background:#f1f2f4}.pink{background:#f6e9ef}
.ar{flex:0 0 30px;display:flex;align-items:center;justify-content:center;font-size:24px;color:#44546a}
.dn{text-align:center;font-size:22px;color:#44546a;line-height:22px;height:24px}
.hd{font-size:16px;font-weight:bold;color:#1f3a5f;text-align:center;padding:4px 0 6px}
.tag{display:inline-block;font-size:12px;border:1px solid #8a94a6;border-radius:9px;padding:0 7px;margin:2px 2px 0 0;color:#44546a;background:#fff}
.num{font-size:26px;font-weight:bold;color:#1f3a5f}
.grid{display:grid;gap:5px;align-items:stretch}
.gc{border:1.5px solid #9aa3b2;border-radius:6px;padding:6px 7px;font-size:13.5px;line-height:1.3;background:#fff}
.gh{font-weight:bold;color:#1f3a5f;text-align:center;font-size:15px;padding:6px 4px;background:#e8eef7;border:1.5px solid #9aa3b2;border-radius:6px}
.gl{font-weight:bold;color:#1f3a5f;font-size:14.5px;padding:6px 6px;background:#f1f2f4;border:1.5px solid #9aa3b2;border-radius:6px;display:flex;align-items:center}
.no{color:#9aa3b2;text-align:center}
.mk{font-weight:bold;color:#2e7d32}
.q{border:2px solid #44546a;border-radius:14px;padding:10px 14px;font-size:17px;background:#fdf5e2}
'''
P = lambda *ls: ''.join('<p>%s</p>' % E(l) for l in ls)
BX = lambda cls, h, *ls, extra='': '<div class="bx %s"><h4>%s</h4>%s%s</div>' % (cls, E(h), P(*ls), extra)
AR = '<div class="ar">➜</div>'
TAGS = lambda *t: '<div>%s</div>' % ''.join('<span class="tag">%s</span>' % E(x) for x in t)
figs = {}

# ---- 그림 1: 읽은 논문 네 편
figs['f1'] = '<div class="row" style="gap:10px">' + ''.join(
    '<div class="bx %s"><h4>%s</h4><p>%s</p><p class="num">%s</p><p><b>고른 이유</b><br>%s</p></div>' % (c, E(n), E(w), E(q), E(r)) for c, n, w, q, r in [
        ('blue', 'Kong 외(2026)', 'KG를 조회해서 수치로 답하는 시스템', '500개 + 80개', 'KG에서 값을 꺼내 답하는 방식이 우리와 같다'),
        ('green', 'Han 외(2026)', 'KG, 문서 검색, LLM을 묶은 수리 분야 시스템', '500개', '수리 분야이고 KG와 문서를 같이 쓴다'),
        ('yellow', 'Hu 외(2025)', '수리·수자원 지식에 대한 LLM', '4,000문항', '문항을 만들고 검토한 과정이 자세하다'),
        ('pink', 'Zhai 외(2026)', '문서를 검색해서 답하는 시스템', '370문항', '글로 쓴 답을 어떻게 채점했는지가 나온다')]) + '</div>'


def paper(steps):
    out = '<div class="row">'
    for k, (c, h, ls) in enumerate(steps):
        out += BX(c, h, *ls) + (AR if k < len(steps) - 1 else '')
    return out + '</div>'


figs['p1'] = paper([('yellow', '질문', ['틀 52개에 자료의 개체를 채워 500개', '유형 다섯 가지, 각 100개', '7개는 답하면 안 되는 질문', '실제 질문 80개는 따로']),
                    ('blue', '정답', ['시스템과 상관없는 코드로 자료에서 계산', '다른 구현으로 다시 계산해 489개가 같은지 확인', '나머지 11개는 사람이 판정']),
                    ('green', '사람의 확인', ['공저자와 현장 담당자가 정답 전부를 확인']),
                    ('gray', '채점', ['답의 수치가 정답과 맞아야 정답', '답하면 안 되는 질문은 거절해야 정답']),
                    ('pink', '틀린 답', ['대부분 질문 해석 단계', '틀을 안 나눠서 같은 형태의 질문에 대한 점수'])])
figs['p2'] = paper([('yellow', '질문', ['500개, 의도 범주 6개', '200개는 실제 질의', '300개는 틀에서 만들고 사람이 표현을 확인']),
                    ('blue', '학습 자료', ['틀 20개에 KG의 개체를 채움', '학습 80%, 검증 10%, 시험 10%', '시험에 학습과 같은 틀을 넣지 않음']),
                    ('gray', '채점', ['전문가 3명이 답이 맞는지 판정', '미리 만든 정답은 논문에 없음']),
                    ('pink', '나눠 본 결과', ['KG 94.2%, 문서 87.5%, LLM 단독 77.0%', '실제 질의 84.5%, 틀 질의 87.7%', '틀린 이유 다섯 가지'])])
figs['p3'] = paper([('yellow', '문항', ['교재와 전문가 출제 1,592문항', '나머지는 LLM이 출처 구절을 보고 생성', '문항마다 출처를 따라갈 수 있음']),
                    ('blue', '짜임', ['하위 분야 9개', '유형 3개(기초 개념, 공학 응용, 추론·계산)']),
                    ('green', '사람의 확인', ['출제자가 아닌 전문가 3명 이상이 검토', 'LLM 문항은 검토와 수정을 세 번 이상']),
                    ('gray', '규모', ['일부만 뽑아 평가하려면 분야와 유형별로 30% 이상'])])
figs['p4'] = paper([('yellow', '문항', ['LLM이 만든 138문항', '문제집에서 모은 232문항', '객관식과 서술형이 섞여 있음']),
                    ('green', '사람의 확인', ['전문가가 쉽거나 모호하거나 실무와 동떨어진 문항을 제외']),
                    ('gray', '채점', ['객관식은 선택지가 맞는지', '서술형은 LLM이 점수를 매김(0.5 이상 통과)', '10%는 사람도 채점, Kappa 약 0.8']),
                    ('pink', '틀린 답', ['38%는 저장소에 자료가 없음', '추론 오류나 지어낸 답은 적음'])])

# ---- 그림 6: 비교
ROWS = [('질문 만들기', ['틀 + 실제 질문 80개', '틀 300개 + 실제 질의 200개', '출제 + LLM 생성', 'LLM 생성 + 문제집']),
        ('정답 정하기', ['자료에서 계산, 두 번 확인', None, '객관식 정답', '표준 답']),
        ('사람이 본 것', ['정답 전부', '질의의 표현', '문항 전체(3명 이상)', '문항 거르기']),
        ('학습·시험 나누기', ['안 나눔(논문에 밝힘)', '틀 단위로 나눔', None, None]),
        ('채점', ['수치가 맞는지, 거절', '전문가 3명 판정', None, 'LLM 채점, 10%는 사람과 대조']),
        ('틀린 답', ['질문 해석 단계', '이유 다섯 가지', None, '38%는 자료 없음']),
        ('규모', ['500 + 80', '500', '4,000', '370'])]
g = '<div class="grid" style="grid-template-columns:150px repeat(4,1fr)"><div></div>' + ''.join('<div class="gh">%s</div>' % n for n in ['Kong 외', 'Han 외', 'Hu 외', 'Zhai 외'])
for lab, cells in ROWS:
    g += '<div class="gl">%s</div>' % E(lab) + ''.join('<div class="gc">%s</div>' % E(c) if c else '<div class="gc no">—</div>' for c in cells)
figs['f6'] = g + '</div>'

# ---- 그림 7: 분석 다섯 가지
figs['f7'] = '<div class="row" style="gap:8px">' + ''.join(BX(c, h, *ls) for c, h, ls in [
    ('blue', '① 답의 형태', ['수치는 계산해 둔 정답과 자동 비교', '글은 사람이나 LLM이 판정']),
    ('yellow', '② 질문', ['틀로 만든 질문과 실제 질문을 같이 씀', '실제 질의 84.5% < 틀 질의 87.7%']),
    ('green', '③ 사람', ['네 편 모두 한 번은 사람이 봄', '본 대상은 논문마다 다름']),
    ('gray', '④ 틀 나누기', ['같은 틀이 양쪽에 있으면', '이미 본 형태에 대한 점수']),
    ('pink', '⑤ 틀린 답', ['어느 단계에서 틀렸는지 나눠 봄', '주된 원인은 시스템마다 다름'])]) + '</div>'

# ---- 그림 8: 추론
R3 = [('답이 값, 목록, 글로 섞여 나온다', '① 답의 형태', '답의 형태마다 정답과 채점을 따로 정한다'),
      ('수치는 KG와 저장소에서 꺼내 답한다', '① 정답을 따로 계산', '정답은 시스템을 거치지 않고 자료에서 직접 조회한다'),
      ('질문 범주가 여섯 가지로 정해져 있다', '② 틀과 실제 질문', '범주마다 틀을 만들어 질문을 만든다'),
      ('자료에 없으면 없다고 답해야 한다', '① 답하면 안 되는 질문', '답하면 안 되는 질문을 한 묶음 넣는다'),
      ('글로 쓰는 답은 맞는 답이 여럿일 수 있다', '③ 사람의 확인', '전문가가 정답을 확정하고, LLM 채점은 사람과 맞춰 본다'),
      ('같은 세트를 sLLM 학습에도 쓴다', '④ 틀 나누기', '같은 틀의 질문은 학습용과 검증용 중 한쪽에만 넣는다'),
      ('답에 출처 번호를 붙인다', '⑤ 틀린 답', '정답이 적힌 자리를 같이 적어 두고 어디서 틀렸는지 가린다 (내가 덧붙인 것)')]
g = '<div class="row"><div class="hd" style="flex:1">우리 시스템</div><div style="flex:0 0 30px"></div><div class="hd" style="flex:0 0 190px">3장에서 가져온 점</div><div style="flex:0 0 30px"></div><div class="hd" style="flex:1.15">그래서</div></div>'
for a, b, c in R3:
    g += ('<div class="row" style="margin-bottom:6px"><div class="bx gray"><p>%s</p></div>%s<div class="bx blue" style="flex:0 0 190px"><p><b>%s</b></p></div>%s<div class="bx green" style="flex:1.15"><p>%s</p></div></div>' % (E(a), AR, E(b), AR, E(c)))
figs['f8'] = g

# ---- 그림 9: 한 건
figs['f9'] = ('<div class="row" style="align-items:center">'
    '<div class="col" style="flex:1"><div class="hd">질문</div><div class="q">2020년 8월 2일 18시 충주댐 수위는?</div>' + TAGS('질문 범주: 과거 상태', '답의 형태: 값', '용도: 검증용') + '</div>' + AR +
    '<div class="col" style="flex:0.8"><div class="hd">정답</div>' + BX('blue', '측정자료의 해당 시각 수위 값', '시스템이 내야 하는 답') + '</div>' + AR +
    '<div class="col" style="flex:1"><div class="hd">정답의 근거</div>' + BX('green', '충주댐 시간자료', '2020-08-02 18:00', '수위 항목') + '</div></div>')

# ---- 그림 10: 여섯 단계
ST = [('① 범위와 개수', '범주 × 답의 형태로 표를 만들고 칸마다 개수를 정함', '개수 표', ['Kong', 'Han', 'Hu']),
      ('② 질문 만들기', '틀에 댐과 시점을 채우고 LLM으로 표현을 바꿈', '질문', ['Kong', 'Han', 'Hu']),
      ('③ 정답과 근거', '값과 목록은 자료에서 조회, 글은 LLM이 초안', '질문, 정답, 근거 묶음', ['Kong', 'Zhai']),
      ('④ 전문가 검토', '질문 전부와 글로 쓴 정답을 확인', '확정된 세트', ['Hu', 'Zhai', 'Kong']),
      ('⑤ 나누기', '같은 틀의 질문은 한쪽에만', '학습 세트, 검증 세트', ['Han', 'Kong']),
      ('⑥ 채점과 원인', '답의 형태에 맞게 채점, 틀린 답은 단계별로 나눔', '정확도, 원인별 건수', ['Kong', 'Zhai', 'Han'])]
g = '<div class="row">'
for k, (h, d, o, refs) in enumerate(ST):
    g += '<div class="col" style="flex:1">' + BX('blue', h, d) + '<div class="dn">↓</div>' + '<div class="bx yellow" style="flex:0"><p><b>%s</b></p></div>' % E(o) + TAGS(*refs) + '</div>' + (AR.replace('30px', '18px') if k < 5 else '')
figs['f10'] = g.replace('flex:0 0 30px', 'flex:0 0 18px') + '</div>'

# ---- 그림 11: 답의 형태별
LN = [('값', '수위, 방류량, 날짜', '자료에서 조회', '정답과 값이 같은지 자동 비교', '질문'),
      ('목록', '승인 건, 운영 기록', '자료에서 조건에 맞는 건을 조회', '빠진 건과 틀린 건을 자동으로 셈', '질문'),
      ('글', '비교, 요약, 판단', 'LLM이 초안, 전문가가 확정', '사람이나 LLM이 정답과 비교해서 판정', '질문과 정답'),
      ('답하면 안 되는 질문', '자료에 없는 대상이나 항목', '"자료에 없음"으로 정함', '거절하거나 없다고 답했는지 확인', '질문')]
g = '<div class="row"><div class="hd" style="flex:0.9">답의 형태</div><div style="flex:0 0 30px"></div><div class="hd" style="flex:1">정답을 어디서</div><div style="flex:0 0 30px"></div><div class="hd" style="flex:1.1">어떻게 채점</div><div style="flex:0 0 30px"></div><div class="hd" style="flex:0.55">전문가가 보는 것</div></div>'
for a, a2, b, c, d in LN:
    g += ('<div class="row" style="margin-bottom:6px"><div class="bx yellow" style="flex:0.9"><h4>%s</h4><p>%s</p></div>%s<div class="bx blue"><p>%s</p></div>%s<div class="bx gray" style="flex:1.1"><p>%s</p></div>%s<div class="bx green" style="flex:0.55"><p>%s</p></div></div>' % (E(a), E(a2), AR, E(b), AR, E(c), AR, E(d)))
figs['f11'] = g

# ---- 그림 12: 원인 가리기
figs['f12'] = ('<div class="row" style="align-items:center">' + BX('yellow', '틀린 답', '정답의 근거와 시스템이 찾아온 근거를 비교') + AR +
    '<div class="col" style="flex:2;gap:8px"><div class="row">' + BX('gray', '근거가 다르다') + AR + BX('pink', '질문 해석이나 근거 조회의 문제') + '</div><div class="row">' + BX('gray', '근거는 같은데 답이 틀리다') + AR + BX('pink', '답을 쓰는 단계의 문제') + '</div></div></div>')

open(os.path.join(OUT, 'sysval.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body>%s</body></html>' % (CSS, ''.join('<div class="fig" id="%s">%s</div>' % kv for kv in figs.items())))
print(' '.join(figs))
