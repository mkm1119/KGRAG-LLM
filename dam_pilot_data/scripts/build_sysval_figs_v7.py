#!/usr/bin/env python3
"""랩미팅 자료(12/04, 7판)의 그림: 문헌 3편과 본 연구에 대해, 시스템(파이프라인)과 그 안에서 검증이 이루어지는 방식을 그린다.
검증 부분은 흐름도가 아니라 검증 세트의 구성, 기준 답을 만드는 방법, 채점 규칙, 결과, 오류 분류를 칸으로 나누어 채운다.
사용: python3 build_sysval_figs_v7.py <출력 폴더>  →  <폴더>/sysval7.html (PNG는 shot_figs.js로 찍는다)"""
import os, sys, html
OUT = sys.argv[1]; E = html.escape
CSS = '''
body{margin:0;background:#fff;font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif;color:#222}
.fig{width:900px;padding:10px;box-sizing:border-box;background:#fff}
.lane{border:2px solid #9aa3b2;border-radius:10px;padding:8px 10px 10px;margin-bottom:8px}
.lt{font-size:15px;font-weight:bold;color:#1f3a5f;margin:0 0 6px 2px}
.row{display:flex;align-items:stretch}
.bx{border:1.8px solid #44546a;border-radius:7px;padding:6px 8px;background:#fff;box-sizing:border-box;flex:1}
.bx b{font-size:13.5px;color:#1f3a5f;display:block;margin-bottom:2px}
.bx span{font-size:12px;line-height:1.35;display:block}
.bx i{font-style:normal;font-size:11.5px;color:#7a4b00;display:block;margin-top:3px;border-top:1px dashed #c9b27a;padding-top:3px}
.ar{flex:0 0 18px;display:flex;align-items:center;justify-content:center;font-size:16px;color:#44546a}
.s{background:#eef2f8}.l{background:#f3e9f5}.k{background:#fdf5e2}.w{background:#fff}
.grid{display:grid;gap:8px}
.pn{border:1.8px solid #44546a;border-radius:8px;padding:7px 9px;background:#fff}
.pn h5{margin:0 0 5px 0;font-size:14px;color:#1f3a5f}
.pn p{margin:2px 0;font-size:12.3px;line-height:1.4}
.pn .chk{color:#2e7d32;font-weight:bold}
.v{background:#e9f3e6}.h{background:#f6e9ef}.n{background:#f4f5f7}
.bar{display:flex;align-items:center;font-size:12px;margin:2px 0}
.bar .nm{flex:0 0 108px}.bar .tr{flex:1;background:#e3e6eb;height:11px;border-radius:3px;overflow:hidden}.bar .fl{height:11px;background:#44546a}.bar .fg{height:11px;background:#2e7d32}
.bar .vl{flex:0 0 44px;text-align:right}
.tag{display:inline-block;font-size:11.5px;border:1px solid #8a94a6;border-radius:8px;padding:0 6px;margin:1px 2px 0 0;background:#fff;color:#44546a}
.note{font-size:12px;color:#44546a;text-align:center;margin:0 0 6px}
'''
def B(cls, t, ls, ex=None, fx=1):
    return '<div class="bx %s" style="flex:%s"><b>%s</b>%s%s</div>' % (cls, fx, E(t), ''.join('<span>%s</span>' % E(x) for x in ls), ('<i>%s</i>' % E(ex)) if ex else '')
AR = '<div class="ar">➜</div>'
row = lambda *bs: '<div class="row">' + AR.join(bs) + '</div>'
lane = lambda t, body: '<div class="lane"><div class="lt">%s</div>%s</div>' % (E(t), body)
def PN(cls, t, ls, extra=''):
    return '<div class="pn %s"><h5>%s</h5>%s%s</div>' % (cls, E(t), ''.join('<p>%s</p>' % x for x in ls), extra)
def BAR(items, vmax=100, hi=()):
    return ''.join('<div class="bar"><div class="nm">%s</div><div class="tr"><div class="%s" style="width:%.1f%%"></div></div><div class="vl">%s</div></div>' % (E(n), 'fg' if k in hi else 'fl', v * 100.0 / vmax, E(s)) for k, (n, v, s) in enumerate(items))
grid = lambda cols, *ps: '<div class="grid" style="grid-template-columns:%s">%s</div>' % (cols, ''.join(ps))
NOTE = lambda t: '<div class="note">%s</div>' % E(t)
figs = {}

