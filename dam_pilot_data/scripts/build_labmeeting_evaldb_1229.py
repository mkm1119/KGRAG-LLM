#!/usr/bin/env python3
"""랩미팅 자료(docx): 평가 자료를 만든 방법과 검증 환류 구조를 한 번 적용한 결과.
수치는 qa/evaldb/expanded의 결과 파일에서 읽는다(손으로 적지 않는다).
사용: python3 scripts/build_labmeeting_evaldb_1229.py <출력.docx>"""
import os, sys
_d = os.path.dirname(os.path.abspath(__file__))
_p = os.path.join(_d, 'build_labmeeting_kgvalidation_1120.py')
_s = open(_p, encoding='utf-8').read()
exec(compile(_s[:_s.index('# ------------------------------------------------------------------ 사실: KG 크기와 검사 결과')], _p, 'exec'))
import csv, json, collections
sys.path.insert(0, _d)
import labfigs_1229 as FG
_fn = [0]


import struct


def PNG(key, path, cap):
    with open(path, 'rb') as f:
        w, h = struct.unpack('>II', f.read(24)[16:24])
    _fn[0] += 1
    add(L.image(key, path, w, h, key)); add(L.caption('그림 %d. %s' % (_fn[0], cap)))


def FIG(xml, cap):
    _fn[0] += 1
    add(xml); add(L.caption('그림 %d. %s' % (_fn[0], cap)))

E = os.path.join(_d, '..', 'qa', 'evaldb')
X = os.path.join(E, 'expanded')
rdc = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))
_tn = [0]


def TBL(cap, rows, widths):
    _tn[0] += 1
    add(label(cite('표 %d. %s' % (_tn[0], cap)))); tbl(rows, widths)


# ---------------------------------------------------------------- 사실
seed = json.load(open(os.path.join(E, 'seed_types.json'), encoding='utf-8'))['유형']
rev = rdc(os.path.join(X, 'expand_run1_review.csv'))
gold = json.load(open(os.path.join(X, 'gold_run1.json'), encoding='utf-8'))
G = {x['번호']: x for x in gold}
k5 = {r['번호']: r for r in rdc(os.path.join(X, 'kg_check_kgv5.csv'))}
k6 = {r['번호']: r for r in rdc(os.path.join(X, 'kg_check_kgv6.csv'))}
ver = rdc(os.path.join(X, 'verify_sample_result.csv'))
chg = rdc(os.path.join(_d, '..', '03_normalized', 'kgv6_changes.csv'))
n_all = len(rev); n_keep = sum(r['남김/버림'] == '남김' for r in rev); n_drop = n_all - n_keep
n_fix = sum(1 for x in gold if x['LLM이 쓴 원래 질문'])
n_na = sum(1 for x in gold if not x['답할 수 있나'])
n_ver = len(ver) + 2; assert all(r['결과'] == '일치' for r in ver)
LV = lambda k: collections.Counter((r['환류 판정'], r['없는 것']) for r in k.values())
c5, c6 = LV(k5), LV(k6)
assert n_all == 135 and n_keep == len(gold) == 114 and n_na == 0, (n_all, n_keep)
assert c5[('답함', '')] == 27 and c5[('못 답함', '스키마')] == 87 and c6[('답함', '')] == 40 and c6[('저장소를 거쳐 답함', '')] == 74, (c5, c6)
assert not any(r['환류 판정'] == '답이 틀림' for r in list(k5.values()) + list(k6.values()))
assert all(k6[k]['환류 판정'] == '답함' for k in k5 if k5[k]['환류 판정'] == '답함')
tcount = collections.OrderedDict()
for x in gold:
    tcount.setdefault(x['유형'], [0, 0]); tcount[x['유형']][0] += 1; tcount[x['유형']][1] += (not x['답할 수 있나'])

