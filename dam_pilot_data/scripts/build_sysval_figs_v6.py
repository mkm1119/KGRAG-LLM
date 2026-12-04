#!/usr/bin/env python3
"""랩미팅 자료(12/04, 6판)의 그림: 유형별 대표 문헌의 시스템과 검증 절차(문헌 3편), 우리 시스템의 검증 절차.
사용: python3 build_sysval_figs_v6.py <출력 폴더>  →  <폴더>/sysval6.html (PNG는 shot_figs.js로 찍는다)"""
import os, sys, html
OUT = sys.argv[1]; E = html.escape
CSS = '''
body{margin:0;background:#fff;font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif;color:#222}
.fig{width:900px;padding:10px;box-sizing:border-box;background:#fff}
.lane{border:2px solid #9aa3b2;border-radius:10px;padding:8px 10px 10px;margin-bottom:6px}
.lt{font-size:15px;font-weight:bold;color:#1f3a5f;margin:0 0 6px 2px}
.row{display:flex;align-items:stretch}
.bx{border:1.8px solid #44546a;border-radius:7px;padding:6px 8px;background:#fff;box-sizing:border-box;flex:1;display:flex;flex-direction:column;justify-content:center}
.bx b{font-size:14px;color:#1f3a5f;display:block;margin-bottom:2px}
.bx span{font-size:12.5px;line-height:1.35;display:block}
.ar{flex:0 0 22px;display:flex;align-items:center;justify-content:center;font-size:18px;color:#44546a}
.s{background:#eef2f8}.l{background:#f3e9f5}.k{background:#fdf5e2}.v{background:#e9f3e6}.h{background:#f6e9ef}.w{background:#fff}
.mid{text-align:center;font-size:13px;color:#44546a;margin:2px 0 6px}
.sub{display:flex;gap:6px;margin-top:6px}
'''
def B(cls, t, *ls, fx=1):
    return '<div class="bx %s" style="flex:%s"><b>%s</b>%s</div>' % (cls, fx, E(t), ''.join('<span>%s</span>' % E(x) for x in ls))
AR = '<div class="ar">➜</div>'
def row(*bs): return '<div class="row">' + AR.join(bs) + '</div>'
def lane(t, *rows, cls=''): return '<div class="lane" style="%s"><div class="lt">%s</div>%s</div>' % (cls, E(t), ''.join(rows))
MID = lambda t: '<div class="mid">▼ %s</div>' % E(t)
figs = {}

figs['h1'] = (lane('시스템 (Kong 외, 2026): LLM은 해석과 문장 작성만 하고, 수치는 질의와 코드가 계산한다',
        row(B('w', '질문'), B('l', '의도 해석', 'LLM', '온톨로지에 있는 이름만 사용'), B('s', '질의 변환', '의도를 정해진 방식으로', 'SPARQL로 변환'), B('k', 'KG 조회', '센서 자료를 연결한', '가상 KG'),
            B('s', '계산', '거리, 기간, 규칙 판정을', '코드로 계산'), B('l', '답변 작성', 'LLM', '계산된 값을 문장으로'), B('w', '답', '수치')))
    + MID('시스템이 낸 답을 아래의 기준 답과 비교')
    + lane('검증: 기준 답을 미리 계산해 두고 자동으로 비교한다',
        row(B('k', '질문 만들기', '틀 52개에 자료의 개체를 채움', '500개(유형 5종, 각 100개)', '답하면 안 되는 질문 7개'),
            B('v', '기준 답 계산', '시스템과 별도의', 'SQL과 Python 코드'),
            B('v', '다시 확인', '두 번째 구현으로 계산', '489개가 같은 값', '11개는 사람이 판정'),
            B('h', '사람의 확인', '공저자와 현장 담당자가', '기준 답 전부를 확인'),
            B('s', '채점', '답의 수치가 기준 답과 같은가', '답하면 안 되는 질문을', '거절했는가'),
            B('w', '결과', '정확도 99.0%', '틀린 5건: 해석 4, 질의 실행 1'))))

