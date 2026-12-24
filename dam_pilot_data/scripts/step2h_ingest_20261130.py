#!/usr/bin/env python3
"""STEP 2H: 2026-12-23에 추가로 받은 자료(01_raw/update_20261130)를 기존과 같은 형식으로 옮긴다. stdlib만 사용.
값은 원자료 그대로 옮기고 바꾸거나 채우지 않는다. 기존 파일(approval_records_clean.csv, hydr_H_wide)은 건드리지 않는다.

 측정자료  hydro/*.xlsx (K-water 수문현황 시간별, 댐 4개, 2026-09-28 00시 ~ 2026-11-30 23시)
   → 03_normalized/kwater_mywater_hydr_H_update_20261130.csv.gz   (hydr_H_wide와 같은 열)
   시각: 화면의 'MM-DD HH시'(00~23시)를 기존 라벨 YYYYMMDDHH(01~24시)로 옮긴다. 화면의 00시 = 전날 24시.
         (근거: 겹치는 2026-09-28 하루의 값을 기존 자료와 대조해 확인함. 아래 check()가 다시 확인한다.)
   기존 자료에 이미 있는 시각(라벨 2026092823까지)은 옮기지 않는다.
 승인 자료  approval/*.csv (data.go.kr 15173078, 2010-07-16 ~ 2026-09-10, 전 시설 5,846행)
   → 03_normalized/approval_records_clean_v2.csv, approval_preprocess_log_v2.csv, approval_seq_map_v1_v2.csv
   열 이름은 기존에 맞춘다(승인일시→승인년월일시분, 방류시작일시→방류시작시간, 방류량→접수방류량). 새 열: 방류종료시간, 승인번호, 접수번호.
   시각은 '2010-07-17 5:00'을 '2010-07-17 05:00'으로 자릿수만 맞춘다. 댐 4개의 관측소명은 기존 표기(충주, 소양강, 횡성, 광동)로 맞추고 원문은 관측소명_원문에 둔다.
   중복: 순차번호를 뺀 모든 값이 같은 행만 뒤의 것을 뺀다(기존 step2f와 같은 원칙. 새 파일은 승인번호가 있어 비교하는 열이 늘었다).
   새 파일은 순차번호를 새로 매겼다. 기존 순차번호와의 대응은 approval_seq_map_v1_v2.csv에 둔다.
사용: python3 scripts/step2h_ingest_20261130.py
"""
import collections, csv, glob, gzip, hashlib, os, re, zipfile
import xml.etree.ElementTree as ET

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); N = os.path.join(ROOT, '03_normalized'); RAW = os.path.join(ROOT, '01_raw', 'update_20261130')
DAMS = {'1003110': '충주', '1012110': '소양강', '1006110': '횡성', '1001210': '광동'}
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
LOG = {r['파일 이름']: r for r in csv.DictReader(open(os.path.join(RAW, '수집기록.csv'), encoding='utf-8-sig'))}


def xlsx_rows(path):
    """첫 시트의 행을 값의 목록으로. 문자열은 sharedStrings에서 찾는다."""
    z = zipfile.ZipFile(path)
    ss = [''.join(t.text or '' for t in si.iter(NS + 't')) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS + 'si')]
    for row in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(NS + 'row'):
        out = {}
        for c in row.iter(NS + 'c'):
            v = c.find(NS + 'v')
            if v is not None:
                out[re.match(r'[A-Z]+', c.get('r')).group()] = ss[int(v.text)] if c.get('t') == 's' else v.text
        yield out


def label(year, s):
    """'09-28 00시' → '2026092724' (00시는 전날 24시)."""
    from datetime import date, timedelta
    m = re.fullmatch(r'(\d\d)-(\d\d) (\d\d)시', s); d = date(year, int(m.group(1)), int(m.group(2))); h = int(m.group(3))
    if h == 0:
        d -= timedelta(days=1); h = 24
    return '%04d%02d%02d%02d' % (d.year, d.month, d.day, h)


