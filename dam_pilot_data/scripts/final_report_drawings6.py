# -*- coding: utf-8 -*-
"""최종보고서 6장 그림 4개의 도형 목록(한글 도형으로 넣는다). 원본 그림의 글은 그대로 옮긴다.
도형: ('box', x, y, w, h, [줄...], 채움색) / ('text', x, y, w, h, [줄...]) / ('ltext', ...)(왼쪽 정렬, 위 맞춤)
      ('arrow', x1, y1, x2, y2[, 'DASH']) / ('line', x1, y1, x2, y2[, 'DASH'][, 색]). 단위는 hwpunit."""
from final_report_drawings import B, G, Y, P, PANEL, W0, FULL, arch, _w
D = 'DASH'


def target():                                        # 그림 6.1
    C = 25000; sh = []
    sh += [('box', 14000, 0, 22000, 4600, ['운영자 인터페이스', '질문·조건 입력 / 근거·결과 확인'], B), ('arrow', C, 4600, C, 6300)]
    sh += [('box', 6250, 6300, 37500, 10000, [], PANEL), ('text', 6250, 6400, 37500, 2300, ['KG 기반 Context Engineering'])]
    sh += [('box', 8000, 9100, 15500, 6200, ['도메인 특화 LLM', '질문 해석·필요 정보 식별', '실행계획 후보 구성'], B),
           ('box', 26500, 9100, 15500, 6200, ['댐 운영 KG', '변수·요구정보·Action', '입력 의존관계·근거 연결'], G),
           ('arrow', 23500, 11200, 26500, 11200), ('arrow', 26500, 13200, 23500, 13200, D)]
    sh += [('arrow', C, 16300, C, 18100)]
    sh += [('box', 9750, 18100, 30500, 6200, ['Agent Harness', '자료·입력·권한·조건 검증 → 승인된 Action 실행', '출력 검증·호출한도·실행 기록'], B),
           ('arrow', 40250, 21200, 42000, 21200), ('box', 42000, 18900, 6400, 4600, ['확인 요청', '또는 보류'], Y)]
    sh += [('line', 9750, 21200, 2000, 21200, D), ('line', 2000, 21200, 2000, 2300, D), ('arrow', 2000, 2300, 14000, 2300, D),
           ('text', 2300, 2500, 11000, 3800, ['검증된 결과', '근거·실행 기록'])]
    cs = [9500, C, 40500]; bw = 13800
    sh += [('line', C, 24300, C, 25800), ('line', cs[0], 25800, cs[2], 25800)]
    for c, a, b in zip(cs, [['검색·조회', '검색 Agent / 조회 Tool'], ['계산·비교', '계산 Tool / 비교 Agent'], ['모의실행', 'WIOS Adapter']],
                       ['문서·관측·예측자료', '계산 함수·운영기준', 'WIOS 모형·시나리오']):
        sh += [('arrow', c, 25800, c, 27300), ('box', c - bw // 2, 27300, bw, 4600, a, G), ('arrow', c, 31900, c, 33700), ('box', c - bw // 2, 33700, bw, 3400, [b], W0)]
    sh += [('text', 0, 37500, FULL, 2300, ['각 실행 결과는 Harness 검증을 거쳐 운영자에게 제공'])]
    return sh, FULL, 39900


def action():                                        # 그림 6.2
    sh = [('text', 0, 0, FULL, 2300, ['KG에 정의하는 의미 관계와 실행 계약'])]
    bw, y = 13400, 3000; X = [0, 17500, 35000]
    sh += [('box', X[0], y, bw, 6200, ['변수·요구정보', 'Variable / Information', '예: 시나리오별 수위 전망'], B),
           ('box', X[1], y, bw, 6200, ['Action Class', '정보를 산출하는 행위', '조회·계산·모형실행'], G),
           ('box', X[2], y, bw, 6200, ['Agent / Tool', '승인된 실행 구현', '함수·API·모형 Adapter'], B),
           ('arrow', X[0] + bw, y + 4300, X[1], y + 4300), ('text', X[0] + bw, y, 4100, 3900, ['산출', '행위']),
           ('arrow', X[1] + bw, y + 4300, X[2], y + 4300), ('text', X[1] + bw, y, 4100, 3900, ['구현', '연결'])]
    sh += [('arrow', 24200, 9200, 24200, 11000),
           ('box', 12600, 11000, 23200, 7600, ['Action 실행 명세', '필수 입력·선행 Action·자료 가용성', '권한·승인 조건·출력 스키마', '검증 규칙·실패 처리·버전'], W0),
           ('text', 0, 18800, FULL, 2300, ['Harness가 실행 명세와 현재 상태를 대조하여 실행 승인'])]
    py = 21500
    sh += [('box', 0, py, FULL, 20100, [], PANEL), ('text', 0, py + 150, FULL, 2300, ['복합 실행 경로 예시   선행 출력 → 후속 입력'])]
    sh += [('box', 1500, py + 3500, 11500, 4600, ['관측자료 조회', '수위·유입량·기준시각'], B), ('box', 1500, py + 9500, 11500, 4600, ['예측·기준 확보', '예측자료·운영조건'], B),
           ('box', 17000, py + 5700, 14000, 6200, ['Agent Harness', '입력·시점·권한 검증', '선행 Action 완료 확인'], G),
           ('line', 13000, py + 5800, 15000, py + 5800), ('line', 15000, py + 5800, 15000, py + 7700), ('arrow', 15000, py + 7700, 17000, py + 7700),
           ('line', 13000, py + 11800, 15000, py + 11800), ('line', 15000, py + 11800, 15000, py + 9900), ('arrow', 15000, py + 9900, 17000, py + 9900),
           ('arrow', 31000, py + 8800, 35400, py + 8800), ('text', 31000, py + 6500, 4400, 2300, ['통과']),
           ('box', 35400, py + 6500, 11500, 4600, ['WIOS 모의실행', '승인된 Adapter 호출'], B), ('arrow', 41150, py + 11100, 41150, py + 14500),
           ('box', 35400, py + 14500, 11500, 4600, ['결과 검증·대안 비교', '요구정보·근거 제공'], G),
           ('arrow', 24000, py + 11900, 24000, py + 14500), ('box', 18000, py + 14500, 12000, 4600, ['조건 미충족', '추가 확인·보류'], Y),
           ('text', 1500, py + 15200, 14500, 3900, ['각 Action의 입력·출력과', '실행 이력을 함께 기록'])]
    return sh, FULL, py + 20100


def roadmap():                                       # 그림 6.3
    cw = FULL // 7; GR = '#BFBFBF'; top, bot = 6200, 18300
    sh = [('ltext', 0, 0, FULL, 2300, ['단계별 연구개발 로드맵']), ('ltext', 0, 2100, FULL, 2300, ['1~7년차 · 7개년 · 3단계'])]
    sh += [('text', k * cw, 4000, cw, 2200, ['%d년차' % (k + 1)]) for k in range(7)]
    sh += [('line', min(k * cw, FULL - 1), top, min(k * cw, FULL - 1), bot, 'SOLID', GR) for k in range(8)]
    sh += [('box', 200, 6800, 3 * cw - 400, 3400, ['1단계 · 3년'], B), ('box', 3 * cw + 200, 10600, 2 * cw - 400, 3400, ['2단계 · 2년'], G),
           ('box', 5 * cw + 200, 14400, 2 * cw - 400, 3400, ['3단계 · 2년'], P),
           ('line', 3 * cw - 1200, 10200, 3 * cw - 1200, 12300), ('arrow', 3 * cw - 1200, 12300, 3 * cw + 200, 12300),
           ('line', 5 * cw - 1200, 14000, 5 * cw - 1200, 16100, D), ('arrow', 5 * cw - 1200, 16100, 5 * cw + 200, 16100, D),
           ('text', 3 * cw + 200, 14300, 2 * cw - 1800, 2300, ['평가 후 조건부 진입'])]
    cols = [['● 1단계 · 기반기술 확보', '1~3년차 · 3년', 'RAG·도메인 특화 LLM 기반', '통합시스템', '', '• 1~2년차', '  시스템 개발·구축', '• 3년차', '  현장 검증·고도화',
             '• 3년차 · 차기 단계 준비', '  Agentic AI 확장', '  Framework와', '  Feasibility·PoC'],
            ['● 2단계 · 시스템 지능화', '4~5년차 · 2년', 'Harness Engineering 기반', '제한적 Agentic AI', '', '• KG Action 메타모델', '  변수·요구정보 → Action →', '  Agent/Tool',
             '• 복합 실행경로·권한·검증', '• WIOS 연계 및 단계적', '  Context Engineering'],
            ['● 3단계 · 재귀 학습형 AI', '6~7년차 · 2년 · 조건부', '검증된 운영기록을 활용한', '안전한 자기개선', '', '• 1~5년차 성과와 당시 기술', '  성숙도·실현가능성 평가 후 추진',
             '• 오프라인 학습 → 검증 →', '  승인 → 배포']]
    y = bot + 900; h = 13 * 1600 + 566
    sh += [('ltext', k * 16130, y, 16100, h, c) for k, c in enumerate(cols)]
    return sh, FULL, y + h


def roadmap_bars():                                  # 발표자료용: 연차 칸 아래에 단계 막대를 둔다
    WW = 76000; cw = WW // 7
    sh = [('box', k * cw, 0, cw, 2300, ['%d년차' % (k + 1)], PANEL) for k in range(7)]
    sh += [('box', 0, 3000, 3 * cw - 1500, 2700, ['1단계 · 3년'], B), ('arrow', 3 * cw - 1500, 4350, 3 * cw, 4350),
           ('box', 3 * cw, 3000, 2 * cw - 1500, 2700, ['2단계 · 2년'], G), ('arrow', 5 * cw - 1500, 4350, 5 * cw, 4350, D),
           ('box', 5 * cw, 3000, 2 * cw, 2700, ['3단계 · 2년'], P), ('text', 5 * cw - 7300, 5700, 13000, 2200, ['평가 후 조건부 진입'])]
    return sh, WW, 7900


def target_wide():                                   # 발표자료용 그림 6.1(가로 배치). 글은 그림 6.1과 같다
    m = 12500; sh = []
    sh += [('box', 0, m - 3500, 11500, 7000, ['운영자 인터페이스', '질문·조건 입력 /', '근거·결과 확인'], B), ('arrow', 11500, m, 13200, m)]
    sh += [('box', 13200, 3500, 18800, 18000, [], PANEL), ('text', 13200, 3600, 18800, 2300, ['KG 기반 Context Engineering']),
           ('box', 14450, 6200, 16300, 6200, ['도메인 특화 LLM', '질문 해석·필요 정보 식별', '실행계획 후보 구성'], B),
           ('box', 14450, 14600, 16300, 6200, ['댐 운영 KG', '변수·요구정보·Action', '입력 의존관계·근거 연결'], G),
           ('arrow', 20000, 12400, 20000, 14600), ('arrow', 25200, 14600, 25200, 12400, D), ('arrow', 32000, m, 33700, m)]
    sh += [('box', 33700, m - 3900, 16500, 7800, ['Agent Harness', '자료·입력·권한·조건 검증', '→ 승인된 Action 실행', '출력 검증·호출한도·실행 기록'], B),
           ('arrow', 41950, m + 3900, 41950, 19000), ('box', 38700, 19000, 6500, 4600, ['확인 요청', '또는 보류'], Y)]
    sh += [('line', 41950, m - 3900, 41950, 1200, D), ('line', 41950, 1200, 5750, 1200, D), ('arrow', 5750, 1200, 5750, m - 3500, D),
           ('text', 6300, 1500, 6800, 5400, ['검증된 결과', '근거·실행', '기록'])]
    sh += [('line', 50200, m, 51500, m), ('line', 51500, 5800, 51500, 19200)]
    for ym, a, b in zip([5800, m, 19200], [['검색·조회', '검색 Agent / 조회 Tool'], ['계산·비교', '계산 Tool / 비교 Agent'], ['모의실행', 'WIOS Adapter']],
                        ['문서·관측·예측자료', '계산 함수·운영기준', 'WIOS 모형·시나리오']):
        sh += [('arrow', 51500, ym, 52800, ym), ('box', 52800, ym - 2300, 12000, 4600, a, G), ('arrow', 64800, ym, 66000, ym), ('box', 66000, ym - 1700, 10000, 3400, [b], W0)]
    sh += [('text', 0, 24500, 76000, 2300, ['각 실행 결과는 Harness 검증을 거쳐 운영자에게 제공'])]
    return sh, 76000, 26800


def action_wide():                                   # 발표자료용 그림 6.2(가로 배치). 글은 그림 6.2와 같다
    sh = [('text', 0, 0, 33100, 2300, ['KG에 정의하는 의미 관계와 실행 계약'])]
    sh += [('box', 0, 3000, 13400, 6200, ['변수·요구정보', 'Variable / Information', '예: 시나리오별 수위 전망'], B), ('arrow', 6700, 9200, 6700, 11200), ('text', 7000, 9100, 6000, 2200, ['산출 행위']),
           ('box', 0, 11200, 13400, 6200, ['Action Class', '정보를 산출하는 행위', '조회·계산·모형실행'], G), ('arrow', 6700, 17400, 6700, 19400), ('text', 7000, 17300, 6000, 2200, ['구현 연결']),
           ('box', 0, 19400, 13400, 6200, ['Agent / Tool', '승인된 실행 구현', '함수·API·모형 Adapter'], B),
           ('arrow', 13400, 14300, 15600, 14300),
           ('box', 15600, 10400, 17500, 7800, ['Action 실행 명세', '필수 입력·선행 Action·자료 가용성', '권한·승인 조건·출력 스키마', '검증 규칙·실패 처리·버전'], W0),
           ('text', 15600, 18500, 17500, 3900, ['Harness가 실행 명세와 현재 상태를', '대조하여 실행 승인'])]
    px = 35000
    sh += [('box', px, 0, 40800, 25600, [], PANEL), ('text', px, 150, 40800, 2300, ['복합 실행 경로 예시   선행 출력 → 후속 입력'])]
    sh += [('box', px + 600, 4000, 10800, 4600, ['관측자료 조회', '수위·유입량·기준시각'], B), ('box', px + 600, 10500, 10800, 4600, ['예측·기준 확보', '예측자료·운영조건'], B),
           ('box', px + 13800, 6000, 12300, 6200, ['Agent Harness', '입력·시점·권한 검증', '선행 Action 완료 확인'], G),
           ('line', px + 11400, 6300, px + 12600, 6300), ('line', px + 12600, 6300, px + 12600, 8000), ('arrow', px + 12600, 8000, px + 13800, 8000),
           ('line', px + 11400, 12800, px + 12600, 12800), ('line', px + 12600, 12800, px + 12600, 10200), ('arrow', px + 12600, 10200, px + 13800, 10200),
           ('arrow', px + 26100, 9100, px + 28600, 9100), ('text', px + 26000, 6700, 2700, 2200, ['통과']),
           ('box', px + 28600, 6800, 11500, 4600, ['WIOS 모의실행', '승인된 Adapter 호출'], B), ('arrow', px + 34350, 11400, px + 34350, 15500),
           ('box', px + 28600, 15500, 11500, 4600, ['결과 검증·대안 비교', '요구정보·근거 제공'], G),
           ('arrow', px + 19950, 12200, px + 19950, 15500), ('box', px + 13950, 15500, 12000, 4600, ['조건 미충족', '추가 확인·보류'], Y),
           ('text', px + 600, 20900, 14000, 3900, ['각 Action의 입력·출력과', '실행 이력을 함께 기록'])]
    return sh, px + 40800, 25600


def pipeline_deck(dx=7600, two=False):                                 # 발표자료용: 사용자 질의가 질의응답 단계로 바깥에서 들어오도록 그린다
    from final_report_drawings import pipeline
    sh0, W_, H_ = pipeline(); sh = []
    for s in sh0:
        if s[0] == 'text' and s[5] == ['사용자 질의']: continue
        if s[0] == 'arrow' and s[1] == 7400: continue
        if s[0] == 'arrow': sh.append(('arrow', s[1] + dx, s[2], s[3] + dx, s[4]) + tuple(s[5:]))
        else: sh.append((s[0], s[1] + dx) + tuple(s[2:]))
    q = [s for s in sh if s[0] == 'box' and s[5] and s[5][0] == '④ 질의 해석'][0]; ym = q[2] + q[4] // 2
    sh += [('text', 0, ym - 1500, dx - 1000, 3000, ['사용자', '질의'] if two else ['사용자 질의']), ('arrow', dx - 1000, ym, q[1], ym)]
    return sh, W_ + dx, H_


DRAWN6 = {'s6_target': target(), 's6_action': action(), 's6_roadmap': roadmap(), 's6_arch': arch(), 's6_roadmap_bars': roadmap_bars(), 's6_target_wide': target_wide(), 's6_action_wide': action_wide(), 's23_pipeline_deck': pipeline_deck(), 's23_pipeline_demo': pipeline_deck(5600, True)}

if __name__ == '__main__':                           # 미리보기(SVG)와 글자 넘침·높이 점검
    import sys
    for k, (sh, W, H) in DRAWN6.items():
        o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-200 -200 %d %d" width="%d" height="%d" font-family="WenQuanYi Zen Hei" font-size="1000">' % (W + 400, H + 400, (W + 400) // 40, (H + 400) // 40),
             '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#404040"/></marker></defs><rect x="-200" y="-200" width="100%" height="100%" fill="white"/>']
        for s in sh:
            if s[0] in ('arrow', 'line'):
                dash = ' stroke-dasharray="300 200"' if D in s[5:] else ''
                col = s[6] if len(s) > 6 else '#404040'
                o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="85"%s%s/>' % (s[1], s[2], s[3], s[4], col, dash, ' marker-end="url(#a)"' if s[0] == 'arrow' else ''))
                continue
            _, x, y, w, h, lines = s[:6]
            if s[0] == 'box': o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" stroke="#404040" stroke-width="57"/>' % (x, y, w, h, s[6]))
            for i, t in enumerate(lines):
                if _w(t) > w - 566: print('넘침', k, t, _w(t), w - 566)
                if s[0] == 'ltext': o.append('<text x="%d" y="%d" xml:space="preserve">%s</text>' % (x + 283, y + 1400 + i * 1600, t))
                else: o.append('<text x="%d" y="%d" text-anchor="middle">%s</text>' % (x + w // 2, y + h // 2 + 350 + int((i - (len(lines) - 1) / 2) * 1600), t))
            if lines and len(lines) * 1600 + 566 > h: print('높이 부족', k, lines[:1], h, len(lines) * 1600 + 566)
            if x < 0 or x + w > W or y + h > H: print('범위 밖', k, s[:6])
        open(sys.argv[1] + '/' + k + '.svg', 'w', encoding='utf-8').write(''.join(o) + '</svg>')
