#!/usr/bin/env python3
"""실적정산분 정산내역서(양식) 생성. 산출내역서의 직접경비 항목(여비, 인쇄비, 회의비)별로 집행 실적과 증빙을 적는 표."""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

OUT = sys.argv[1]
F = '맑은 고딕'
thin = Side(style='thin', color='808080'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
HEAD = PatternFill('solid', fgColor='DCE6F1'); INPUT = PatternFill('solid', fgColor='FFF9E5'); SUM = PatternFill('solid', fgColor='F2F2F2')
NUM = '#,##0'


def cell(ws, ref, v=None, bold=False, fill=None, align='center', fmt=None, size=10, border=True, color='000000'):
    c = ws[ref]
    if v is not None: c.value = v
    c.font = Font(name=F, size=size, bold=bold, color=color)
    c.alignment = Alignment(horizontal=align, vertical='center', wrap_text=True)
    if fill: c.fill = fill
    if border: c.border = BOX
    if fmt: c.number_format = fmt
    return c


def title(ws, text, last):
    ws.merge_cells('A1:%s1' % last); cell(ws, 'A1', text, bold=True, size=15, border=False); ws.row_dimensions[1].height = 34
    ws.merge_cells('A2:%s2' % last)
    cell(ws, 'A2', '용역명: 댐 운영 의사결정 프레임워크 구축 자문 용역          (단위: 원)', align='right', border=False, size=9)


def widths(ws, ws_):
    for i, w in enumerate(ws_, 1): ws.column_dimensions[get_column_letter(i)].width = w


def header(ws, row, names):
    for i, n in enumerate(names, 1): cell(ws, '%s%d' % (get_column_letter(i), row), n, bold=True, fill=HEAD)
    ws.row_dimensions[row].height = 30


wb = Workbook()
# ---------------------------------------------------------------- 1. 총괄
ws = wb.active; ws.title = '1.총괄'
title(ws, '실적정산분 정산내역서', 'F'); widths(ws, [18, 16, 16, 16, 30, 26])
header(ws, 4, ['비목', '계약금액\n(산출내역서)', '집행 실적', '차액\n(계약 − 실적)', '증빙서류', '비고'])
ROWS = [('여비', 700800, "='2.여비'!J13", '출장 품의문서, 지출 시스템 등록문서, 숙박 영수증', "시트 '2.여비'"),
        ('인쇄비', 980000, "='3.인쇄비'!G11", '영수증, 세금계산서', "시트 '3.인쇄비'"),
        ('회의비', 1250000, "='4.회의비'!G11", '회의 시행 품의, 회의록, 영수증', "시트 '4.회의비'")]
for k, (nm, amt, f, ev, note) in enumerate(ROWS):
    r = 5 + k
    cell(ws, 'A%d' % r, nm, bold=True); cell(ws, 'B%d' % r, amt, fmt=NUM, align='right'); cell(ws, 'C%d' % r, f, fmt=NUM, align='right')
    cell(ws, 'D%d' % r, '=B%d-C%d' % (r, r), fmt=NUM, align='right'); cell(ws, 'E%d' % r, ev, align='left'); cell(ws, 'F%d' % r, note, align='left')
    ws.row_dimensions[r].height = 32
cell(ws, 'A8', '직접경비 계', bold=True, fill=SUM)
for col in 'BCD': cell(ws, '%s8' % col, '=SUM(%s5:%s7)' % (col, col), fmt=NUM, align='right', bold=True, fill=SUM)
cell(ws, 'E8', '', fill=SUM); cell(ws, 'F8', '', fill=SUM); ws.row_dimensions[8].height = 26
ws.merge_cells('A10:F10'); cell(ws, 'A10', '※ 인건비(38,579,200원)는 확정분으로 증빙 대상이 아님. 일반관리비는 (인건비 + 경비) × 6%로 산정', align='left', border=False, size=9)
ws.merge_cells('A11:F11'); cell(ws, 'A11', '※ 집행 실적은 비목별 시트의 합계가 자동으로 들어감. 노란 칸에 실적을 입력', align='left', border=False, size=9)
ws.merge_cells('A13:F13'); cell(ws, 'A13', '위와 같이 실적정산분 집행 내역을 제출합니다.', border=False)
ws.merge_cells('A15:F15'); cell(ws, 'A15', '2026.    .    .', border=False)
ws.merge_cells('A17:F17'); cell(ws, 'A17', '계약상대자:                                   (인)', border=False)

# ---------------------------------------------------------------- 2. 여비
ws = wb.create_sheet('2.여비'); title(ws, '여비 집행 내역', 'L'); widths(ws, [5, 16, 22, 12, 12, 11, 11, 11, 11, 13, 30, 9])
header(ws, 4, ['번호', '출장일자', '출장지(용무)', '출장자', '구분', '일비', '식비', '숙박비', '운임', '계', '증빙서류', '증빙\n번호'])
TRIP = [('2026.11.26.~11.27.', '한강수력본부(현장방문)', '신주영', '책임연구원', 65270, 120000, 148959, 19600),
        ('2026.11.26.~11.27.', '한강수력본부(현장방문)', '문경민', '연구보조원', 49689, 80000, 95784, 0),
        ('2026.11.26.', '한강수력본부(현장방문)', '김장호', '연구원', 37054, 0, 0, 19600),
        ('2026.11.26.', '한강수력본부(현장방문)', '황솔희', '연구보조원', 24844, 40000, 0, 0)]
for k in range(8):
    r = 5 + k; t = TRIP[k] if k < len(TRIP) else None
    cell(ws, 'A%d' % r, k + 1)
    for j, col in enumerate('BCDE'): cell(ws, '%s%d' % (col, r), t[j] if t else None, fill=INPUT)
    for j, col in enumerate('FGHI'): cell(ws, '%s%d' % (col, r), t[4 + j] if t else None, fill=INPUT, fmt=NUM, align='right')
    cell(ws, 'J%d' % r, '=SUM(F%d:I%d)' % (r, r), fmt=NUM, align='right')
    cell(ws, 'K%d' % r, '출장 품의문서, 지출 시스템 등록문서' + (', 숙박 영수증' if t and t[6] else '') if t else None, fill=INPUT, align='left')
    cell(ws, 'L%d' % r, None, fill=INPUT); ws.row_dimensions[r].height = 30
cell(ws, 'A13', '계', bold=True, fill=SUM); ws.merge_cells('A13:E13')
for col in 'FGHIJ': cell(ws, '%s13' % col, '=SUM(%s5:%s12)' % (col, col), fmt=NUM, align='right', bold=True, fill=SUM)
for col in 'BCDEKL': cell(ws, '%s13' % col, None, fill=SUM)
ws.merge_cells('A15:L15'); cell(ws, 'A15', '※ 국민대학교 여비규정과 여비 업무 처리 지침에 따라 산정하고, 4명 합계가 계약금액(700,800원)을 넘는 금액은 일비에서 감액', align='left', border=False, size=9)
ws.merge_cells('A16:L16'); cell(ws, 'A16', '※ 금액은 지출 신청 기준. 지급이 확정되면 지출 시스템의 금액과 숙박 영수증 금액으로 대조하여 고침', align='left', border=False, size=9)

# ---------------------------------------------------------------- 3. 인쇄비 / 4. 회의비
for name, ttl, heads, note in [
        ('3.인쇄비', '인쇄비 집행 내역', ['번호', '일자', '내용', '규격·매수', '부수', '거래처', '금액', '증빙서류', '증빙\n번호'], '※ 산출내역: 보고서 인쇄(컬러) 150매 × 20부 × 300원 = 900,000원, 보고서 표지 2,000원 × 2 × 20부 = 80,000원'),
        ('4.회의비', '회의비 집행 내역', ['번호', '회의일자', '회의명(안건)', '장소', '참석 인원', '거래처', '금액', '증빙서류', '증빙\n번호'], '※ 산출내역: 착수회의 10명 × 50,000원 = 500,000원, 실무회의 15명 × 50,000원 = 750,000원')]:
    ws = wb.create_sheet(name); title(ws, ttl, 'I'); widths(ws, [5, 14, 30, 16, 10, 18, 13, 30, 9]); header(ws, 4, heads)
    for k in range(6):
        r = 5 + k; cell(ws, 'A%d' % r, k + 1)
        for col in 'BCDEF': cell(ws, '%s%d' % (col, r), None, fill=INPUT)
        cell(ws, 'G%d' % r, None, fill=INPUT, fmt=NUM, align='right'); cell(ws, 'H%d' % r, None, fill=INPUT, align='left'); cell(ws, 'I%d' % r, None, fill=INPUT)
        ws.row_dimensions[r].height = 28
    ws.merge_cells('A11:F11'); cell(ws, 'A11', '계', bold=True, fill=SUM)
    for col in 'BCDEF': cell(ws, '%s11' % col, None, fill=SUM)
    cell(ws, 'G11', '=SUM(G5:G10)', fmt=NUM, align='right', bold=True, fill=SUM); cell(ws, 'H11', None, fill=SUM); cell(ws, 'I11', None, fill=SUM)
    ws.merge_cells('A13:I13'); cell(ws, 'A13', note, align='left', border=False, size=9)
    ws.merge_cells('A14:I14')
    cell(ws, 'A14', '※ 증빙서류: ' + ('영수증, 세금계산서' if '인쇄' in name else '회의 시행 품의, 회의록, 영수증'), align='left', border=False, size=9)

# ---------------------------------------------------------------- 5. 증빙 목록
ws = wb.create_sheet('5.증빙목록'); title(ws, '증빙서류 목록', 'F'); widths(ws, [9, 12, 40, 16, 10, 26])
header(ws, 4, ['증빙\n번호', '비목', '서류명', '작성(발행)일', '매수', '비고'])
for k in range(15):
    r = 5 + k; cell(ws, 'A%d' % r, k + 1)
    for col in 'BCDEF': cell(ws, '%s%d' % (col, r), None, fill=INPUT, align='left' if col in 'CF' else 'center')
    ws.row_dimensions[r].height = 24
ws.merge_cells('A21:F21'); cell(ws, 'A21', '※ 증빙서류는 번호 순서로 붙이고, 서류의 품목란에 사업명(용역명)을 적음', align='left', border=False, size=9)
for s in wb:
    s.page_setup.orientation = 'landscape'; s.page_setup.paperSize = 9; s.page_setup.fitToWidth = 1; s.page_setup.fitToHeight = 0
    s.sheet_properties.pageSetUpPr.fitToPage = True; s.print_options.horizontalCentered = True
wb.save(OUT); print('저장', OUT)
