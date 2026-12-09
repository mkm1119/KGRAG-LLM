#!/usr/bin/env python3
"""최종보고서(hwpx) 1장 '다. 추진 경위'의 '4) 최종보고회'를 채운다.
사용: python3 fill_final_briefing.py <입력.hwpx> <출력.hwpx>
착수보고회와 같은 구성(회의개요, 참석자 표, 주요의견 및 답변 표)으로 넣고, 표 목차에 두 표를 더한다.
내용이 한 쪽 늘어나므로 목차·표 목차·그림 목차에서 8쪽 이후의 쪽 번호를 1씩 올린다(한글에서 다시 확인해야 한다)."""
import sys, re, os, zipfile, xml.dom.minidom
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final_report_lib as L

SRC, OUT = sys.argv[1:3]
L._id[0] = 1970000000                                   # 보고서에 이미 있는 개체 번호와 겹치지 않게 한다
fix = lambda x: x.replace('charPrIDRef="27"', 'charPrIDRef="23"').replace('charPrIDRef="26"', 'charPrIDRef="17"')
SQ = lambda t: L._p('□ ' + t, 39, 40, 17)
CI = lambda t: L._p('◦ ' + t, 40, 41, 17)
BLANK = lambda: '<hp:p id="0" paraPrIDRef="38" styleIDRef="39" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="17"/></hp:p>'

z = zipfile.ZipFile(SRC)
sec = z.read('Contents/section0.xml').decode('utf8')
sp = L._top_paragraphs(sec)
head, tail = sec[:sp[0][0]], sec[sp[-1][1]:]
ps = [sec[a:b] for a, b in sp]
T = L.text_of

i4 = [k for k, p in enumerate(ps) if T(p) == '4) 최종보고회'][0]
assert T(ps[i4 + 1]).startswith('【최종보고회 후 작성】'), T(ps[i4 + 1])[:40]
assert T(ps[i4 + 2]).startswith('2. 국내외 기술 트렌드 조사')
ex = [p for p in ps if '<hp:tbl' in p and '자문위원' in p and '조치계획' in p][0]        # 표 1.5: 테두리 번호의 본보기
L._load_borderfills(ex)

ATT = [['소속', '직책', '성명'],
       ['한국수력원자력', '차장', '신홍준'],
       ['한국수력원자력', '차장', '안정환'],
       ['국민대학교 산학협력단', '교수', '신주영'],
       ['국민대학교 산학협력단', '연구원', '문경민']]
S, A = '신홍준 차장', '안정환 차장'
OPN = [['구분', '주요의견', '답변'],
       [S, 'ㅇ 물리 모형을 호출하여 실행하고 그 결과를 그래프로 제시하는 기능이 포함되는지 문의함',
        '- 모형의 호출과 실행은 로드맵(안)의 후속 단계에 두었으며, 본 과업은 근거에 기반하여 정확한 정보를 제공하는 구성에 집중하였다고 답변함'],
       [S, 'ㅇ 공개 모델은 보안 측면에서 사용이 제한될 수 있으므로, 실제 적용 단계에서는 사용할 모델에 대한 검토가 필요함',
        '- 조사한 후보 모델은 폐쇄망 내부에서 구동할 수 있으나, 적용 전에 보안 검토가 필요하다는 점에 동의함\n'
        '- 사내 AI 인프라(하이누리)의 모델을 활용하고, 필요하면 댐 운영 분야에 맞게 조정하는 방안을 제시함'],
       [S, 'ㅇ 7개년 로드맵(안)은 기간이 길어 사내 과제로 추진할 때 설득이 쉽지 않을 수 있음\n'
           'ㅇ 1단계는 추진 중인 WIOS 2.0 사업과 연계하고, 2단계는 사내 과제로 추진하는 방안을 제안함',
        '- 1단계의 범위를 줄여 해당 사업과 연계할 수 있는 형태로 조정하고, 단계별 개략 예산을 산정하여 제시하겠음'],
       [A, 'ㅇ 온톨로지의 관계를 사람이 모두 정의하여야 하는지, 그 과정에서 빠지는 내용이 생기지 않는지 문의함',
        '- 온톨로지는 개념 사이의 관계만 정의하고 개별 자료는 지식그래프에 채우는 구조이며, 초기 설계는 분야 전문가가 수행하여야 한다고 답변함\n'
        '- 누락을 완전히 없앨 수는 없으므로 여러 실무자의 질문을 모아 설계를 보완하고, 변동이 잦은 내용은 문서 검색으로 보완하는 구성을 설명함'],
       [A, 'ㅇ 구축 후 수년이 지나면 이를 다룰 수 있는 인력이 사내에 없을 수 있으므로, 새로 들어오는 정보로 갱신하는 방법이 필요함\n'
           'ㅇ 구축 과정에 참여할 내부 인력의 확보가 쉽지 않을 수 있음',
        '- 운영 규칙이나 기준값의 변경은 지식그래프에서 바로 반영할 수 있다고 답변함\n'
        '- 구조 자체의 갱신을 자동화하는 내용은 로드맵(안) 3단계에서 다루며, 구축은 외부 전문가가 주로 수행하고 내부에서는 소수 인원이 검토하는 방식을 설명함'],
       [A, 'ㅇ 시연에서 일정 기간 중 하루 수위 변동이 기준값 이상인 경우의 수를 질의하였으나 답변을 얻지 못함\n'
           'ㅇ 사내 하이누리는 질의의 뜻은 잘 이해하는 편임',
        '- 시연 구성의 질의 해석 단계가 보유 자료로 계산하는 방향으로 질의를 나누지 못한 것이 원인이라고 설명함\n'
        '- 질의 해석에는 더 큰 모델과 댐 운영 분야의 추가 학습이 필요하며, 지식그래프 방식은 어느 단계가 미흡하였는지 확인할 수 있다는 점을 설명함'],
       [A, 'ㅇ 댐 운영 업무에서는 자연어 질의가 반드시 필요하지 않을 수 있으며, 정형화된 질의만으로 구성하면 모델의 규모를 줄일 수 있음',
        '- 실무적으로 타당한 방향이며, 제한된 기능을 우선 구현하는 방식과 함께 추진할 수 있다고 답변함'],
       [A, 'ㅇ 실시간 데이터베이스와 연동하여 필요한 값을 조회하고 계산할 수 있는지 문의함',
        '- 실시간 자료를 지식그래프에 연동하여 필요한 시점에 값을 가져오는 구성이 가능하다고 답변함']]