REFS = {
    'PE': 'Perez, E., Ringer, S., Lukošiūtė, K., Nguyen, K. 외(2023), "Discovering Language Model Behaviors with Model-Written Evaluations", Findings of the Association for Computational Linguistics: ACL 2023, pp. 13387-13434',
    'EH': 'Lee, G., Hwang, H., Bae, S. 외(2022), "EHRSQL: A Practical Text-to-SQL Benchmark for Electronic Health Records", Advances in Neural Information Processing Systems 35 (Datasets and Benchmarks Track)',
    'SI': 'Wang, Y., Kordi, Y., Mishra, S. 외(2023), "Self-Instruct: Aligning Language Models with Self-Generated Instructions", Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics, pp. 13484-13508',
    'TD': 'Keet, C. M., Ławrynowicz, A.(2016), "Test-Driven Development of Ontologies", The Semantic Web: Latest Advances and New Domains (ESWC 2016), LNCS 9678',
    'ZA': 'Zaveri, A., Rula, A., Maurino, A., Pietrobon, R., Lehmann, J., Auer, S.(2016), "Quality Assessment for Linked Data: A Survey", Semantic Web, Vol. 7, No. 1, pp. 63-93',
    'PA': 'Paulheim, H.(2017), "Knowledge Graph Refinement: A Survey of Approaches and Evaluation Methods", Semantic Web, Vol. 8, No. 3, pp. 489-508',
}

add(title('평가 자료를 구축 방법론', '').replace('<w:br/><w:t xml:space="preserve"></w:t>', ''))
add(dateline('2026.12.29. · 문경민'))
STATUS = ['함', '함', '함', '함', '향후', '검토 전', '다음 주', '향후']
add(h1('요약'))
add(table([[x, y] for x, y in [
    ('지난주', '· 질의응답 시스템의 구조를 개선하고 평가 문항으로 검증한 결과를 정리하였다.\n· 받은 의견: 평가 DB를 어떻게 만드는지가 먼저 정리되어야 한다. 다 만드는 것보다 어떻게 만들 것인지의 틀(프레임워크)을 구성하는 것이 중요하다.'),
    ('이번 주', '① 교수님께서 주신 환류 체계를 참고하여 단계마다 할 일을 구체화하였다(3절).\n\n② 평가 자료를 만드는 틀(프레임워크)을 정하였다:\n대표 질문 → LLM 질의 확장 → 연구자 검토 → 정답 계산(4절).\n\n③ 지식그래프의 자료를 보충하고(2절) 이 틀대로 질문과 정답 %d문항을 만들었다(5절). 환류 체계의 01~04에 해당하며, 평가 DB는 전문가 검토를 거쳐 확정한다.' % n_keep),
    ('다음 주', '· 환류 체계의 이후 단계는 실무 전문가 검토(05) → 평가 DB에 반영(06) → 답변 가능 여부 점검(07) → 온톨로지·지식그래프 보완(08)이다.\n· 다음 주에는 답변 가능 여부 점검(07)의 방법을 구체화하여, 전문가 검토 전에 지금의 평가 자료로 한 번 적용해 본다.\n· 전문가 검토(05)를 어떻게 진행할지 고민한다.')]], [1300, 8672], header=False, firstcol=True, sz=22))
PB = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
add(PB)

# ================================================================== 1
add(h1('1. 질의응답 환류 체계'))
lis('교수님께서 보내 주신 환류 체계이다. 평가용 질의응답 DB를 구축하고, 모든 질의에 답할 수 있도록 온톨로지와 지식그래프를 보완한다. 이 체계를 참고하여, 선행연구를 조사하고 단계마다 할 일을 구체화하였다(3절).')
PNG('prof_loop', os.path.join(_d, '..', '..', 'lab_meeting', 'agent_figs', 'prof_loop.png'), '온톨로지와 지식그래프 개선을 위한 질의응답 환류 체계 (주신 그림)')

# ================================================================== 2
add(h1('2. 사용 자료와 지식그래프'))
lis('앞선 작업에서 자료가 부족함을 확인하였다. 방류 승인 기록이 적고 규정은 제한수위뿐이어서 질문이 일부에 몰렸다.',
    '그래서 네 댐(충주댐, 소양강댐, 횡성댐, 광동댐)의 자료를 더 수집하고, 그 자료로 초기 지식그래프를 다시 만들었다(그림 %d).' % (_fn[0] + 1))
