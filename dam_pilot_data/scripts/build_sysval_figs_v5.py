#!/usr/bin/env python3
"""랩미팅 자료(12/04, 5판)의 그림 4개: 검증 방법 세 유형의 원리(예시)와 우리 검증 방법의 채점 예시.
사용: python3 build_sysval_figs_v5.py <출력 폴더>  →  <폴더>/sysval5.html (PNG는 shot_figs.js로 찍는다)"""
import os, sys, html
OUT = sys.argv[1]; E = html.escape
CSS = '''
body{margin:0;background:#fff;font-family:'WenQuanYi Zen Hei','Noto Sans CJK KR',sans-serif;color:#222}
.fig{width:880px;padding:12px;box-sizing:border-box;background:#fff}
.row{display:flex;align-items:center}
.col{display:flex;flex-direction:column;gap:8px}
.bx{border:2px solid #44546a;border-radius:8px;padding:9px 12px;background:#fff;box-sizing:border-box}
.bx h4{margin:0 0 4px 0;font-size:16px;color:#1f3a5f}
.bx p{margin:2px 0;font-size:15px;line-height:1.4}
.q{background:#fdf5e2}.a{background:#e8eef7}.g{background:#e9f3e6}.n{background:#f1f2f4}.r{background:#f6e9ef}
.ar{flex:0 0 34px;text-align:center;font-size:24px;color:#44546a}
.lab{font-size:13px;color:#5a6577;margin:0 0 3px 2px}
.ok{font-size:22px;font-weight:bold;color:#2e7d32}.no{font-size:22px;font-weight:bold;color:#c62828}
.hd{font-size:16px;font-weight:bold;color:#1f3a5f;margin:0 0 8px 0}
.small{font-size:13px;color:#5a6577}
.case{border:1.5px dashed #9aa3b2;border-radius:8px;padding:8px 10px;margin-top:8px}
'''
BX = lambda cls, h, *ls, st='': '<div class="bx %s" style="%s">%s%s</div>' % (cls, st, ('<h4>%s</h4>' % E(h)) if h else '', ''.join('<p>%s</p>' % E(l) for l in ls))
AR = '<div class="ar">➜</div>'
figs = {}

# ---- 그림 1: 자동 비교형
figs['g1'] = ('<div class="hd">① 정답을 미리 정해 두고 자동으로 맞춰 본다</div>'
    '<div class="row">' + BX('q', '질문', '충주댐 홍수기 제한수위는 얼마야?', st='flex:1.1') + AR +
    '<div class="col" style="flex:1.2">' + BX('a', '정답 (자료에서 미리 조회)', '138.0 EL.m') + BX('n', '시스템이 낸 답', '138.0 EL.m') + '</div>' + AR +
    BX('g', '비교', '수치가 같은가', st='flex:0.8') + AR + '<div style="flex:0.5;text-align:center"><span class="ok">○ 정답</span></div></div>'
    '<div class="case"><div class="row">' + BX('q', '답하면 안 되는 질문', '자료에 없는 항목을 물음', st='flex:1.1') + AR +
    '<div class="col" style="flex:1.2">' + BX('a', '정답', '자료에 없음') + BX('n', '시스템이 낸 답', '없다고 답하거나 거절') + '</div>' + AR +
    BX('g', '비교', '거절했는가', st='flex:0.8') + AR + '<div style="flex:0.5;text-align:center"><span class="ok">○ 정답</span></div></div></div>')

# ---- 그림 2: LLM 채점형
figs['g2'] = ('<div class="hd">② 표준 답을 두고 LLM이 채점한 뒤, 일부를 사람과 맞춰 본다</div>'
    '<div class="row">' + BX('q', '질문', '글로 답해야 하는 질문', '(비교, 요약, 판단)', st='flex:1') + AR +
    '<div class="col" style="flex:1.15">' + BX('a', '표준 답 (전문가가 확정)', '글로 쓴 정답') + BX('n', '시스템이 낸 답', '글로 쓴 답') + '</div>' + AR +
    BX('g', 'LLM이 채점', '두 글을 비교해 점수를 매김', '기준 이상이면 통과', st='flex:1.05') + AR +
    BX('r', '사람과 대조', '문항의 10%는 사람도 채점', '둘이 얼마나 같은지 확인', st='flex:1.05') + '</div>')

# ---- 그림 3: 전문가 판정형
figs['g3'] = ('<div class="hd">③ 정답을 미리 두지 않고 전문가가 답을 읽고 판정한다</div>'
    '<div class="row">' + BX('q', '질문', '실제 질의와 틀에서 만든 질의', st='flex:1') + AR +
    BX('n', '시스템이 낸 답', '세 경로 가운데 하나로 답함', st='flex:1.05') + AR +
    '<div class="col" style="flex:1">' + BX('a', None, '전문가 1') + BX('a', None, '전문가 2') + BX('a', None, '전문가 3') + '</div>' + AR +
    BX('g', '판정', '답이 맞는지 틀린지', st='flex:0.9') + '</div>')

# ---- 그림 4: 우리 방법의 채점 예시
def case(name, ans, ev, r1, r2, verdict, cls, mark):
    return ('<div class="case"><div class="row"><div style="flex:0 0 78px;font-weight:bold;color:#1f3a5f;font-size:15px">%s</div>' % E(name) +
            BX('n', '시스템이 낸 답', ans, st='flex:1') + '<div style="flex:0 0 12px"></div>' + BX('n', '시스템이 찾아온 근거', ev, st='flex:1.2') + AR +
            BX('a', None, '답: ' + r1, '근거: ' + r2, st='flex:0.9') + AR +
            '<div class="bx %s" style="flex:1.2"><p><span class="%s">%s</span> %s</p></div></div></div>' % (cls, 'ok' if mark == '○' else 'no', mark, E(verdict)))


figs['g4'] = ('<div class="hd">우리 검증: 답과 근거를 둘 다 맞춰 본다 (예)</div>'
    '<div class="row">' + BX('q', '질문', '충주댐 홍수기 제한수위는 얼마야?', st='flex:1.1') + '<div style="flex:0 0 14px"></div>' +
    BX('a', '정답', '138.0 EL.m', st='flex:0.7') + '<div style="flex:0 0 14px"></div>' + BX('a', '정답의 근거', '운영 규정의 별표, 충주댐 홍수기 제한수위 항목', st='flex:1.5') + '</div>' +
    case('경우 1', '138.0 EL.m', '운영 규정의 별표', '같다', '같다', '정답', 'g', '○') +
    case('경우 2', '다른 값', '다른 자료나 다른 댐의 항목', '다르다', '다르다', '질문 해석이나 근거 조회에서 틀림', 'r', '✕') +
    case('경우 3', '다른 값', '운영 규정의 별표', '다르다', '같다', '답을 쓰는 단계에서 틀림', 'r', '✕'))

open(os.path.join(OUT, 'sysval5.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body>%s</body></html>' % (CSS, ''.join('<div class="fig" id="%s">%s</div>' % kv for kv in figs.items())))
print(' '.join(figs))
