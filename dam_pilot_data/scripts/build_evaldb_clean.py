#!/usr/bin/env python3.13
"""평가 문항 160개의 질문과 정답만 정리한 엑셀을 만든다(교수님 공유용). qa/eval/gold.json에서 읽는다(실시간 파트 e001~e020은 뺀다).
정답의 내용은 바꾸지 않고 표기만 다듬는다(계산에 쓴 값의 개수 같은 부가 표기를 뺌).
사용: python3.13 build_evaldb_clean.py <출력.xlsx>   (openpyxl 필요)"""
import json, os, re, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

D = os.path.dirname(os.path.abspath(__file__))
G = [x for x in json.load(open(os.path.join(D, '..', 'qa', 'eval', 'gold.json'), encoding='utf-8')) if x['id'] >= 'e021']
assert len(G) == 160
PARTS = [('특정 시각의 값', '한 댐의 한 시각 측정값을 묻는다', '측정자료'),
         ('기간 집계', '기간의 합계, 평균, 최댓값, 최솟값을 묻는다', '측정자료'),
         ('변화와 차이', '두 시각의 값이나 기간 안의 최대와 최소의 차이를 묻는다', '측정자료'),
         ('세기와 찾기', '하루·한 달·한 해로 묶어, 기준을 넘는 묶음을 세거나 가장 큰(작은) 묶음을 찾는다', '측정자료'),
         ('방류 승인', '방류 승인 기록에서 건을 세거나 찾는다', '방류 승인 기록'),
         ('규정과 운영기준', '홍수기 제한수위와 연계운영규정의 조문을 묻는다', '연계운영규정(별표 3, 조문)'),
         ('자료의 결합', '자료 두 가지를 이어야 답할 수 있다(승인 기록의 방류 시작 시각 → 그 시각의 측정값, 측정값 ↔ 제한수위)', '방류 승인 기록 + 측정자료 + 별표 3'),
         ('자료에 없는 것', '자료에 답이 없는 것을 묻는다. 없다고 답하거나 거절하면 정답이다', '없음')]


def tidy(x):
    g = x['gold']; k = x['spec'][0]
    g = re.sub(r' \(정시 값 \d+개\)', '', g)
    g = re.sub(r' \(같은 값이 \d+개 시각에 나옴\)', '', g)
    if k == 'count':
        g = re.sub(r'^(\d+)개 \(자료가 있는 \d+개 가운데\)', r'\1일', g)
    if k == 'none':
        g = '자료에 없음 (' + g.replace('자료에 없음 또는 답할 수 없음: ', '') + ')'
    return g


thin = Side(style='thin', color='B0B7C3'); BD = Border(left=thin, right=thin, top=thin, bottom=thin)
FN = '맑은 고딕'; HF = Font(name=FN, bold=True, color='FFFFFF', size=10); HB = PatternFill('solid', fgColor='1F4E79'); BF = Font(name=FN, size=10)
WRAP = Alignment(wrap_text=True, vertical='top'); CEN = Alignment(horizontal='center', vertical='top', wrap_text=True)


def table(ws, r0, head, rows, widths, center=()):
    for j, (h, w) in enumerate(zip(head, widths), 1):
        c = ws.cell(row=r0, column=j, value=h); c.font = HF; c.fill = HB; c.border = BD; c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.column_dimensions[chr(64 + j)].width = w
    for i, row in enumerate(rows, r0 + 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=v); c.font = BF; c.border = BD; c.alignment = CEN if j in center else WRAP


wb = Workbook()
ws = wb.active; ws.title = '문항 160'
table(ws, 1, ['번호', '유형', '질문', '정답'], [[x['id'], x['category'], x['question'], tidy(x)] for x in G], [8, 16, 62, 90], center=(1, 2))
ws.freeze_panes = 'C2'; ws.auto_filter.ref = 'A1:D161'; ws.row_dimensions[1].height = 22

ws = wb.create_sheet('만든 방법')
ws['A1'] = '평가 문항 160개를 만든 방법'; ws['A1'].font = Font(name=FN, bold=True, size=13, color='1F4E79')
ws['A3'] = '자료 → 유형을 나눔 → 질문 생성'; ws['A3'].font = Font(name=FN, bold=True, size=11)
steps = [('① 자료', '측정자료(K-water 시간 수문자료, 충주댐·소양강댐·횡성댐·광동댐), 방류 승인 기록(한강홍수통제소, 네 댐 80건), 연계운영규정(별표 3의 홍수기 제한수위, 조문)'),
         ('② 유형을 나눔', 'LLM이 자료를 보고 질문을 8개 유형으로 나누었다(아래 표)'),
         ('③ 질문 생성', '유형마다 LLM이 질문을 20개씩 썼다. 측정자료 질문의 댐과 날짜는 코드가 난수로 뽑았다'),
         ('④ 정답', '정답의 숫자는 LLM이 쓰지 않았다. LLM은 계산 조건(댐, 변수, 기간, 계산)만 쓰고, 코드가 원자료에서 값을 찾아 계산하였다. 규정 문항의 정답은 원문의 문장이다'),
         ('⑤ 검토', '연구자가 문항을 읽고 고쳤다(질문이나 정답을 고친 것 18문항, 규정과 운영기준 20문항은 다시 만듦). 정답은 원자료에서 다시 구해 대조하였다')]
table(ws, 5, ['단계', '내용'], steps, [18, 110])
r = 5 + len(steps) + 2
ws.cell(row=r, column=1, value='유형 8개 (유형마다 20문항)').font = Font(name=FN, bold=True, size=11)
head = ['유형', '묻는 것', '쓰는 자료', '예']
ex = {p[0]: next(x['question'] for x in G if x['category'] == p[0]) for p in PARTS}
for j, h in enumerate(head, 1):
    c = ws.cell(row=r + 1, column=j, value=h); c.font = HF; c.fill = HB; c.border = BD; c.alignment = Alignment(horizontal='center', vertical='center')
for i, (name, what, src) in enumerate(PARTS, r + 2):
    for j, v in enumerate([name, what, src, ex[name]], 1):
        c = ws.cell(row=i, column=j, value=v); c.font = BF; c.border = BD; c.alignment = WRAP
ws.column_dimensions['C'].width = 32; ws.column_dimensions['D'].width = 60
wb.save(sys.argv[1]); print('저장', sys.argv[1])