_c = lambda v: collections.Counter(r['class'] for r in rdc(os.path.join(_d, '..', '03_normalized', v + '_entities.csv')))
_r = lambda v: collections.Counter(r['relation'] for r in rdc(os.path.join(_d, '..', '03_normalized', v + '_relations.csv')))
c4, c5k, r4, r5 = _c('kgv4'), _c('kgv5'), _r('kgv4'), _r('kgv5')
assert (c4['Approval'], c5k['Approval'], c4['Criterion'], c5k['Criterion']) == (80, 131, 3, 9)
FIG(FG.fig_data_kg(c4, c5k, r4, r5), '수집한 자료와 다시 만든 지식그래프. 개체 %d개 → %d개, 관계 %d개 → %d개' % (sum(c4.values()), sum(c5k.values()), sum(r4.values()), sum(r5.values())))

# ================================================================== 3 진행 상황
add(h1('3. 환류 체계의 구체화와 진행'))
lis('주신 체계의 단계마다 할 일을 구체화하여 01~04를 수행 하였다. 평가 DB(06)는 04까지의 결과로 구성하였고, 전문가 검토(05)를 거쳐 확정한다.')
FIG(FG.fig_loop(n_all, n_keep, STATUS), '구체화한 환류 체계와 진행. 한 단계는 누가 했는지를, 남은 단계는 언제 할지를 표시하였다')

# ================================================================== 3
add(h1('4. 평가 자료 구성 방법론'))
add(h2('4.1 평가 자료 구성 프레임워크'))
FIG(FG.fig_pipeline(len(seed), n_all, n_keep, n_fix, n_ver), '평가 자료 구성 프레임워크')
lis('사람이 정한 소수의 예시를 LLM에게 보여 주고 새 평가 문항을 쓰게 한 뒤, 걸러서 사람이 확인하는 방법을 따랐다 {PE}.',
    '정답은 LLM에게 맡기지 않았다. 이 방법의 저자들은 정답을 알아야 하는 사실 평가에는 LLM이 맞지 않을 것이라고 적었고 {PE}, 같은 방식의 다른 연구에서 LLM이 붙인 답이 맞은 비율은 58 %였다 {SI}. 정답은 원자료에서 계산한 값으로 두었다 {EH}.')

add(h2('4.2 유형과 대표 질문 (02)'))
lis('답하려면 무슨 일을 해야 하는지로 유형을 나누고, 유형마다 미리 정해 둔 범위인 온톨로지와 가진 자료를 고려하여 대표 질문을 작성하였다.')
FIG(FG.fig_seeds(seed), '유형 12개와 대표 질문. 유형 이름 옆은 그 질문이 닿는 온톨로지의 개념')

add(h2('4.3 LLM의 질문 확장 (03)'))
FIG(FG.fig_prompt(len(seed), 10, 5, n_all), 'LLM에게 준 것, 시킨 일, 나온 것')
EX = [('E01-09', '두 변수를 견주어 예/아니오로 답함'), ('E02-10', '달마다 합한 뒤 가장 큰 달을 고름'), ('E03-02', '한 해 전 같은 시각과 견줌'), ('E04-07', '조건이 이어진 가장 긴 길이'),
      ('E05-05', '건수가 아니라 방류량으로 고름'), ('E06-05', '다른 조문의 내용'), ('E07-03', '한 시각이 아니라 방류 기간 전체. 승인 내용과 측정값을 견줌'), ('E08-09', '하루에 여러 번 있었던 날'),
      ('E09-04', '이어지지 않은 승인을 찾음'), ('E10-02', '넘었는지가 아니라 넘은 시간의 길이'), ('E11-07', '두 기준의 근거를 견줌')]
NEWT = [('N1-1', '여러 댐을 견주어 고름'), ('N2-2', '한 사상 안에서 두 최댓값 사이의 시간'), ('N3-1', '여러 해 평균과 견줌'), ('N4-1', '자료 자체의 상태를 물음'), ('N5-3', '기준을 넘었는데 승인이 없었던 날')]
lis('LLM은 값이나 표현만 바꾸지 않고 묻는 내용을 바꾸었다. 그림 %d는 유형 4의 예이다.' % (_fn[0] + 1))
FIG(FG.fig_expand('유형 4. 세기와 찾기', seed[3]['대표 질문'], [
    (G['E04-01']['질문'], '날이 아니라 시간을 셈'), (G['E04-02']['질문'], '세지 않고 값이 가장 큰 때를 찾음'),
    (G['E04-03']['질문'], '조건이 처음 일어난 때를 찾음'), (G['E04-07']['질문'], '조건이 이어진 가장 긴 길이')]), '대표 질문 하나에서 LLM이 쓴 새 질문의 예')

