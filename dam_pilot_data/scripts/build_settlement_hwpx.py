#!/usr/bin/env python3
"""실적정산분 정산내역서(한글, hwpx). 총괄, 비목별 집행 내역, 증빙서류 목록, 영수증 붙임 쪽으로 구성한다.
서식과 표 함수는 build_trip_hwpx_1125.py의 것을 그대로 쓴다. 사용: python3 build_settlement_hwpx.py <서식 hwpx> <출력 hwpx>"""
import sys, os
TPL, OUT = sys.argv[1:3]
_here = os.path.dirname(os.path.abspath(__file__))
_code = open(os.path.join(_here, 'build_trip_hwpx_1125.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- 내용')[0]
_argv = sys.argv; sys.argv = ['x', TPL, '', '', '']; exec(_code); sys.argv = _argv

brk = lambda t: sec(t).replace('pageBreak="0"', 'pageBreak="1"', 1)          # 새 쪽에서 시작하는 소제목
B = ''                                                                        # 입력할 빈칸
TRIP = [('11. 26.~11. 27.', '신주영', 65270, 120000, 148959, 19600), ('11. 26.~11. 27.', '문경민', 49689, 80000, 95784, 0),
        ('11. 26.', '김장호', 37054, 0, 0, 19600), ('11. 26.', '황솔희', 24844, 40000, 0, 0)]
z_ = lambda n: won(n) if n else '-'
T = [sum(x[i] for x in TRIP) for i in range(2, 6)]; TT = sum(T)
trip_rows = [[x[0], x[1], z_(x[2]), z_(x[3]), z_(x[4]), z_(x[5]), won(sum(x[2:]))] for x in TRIP] + [['계', '4명'] + [won(v) for v in T] + [won(TT)]]
EV = [('여비', '출장계획서', '별도 서류 첨부'), ('여비', '여비지급내역서', '별도 서류 첨부'),
      ('여비', '숙박 영수증', '붙임 1'), ('여비', '국민대학교 여비규정, 여비 업무 처리 지침', '별도 서류 첨부(발췌는 붙임 4)'),
      ('인쇄비', '영수증', '붙임 2'), ('회의비', '회의 시행 품의', '별도 서류 첨부'),
      ('회의비', '영수증', '붙임 3')]
box = lambda n: table([W], [[dict(t=[''] * n)]])                             # 영수증을 붙이는 빈 상자


import re as _re, zipfile as _zip
import final_report_lib as _L
FIGDIR = os.path.join(_here, '..', '..', 'project_khnp', 'settlement_figs')


def pic(name, max_h=30000):
    """그림 한 장을 가운데 정렬 문단으로 넣는다(그림 파일은 저장할 때 BinData에 담는다)."""
    x = _L.PIC(os.path.join(FIGDIR, name), max_w=46000, max_h=max_h)
    body = _re.search(r'<hp:pic .*</hp:pic>', x, flags=_re.S).group(0)
    return '<hp:p id="%s" paraPrIDRef="28" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="7">%s<hp:t/></hp:run></hp:p>' % (rid(), body)


def add_pics(path):
    """저장한 hwpx에 넣은 그림 파일과 목록(manifest)을 더한다."""
    tmp = path + '.tmp'; zi = _zip.ZipFile(path); zo = _zip.ZipFile(tmp, 'w')
    for it in zi.infolist():
        d = zi.read(it.filename)
        if it.filename == 'Contents/content.hpf':
            items = ''.join('<opf:item id="%s" href="BinData/%s.png" media-type="image/png" isEmbeded="1"/>' % (b, b) for b, _ in _L.PICS)
            d = d.decode('utf8').replace('</opf:manifest>', items + '</opf:manifest>').encode('utf8')
        ni = _zip.ZipInfo(it.filename, it.date_time); ni.compress_type = it.compress_type; ni.create_system = it.create_system; ni.external_attr = it.external_attr
        zo.writestr(ni, d)
    for b, src_ in _L.PICS:
        zo.write(src_, 'BinData/%s.png' % b, compress_type=_zip.ZIP_DEFLATED)
    zo.close(); zi.close(); os.replace(tmp, path)


def attach(no, name, items):
    return ''.join([brk('붙임 %d. %s' % (no, name))] + [x for it in items for x in (dot(it), box(15))])


doc = ''.join([
    title(['『댐 운영 의사결정 프레임워크 구축 자문 용역』', '실적정산분 정산내역서']),
    sec('정산 총괄'),
    dot('용역비 산출내역서의 직접경비 항목별 집행 실적, 단위: 원'),
    grid([12040, 12050, 12050, 12050], ['비목', '계약금액', '집행 실적', '차액'], [
        ['여비', won(700800), won(TT), won(700800 - TT)],
        ['인쇄비', won(980000), B, B],
        ['회의비', won(1250000), B, B],
        ['계', won(2930800), B, B]], total=True),
    note('※ 인건비는 확정분으로 정산 대상에서 제외'),
    sec('여비 집행 내역'),
    dot('출장지: 한국수력원자력(주) 한강수력본부(강원특별자치도 춘천시), 용무: 용역 수행 결과 발표 및 실무 협의'),
    grid([9400, 6000, 6400, 6600, 6600, 6000, 7190], ['출장일자', '출장자', '일비', '식비', '숙박비', '운임', '계'], trip_rows, total=True),
    note('※ 국민대학교 여비규정과 여비 업무 처리 지침에 따라 산정하고, 4명 합계가 계약금액을 넘는 금액은 일비에서 감액'),
    note('※ 출장자별 산출내역과 감액 금액, 감액 사유는 여비지급내역서 참조'),
    note('※ 산정 근거 규정은 붙임 4 참조'),
    sec('인쇄비 집행 내역'),
    grid([7500, 17000, 9000, 6000, 8690], ['일자', '내용', '규격·매수', '부수', '금액'], [[B] * 5, [B] * 5, ['계', B, B, B, B]], total=True),
    sec('회의비 집행 내역'),
    grid([7500, 17000, 9000, 6000, 8690], ['회의일자', '회의명(안건)', '장소', '참석 인원', '금액'], [[B] * 5, [B] * 5, [B] * 5, ['계', B, B, B, B]], total=True),
    brk('증빙서류 목록'),
    grid([5000, 7000, 24000, 12190], ['번호', '비목', '서류명', '첨부 방법'], [[str(i + 1), a, b, c] for i, (a, b, c) in enumerate(EV)], left=(2,)),
    note('※ 영수증은 붙임 쪽에 붙이고, 품의 문서와 규정은 별도 서류로 번호 순서에 따라 첨부'),
    attach(1, '여비 영수증', ['숙박 영수증(신주영)', '숙박 영수증(문경민)']),
    attach(2, '인쇄비 영수증', ['인쇄비 영수증']),
    attach(3, '회의비 영수증', ['회의비 영수증 1', '회의비 영수증 2', '회의비 영수증 3', '회의비 영수증 4']),
    brk('붙임 4. 여비 산정 근거 규정'),
    dot('국민대학교 여비규정(2024. 3. 14. 개정) [별표 1] 여비 지급 구분표'), pic('rule_b1.png', 27000),
    dot('국민대학교 여비규정 [별표 2] 국내 여비 정액표'), pic('rule_b2.png', 30000),
    dot('국민대학교 여비규정 제17조(교통비)'), pic('rule_a17.png'),
    dot("여비 업무 처리 지침('25. 11. 1. 시행) 제4조~제6조"), pic('jichim_5_6.png'),
    dot('여비 업무 처리 지침 (별표 1) 국내 출장비 지급 기준'), pic('jichim_b1.png'),
])
save(OUT, doc, '『댐 운영 의사결정 프레임워크 구축 자문 용역』\r\n실적정산분 정산내역서\r\n')
add_pics(OUT)
