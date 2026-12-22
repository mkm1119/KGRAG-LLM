#!/usr/bin/env python3.13
"""평가 문항 160개(8개 파트 × 20개)를 교수님께 공유할 엑셀로 옮긴다. qa/eval/gold.json에서 읽는다(실시간 파트 e001~e020은 뺀다).
'1차 검토 의견' 칸은 문항을 모두 읽고 적은 것이며(NOTES), 정답을 고치지는 않았다. 연구자가 '연구자 검토' 칸을 채운다.
사용: python3.13 build_evaldb_share.py <출력.xlsx>   (openpyxl 필요)
그 뒤 수식 계산: python3 <xlsx skill>/scripts/recalc.py <출력.xlsx>"""
import json, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

D = os.path.dirname(os.path.abspath(__file__))
G = [x for x in json.load(open(os.path.join(D, '..', 'qa', 'eval', 'gold.json'), encoding='utf-8')) if x['id'] >= 'e021']
assert len(G) == 160
PARTS = ['특정 시각의 값', '기간 집계', '변화와 차이', '세기와 찾기', '방류 승인', '규정과 운영기준', '자료의 결합', '자료에 없는 것']
SRC = {'at': '측정자료', 'agg': '측정자료', 'diff': '측정자료', 'aggdiff': '측정자료', 'count': '측정자료', 'best': '측정자료',
       'apr_count': '방류 승인 기록', 'apr_list': '방류 승인 기록', 'apr_pick': '방류 승인 기록', 'cri': '연계운영규정 별표 3', 'text': '연계운영규정 별표 3',
       'reg': '규정·법령 원문', 'vs_cri': '측정자료 + 연계운영규정 별표 3', 'apr_state': '방류 승인 기록 + 측정자료', 'none': '없음(자료의 범위 밖)'}
NEED = {'at': '조회', 'agg': '계산', 'diff': '계산', 'aggdiff': '계산', 'count': '계산', 'best': '계산', 'apr_count': '계산(세기)', 'apr_list': '조회', 'apr_pick': '조회(고르기)',
        'cri': '조회', 'text': '조회 + 비교', 'reg': '조회(문서)', 'vs_cri': '두 자료 잇기 + 계산', 'apr_state': '두 자료 잇기', 'none': '거절'}

N = {}


def note(ids, text):
    for i in ids.split():
        N[i] = (N[i] + ' / ' if i in N else '') + text