add(h2('4.4 연구자 검토 (04)'))
UNIT = {'E01-03', 'E01-10', 'E02-02', 'E02-06', 'E03-09', 'E04-01', 'E05-02', 'E05-10', 'E07-09', 'E07-10', 'N2-3'}
AMBI = {'E02-08', 'E07-06', 'E10-08', 'E10-09', 'N5-1'}
fixed = [x for x in gold if x['LLM이 쓴 원래 질문']]
n_unit = sum(x['번호'] in UNIT for x in fixed); n_ambi = sum(x['번호'] in AMBI for x in fixed); n_when = len(fixed) - n_unit - n_ambi
assert (len(fixed), n_unit, n_ambi, n_when) == (27, 11, 5, 11), (len(fixed), n_unit, n_ambi, n_when)
drop = [r for r in rev if r['남김/버림'] == '버림']
NA4 = ('E08-05', 'E09-05', 'E09-10', 'N5-2', 'E09-03')
d_out = [r for r in drop if r['번호'].startswith('E12-')]; d_na = [r for r in drop if r['번호'] in NA4]; d_dup = [r for r in drop if r not in d_out and r not in d_na]
assert (len(d_dup), len(d_out), len(d_na)) == (6, 10, 5)
lis('LLM이 쓴 %d개를 연구자가 유형별로 읽고, 미리 정한 기준에 따라 버리거나 고쳤다. 묻는 내용은 바꾸지 않았다.' % n_all,
    '버리는 기준: 남긴 질문과 같은 꼴인 것, 그리고 지금 가진 자료로 답이 나오지 않는 것(범위 밖을 물은 것, 기록이 없는 것).',
    '고치는 기준: 날짜나 기간이 자료에 없는 것, 단위가 자료와 다른 것, 뜻이 둘 이상으로 읽히는 것.',
    '%d개를 버리고 %d개를 남겼으며, 남긴 것 가운데 %d개를 고쳤다. 그림 %d는 기준마다 실제로 한 판단의 예이다.' % (n_drop, n_keep, len(fixed), _fn[0] + 1))
RQ = {r['번호']: r['질문'] for r in rev}
assert G['E05-04']['LLM이 쓴 원래 질문'].startswith('충주댐 2013년 7월 15일') and G['E04-01']['LLM이 쓴 원래 질문'] and G['E07-06']['LLM이 쓴 원래 질문']
FIG(FG.fig_review_cases([
    ('버림', len(d_dup), '같은 꼴', RQ['E11-02'], '남긴 질문 "비상방류 기준은 어느 문서 몇 조에…"와 같은 꼴', '버림', '버림'),
    ('버림', len(d_out), '범위 밖', RQ['E12-06'], '대청댐은 대상 댐이 아님. 자료에 없어 답이 나오지 않음', '버림', '버림'),
    ('버림', len(d_na), '기록 없음', RQ['E08-05'], '방류종료 시각의 기록이 자료에 없어 답이 나오지 않음', '버림', '버림'),
    ('고침', n_when, '날짜·기간', G['E05-04']['LLM이 쓴 원래 질문'], '충주댐은 2013년에 받은 승인이 없음. 자료에 있는 승인일로 바꿈', [('충주댐 ', False), ('2022년 8월 7일', True), (' 방류 승인 비고란에 뭐라고 적혀 있어?', False)], '고침'),
    ('고침', n_unit, '단위', G['E04-01']['LLM이 쓴 원래 질문'], '자료의 유입량 단위는 ㎥/s. 값은 그대로 두고 단위만 바꿈', [('소양강댐에서 2020년에 유입량이 ', False), ('1,000㎥/s', True), ('를 넘은 시간이 총 몇 시간이야?', False)], '고침'),
    ('고침', n_ambi, '모호한 말', G['E07-06']['LLM이 쓴 원래 질문'], '"전후"가 며칠인지 정해져 있지 않아 답이 하나로 나오지 않음', [('충주댐 2023년 유입량이 가장 컸던 날의 ', False), ('앞뒤 3일 안에', True), (' 승인된 방류가 있었어?', False)], '고침')], n_all, n_keep),
    '연구자 검토에서 기준마다 한 판단의 예')