def hydro():
    old = {}
    for f in ('kwater_mywater_hydr_H_wide.csv.gz', 'kwater_mywater_hydr_H_aligned_wide.csv.gz'):
        for r in csv.DictReader(gzip.open(os.path.join(N, f), 'rt', encoding='utf-8-sig')):
            if r['DAM_CD'] in DAMS and r['SDATE_raw'] >= '2026092700':
                old.setdefault((r['DAM_CD'], r['SDATE_raw']), r)
    cols = ['source_file', 'retrieval_time_utc', 'param1_resolution', 'DAM_CD', 'SDATE_raw', 'DATA1_수위(EL.m)', 'DATA2_저수량(MCM)', 'DATA3_강우량(mm)',
            'DATA4_유입량(CMS)', 'DATA5_source_label_unknown', 'DATA6_총방류량(CMS)', 'DATA7_저수율(%)']
    out, same, differ = [], 0, []
    for path in sorted(glob.glob(os.path.join(RAW, 'hydro', '*.xlsx'))):
        b = os.path.basename(path); code = b.split('_')[0]; rows = list(xlsx_rows(path))
        assert [rows[2].get(c) for c in 'ABCDEFG'] == ['일시', '수위(EL.m)', '저수량(백만㎥)', '저수율(%)', '강우량(mm)', '유입량(㎥/s)', '총방류량(㎥/s)'], b
        for r in rows[3:]:
            lab = label(2026, r['A'])
            new = {'source_file': '01_raw/update_20261130/hydro/' + b, 'retrieval_time_utc': LOG['hydro/' + b]['받은 시각'] + ' (KST, 수집기록)', 'param1_resolution': 'H', 'DAM_CD': code,
                   'SDATE_raw': lab, 'DATA1_수위(EL.m)': r.get('B', ''), 'DATA2_저수량(MCM)': r.get('C', ''), 'DATA3_강우량(mm)': r.get('E', ''), 'DATA4_유입량(CMS)': r.get('F', ''),
                   'DATA5_source_label_unknown': '', 'DATA6_총방류량(CMS)': r.get('G', ''), 'DATA7_저수율(%)': r.get('D', '')}
            o = old.get((code, lab))
            if o:                                                        # 겹치는 시각: 값이 같은지 보고, 옮기지는 않는다
                ok = all(abs(float(o[c]) - float(new[c])) < 1e-3 for c in cols[5:] if c != 'DATA5_source_label_unknown' and o[c] != '' and new[c] != '')
                same += ok; differ += [] if ok else [(code, lab)]
            else:
                out.append(new)
    out.sort(key=lambda r: (r['DAM_CD'], r['SDATE_raw']))
    with gzip.open(os.path.join(N, 'kwater_mywater_hydr_H_update_20261130.csv.gz'), 'wt', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)
    print('측정자료: 옮긴 행 %d | 기존과 겹쳐 옮기지 않은 시각 %d (값이 같음 %d, 다름 %d)' % (len(out), same + len(differ), same, len(differ)))
    for c in DAMS:
        x = [r['SDATE_raw'] for r in out if r['DAM_CD'] == c]
        print('  %s댐: %d행, 라벨 %s ~ %s, 빈 값 %d' % (DAMS[c], len(x), min(x), max(x), sum(1 for r in out if r['DAM_CD'] == c for k in cols[5:] if k != 'DATA5_source_label_unknown' and r[k] == '')))
    assert not differ, differ