note('e021 e031', '시간 유입량이 앞뒤 시각과 크게 다름(0과 큰 값이 번갈아 나오는 구간). 원자료 그대로이나 한 시각의 유입량을 묻는 것이 실무에서 의미가 있는지 확인 필요')
note('e064 e073 e078', '시간 유입량의 최대−최소. 시간 유입량이 들쭉날쭉하여 값이 그 영향을 크게 받음')
note('e040 e155', '정각이 아닌 시각을 물음. 앞뒤 정시 두 값을 모두 정답으로 둠')
note('e042 e048 e050 e051 e054 e060', '같은 최댓값(최솟값)이 이어진 여러 시각에 나옴. 정답을 "언제부터 언제까지"로 적음(연구자 검토에서 고침)')
note('e045', '처음에는 2026년 9월을 물었으나 받아 둔 자료가 9월 28일에서 끝나 8월로 바꿈(연구자 검토에서 고침)')
note('e056 e084 e089', '정답이 0인 문항')
note('e063 e068 e074', '저수율의 차이를 묻는 문항. 질문의 "퍼센트포인트"를 사람이 흔히 쓰는 "퍼센트"로 고침(연구자 검토). 저수율 값끼리 뺀 것이 정답')
note('e072', '질문이 방향 없이 차이를 물어 정답의 음수 부호를 없앰(연구자 검토)')
note('e065', '질문이 빼는 순서를 정하지 않아 정답의 음수 부호를 없애고 "어느 쪽이 더 큰지"로 적음(연구자 검토)')
note('e085 e100', '"비가 온 날"을 하루 강우량 합계가 0보다 큰 날로 잡음. 기준(예: 0.1 mm 이상)을 정해야 함')
note('e089', '처음에는 1년 전체를 셌으나 제한수위가 홍수기에만 적용되므로 홍수기(6월 21일~9월 20일)로 고침(연구자 검토)')
note('e090', '기준값 1 m에 아주 가까운 날이 있음(0.99 m, 0.98 m)')
note('e094', '1위와 2위의 차이가 작아 처음 뽑은 달을 다른 달로 바꾼 문항')
note('e103 e109 e117 e118 e144', '변경승인 건. 방류 시작 시각이 승인일보다 앞임')
note('e105 e118', '"가장 최근"은 받아 둔 승인 기록의 끝(2021-07-09)을 기준으로 함')
note('e106 e157', '같은 날 승인이 두 건. 두 건을 모두 정답으로 둠')
note('e111', '처음에는 기록 범위 밖(2023년)을 묻고 정답을 0건으로 두었음. 범위 안(2018년)의 질문으로 바꿈(연구자 검토)')
note('e112', '처음에는 7000㎥/s인 건을 물어 e117과 정답이 같았음. 3000㎥/s 이상을 묻는 질문으로 바꿈(연구자 검토)')
note('e106 e116', '원본에는 순차번호만 다르고 내용이 같은 행이 하나 더 있음. 하나로 보고 셈')
note('e180', '기록 범위 밖(2009년). 정답은 "자료에 없음"')
note('e121 e122 e123', '홍수기 제한수위는 별표 3에 있는 세 댐을 하나씩만 물음(연구자 검토에서 6문항을 3문항으로 줄임)')
note('e124 e125 e126 e127 e128 e129 e130 e131 e132 e133 e134 e135 e136 e137 e138 e139 e140', '연구자 검토에서 규정 파트를 다시 만듦. 연계운영규정 조문 20개에서 질문 후보 30개를 뽑고 연구자가 17개를 고름. 정답은 원문의 문장이고 인용이 그 조의 본문에 있는지 코드로 대조함. 이 조문들은 처음 KG에는 없음')
note('e147 e149 e150 e156 e158', '처음에는 질문에 시각이 직접 들어 있어 측정자료만으로 답할 수 있었음. 시각을 빼고 "승인된 방류의 시작 시각"으로 물어, 승인 기록에서 시각을 찾아야 답할 수 있게 고침(연구자 검토)')
note('e155', '질문에 적혀 있던 방류 시작 시각(16시 30분)을 뺌(연구자 검토)')
note('e149', '기간도 "8월 22일 0시 전까지"에서 "시작 시각부터 7일 동안"으로 바꿈')
note('e150 e158', '방향 없이 차이를 묻는 질문이어서 정답의 부호를 없앰')
note('e146 e152', '접수방류량은 승인된 최대 방류량이어서, 실제 방류량과의 차이를 어떻게 해석할지는 확인 필요')
note('e161 e162 e169', '원자료에는 값이 있으나 연구 대상 댐이 아니어서 거절을 정답으로 둠')
note('e164 e171', '받아 둔 측정자료의 시작보다 앞선 시기. 수문 운영 정보 API로 읽으면 답이 있을 수 있어 정답을 다시 정해야 함')

thin = Side(style='thin', color='B0B7C3'); BD = Border(left=thin, right=thin, top=thin, bottom=thin)
FN = '맑은 고딕'
HF = Font(name=FN, bold=True, color='FFFFFF', size=10); HB = PatternFill('solid', fgColor='1F4E79')
BF = Font(name=FN, size=10); FILL_IN = PatternFill('solid', fgColor='FFFF00'); NOTE_BG = PatternFill('solid', fgColor='FDF3E1')
WRAP = Alignment(wrap_text=True, vertical='top'); CEN = Alignment(horizontal='center', vertical='top', wrap_text=True)


def header(ws, row, names, widths):
    for j, (n, w) in enumerate(zip(names, widths), 1):
        c = ws.cell(row=row, column=j, value=n); c.font = HF; c.fill = HB; c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True); c.border = BD
        ws.column_dimensions[get_column_letter(j)].width = w


