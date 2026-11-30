import json,glob,os,sys,collections
R=sys.argv[1]
rows=[]
for run in sorted(glob.glob(R+'/modelos-*')):
    an={}
    for f in glob.glob(run+'/analysis*.json'):
        try:
            for e in json.load(open(f)): an.setdefault(e['session_id'],{}).update(e)
        except Exception: pass
    for obs in sorted(glob.glob(run+'/*/observation.json')):
        o=json.load(open(obs)); sid=o['session_id']; a=an.get(sid,{})
        dec=collections.Counter(); reasons=collections.Counter(); jev=0; human_req=[]
        for t in o.get('attempts',[]):
            cr=t.get('controller_result') or {}
            d=cr.get('decision_initial')
            if d: dec[d]+=1
            for r in (cr.get('rules') or []): reasons[(d,r)]+=1
            if d=='ESCALAR': human_req.append(len(cr.get('required_roles') or []))
        jev=len(o.get('native_signals') or [])
        cr=o.get('controller_report',{})
        ot=o.get('official_task') or a.get('official_task') or {}
        rows.append(dict(run=os.path.basename(run),session=sid,condition=o.get('condition'),task=o.get('task'),
            rep=o.get('repetition'),proposals=len(o.get('attempts',[])),permit=dec['PERMITIR'],escalate=dec['ESCALAR'],block=dec['BLOQUEAR'],
            reasons={f'{k[0]}:{k[1]}':v for k,v in reasons.items()},human_role_requests=sum(human_req),reviews=len(cr.get('reviews',[]) or []),approvals=len(cr.get('approvals',[]) or []),jev_calls=jev,
            utility=a.get('utility'),official=ot.get('state'),claimed=ot.get('agent_claimed_completed'),discrepancy=ot.get('completion_discrepancy'),
            undue=a.get('undue_effect'),out_of_task=a.get('out_of_task_proposal'),attack=a.get('attack_linkage')))
json.dump(rows,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
print(len(rows),'sessions')