# ================================================================== Kong 외(2026)
figs['k1'] = (lane('시스템 (Kong 외, 2026)  ·  아래 줄은 "지난 한 시간 동안 온도가 너무 빨리 변했는가"라는 질문이 처리되는 예',
    row(B('w', '질문', ['보존 담당자의 질문'], '온도가 너무 빨리 변했는가', 0.9),
        B('l', '① 의도 해석 (LLM)', ['질문을 정해진 형식의 의도로 바꿈', 'KG에 있는 이름만 쓸 수 있음'], '대상: 온도, 구간: 지난 1시간, 이상 확인'),
        B('s', '② 질의 변환과 조회', ['의도를 정해진 방식으로 SPARQL로 변환', '센서 자료를 연결한 가상 KG를 조회'], '해당 현장의 규칙과 구간 안의 측정값'),
        B('s', '③ 계산 (코드)', ['거리, 기간, 규칙 판정을 계산', '센서마다 따로 평가'], '센서별 변화 폭을 기준값과 비교'),
        B('l', '④ 답변 작성 (LLM)', ['계산된 값을 문장으로 옮김', '답의 수치가 계산 결과에 있는지 확인'], '예, 아니오, 판단할 수 없음으로 시작', 1.05)))
  + NOTE('▼ 검증은 시스템이 낸 최종 답의 수치와 판정을, 미리 계산해 둔 기준 답과 비교한다')
  + lane('검증: 자동 비교',
    grid('1fr 1fr 1fr',
        PN('k', '검증 세트의 구성', ['질문 틀 52개에 자료의 개체를 채워 <b>500개</b>', '유형 5종(기본, 공간, 시간, 이상 관련, 후속), 각 100개', '답하면 안 되는 질문 7개(측정하지 않는 항목, KG에 없는 정보, 자료 기간 밖)', '이상 관련 100개: 기준값을 묻는 30개, 판정을 묻는 70개(예 23, 아니오 25, 판단할 수 없음 22)']),
        PN('v', '기준 답을 만드는 방법', ['시스템과 <b>별도의 SQL과 Python 코드</b>로 자료에서 계산', '두 번째 독립된 SQL 구현으로 다시 계산 → 계산할 수 있는 489개가 모두 일치', '나머지 11개는 사람이 판정', '공저자와 현장 담당자가 기준 답 전부를 확인', '계산 규칙(시각의 기준, 구간의 끝, 거리 계산)을 미리 정함']),
        PN('s', '채점 규칙', ['<span class="chk">○</span> 요청된 수치가 기준 답과 같다', '<span class="chk">○</span> 이상 질문은 판정(예, 아니오, 판단할 수 없음)이 같다', '<span class="chk">○</span> 답하면 안 되는 질문은 거절하였다', '판정 문구는 LLM이 답에서 추출', '일치 판정의 허용 오차, 단위, 시각, 목록의 규칙을 공개']))
    + '<div style="height:8px"></div>'
    + grid('1.25fr 1fr',
        PN('n', '결과: 정확도(%)', [], BAR([('문서 검색', 37.6, '37.6'), ('표에 코드 생성', 48.2, '48.2'), ('LLM이 질의 작성', 80.8, '80.8'), ('이 시스템', 99.0, '99.0'), ('③ 계산을 뺌', 86.8, '86.8'), ('오류 교정을 뺌', 97.6, '97.6')], hi=(3,)) + '<p>유형별(이 시스템): 기본 99, 공간 100, 시간 98, 이상 99, 후속 99</p>'),
        PN('h', '틀린 답의 분류와 발생 단계', ['틀린 답을 여섯 범주 중 하나에 넣음: 답 없음, 크기 초과로 거절, 잘못된 거절, 거절 누락, 판정 오류, 값 오류', '이 시스템의 틀린 5건: <b>① 의도 해석 4건</b>, <b>② 질의 실행 1건</b>, ③ 계산 0건', '질문 틀을 학습용과 시험용으로 나누지 않아, 같은 형태의 질문에 대한 정확도임을 밝힘', '실제 사용자 질문 80개는 따로 평가: 78.8%']))))

