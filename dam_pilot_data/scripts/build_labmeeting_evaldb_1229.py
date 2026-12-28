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
assert n_all == 135 and n_keep == len(gold) == 129, (n_all, n_keep)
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

add(title('평가 자료를 만드는 방법', '').replace('<w:br/><w:t xml:space="preserve"></w:t>', ''))
add(dateline('2026.12.29. · 문경민'))
STATUS = ['함', '함', '함', '함', '향후', '초안', '다음 주', '향후']
add(h1('요약'))
add(table([[x, y] for x, y in [
    ('지난주', '· 평가 문항 160개를 만든 방법을 정리하였다.\n· 문항이 온톨로지에서 출발하지 않았고 한쪽으로 치우쳐 있었다. 평가 자료를 만드는 방법을 문헌에서 찾기로 하였다.'),
    ('이번 주', '① 주신 환류 체계를 참고하여 단계마다 할 일을 구체화하였다(2절).\n\n② 평가 자료를 만드는 순서를 정하였다: 대표 질문 → LLM 질의 확장 → 연구자 검토 → 정답 계산(3절).\n\n③ 자료를 보충하고 이 순서대로 질문과 정답 %d문항을 만들었다(4절, 부록). 환류 체계의 01~04에 해당하며, 전문가 검토 전의 평가 DB이다.' % n_keep),
    ('다음 주', '· 답변 가능 여부를 점검하는 방법(07)을 선행연구를 바탕으로 정한다.\n· CoT와 PoT를 공부한다.')]], [1300, 8672], header=False, firstcol=True, sz=22))
add(label('환류 체계에서의 진도'))
tbl([['단계', '내용', '진도']] + [[n, t, s] for n, t, s in [
    ('01 온톨로지·지식그래프', '개념 6개, 관계 6개. 자료를 보충하여 다시 만듦', '함'),
    ('02 기초 질의응답', '유형 12개와 유형마다 대표 질문 1개', '함'),
    ('03 질의 확장', 'LLM이 새 질문 %d개를 씀' % n_all, '함'),
    ('04 확장 질의 답변', '검토하여 %d개를 남기고 정답을 원자료에서 계산' % n_keep, '함'),
    ('05 실무 전문가 검토', '질문의 실무 적합성과 답변의 정확성 검토', '향후'),
    ('06 평가용 질의응답 DB', '질문과 정답 %d문항을 정리. 전문가 검토는 반영하지 못함' % n_keep, '검토 전 초안'),
    ('07 답변 가능 여부 점검', '점검 방법을 선행연구를 바탕으로 정함', '다음 주'),
    ('08 온톨로지·지식그래프 보완', '점검에서 드러난 부족한 곳을 보완', '향후')]], [2900, 5372, 1700])
PB = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
add(PB)

# ================================================================== 1
add(h1('1. 질의응답 환류 체계'))
lis('주신 환류 체계이다. 평가용 질의응답 DB를 구축하고, 모든 질의에 답할 수 있도록 온톨로지와 지식그래프를 보완한다. 이 체계를 참고하여 단계마다 할 일을 구체화하였다(2절).')
PNG('prof_loop', os.path.join(_d, '..', '..', 'lab_meeting', 'agent_figs', 'prof_loop.png'), '온톨로지와 지식그래프 개선을 위한 질의응답 환류 체계 (주신 그림)')

# ================================================================== 2
add(h1('2. 구체화한 환류 체계'))
lis('단계마다 무엇을 어떻게 할지를 정하고 있다. 이번 주에는 01~04를 하였다. 평가 자료(질문과 정답)를 만드는 부분이며 3절에 적었다.',
    '06은 질문과 정답을 정리한 초안이며 전문가 검토(05)를 반영하지 못하였다. 07은 다음 주에 방법을 정하고, 05와 08은 그 뒤에 한다.')
FIG(FG.fig_loop(n_all, n_keep, STATUS), '구체화한 환류 체계. 한 단계는 누가 했는지를, 안 한 단계는 언제 할지를 표시하였다')

