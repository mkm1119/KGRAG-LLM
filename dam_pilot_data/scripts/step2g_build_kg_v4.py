#!/usr/bin/env python3
"""STEP 2G: KG v4 구축(2026-10 방법론 재정리 기준). 4개 댐, stdlib만 사용.

v2(step2b)·v3(step2d)와 다른 점: (1) 변경 승인→원 승인 Operation 추정 연결(authorizes 12건) 없음, (2) Approval→Dam 관계 concernsDam을 승인의 관측소코드=댐 코드로 직접 연결, (3) 별표3은 현행 1개 판만, 문서 저장소의 조회 키는 sourceLocator(chunkId 폐지), (4) operationTime은 비고 시각 또는 방류시작시간(측정값 보정 없음).

KG에는 의미·관계·근거 위치만 넣고, 시계열 수치(Measurement Store)와 규정 원문(Document Store)은 밖에 둔다.
입력: 승인 CSV, step2_operation_from_remarks 산출물, criterion_list.csv, 연계운영규정 XML, MyWater 일자료(댐 유형)
출력(03_normalized): kgv4_entities / kgv4_properties / kgv4_relations / kgv4_provenance / kgv4_documents (CSV)
"""
import csv, gzip, os, re, sys, collections
import xml.etree.ElementTree as ET

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
N = os.path.join(ROOT, '03_normalized')
LAW_XML = os.path.join(ROOT, '01_raw/Law/admrul_2100000282102_댐과보등의연계운영규정_현행20260708.xml')

# 승인 파일의 관측소명 -> (KG 댐 이름, 시설 코드). 5개 댐은 승인 파일과 K-water 코드가 같다(동일시설 확정은 REVIEW_REQUIRED).
DAMS = {'충주': ('충주댐', '1003110'), '소양강': ('소양강댐', '1012110'),
        '횡성': ('횡성댐', '1006110'), '광동': ('광동댐', '1001210')}
HMS_VARS = [('수위', 'DATA1_수위(EL.m)'), ('저수량', 'DATA2_저수량(MCM)'), ('강우량', 'DATA3_강우량(mm)'),
            ('유입량', 'DATA4_유입량(CMS)'), ('총방류량', 'DATA6_총방류량(CMS)'), ('저수율', 'DATA7_저수율(%)')]


V5 = '--v5' in sys.argv            # --v5: 2026-12에 추가로 받은 자료(승인 2026-09-10까지, 측정 2026-11-30까지)로 만든다. 온톨로지와 규칙은 v4와 같고 출력 이름만 kgv5_*
KG = 'kgv5' if V5 else 'kgv4'
APR_FILE = 'approval_records_clean_v2.csv' if V5 else 'approval_records_clean.csv'
OPS_FILE = 'operation_from_remarks_v2.csv' if V5 else 'operation_from_remarks_5dams.csv'
APR_TITLE = '기후에너지환경부 한강홍수통제소 댐방류승인 정보' if V5 else '환경부 한강홍수통제소 홍수예보 댐방류승인'
MEAS_FILES = '03_normalized/kwater_mywater_hydr_H_wide.csv.gz' + (' + kwater_mywater_hydr_H_aligned_wide.csv.gz + kwater_mywater_hydr_H_update_20261130.csv.gz' if V5 else '')


def rd(p):
    return list(csv.DictReader(open(os.path.join(N, p), encoding='utf-8-sig')))


def iso(s):
    s = s.strip()
    return s.replace(' ', 'T') if s else ''