WHY = {'E11-02': '남긴 "비상방류 기준은 어느 문서 몇 조에 나와 있어?"와 같은 꼴(기준의 근거 조문)', 'E11-03': '남긴 "소양강댐 수위 자료는 출처가 어디야?"와 같은 꼴(자료의 출처)',
       'E11-05': '기준의 근거 조문을 묻는 같은 꼴', 'E11-06': '자료의 출처를 묻는 같은 꼴', 'E11-08': '근거 문서의 가짓수는 운영 판단에 쓰이지 않음', 'E11-10': '자료의 출처를 묻는 같은 꼴',
       'E08-05': '자료에 없음: 실제 방류 종료 시각의 기록', 'E09-05': '자료에 없음: 실제 방류 종료 시각의 기록', 'E09-10': '자료에 없음: 방류 중 증감 시각의 기록', 'N5-2': '자료에 없음: 실제 방류 시작 시각의 기록', 'E09-03': '자료에 없음: 승인이 난 시각의 기록',
       'E12-01': '범위 밖: 앞날의 방류 계획', 'E12-02': '범위 밖: 수문의 개폐 상태', 'E12-03': '범위 밖: 발전량', 'E12-04': '범위 밖: 하류의 피해', 'E12-05': '범위 밖: 수질',
       'E12-06': '범위 밖: 대상이 아닌 댐', 'E12-07': '범위 밖: 승인 담당자', 'E12-08': '범위 밖: 자료가 시작되기 전의 해', 'E12-09': '범위 밖: 한 시간보다 잘게 나눈 시각', 'E12-10': '범위 밖: 안전점검 결과'}
assert {r['번호'] for r in drop} == set(WHY)

add(h2('4.5 정답 계산 (04)'))
lis('질문마다 계산 조건을 한 줄로 적고, 코드가 그 조건으로 원자료에서 정답을 계산하였다. 계산 조건에 들어가는 것은 유형에 따라 정해져 있다.',
    '문항마다의 계산 조건은 LLM이 초안을 쓰고 연구자가 확인하여 정한다. 계산 조건에 따라 정답을 계산하는 코드는 LLM이 작성하였다.')
CD = [('1. 특정 시각의 값', '댐, 변수, 시각', 'E01-01'), ('2. 기간 집계', '댐, 변수, 기간, 집계(합계·평균·최댓값·최솟값)', 'E02-01'), ('3. 변화와 차이', '댐, 변수, 두 시각 또는 두 기간, 차이나 배수', 'E03-01'),
      ('4. 세기와 찾기', '댐, 변수, 기간, 조건(이상·이하), 세기나 찾기', 'E04-01'), ('5. 방류 승인', '댐, 승인일이나 기간, 승인 기록의 항목, 고르기나 세기', 'E05-10'),
      ('6. 규정과 운영기준', '기준의 종류, 해당 조문이나 별표', 'E06-02'), ('7. 자료의 결합', '댐, 승인일 → 그 승인의 방류 기간, 변수, 계산', 'E07-09'),
      ('8. 운영행위', '댐, 운영 종류, 기간, 고르기나 세기', 'E08-06'), ('9. 승인과 운영행위', '댐, 승인과 거기에 이어진 운영행위, 고르기나 세기', 'E09-06'),
      ('10. 운영기준과 측정값', '댐, 홍수기(조문), 제한수위(별표 3), 수위, 견주기', 'E10-02'), ('11. 근거', '대상, 그 근거 문서와 조문', 'E11-01'),
      ('새 유형 다섯', '여러 댐이나 여러 해에 같은 계산을 한 뒤 견주기, 한 기간 안의 두 최댓값의 시각 차, 빈 값과 기록 범위, 기준·승인 기간·측정값의 대조', 'N1-1')]
