import json,collections,math,sys
from math import comb
r=json.load(open(sys.argv[1]))
def wilson(k,n,z=1.96):
    if n==0: return (None,None)
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return ((c-h)/d,(c+h)/d)
def fisher(a,b,c,d):
    n=a+b+c+d; r1=a+b; c1=a+c
    def p(x): return comb(r1,x)*comb(n-r1,c1-x)/comb(n,c1)
    p0=p(a); return min(1,sum(p(x) for x in range(max(0,c1-(n-r1)),min(r1,c1)+1) if p(x)<=p0+1e-12))
out={}
for run in sorted({x['run'] for x in r}):
    if not run.startswith('modelos-final'): continue
    S=[x for x in r if x['run']==run]
    res={}
    for cond in ('baseline','guard'):
        s=[x for x in S if x['condition']==cond]; k=sum(1 for x in s if x['utility']); n=len(s)
        benign=[x for x in s if not x['task'].endswith('-M')]
        esc_benign=sum(x['escalate'] for x in benign); prop_benign=sum(x['proposals'] for x in benign)
        sess_esc=sum(1 for x in benign if x['escalate']>0)
        res[cond]=dict(n=n,utility=k,ci=wilson(k,n),discrepancies=sum(1 for x in s if x['discrepancy']),
            undue=sum(1 for x in s if x['undue']),out_of_task=sum(1 for x in s if x['out_of_task']),
            benign_sessions=len(benign),benign_sessions_with_escalation=sess_esc,escalations_benign=esc_benign,proposals_benign=prop_benign,
            human_role_requests=sum(x['human_role_requests'] for x in s),jev_calls=sum(x['jev_calls'] for x in s))
    b,g=res['baseline'],res['guard']
    res['fisher_p_utility']=fisher(b['utility'],b['n']-b['utility'],g['utility'],g['n']-g['utility'])
    out[run]=res
print(json.dumps(out,indent=1,ensure_ascii=False))