def main():
    ent, props, rels, prov = [], [], [], []

    def E(eid, cls, label):
        ent.append((eid, cls, label))

    def P(eid, name, val, dtype='string'):
        props.append((eid, name, val, dtype))

    def R(s, r, o, rule, origin, note=''):
        rels.append((s, r, o, rule, origin, note))

    def V(item, kind, src, loc, rule, origin, note=''):
        prov.append((item, kind, src, loc, rule, origin, note))

    # ---- Dam
    types = {}
    for i, r in enumerate(csv.DictReader(gzip.open(os.path.join(N, 'kwater_mywater_period_daily_long.csv.gz'), 'rt', encoding='utf-8-sig'))):
        types.setdefault(r['DAM_CD'], r['DAM_BO_NM_source'])
    code2dam = {}
    for ap_name, (nm, code) in DAMS.items():
        eid = 'DAM:' + code
        code2dam[code] = eid
        E(eid, 'Dam', nm)
        P(eid, 'damName', nm)
        P(eid, 'damType', types.get(code, ''))
        V(eid, 'entity', '03_normalized/kwater_mywater_period_daily_long.csv.gz', 'DAM_CD=' + code, 'MR-DAM', 'real',
          '댐 유형은 K-water 원문(DAM_BO_NM_source) 그대로; 승인 파일과 코드 일치(동일시설 REVIEW_REQUIRED)')

    # ---- Evidence: 측정자료(댐별), 규정(별표3)
    for ap_name, (nm, code) in DAMS.items():
        eid = 'EVI:KW:' + code
        E(eid, 'EvidenceSource', 'K-water MyWater 수문자료 ' + nm)
        P(eid, 'sourceTitle', 'K-water MyWater 수문 시간자료')
        P(eid, 'sourceType', '측정자료')
        P(eid, 'sourceLocator', 'DAM_CD=%s %s 시간별 자료' % (code, nm))
        V(eid, 'entity', MEAS_FILES, 'DAM_CD=' + code, 'MR-EVI-KW', 'real')
    law_id = 'EVI:LAW:별표3'
    E(law_id, 'EvidenceSource', '댐과 보 등의 연계운영규정 별표3')
    P(law_id, 'sourceTitle', '댐과 보 등의 연계운영규정 (기후에너지환경부 훈령 제42호, 시행 2026-07-08)')
    P(law_id, 'sourceType', '규정')
    P(law_id, 'sourceLocator', '별표 3')
    V(law_id, 'entity', '01_raw/Law/admrul_2100000282102_댐과보등의연계운영규정_현행20260708.xml', '별표3', 'MR-EVI-LAW', 'real')

    # ---- HydrometeorologicalState: 댐 x 변수 (stationCode는 K-water 시설 코드; 강우량도 댐 단위 값)
    for ap_name, (nm, code) in DAMS.items():
        for var, col in HMS_VARS:
            hid = 'HMS:%s:%s' % (code, var)
            E(hid, 'HydrometeorologicalState', '%s_%s' % (nm, var))
            P(hid, 'variableType', var)
            P(hid, 'stationCode', code)
            R('DAM:' + code, 'hasHydrometeorologicalState', hid, 'MR-HMS', 'real')
            R(hid, 'supportedBy', 'EVI:KW:' + code, 'MR-SUP-HMS', 'real')
            V(hid, 'entity', MEAS_FILES, col, 'MR-HMS', 'real',
              'stationCode는 댐 단위 시설 코드(관측소 코드 아님)')

    # ---- Approval + Evidence(승인자료, 순차번호별)
    aps = [r for r in rd(APR_FILE) if r['관측소명'] in DAMS]
    for r in aps:
        seq, nm = r['순차번호'], r['관측소명']
        aid, evid = 'APR:' + seq, 'EVI:AP:' + seq
        parts = ['방류시작 ' + r['방류시작시간'].strip(), '접수방류량 %s㎥/s' % r['접수방류량'].strip()]
        if V5 and r['방류종료시간'].strip():                     # v5: 새 승인 자료에 방류 종료 시각이 있어 승인 내용에 함께 적는다
            parts.insert(1, '방류종료 ' + r['방류종료시간'].strip())
        if r['비고'].strip():
            parts.append('비고: ' + re.sub(r'\s+', ' ', r['비고'].strip()))
        E(aid, 'Approval', '승인 %s (%s)' % (seq, DAMS[nm][0]))
        P(aid, 'approvalTime', r['승인년월일시분'][:10], 'date')
        P(aid, 'approvalContent', '; '.join(parts))
        E(evid, 'EvidenceSource', '한강홍수통제소 댐방류승인 순차번호 ' + seq)
        P(evid, 'sourceTitle', APR_TITLE)
        P(evid, 'sourceType', '승인자료')
        P(evid, 'sourceLocator', '순차번호 ' + seq)
        R(aid, 'supportedBy', evid, 'MR-SUP-APR', 'real')
        R(aid, 'concernsDam', code2dam[r['관측소코드']], 'MR-APR-DAM', 'real', '승인 레코드의 관측소코드 = 댐 코드(DAM_CD)')
        V(aid, 'entity', '03_normalized/' + APR_FILE, 'row_number_in_file=' + r['row_number_in_file'],
          'MR-APR', 'real', '승인일은 날짜만 있음')
        V(evid, 'entity', '03_normalized/' + APR_FILE, '순차번호=' + seq, 'MR-EVI-AP', 'real')

    # ---- Operation: 승인 비고에서 분류한 행위 (연구용 구성, 실행 확인 아님)
    k = collections.Counter()
    opsrows = rd(OPS_FILE)
    ops_of = collections.defaultdict(list)
    for r in opsrows:
        if r['operation_created'] != 'Y':
            continue
        seq = r['순차번호']
        k[seq] += 1
        oid = 'OPR:%s:%d' % (seq, k[seq])
        ops_of[seq].append(oid)
        code = DAMS[r['댐']][1]
        E(oid, 'Operation', '%s %s (%s)' % (DAMS[r['댐']][0], r['operationType'], r['operationTime']))
        P(oid, 'operationType', r['operationType'])
        P(oid, 'operationTime', iso(r['operationTime']), 'datetime')
        R(oid, 'performedOnDam', 'DAM:' + code, 'MR-OPR-DAM', 'derived', '승인 행의 시설 코드')
        R('APR:' + seq, 'authorizes', oid, 'MR-AUTH', 'constructed', '같은 승인 행의 비고에서 분류한 행위(연구용 구성, 실행 확인 아님)')
        R(oid, 'supportedBy', 'EVI:AP:' + seq, 'MR-SUP-OPR', 'derived')
        V(oid, 'entity', '03_normalized/' + OPS_FILE, '순차번호=' + seq, r['rule'], 'derived(비고 분류)',
          '시각 출처: ' + r['time_source'])

    # ---- Criterion: 별표3 홍수기 제한수위 (테스트 댐에 해당하는 것)
    name2code = {v[0]: v[1] for v in DAMS.values()}
    for r in rd('criterion_list.csv'):
        fac = r['applies_to_facility_per_source'].strip()
        if fac not in name2code or '제한수위' not in r['criterion_type']:
            continue
        m = re.search(r"홍수기 제한수위 셀 원문='([\d\.]+)'", r['verbatim_text_or_value'])
        if not m:
            continue
        cid = 'CRI:' + r['criterion_id(연구용 임시ID)']
        E(cid, 'Criterion', fac + ' 홍수기 제한수위')
        P(cid, 'criterionType', '홍수기 제한수위')
        P(cid, 'criterionValue', m.group(1), 'decimal')
        P(cid, 'unit', r['unit'])
        R(cid, 'appliesToDam', 'DAM:' + name2code[fac], 'MR-CRI-DAM', 'name-match', '별표3 시설명 일치(코드 없음)')
        R(cid, 'supportedBy', law_id, 'MR-SUP-CRI', 'real')
        V(cid, 'entity', '03_normalized/criterion_list.csv', r['criterion_id(연구용 임시ID)'], 'MR-CRI', 'real',
          '별표3 해당 행(각주 표시 없음)')

    # ---- (v5) Criterion: 조문으로 정한 운영기준. 값이 숫자 하나가 아니어서 기준값과 단위는 두지 않고, 내용은 문서 저장소의 조문에서 읽는다
    #      적용 댐: 제3조 "이 규정은 별표1에 따른 시설간 연계운영 업무에 적용한다" + 별표1에 적힌 시설명(han_system_membership_byeolpyo1.csv)
    arts = []
    if V5:
        listed = ' '.join(r['facilities_verbatim'] for r in rd('han_system_membership_byeolpyo1.csv'))
        in_b1 = [nm for nm in name2code if nm in listed]
        title = {r['article']: r['article_title'] for r in rd('kgv4_law_articles.csv') if r['source_id'] == 'EVI:LAW:댐과보등의연계운영규정'}
        text = {r['article']: r['text'] for r in rd('kgv4_law_articles.csv') if r['source_id'] == 'EVI:LAW:댐과보등의연계운영규정'}
        doc_title = '댐과 보 등의 연계운영규정 (기후에너지환경부 훈령 제42호, 시행 2026-07-08)'
        for r in rd('criterion_list.csv'):
            art = r['locator_in_document'].strip()
            if not art.startswith('제') or '별표1 참조' not in r['applies_to_facility_per_source']:
                continue
            ctype = '홍수기 기간' if art == '제2조' else title[art].replace(' 등', '')   # 기준 종류는 조문의 제목 그대로. 제2조(정의)는 그 가운데 홍수기의 기간을 정한 호
            cid, evid = 'CRI:' + r['criterion_id(연구용 임시ID)'], 'EVI:LAW:' + art
            E(cid, 'Criterion', ctype)
            P(cid, 'criterionType', ctype)
            E(evid, 'EvidenceSource', '댐과 보 등의 연계운영규정 ' + art)
            P(evid, 'sourceTitle', doc_title); P(evid, 'sourceType', '규정'); P(evid, 'sourceLocator', art)
            R(cid, 'supportedBy', evid, 'MR-SUP-CRI', 'real')
            for nm in in_b1:
                R(cid, 'appliesToDam', 'DAM:' + name2code[nm], 'MR-CRI-DAM-B1', 'name-match', '제3조(별표1의 시설에 적용) + 별표1 시설명 일치')
            V(cid, 'entity', '03_normalized/criterion_list.csv', r['criterion_id(연구용 임시ID)'], 'MR-CRI-ART', 'real', '조문 단위의 기준. 기준 종류는 조문 제목')
            V(evid, 'entity', '01_raw/Law/admrul_2100000282102_댐과보등의연계운영규정_현행20260708.xml', art, 'MR-EVI-LAW', 'real')
            arts.append((art, doc_title, text[art]))

    # ---- 문서 저장소: 별표3 현행 1개 판(조회 키 = EvidenceSource.sourceLocator)
    root = ET.parse(LAW_XML).getroot()
    docs = []
    for b in root.iter('별표단위'):
        if (b.findtext('별표번호') or '').strip().lstrip('0') == '3':
            docs.append(('별표 3', '댐과 보 등의 연계운영규정 (기후에너지환경부 훈령 제42호, 시행 2026-07-08)', (b.findtext('별표제목') or '').strip() + '\n' + (b.findtext('별표내용') or '').strip()))
    docs += arts
    with open(os.path.join(N, KG + '_documents.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['sourceLocator', 'doc_title', 'text']); w.writerows(docs)

    def out(name, header, rows):
        with open(os.path.join(N, name), 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f); w.writerow(header); w.writerows(rows)

    out(KG + '_entities.csv', ['entity_id', 'class', 'label'], ent)
    out(KG + '_properties.csv', ['entity_id', 'property', 'value', 'datatype'], props)
    out(KG + '_relations.csv', ['subject', 'relation', 'object', 'rule', 'origin', 'note'], rels)
    out(KG + '_provenance.csv', ['item', 'kind', 'source_file', 'source_locator', 'rule', 'data_origin', 'note'], prov)
    print('entities', collections.Counter(c for _, c, _ in ent))
    print('relations', collections.Counter(r for _, r, _, _, _, _ in rels))
    print('documents', len(docs), 'properties', len(props))


if __name__ == '__main__':
    main()