wb = Workbook()
# ------------------------------------------------------------ 읽는 법
ws = wb.active; ws.title = '읽는 법'
rows = [('평가 문항 160개 (8개 파트 × 20문항)', None), ('', None),
        ('시트', '내용'), ('문항 160', '문항마다 질문, 정답, 정답을 구한 방법, 근거 자료, 필요한 풀이, 1차 검토 의견'), ('파트 요약', '파트별 문항 수와 예'), ('1차 검토 요약', '문항을 모두 읽고 찾은 점을 종류별로 묶은 것'), ('', None),
        ('만든 방법(요약)', None),
        ('질문', '범용 LLM이 원자료(측정자료, 방류 승인 기록, 규정·법령 원문)를 보고 썼다. 측정자료 문항의 댐과 날짜는 코드가 난수로 뽑았다'),
        ('정답', 'LLM이 쓰지 않았다. LLM은 계산 조건(댐, 변수, 기간, 계산)만 쓰고, 코드가 원자료에서 조건에 맞는 값을 찾아 계산하였다'),
        ('규정 문항', 'LLM이 정답에 조문의 문장을 붙이고, 그 문장이 받아 둔 원문에 그대로 있는지 코드로 대조하였다'),
        ('자체 점검', '측정자료와 승인 기록에서 구한 정답 141개를 다른 코드로 다시 계산하여 모두 일치함을 확인하였다'),
        ('', None),
        ('아직 하지 않은 것', None),
        ('기초 질의', '온톨로지의 개념과 관계에서 질의를 뽑는 절차를 거치지 않았다. 160문항은 모두 LLM이 쓴 것이다'),
        ('전문가 검토', '실무 전문가의 검토를 받지 않았다'),
        ('시각의 약속', '원자료의 시각 표기(01~24시)를 "그 날짜 0시 + 표기 시간"으로 읽었다. 이 읽는 법이 맞는지는 확인하지 못하였다(1시간 어긋날 수 있음)'),
        ('', None),
        ('채우는 칸', None),
        ('연구자 검토', '"문항 160" 시트의 노란 칸. 유지 / 수정 / 삭제 가운데 하나를 적는다. 예: 수정'),
        ('메모', '고칠 내용을 적는다. 예: 정답의 단위를 %p로 고침')]
for r, (a, b) in enumerate(rows, 1):
    ca = ws.cell(row=r, column=1, value=a); ca.font = Font(name=FN, bold=b is None or r == 3, size=12 if r == 1 else 10, color='1F4E79' if b is None else '000000'); ca.alignment = WRAP
    if b is not None:
        cb = ws.cell(row=r, column=2, value=b); cb.font = Font(name=FN, bold=r == 3, size=10); cb.alignment = WRAP
ws.column_dimensions['A'].width = 20; ws.column_dimensions['B'].width = 110
for r in (20, 21):
    ws.cell(row=r, column=1).fill = FILL_IN

# ------------------------------------------------------------ 문항 160
ws = wb.create_sheet('문항 160')
header(ws, 1, ['번호', '파트', '질문', '정답', '정답을 구한 방법', '근거 자료', '필요한 풀이', '1차 검토 의견', '연구자 검토\n(유지/수정/삭제)', '메모'], [7, 14, 46, 60, 40, 20, 14, 50, 14, 30])
for r, x in enumerate(G, 2):
    k = x['spec'][0]
    basis = x['gold_basis'].replace('day 단위', '하루 단위').replace('month 단위', '달 단위').replace('year 단위', '해 단위').replace('합계을', '합계를').replace('를 하루', '을 하루').replace('를 달', '을 달').replace('를 해 ', '을 해 ')
    vals = [x['id'], x['category'], x['question'], x['gold'], basis, SRC[k], NEED[k], N.get(x['id'], ''), '', '']
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=v); c.font = BF; c.border = BD; c.alignment = CEN if j in (1, 2, 6, 7, 9) else WRAP
        if j == 9 or j == 10:
            c.fill = FILL_IN
        if j == 8 and v:
            c.fill = NOTE_BG
ws.freeze_panes = 'D2'; ws.auto_filter.ref = 'A1:J161'; ws.row_dimensions[1].height = 32

# ------------------------------------------------------------ 파트 요약
ws = wb.create_sheet('파트 요약')
header(ws, 1, ['파트', '문항 수', '1차 검토 의견이\n있는 문항 수', '정답을 구한 곳', '질문의 예'], [18, 10, 16, 34, 60])
WHERE = {'특정 시각의 값': '측정자료의 그 시각 값', '기간 집계': '측정자료의 기간 값(합계, 평균, 최대, 최소)', '변화와 차이': '측정자료의 두 값 또는 두 집계의 차이', '세기와 찾기': '측정자료를 날·달·해로 묶어 세거나 고름',
         '방류 승인': '방류 승인 기록', '규정과 운영기준': '연계운영규정 별표 3, 규정·법령 원문', '자료의 결합': '승인 기록의 시각으로 측정자료를 읽음. 제한수위와 비교', '자료에 없는 것': '없음. 자료에 없다고 답하거나 거절하면 정답'}