new = [SQ('회의개요'),
       CI('목적: 과업 수행 결과와 연구개발 로드맵(안)의 최종 보고, 시범 구성의 시연, 발주처 의견 수렴'),
       CI('일시: 2026년 12월 9일(수) 10:00 ~ 12:00'),
       CI('장소: 서울역2 스마트워크센터'),
       CI('참석자')]
new += [fix(x) for x in L.table('표 1.8 최종보고회 참석자', ATT, [45, 20, 35], align=['c', 'c', 'c'])[:-1]] + [BLANK()]
new += [SQ('최종보고회 주요의견 및 답변')]
new += [fix(x) for x in L.table('표 1.9 최종보고회 주요의견 및 답변', OPN, [16, 38, 46], align=['c', 'l', 'l'])[:-1]] + [BLANK()]
ps[i4 + 1:i4 + 2] = new

# 표 목차: 표 1.7 줄 뒤에 두 줄을 더한다(쪽 번호 7)
PAGE = re.compile(r'(<hp:tab [^>]*/>)(\d+)(</hp:t>)')
body_start = [k for k, p in enumerate(ps) if 'styleIDRef="34"' in p and T(p).startswith('1.')][0]
k17 = [k for k in range(body_start) if T(ps[k]).startswith('표 1.7 ')][0]
def entry(title, page):
    e = re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>', '', ps[k17], flags=re.S)
    e = re.sub(r'<hp:t>.*?<hp:tab', '<hp:t>' + title + '<hp:tab', e, count=1, flags=re.S)
    return PAGE.sub(lambda m: m.group(1) + str(page) + m.group(3), e)
ps[k17 + 1:k17 + 1] = [entry('표 1.8 최종보고회 참석자', 7), entry('표 1.9 최종보고회 주요의견 및 답변', 7)]
body_start += 2

# 목차·표 목차·그림 목차: 2장부터(8쪽 이후) 한 쪽씩 밀린다
n = 0
for k in range(body_start):
    if re.search(r'paraPrIDRef="5[67]"', ps[k][:120]):
        def up(m):
            global n
            v = int(m.group(2))
            if v >= 8:
                n += 1; v += 1
            return m.group(1) + str(v) + m.group(3)
        ps[k] = PAGE.sub(up, ps[k])
print('쪽 번호를 올린 목차 줄:', n)

body = head + ''.join(ps) + tail
xml.dom.minidom.parseString(body.encode('utf8'))
with zipfile.ZipFile(OUT, 'w') as zo:
    zo.writestr(zipfile.ZipInfo('mimetype'), z.read('mimetype'), compress_type=zipfile.ZIP_STORED)
    for it in z.infolist():
        if it.filename == 'mimetype':
            continue
        data = body.encode('utf8') if it.filename == 'Contents/section0.xml' else z.read(it.filename)
        zo.writestr(it, data, compress_type=zipfile.ZIP_DEFLATED)

# 분량 어림(쪽이 한 쪽만 늘어나는지): 표 칸의 줄 수로 높이를 셈한다
def lines(t, w):
    em = (w - 1020) / 1000.0
    return sum(max(1, -(-L._em(x) // em)) for x in t.split('\n'))
tot = float(16 + 38 + 46); ws = [int(round(w * L.WIDTH / tot)) for w in (16, 38, 46)]
h = 1700 + sum(max(1700, max(lines(c, w) for c, w in zip(r, ws)) * 1300 + 282) for r in OPN[1:])
print('의견 표 높이 어림 %d, 그 앞의 내용 31860, 합 %d (남은 자리 40200, 한 쪽 67173)' % (h, h + 31860))