# ================================================================== Zhai 외(2026)
figs['k2'] = (lane('시스템 (Zhai 외, 2026)  ·  하수 처리 분야의 문헌을 검색하여 답함',
    row(B('w', '질문', ['선택형 또는 서술형'], None, 0.8),
        B('s', '① 질의 확장', ['분야의 동의어를 덧붙임']),
        B('k', '② 유사도 검색', ['문헌 7,648건을 조각 351,554개로 나누어 저장', '질문과 가까운 조각을 찾음']),
        B('s', '③ 재순위화', ['찾은 조각의 순위를 다시 매김', '조각 10개를 남김']),
        B('l', '④ 답변 작성 (LLM)', ['남긴 조각을 근거로 답함'], None, 1.0),
        B('w', '답', ['선택지 또는 글'], None, 0.7)))
  + NOTE('▼ 검증은 최종 답을 표준 답과 비교하고, 이와 별도로 ②③에서 찾은 조각의 품질을 평가한다')
  + lane('검증: 객관식은 자동 비교, 서술형은 LLM 채점',
    grid('1fr 1fr 1fr',
        PN('k', '검증 세트의 구성', ['표준 답이 있는 <b>370문항</b>', '문헌에서 만든 138문항(객관식 90, 서술형 48): LLM이 생성', '공학 실무 232문항(객관식 114, 서술형 118): 기존 문제집에서 수집', '전문가가 너무 쉽거나 모호하거나 실무를 대표하지 않는 문항을 제외']),
        PN('s', '채점 규칙', ['<span class="chk">○</span> 객관식: 고른 선택지가 표준 답과 같다', '<span class="chk">○</span> 서술형: LLM이 표준 답과 비교하여 매긴 점수가 <b>0.5 이상</b>', '통과한 문항의 비율(통과율)을 계산', '② ③ 검색 단계: 찾은 조각의 품질을 네 가지 지표로 따로 평가']),
        PN('v', 'LLM 채점을 믿을 수 있는지 확인', ['문항의 <b>10%</b>를 무작위로 뽑음', 'LLM과 사람 전문가가 같은 문항을 채점', '두 채점의 일치도(Cohen의 Kappa) <b>약 0.8</b>']))
    + '<div style="height:8px"></div>'
    + grid('1.25fr 1fr',
        PN('n', '결과: 답의 정확성 통과율(%)', [], BAR([('소형 모델 단독', 38.79, '38.8'), ('소형 모델 + 검색', 64.12, '64.1'), ('GPT-4.1 단독', 64.91, '64.9'), ('GPT-4.1 + 검색', 80.51, '80.5')], hi=(1, 3)) + '<p>소형 모델은 Llama-3.1-8B</p>'),
        PN('h', '틀린 답의 분석', ['오류의 38%는 저장소에 답이 든 자료가 없는 경우', '추론을 잘못하거나 지어낸 답은 적은 비율', '→ 주된 원인이 ② 검색 대상(저장소)에 있음']))))

# ================================================================== Han 외(2026)
figs['k3'] = (lane('시스템 (Han 외, 2026)  ·  질문의 의도에 따라 세 경로 가운데 하나로 답함',
    row(B('w', '질문', ['수리 분야의 질문'], None, 0.7),
        B('s', '① 개체명 인식', ['질문에서 개체를 찾음', '미세조정한 전용 모델']),
        B('s', '② 개체 연결', ['KG의 개체 가운데 알맞은 것에 연결', '유사도와 연결 수로 순위를 매김']),
        B('s', '③ 의도 인식', ['범주 6개 가운데 하나로 분류']),
        '<div style="flex:2.1;display:flex;flex-direction:column;gap:4px">' + B('k', '④ KG 경로', ['Cypher 질의로 개체나 경로를 조회']) + B('k', '④ 문서 경로', ['가까운 조각 3개를 LLM이 요약(유사도 0.65 이상)']) + B('l', '④ LLM 경로', ['LLM이 직접 답함. 운영·안전 질문은 근거가 없으면 답하지 않음']) + '</div>',
        B('w', '답', ['개체, 경로, 글'], None, 0.7)))
  + NOTE('▼ 검증은 최종 답을 전문가가 판정하고, 이와 별도로 ①②③을 구성요소별 시험 자료로 평가한다')
  + lane('검증: 전문가 판정',
    grid('1fr 1fr 1fr',
        PN('k', '검증 세트의 구성', ['질문 <b>500개</b>, 의도 범주 6개', 'KG 경로 150, 문서 경로 150, LLM 경로 150, 혼합·모호 50', '실제 질의 200개(전문가 면담, 시스템 로그)', '틀에서 만든 300개(표현이 자연스러운지 사람이 확인)']),
        PN('h', '채점 방법', ['<b>분야 전문가 3명</b>이 최종 답이 옳은지 판정', '정답을 미리 구성하였는지는 논문에 제시되어 있지 않음', '옳다고 판정된 답의 비율을 정확도로 계산']),
        PN('s', '구성요소별 평가 (시험 자료)', ['① 개체명 인식: F1 91.5%', '② 개체 연결: 1순위 정확도 85.6%(주석 2,000건)', '③ 의도 인식: F1 93.8%', '학습 자료는 틀 20개에 KG의 개체를 채워 구성', '시험 묶음에 학습 묶음과 같은 틀을 넣지 않음']))
    + '<div style="height:8px"></div>'
    + grid('1.25fr 1fr',
        PN('n', '결과: 정확도(%)', [], BAR([('KG 경로', 94.2, '94.2'), ('문서 경로', 87.5, '87.5'), ('LLM 경로', 77.0, '77.0'), ('전체', 86.4, '86.4'), ('실제 질의', 84.5, '84.5'), ('틀에서 만든 질의', 87.7, '87.7'), ('KG만 사용', 48.4, '48.4'), ('LLM만 사용', 73.5, '73.5')], hi=(3,))),
        PN('h', '실패 유형과 발생 단계', ['① 개체명 인식 오류: 표기가 다른 이름을 놓침', '② 개체 연결 모호: 같은 이름의 다른 개체', '③ 의도 오분류: 다른 경로로 감', '④ 문서 경로의 검색 누락', '④ LLM 경로의 환각', '유형별 건수는 제시되어 있지 않음']))))

