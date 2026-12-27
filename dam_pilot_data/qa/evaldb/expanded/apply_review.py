"""검토 결과를 표에 적는다. 쓰는 법: python3 apply_review.py 유형번호 '{"E02-02": ["고친 질문","의견"], ...}' [버릴 번호들]"""
import csv,json,sys
p=__file__.replace('apply_review.py','expand_run1_review.csv')
pre=sys.argv[1]; fix=json.loads(sys.argv[2]); drop=dict(a.split('=',1) for a in sys.argv[3:])
rows=list(csv.reader(open(p,encoding='utf-8-sig')))
for r in rows[1:]:
    if r[0].startswith(pre):
        if r[0] in drop: r[5],r[6]='버림',drop[r[0]]
        elif r[0] in fix: r[4],r[5],r[6]=fix[r[0]][0],'남김',fix[r[0]][1]
        else: r[5],r[6]='남김','그대로'
csv.writer(open(p,'w',newline='',encoding='utf-8-sig')).writerows(rows)
print({k:sum(1 for r in rows[1:] if r[5]==k) for k in ('남김','버림','')})