figs['h2'] = (lane('시스템 (Zhai 외, 2026): 문헌을 검색해서 찾은 조각을 근거로 LLM이 답한다',
        row(B('w', '질문'), B('s', '질의 확장', '분야 동의어를 덧붙임'), B('k', '유사도 검색', '문헌 7,648건', '조각 351,554개'), B('s', '재순위화', '조각 10개를 남김'), B('l', '답변 작성', 'LLM', '찾은 조각을 근거로'), B('w', '답', '선택지 또는 글')))
    + MID('시스템이 낸 답을 아래의 표준 답과 비교')
    + lane('검증: 표준 답을 두고, 글로 쓴 답은 LLM이 채점한다',
        row(B('k', '문항 만들기', 'LLM이 만든 138문항', '문제집에서 모은 232문항', '모두 표준 답이 있음'),
            B('h', '사람의 확인', '전문가가 쉽거나 모호하거나', '실무와 동떨어진 문항을 제외'),
            B('s', '채점', '객관식: 선택지가 같은가', '서술형: LLM이 점수를 매김', '0.5 이상이면 통과'),
            B('h', '사람과 대조', '문항의 10%를 사람도 채점', 'Kappa 약 0.8'),
            B('w', '결과', '통과율 80.5%', '(LLM 단독 64.9%)', '오류의 38%는 자료 없음'))))

figs['h3'] = (lane('시스템 (Han 외, 2026): 질문의 의도에 따라 세 경로 가운데 하나로 답한다',
        row(B('w', '질문', fx=0.6), B('s', '개체명 인식', '질문에서 개체를 찾음'), B('s', '개체 연결', 'KG의 개체에 연결'), B('s', '의도 인식', '범주 6개 가운데 하나'),
            '<div style="flex:2.2;display:flex;flex-direction:column;gap:5px">' + B('k', 'KG 경로', 'Cypher 질의로 조회') + B('k', '문서 경로', '가까운 조각 3개를 LLM이 요약(유사도 0.65 이상)') + B('l', 'LLM 경로', 'LLM이 직접 답함') + '</div>',
            B('w', '답', '개체, 경로, 글', fx=0.8)))
    + MID('시스템이 낸 답을 전문가가 읽음')
    + lane('검증: 정답을 미리 두지 않고 전문가가 답을 판정한다',
        row(B('k', '질문 만들기', '500개', '실제 질의 200개', '틀에서 만든 300개'),
            B('h', '사람의 확인', '틀에서 만든 질의의 표현이', '자연스러운지 확인'),
            B('h', '채점', '분야 전문가 3명이', '답이 맞는지 판정'),
            B('w', '결과', '전체 86.4%', 'KG 94.2%, 문서 87.5%', 'LLM 단독 77.0%'),
            B('s', '구성요소별 확인', '개체명 인식 F1 91.5%', '개체 연결 85.6%', '의도 인식 F1 93.8%'))))

figs['h4'] = (lane('우리 시스템: 질문을 해석하고, KG와 저장소에서 근거를 찾아 출처와 함께 답한다',
        row(B('w', '질문', fx=0.6), B('l', '④ 질의 해석', 'sLLM', '의도, 대상, 기간'), B('k', '⑤ 근거 조회', 'KG, 측정자료 저장소,', '문서 저장소'), B('s', '⑥ 근거 정리', '출처 번호를 붙임'), B('l', '⑦ 응답', 'sLLM', '근거 안에서 답함'), B('w', '답과 근거', '값, 목록, 글', '출처 번호', fx=0.9)))
    + MID('시스템이 낸 답과 찾아온 근거를 아래의 정답, 정답의 근거와 비교')
    + lane('검증: 답의 형태에 따라 채점 방법을 나누고, 근거도 같이 맞춰 본다',
        row(B('k', '질문 만들기', '범주별 틀에 댐과 시점을 채움', '자료에 없는 것을 묻는 질문 포함'),
            B('v', '정답과 근거', '값, 목록: 자료에서 직접 조회', '글: LLM 초안, 전문가 확정', '정답이 적힌 자리를 같이 기록'),
            B('h', '사람의 확인', '질문 전부와', '글로 쓴 정답'),
            '<div style="flex:1.5;display:flex;flex-direction:column;gap:5px">' + B('s', '답의 채점', '값, 목록: 자동 비교', '글: LLM 채점, 일부는 사람과 대조') + B('s', '근거의 비교', '찾아온 근거가 정답의 근거와 같은가') + '</div>',
            B('w', '결과', '정확도', '어느 단계에서 틀렸는지'))))

open(os.path.join(OUT, 'sysval6.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body>%s</body></html>' % (CSS, ''.join('<div class="fig" id="%s">%s</div>' % kv for kv in figs.items())))
print(' '.join(figs))