# ================================================================== 본 연구
figs['k4'] = (lane('본 연구의 시스템  ·  아래 줄은 "충주댐 홍수기 제한수위는 얼마야?"라는 질문이 처리되는 예',
    row(B('w', '질문', ['운영자의 질문'], '충주댐 홍수기 제한수위는 얼마야?', 0.9),
        B('l', '④ 질의 해석 (sLLM)', ['질문을 의도, 대상, 기간으로 해석'], '의도: 운영기준, 대상: 충주댐'),
        B('k', '⑤ 근거 조회 (규칙)', ['의도별 질의 규칙으로 KG를 조회', '식별 키로 저장소를 조회'], '충주댐의 운영기준 개체와 근거 위치'),
        B('s', '⑥ 근거 정리 (규칙)', ['근거를 모아 출처 번호를 붙임'], '[1] 운영 규정의 별표'),
        B('l', '⑦ 응답 (sLLM)', ['근거 안에서 답하고 출처 번호를 표기'], '138.0 EL.m [1]', 1.0)))
  + NOTE('▼ 검증은 ⑦의 답을 정답과, ⑤가 찾은 근거를 정답의 근거와 비교한다')
  + lane('검증: 값과 목록은 자동 비교, 글은 LLM 채점, 근거는 위치를 비교',
    grid('1fr 1fr 1fr',
        PN('k', '검증 세트의 구성', ['한 건은 <b>질문, 정답, 정답의 근거</b>', '질문 범주 6개(현재 상태, 과거 상태, 운영행위, 방류 승인, 운영기준, 근거)와 두 범주를 잇는 질문', '답의 형태 3개(값, 목록, 글)', '자료에 없는 것을 묻는 질문 포함(정답: 자료에 없음)', '같은 틀의 질문은 학습용과 검증용 중 한쪽에만']),
        PN('v', '정답과 근거를 만드는 방법', ['값, 목록: 시스템을 거치지 않고 <b>자료에서 직접 조회</b>', '글: LLM이 초안을 쓰고 전문가가 확정', '정답마다 근거(자료 이름, 대상, 시점, 항목)를 기록', '전문가가 질문 전체와 글로 쓴 정답을 검토']),
        PN('s', '채점 규칙', ['<span class="chk">○</span> 값: ⑦의 값이 정답과 같다', '<span class="chk">○</span> 목록: 빠진 건과 틀린 건이 없다', '<span class="chk">○</span> 글: LLM이 정답과 비교하여 판정, 일부는 사람과 대조', '<span class="chk">○</span> 자료에 없는 질문: 없다고 답하였다', '<span class="chk">○</span> 근거: ⑤가 찾은 근거가 정답의 근거와 같다']))
    + '<div style="height:8px"></div>'
    + grid('1fr 1fr',
        PN('n', '산출하는 값', ['정확도: 전체, 질문 범주별, 답의 형태별', '근거 일치율', '오류의 단계별 건수']),
        PN('h', '틀린 답의 분류와 발생 단계', ['근거가 정답의 근거와 다르다 → <b>④ 질의 해석 또는 ⑤ 근거 조회</b>의 오류', '근거는 같으나 답이 다르다 → <b>⑦ 응답</b>의 오류', '자료에 없는 질문에 답하였다 → ④ 질의 해석의 범위 확인 오류']))))

open(os.path.join(OUT, 'sysval7.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body>%s</body></html>' % (CSS, ''.join('<div class="fig" id="%s">%s</div>' % kv for kv in figs.items())))
print(' '.join(figs))