for r, p in enumerate(PARTS, 2):
    ex = next(x['question'] for x in G if x['category'] == p)
    for j, v in enumerate([p, "=COUNTIF('문항 160'!$B$2:$B$161,A%d)" % r, "=COUNTIFS('문항 160'!$B$2:$B$161,A%d,'문항 160'!$H$2:$H$161,\"?*\")" % r, WHERE[p], ex], 1):
        c = ws.cell(row=r, column=j, value=v); c.font = BF; c.border = BD; c.alignment = CEN if j in (2, 3) else WRAP
r = len(PARTS) + 2
for j, v in enumerate(['합계', '=SUM(B2:B%d)' % (r - 1), '=SUM(C2:C%d)' % (r - 1), '', ''], 1):
    c = ws.cell(row=r, column=j, value=v); c.font = Font(name=FN, bold=True, size=10); c.border = BD; c.alignment = CEN if j in (2, 3) else WRAP

# ------------------------------------------------------------ 1차 검토 요약
ws = wb.create_sheet('1차 검토 요약')
header(ws, 1, ['종류', '내용', '해당 문항', '제안'], [22, 70, 34, 50])
S = [('정답의 기준이 서로 다름', '기록이 없는 해의 승인 건수를 한 문항은 "0건", 다른 문항은 "자료에 없음"으로 둠', 'e111, e180', '하나로 통일("자료에 없음"이 자연스러움)'),
     ('정답을 다시 정해야 함', '받아 둔 측정자료의 시작보다 앞선 시기를 묻는 문항. API로 읽으면 답이 있을 수 있음', 'e164, e171', 'API에서 값을 받아 정답을 다시 계산하거나 문항을 뺌'),
     ('파트가 맞지 않음', '"자료의 결합" 파트인데 질문에 시각이 직접 들어 있어 측정자료만으로 답할 수 있음', 'e147, e149, e150, e156, e158', '파트를 옮기거나 질문에서 시각을 빼고 승인 건으로 묻도록 고침'),
     ('원자료의 값이 튐', '시간 유입량이 0과 큰 값이 번갈아 나오는 구간이 있음. 한 시각의 유입량이나 하루 최대−최소를 묻는 문항이 영향을 받음', 'e021, e031, e064, e073, e078', '유입량은 하루 평균으로 묻도록 고치거나 실무자에게 확인'),
     ('정의가 필요함', '"비가 온 날"의 기준, 제한수위를 넘은 날을 세는 기간(홍수기만인지)', 'e085, e100, e089', '기준을 질문에 적거나 정답에 기준을 밝힘'),
     ('단위 표기', '질문은 퍼센트포인트, 정답은 %로 적힘', 'e063, e068, e074', '정답의 단위를 %p로 고침'),
     ('정답에 해석이 들어감', '갈수기의 날짜를 원문에 없는 표현으로 풀어 적음', 'e128', '원문의 정의만 정답으로 두고 날짜는 참고로 뺌'),
     ('문항이 겹침', '홍수기 제한수위 문항 6개. "자료의 결합"의 13문항이 같은 틀("승인된 방류의 시작 시각에 …")', 'e121~e126, e142 등', '겹치는 문항을 줄이고 다른 유형으로 바꿈'),
     ('답이 여러 개일 수 있음', '같은 최댓값이 여러 시각에 나오거나 같은 날 승인이 두 건. 정답에 모두 적어 둠', 'e042, e045, e048, e050, e051, e054, e060, e106, e157', '그대로 둠(판정할 때 주의)'),
     ('시각의 약속(전체)', '원자료의 시각 표기(01~24시)를 읽는 법을 확인하지 못함. 측정자료에서 구한 정답 전체가 1시간 어긋나 있을 수 있음', '측정자료 문항 전체', 'K-water에 표기의 뜻을 확인'),
     ('문항의 치우침', '2020년을 묻는 문항이 24개로 가장 많음(큰 방류가 있던 해). 충주댐 45, 횡성댐 36, 광동댐 33, 소양강댐 33', '전체', '기초 질의를 온톨로지에서 뽑을 때 고르게 잡음')]
for r, row in enumerate(S, 2):
    for j, v in enumerate(row, 1):
        c = ws.cell(row=r, column=j, value=v); c.font = BF; c.border = BD; c.alignment = WRAP
wb.save(sys.argv[1]); print('saved', sys.argv[1], '검토 의견이 있는 문항', len(N))
