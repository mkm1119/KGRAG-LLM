#!/usr/bin/env python3.13
"""평가 문항 160개의 질문과 정답만 정리한 엑셀을 만든다(교수님 공유용). 번호는 1~160으로 다시 매긴다(엑셀의 n번 = gold.json의 e(n+20), 예: 1번 = e021). 시트는 문항 하나뿐이고, 만든 방법은 넣지 않는다(메일 본문에 적음). qa/eval/gold.json에서 읽는다(실시간 파트 e001~e020은 뺀다).
정답의 내용은 바꾸지 않고 표기만 다듬는다(계산에 쓴 값의 개수 같은 부가 표기를 뺌).
사용: python3.13 build_evaldb_clean.py <출력.xlsx>   (openpyxl 필요)"""
import json, os, re, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

D = os.path.dirname(os.path.abspath(__file__))
G = [x for x in json.load(open(os.path.join(D, '..', 'qa', 'eval', 'gold.json'), encoding='utf-8')) if x['id'] >= 'e021']
assert len(G) == 160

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
table(ws, 1, ['번호', '유형', '질문', '정답'], [[i, x['category'], x['question'], tidy(x)] for i, x in enumerate(G, 1)], [8, 16, 62, 90], center=(1, 2))
ws.freeze_panes = 'C2'; ws.auto_filter.ref = 'A1:D161'; ws.row_dimensions[1].height = 22

wb.save(sys.argv[1]); print('저장', sys.argv[1])