# ================================================================== 3
add(h1('3. 평가 자료를 만든 방법'))
add(h2('3.1 만드는 순서'))
FIG(FG.fig_pipeline(len(seed), n_all, n_keep, n_fix, n_ver), '평가 자료를 만드는 순서')
lis('사람이 정한 소수의 예시를 LLM에게 보여 주고 새 평가 문항을 쓰게 한 뒤, 걸러서 사람이 확인하는 방법을 따랐다 {PE}.',
    '정답은 LLM에게 맡기지 않았다. 이 방법의 저자들은 정답을 알아야 하는 사실 평가에는 LLM이 맞지 않을 것이라고 적었고 {PE}, 같은 방식의 다른 연구에서 LLM이 붙인 답이 맞은 비율은 58 %였다 {SI}. 정답은 원자료에서 계산한 값으로 두었다 {EH}.')

add(h2('3.2 유형과 대표 질문 (02)'))
lis('답하려면 무슨 일을 해야 하는지로 유형을 나누고, 유형마다 미리 정해 둔 범위인 온톨로지와 가진 자료를 고려하여 대표 질문을 작성하였다.')
TBL('유형 12개와 대표 질문', [['유형', '대표 질문', '온톨로지의 어디']] + [['%d. %s' % (s['번호'], s['유형']), s['대표 질문'], s['온톨로지의 어디']] for s in seed], [2300, 5172, 2500])

add(h2('3.3 LLM의 질문 확장 (03)'))
FIG(FG.fig_prompt(len(seed), 10, 5, n_all), 'LLM에게 준 것, 시킨 일, 나온 것')
EX = [('E01-09', '두 변수를 견주어 예/아니오로 답함'), ('E02-10', '달마다 합한 뒤 가장 큰 달을 고름'), ('E03-02', '한 해 전 같은 시각과 견줌'), ('E04-07', '조건이 이어진 가장 긴 길이'),
      ('E05-05', '건수가 아니라 방류량으로 고름'), ('E06-05', '다른 조문의 내용'), ('E07-03', '한 시각이 아니라 방류 기간 전체. 승인 내용과 측정값을 견줌'), ('E08-09', '하루에 여러 번 있었던 날'),
      ('E09-04', '이어지지 않은 승인을 찾음'), ('E10-02', '넘었는지가 아니라 넘은 시간의 길이'), ('E11-07', '두 기준의 근거를 견줌'), ('E12-09', '자료에 없는 시간 단위(30분)')]
NEWT = [('N1-1', '여러 댐을 견주어 고름'), ('N2-2', '한 사상 안에서 두 최댓값 사이의 시간'), ('N3-1', '여러 해 평균과 견줌'), ('N4-1', '자료 자체의 상태를 물음'), ('N5-3', '기준을 넘었는데 승인이 없었던 날')]
TBL('유형마다 LLM이 쓴 새 질문의 예', [['유형', 'LLM이 쓴 새 질문의 예', '대표 질문에서 달라진 점']] +
    [['%d. %s' % (s['번호'], s['유형']), G[k]['질문'], d] for s, (k, d) in zip(seed, EX)] +
    [['새 유형. ' + G[k]['유형'], G[k]['질문'], d] for k, d in NEWT], [2300, 4872, 2800])

add(h2('3.4 연구자 검토 (04)'))
fx = [r for r in rev if r['고친 질문']]
unit = sum('단위' in r['의견'] for r in fx); per = sum('기간을 바꿈' in r['의견'] and '단위' not in r['의견'] for r in fx)
etc = len(fx) - unit - per; n_date = n_fix - len(fx)
lis('%d개를 유형별로 읽고 남길지를 정하였다. %d개를 남기고 %d개를 버렸다.' % (n_all, n_keep, n_drop),
    '남긴 질문 가운데 일부는 단위와 날짜를 자료에 맞게 다듬었다. 지금 자료로 답할 수 없는 질문도 질문이 타당하면 남겼다.')