def approval():
    path = glob.glob(os.path.join(RAW, 'approval', '*.csv'))[0]; raw = open(path, 'rb').read(); b = os.path.basename(path)
    rows = list(csv.DictReader(raw.decode('cp949').splitlines()))
    pad = lambda s: re.sub(r' (\d):', r' 0\1:', s.strip())
    keep, log, seen = [], [], {}
    cols = ['row_number_in_file', '순차번호', '관측소코드', '관측소명', '관측소명_원문', '승인년월일시분', '방류시작시간', '방류종료시간', '접수방류량', '접수일자', '비고', '승인번호', '접수번호',
            'source_organization', 'source_dataset_page_url', 'original_file_name', 'file_sha256', 'retrieval_time_kst(수집기록)', 'encoding_of_original(cp949)']
    for i, r in enumerate(rows, 1):
        code = r['관측소 코드'].strip()
        o = {'row_number_in_file': i, '순차번호': r['순차번호'].strip(), '관측소코드': code, '관측소명': DAMS.get(code, r['관측소명'].strip()), '관측소명_원문': r['관측소명'],
             '승인년월일시분': r['승인일시'].strip(), '방류시작시간': pad(r['방류시작일시']), '방류종료시간': pad(r['방류종료일시']), '접수방류량': r['방류량'].strip(), '접수일자': r['접수일자'].strip(),
             '비고': r['비고'], '승인번호': r['승인번호'].strip(), '접수번호': r['접수번호'].strip(), 'source_organization': '기후에너지환경부 한강홍수통제소',
             'source_dataset_page_url': 'https://www.data.go.kr/data/15173078/fileData.do', 'original_file_name': b, 'file_sha256': hashlib.sha256(raw).hexdigest(),
             'retrieval_time_kst(수집기록)': LOG['approval/' + b]['받은 시각'], 'encoding_of_original(cp949)': 'cp949'}
        k = tuple(o[c].strip() for c in ('관측소코드', '승인년월일시분', '방류시작시간', '방류종료시간', '접수방류량', '접수일자', '비고', '승인번호', '접수번호'))
        if k in seen:
            log.append({'removed_seq': o['순차번호'], 'kept_seq': seen[k], '관측소명': o['관측소명'], '승인일': o['승인년월일시분'], '방류시작시간': o['방류시작시간'],
                        'reason': '값이 모두 같은 중복 행(순차번호만 다름): 첫 행만 유지'})
        else:
            seen[k] = o['순차번호']; keep.append(o)
    with open(os.path.join(N, 'approval_records_clean_v2.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(keep)
    with open(os.path.join(N, 'approval_preprocess_log_v2.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['removed_seq', 'kept_seq', '관측소명', '승인일', '방류시작시간', 'reason']); w.writeheader(); w.writerows(log)
    print('승인 자료: 전체 %d, 유지 %d, 중복 제거 %d %s' % (len(rows), len(keep), len(log), dict(collections.Counter(x['관측소명'] for x in log))))
    four = [r for r in keep if r['관측소코드'] in DAMS]
    for c, n in DAMS.items():
        x = sorted(r['승인년월일시분'] for r in four if r['관측소코드'] == c); print('  %s댐: %d건, %s ~ %s' % (n, len(x), x[0], x[-1]))
    # 기존 순차번호와의 대응(댐 4개). 댐·승인일·방류시작·방류량이 같고 비고가 같은 행(쉼표와 공백의 차이는 무시)
    sq = lambda s: re.sub(r'[\s,]+', '', s)
    idx = collections.defaultdict(list)
    for r in four:
        idx[(r['관측소코드'], r['승인년월일시분'], r['방류시작시간'], r['접수방류량'], sq(r['비고']))].append(r['순차번호'])
    old = [r for r in csv.DictReader(open(os.path.join(N, 'approval_records_clean.csv'), encoding='utf-8-sig')) if r['관측소코드'] in DAMS]
    m, used = [], set()
    for o in old:
        c = [s for s in idx[(o['관측소코드'], o['승인년월일시분'], pad(o['방류시작시간']), o['접수방류량'].strip(), sq(o['비고']))] if s not in used]
        m.append({'v1_순차번호': o['순차번호'], 'v2_순차번호': c[0] if c else '', '관측소코드': o['관측소코드'], '승인일': o['승인년월일시분'], '후보 수': len(c)})
        used |= set(c[:1])
    with open(os.path.join(N, 'approval_seq_map_v1_v2.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(m[0].keys())); w.writeheader(); w.writerows(m)
    print('  기존 %d건 가운데 새 파일에서 찾은 것 %d건, 못 찾은 것 %d건 | 기존에 없던 것 %d건' % (len(old), sum(1 for x in m if x['v2_순차번호']), sum(1 for x in m if not x['v2_순차번호']), len(four) - len(used)))


if __name__ == '__main__':
    hydro(); approval()