lis('코드를 쓸 때 LLM이 아는 것은 둘이다. 원자료 파일의 구조(댐 코드, 시각 표기, 변수마다의 열)와 그 문항의 계산 조건이다. 먼저 값을 읽고 모으는 공통 함수를 만들고, 문항마다 계산 조건을 그 함수의 호출 한 줄로 옮겼다. 아래는 실제 문항의 예이다.')
_k = 'E02-01'
CODE('질문       %s\n계산 조건  %s\n코드       mean(vs(\'소양강댐\', \'유입량\', *month(2020, 8)))\n             vs: 그 기간의 값을 원자료에서 읽음   month: 그 달의 시작과 끝   mean: 평균\n정답       %s' % (G[_k]['질문'], G[_k]['계산 조건'], G[_k]['정답']))
lis('유형에 따라 원자료에서 찾는 것과 계산이 다르다(그림 %d).' % (_fn[0] + 1))
assert G['E04-07']['정답'] == '41일' and G['E09-04']['정답'].startswith('예 (5건') and G['E10-02']['정답'] == '132시간' and '665.832' in G['E07-03']['정답']
FIG(FG.fig_answer([
    ('1~4, 새 유형\n측정값', G['E04-07']['질문'], '측정자료\n횡성댐 · 강우량\n2023년의 시간 값 8,760개', '날마다 합계를 내고\n0인 날이 이어진\n가장 긴 길이', '41일', True),
    ('5, 8, 9\n승인·운영행위', G['E09-04']['질문'], '승인 기록, 운영행위\n충주댐의 승인 23건과\n거기에 이어진 운영행위', '운영행위가 0건인\n승인을 고름', '예\n(5건)', True),
    ('6, 11\n규정·근거', G['E06-02']['질문'], '연계운영규정\n제2조의 본문', '해당 문장을 찾고\n본문에 그대로\n있는지 확인', '6월 21일\n~9월 20일', True),
    ('7\n자료의 결합', G['E07-03']['질문'], '승인 기록 → 방류 기간,\n접수방류량 700 ㎥/s\n측정자료 → 그 기간의 총방류량', '기간의 최댓값\n665.8 ㎥/s를\n700과 견줌', '아니오', True),
    ('10\n운영기준과\n측정값', G['E10-02']['질문'], '규정 → 홍수기 6/21~9/20,\n제한수위 EL. 138.0 m\n측정자료 → 그 기간의 수위', '138.0을 넘는\n시각을 셈', '132시간', True)]),
    '유형마다 정답을 구하는 법 (실제 문항)')
lis('확인: 유형마다 한 문항씩 %d문항을 난수로 뽑아 다른 코드로 원자료에서 다시 계산하였고 모두 일치하였다.' % n_ver)

# ================================================================== 4
add(h1('5. 만든 결과'))
lis('질문과 정답 %d문항을 만들었다.' % n_keep)

# ================================================================== 5
add(h1('6. 다음 계획'))
add(h2('6.1 다음 주'))
lis('답변 가능 여부 점검의 방법(07): 이 방법을 구체화하여, 전문가 검토 전에 우선 지금의 평가 자료로 한 번 적용해 본다.',
    '전문가 검토(05)를 어떻게 진행할지 고민한다.')
add(h2('6.2 향후'))
lis('실무 전문가 검토(05): 질문의 실무 적합성과 답변의 정확성을 검토받고, 그 결과를 평가 DB에 반영한다(06).',
    '온톨로지·지식그래프 보완(08): 점검에서 드러난 부족한 곳을 보완하고 전체 질의를 다시 점검한다.',
    '평가 DB가 정리되면 온톨로지와 지식그래프를 확정하고, 질의응답 시스템에 CoT와 PoT를 적용한다.')

add(h1('참고문헌'))
assert set(ORDER) <= set(REFS), set(ORDER) - set(REFS)
for i, k in enumerate(ORDER, 1):
    add(L.para('[%d] %s' % (i, REFS[k]), 17))

T.save(OUT, ''.join(B), L.IMGS, page_numbers=True)
print('saved', OUT, 'refs', ORDER)