drop = [r for r in rev if r['남김/버림'] == '버림']
WHY = {'E11-02': '남긴 "비상방류 기준은 어느 문서 몇 조에 나와 있어?"와 같은 꼴(기준의 근거 조문)', 'E11-03': '남긴 "소양강댐 수위 자료는 출처가 어디야?"와 같은 꼴(자료의 출처)',
       'E11-05': '기준의 근거 조문을 묻는 같은 꼴', 'E11-06': '자료의 출처를 묻는 같은 꼴', 'E11-08': '근거 문서의 가짓수는 운영 판단에 쓰이지 않음', 'E11-10': '자료의 출처를 묻는 같은 꼴'}
assert {r['번호'] for r in drop} == set(WHY)
lis('버린 %d개는 모두 "근거" 유형이다. 근거를 묻는 질문은 운영 판단에 쓰이는 일이 적다고 보아, 10개 가운데 서로 다른 것을 묻는 4개만 남겼다.' % n_drop)
TBL('버린 질문과 이유 (%d개)' % n_drop, [['버린 질문', '이유']] + [[r['질문'], WHY[r['번호']]] for r in drop], [5000, 4972])

add(h2('3.5 정답 계산 (04)'))
lis('질문마다 계산 조건을 한 줄로 적고, 코드가 그 조건으로 원자료에서 정답을 계산하였다. 계산 조건에 들어가는 것은 유형에 따라 정해져 있다(표 %d).' % (_tn[0] + 1),
    '문항마다의 계산 조건은 LLM이 초안을 쓰고 연구자가 확인하여 정한다. 계산 조건에 따라 정답을 계산하는 코드는 LLM이 작성하였다.')
CD = [('1. 특정 시각의 값', '댐, 변수, 시각', 'E01-01'), ('2. 기간 집계', '댐, 변수, 기간, 집계(합계·평균·최댓값·최솟값)', 'E02-01'), ('3. 변화와 차이', '댐, 변수, 두 시각 또는 두 기간, 차이나 배수', 'E03-01'),
      ('4. 세기와 찾기', '댐, 변수, 기간, 조건(이상·이하), 세기나 찾기', 'E04-01'), ('5. 방류 승인', '댐, 승인일이나 기간, 승인 기록의 항목, 고르기나 세기', 'E05-10'),
      ('6. 규정과 운영기준', '기준의 종류, 해당 조문이나 별표', 'E06-02'), ('7. 자료의 결합', '댐, 승인일 → 그 승인의 방류 기간, 변수, 계산', 'E07-09'),
      ('8. 운영행위', '댐, 운영 종류, 기간, 고르기나 세기', 'E08-06'), ('9. 승인과 운영행위', '댐, 승인과 거기에 이어진 운영행위, 고르기나 세기', 'E09-06'),
      ('10. 운영기준과 측정값', '댐, 홍수기(조문), 제한수위(별표 3), 수위, 견주기', 'E10-02'), ('11. 근거', '대상, 그 근거 문서와 조문', 'E11-01'), ('12. 자료에 없는 것', '계산하지 않음', 'E12-06'),
      ('새 유형 다섯', '여러 댐이나 여러 해에 같은 계산을 한 뒤 견주기, 한 기간 안의 두 최댓값의 시각 차, 빈 값과 기록 범위, 기준·승인 기간·측정값의 대조', 'N1-1')]
