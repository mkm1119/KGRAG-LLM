#!/usr/bin/env python3
"""정산내역서(hwpx)의 회의비 집행 내역 표를 채우고 주석을 한 줄 더한다. 다른 내용은 건드리지 않는다.
사용: python3 fill_meeting_table.py <입력.hwpx> <출력.hwpx>"""
import sys, re, zipfile
from xml.sax.saxutils import escape
SRC, OUT = sys.argv[1:3]
ROWS = [['11. 13.', '실무회의(용역 추진 현황 공유, 최종보고서 작성 방향 논의)', '청수장', '9명', '451,816'],
        ['11. 20.', '실무회의(한강수력본부 발표 구성 공유, 준비사항 점검)', '하남돼지집 정릉점', '11명', '491,818'],
        ['11. 24.', '실무회의(최종보고서 초안 검토, 제출 준비사항 논의)', '등촌샤브칼국수 돈암점', '8명', '192,729'],
        [None, None, None, None, '1,136,363']]
NOTE = '※ 금액은 부가가치세를 제외한 공급가액(결제금액 합계 1,250,000원)'
z = zipfile.ZipFile(SRC); x = z.read('Contents/section0.xml').decode('utf8')
i = x.index('회의비 집행 내역'); a = x.index('<hp:tbl ', i); b = x.index('</hp:tbl>', a) + len('</hp:tbl>'); t = x[a:b]
parts = t.split('<hp:tc '); H = 3600
for k in range(1, len(parts)):
    c, r = map(int, re.search(r'colAddr="(\d+)" rowAddr="(\d+)"', parts[k]).groups())
    if r == 0: continue
    v = ROWS[r - 1][c]
    if v is not None:
        assert re.search(r'<hp:run charPrIDRef="\d+"/>', parts[k]), (r, c)
        parts[k] = re.sub(r'<hp:run charPrIDRef="(\d+)"/>', lambda m: '<hp:run charPrIDRef="%s"><hp:t>%s</hp:t></hp:run>' % (m.group(1), escape(v)), parts[k], count=1)
        parts[k] = re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>', '', parts[k], flags=re.S)
    if r <= 3: parts[k] = re.sub(r'(<hp:cellSz width="\d+" height=")\d+', lambda m: m.group(1) + str(H), parts[k])
t2 = '<hp:tc '.join(parts)
t2 = re.sub(r'(<hp:sz width="48190" widthRelTo="ABSOLUTE" height=")\d+', lambda m: m.group(1) + str(2200 * 2 + H * 3), t2, count=1)
pe = x.index('</hp:p>', b) + len('</hp:p>')                                   # 표를 담은 문단의 끝
tail = re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>', '', x[b:pe], flags=re.S)
j = x.index('산정 근거 규정은 붙임 4 참조'); pa = x.rfind('<hp:p ', 0, j); pb = x.index('</hp:p>', j) + len('</hp:p>')
note = re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>', '', re.sub(r'<hp:t>.*?</hp:t>', '<hp:t>%s</hp:t>' % escape(NOTE), x[pa:pb]), flags=re.S)
x = x[:a] + t2 + tail + note + x[pe:]
import xml.dom.minidom; xml.dom.minidom.parseString(x.encode('utf8'))
with zipfile.ZipFile(OUT, 'w') as zo:
    for it in z.infolist():
        d = x.encode('utf8') if it.filename == 'Contents/section0.xml' else z.read(it.filename)
        ni = zipfile.ZipInfo(it.filename, it.date_time); ni.compress_type = it.compress_type; ni.create_system = it.create_system; ni.external_attr = it.external_attr
        zo.writestr(ni, d)
print('저장', OUT)