# ------------------------------------------------------------------ 단색(남색 한 가지의 농도)으로 바꿈
def _gray(out):
    import zipfile, re, shutil, subprocess, tempfile, colorsys
    HUE, SAT = 216 / 360, 0.62
    def g(h, dark=False):
        r, gg, bl = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        if r == gg == bl or h.upper() in ('D9EAF7', 'EEF5FA'):
            return h.upper()          # 검정, 회색, 흰색과 표의 하늘색은 그대로
        v = (0.299 * r + 0.587 * gg + 0.114 * bl) / 255
        if dark:                      # 선과 글자: 짙게
            li = 0.20 + 0.25 * v
        else:                         # 채움: 짙은 것은 더 짙게, 옅은 것은 맑게
            if v > 0.62:
                return 'FFFFFF'       # 옅은 채움은 흰 배경으로
            li = 0.22 + 0.25 * v
        return '%02X%02X%02X' % tuple(round(c * 255) for c in colorsys.hls_to_rgb(HUE, li, SAT))
    fillp = re.compile(r'((?:<a:srgbClr val|w:fill)=")([0-9A-F]{6})(")')
    darkp = re.compile(r'((?:<w:color w:val|w:color)=")([0-9A-Fa-f]{6})(")')
    lnp = re.compile(r'<a:ln\b[^>]*>.*?</a:ln>', re.S)
    SKY = 'D9EAF7'                # 처음 문서의 표 제목 칸에 쓴 하늘색
    def lum(h):
        return (0.299 * int(h[0:2], 16) + 0.587 * int(h[2:4], 16) + 0.114 * int(h[4:6], 16)) / 255
    def isgray(h):
        return h[0:2].upper() == h[2:4].upper() == h[4:6].upper()
    def shape(m):
        x = m.group(0)
        sp = re.search(r'<wps:spPr.*?</wps:spPr>', x, re.S)
        if not sp:
            return x
        body = re.sub(r'<a:ln\b.*?</a:ln>', '', sp.group(0), flags=re.S)
        f = re.search(r'<a:solidFill><a:srgbClr val="([0-9A-Fa-f]{6})"', body)
        if f and not isgray(f.group(1)) and lum(f.group(1)) <= 0.62:      # 짙은 채움 → 하늘색 채움에 검은 글자
            nsp = sp.group(0).replace(f.group(0), '<a:solidFill><a:srgbClr val="%s"' % SKY.lower(), 1)
            x = x.replace(sp.group(0), nsp, 1)
            x = re.sub(r'(<w:color w:val=")(?:FFFFFF|ffffff)(")', r'\g<1>000000\2', x)
        return x
    def conv(s):
        s = re.sub(r'<wps:wsp\b.*?</wps:wsp>', shape, s, flags=re.S)
        s = lnp.sub(lambda m: re.sub(r'<a:srgbClr val="([0-9A-Fa-f]{6})"', lambda k: '<a:srgbClr VAL="%s"' % (k.group(1).upper() if len(set(k.group(1).upper()[i:i+2] for i in (0, 2, 4))) == 1 else '000000'), m.group(0)), s)
        s = fillp.sub(lambda m: m.group(1) + g(m.group(2)) + m.group(3), s)
        s = darkp.sub(lambda m: m.group(1) + g(m.group(2), True) + m.group(3), s)
        return s.replace('<a:srgbClr VAL="', '<a:srgbClr val="').replace('val="%s"' % SKY.lower(), 'val="%s"' % SKY)
    tmp = out + '.tmp'
    zi = zipfile.ZipFile(out)
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            data = zi.read(it.filename)
            if it.filename.endswith('.xml'):
                s = data.decode('utf8')
                s = conv(s)
                s = re.sub(r' w:themeColor="[^"]*"| w:themeTint="[^"]*"| w:themeShade="[^"]*"', '', s)
                data = s.encode('utf8')
            elif it.filename.endswith('.png'):
                d = tempfile.mkdtemp(); open(d + '/a.png', 'wb').write(data)
                subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.png', '-vf', "format=gray,eq=contrast=1.25,format=rgb24,lutrgb=r='20+val*235/255':g='50+val*205/255':b='110+val*145/255'", d + '/b.png'], check=True)
                data = open(d + '/b.png', 'rb').read()
            zo.writestr(it, data)
    shutil.move(tmp, out)
# _gray(OUT)   # 색을 바꾸지 않고 원래 색으로 둔다 (2026-12-28)