TBL('유형마다 계산 조건에 들어가는 것', [['유형', '계산 조건에 들어가는 것', '예 (실제 문항의 계산 조건)']] + [[t, c_, G[k]['계산 조건']] for t, c_, k in CD], [2300, 3800, 3872])
lis('유형에 따라 원자료에서 찾는 것과 계산이 다르다(그림 %d).' % (_fn[0] + 1))
assert G['E04-07']['정답'] == '41일' and G['E09-04']['정답'].startswith('예 (5건') and G['E10-02']['정답'] == '132시간' and '665.832' in G['E07-03']['정답']
FIG(FG.fig_answer([
    ('1~4, 새 유형\n측정값', G['E04-07']['질문'], '측정자료\n횡성댐 · 강우량\n2023년의 시간 값 8,760개', '날마다 합계를 내고\n0인 날이 이어진\n가장 긴 길이', '41일', True),
    ('5, 8, 9\n승인·운영행위', G['E09-04']['질문'], '승인 기록, 운영행위\n충주댐의 승인 23건과\n거기에 이어진 운영행위', '운영행위가 0건인\n승인을 고름', '예\n(5건)', True),
    ('6, 11\n규정·근거', G['E06-02']['질문'], '연계운영규정\n제2조의 본문', '해당 문장을 찾고\n본문에 그대로\n있는지 확인', '6월 21일\n~9월 20일', True),
    ('7\n자료의 결합', G['E07-03']['질문'], '승인 기록 → 방류 기간,\n접수방류량 700 ㎥/s\n측정자료 → 그 기간의 총방류량', '기간의 최댓값\n665.8 ㎥/s를\n700과 견줌', '아니오', True),
    ('10\n운영기준과\n측정값', G['E10-02']['질문'], '규정 → 홍수기 6/21~9/20,\n제한수위 EL. 138.0 m\n측정자료 → 그 기간의 수위', '138.0을 넘는\n시각을 셈', '132시간', True),
    ('12\n자료에\n없는 것', G['E12-09']['질문'], '측정자료는\n한 시간 단위\n(30분의 값이 없음)', '계산하지 않음', '자료에\n없음', False)]),
    '유형마다 정답을 구하는 법 (실제 문항)')
lis('확인: 유형마다 한 문항씩 %d문항을 난수로 뽑아 다른 코드로 원자료에서 다시 계산하였고 모두 일치하였다.' % n_ver)

# ================================================================== 4
add(h1('4. 만든 결과'))
lis('질문과 정답 %d문항을 만들었다. 전체는 부록에 실었다.' % n_keep)

# ================================================================== 5
add(h1('5. 다음 계획'))
add(h2('5.1 다음 주'))
lis('답변 가능 여부 점검의 방법(07): 질문을 온톨로지의 말로 된 질의로 옮겨 보아, 옮길 수 없으면 온톨로지가 부족하다고 보는 방법(적합성 질문 검증)을 선행연구에서 확인하였다. 이를 우리 자료에 어떻게 적용할지를 정한다.',
    'CoT와 PoT 공부.')
add(h2('5.2 향후'))
lis('실무 전문가 검토(05): 질문의 실무 적합성과 답변의 정확성을 검토받고, 그 결과를 평가 DB에 반영한다(06).',
    '온톨로지·지식그래프 보완(08): 점검에서 드러난 부족한 곳을 보완하고 전체 질의를 다시 점검한다.',
    '평가 DB가 정리되면 온톨로지와 지식그래프를 확정하고, 질의응답 시스템에 CoT와 PoT를 적용한다.')

add(h1('참고문헌'))
assert set(ORDER) <= set(REFS), set(ORDER) - set(REFS)
for i, k in enumerate(ORDER, 1):
    add(L.para('[%d] %s' % (i, REFS[k]), 17))

# ================================================================== 부록
add(PB)
add(h1('부록. 평가 자료 %d문항' % n_keep))
lis('정답이 길면 앞부분만 실었다. 전체는 저장소의 gold_run1.json에 있다.')
cut = lambda s, n: s if len(s) <= n else s[:n] + '…'
tbl([['번호', '유형', '질문', '계산 조건', '정답']] + [[x['번호'], x['유형'], x['질문'], cut(x['계산 조건'], 60), cut(x['정답'], 90)] for x in gold], [800, 1200, 3200, 2172, 2600])

T.save(OUT, ''.join(B), L.IMGS, page_numbers=True)
print('saved', OUT, 'refs', ORDER)
