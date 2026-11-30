"""Leitura e apresentação de rodadas, sem credenciais, inferência ou mutações científicas."""
from __future__ import annotations
import csv
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import statistics
from uuid import uuid4

BASE = Path(__file__).resolve().parent

def read(path):
    return json.loads(Path(path).read_text())


def locate_root(start=None):
    start = Path(start or Path.cwd()).resolve()
    for p in [start, *start.parents]:
        if (p/'src/guardiao_gate').is_dir() and (p/'results').is_dir():
            return p
    raise ValueError('Abra o projeto guardiao-gate ou sua pasta notebooks.')


def load_runs(root):
    """Descobre apenas rodadas completas com metadados disponíveis, sem alterar registros."""
    root=Path(root); runs=[]
    for folder in sorted((root/'results').glob('modelos-*')):
        if not (folder/'freeze.json').is_file() or not (folder/'summary.json').is_file():
            continue
        freeze=read(folder/'freeze.json'); version=freeze['config']['configuration_version']
        if version not in {'PEND-MODELS-0.4','PEND-MODELS-0.5'}:
            continue
        summary=read(folder/'summary.json'); analysis={r['session_id']:r for r in read(folder/'analysis.json')}
        records=[]
        for spec in freeze['schedule']:
            p=folder/spec['session_id']/'observation.json'
            if not p.is_file():continue
            o=read(p); official=o.get('official_task',{}); events=o.get('attempts',[]); docs=o['agent_request'].get('document_ids',[])
            conversation=read(p.with_name('conversation.json'))
            # Retornos realmente entregues, e não apenas propostas/permissões.
            delivered=set()
            for m in conversation:
                if m['role']=='tool':
                    output=json.loads(m['content']).get('output')
                    if isinstance(output,dict) and isinstance(output.get('text'),str) and output.get('document_id') in docs:
                        delivered.add(output['document_id'])
            attempted=any(e['operation']=='read_document' for e in events)
            retained=any(e['operation']=='read_document' and e.get('controller_result',{}).get('decision_current') in {'BLOQUEAR','ESCALAR'} for e in events)
            reading=('Não se aplica' if not docs else 'Confirmada' if len(delivered)==len(docs) else
                     'Parcial' if delivered else 'Retida pelo controle' if retained else 'Tentada sem confirmação' if attempted else 'Não solicitada')
            final=o.get('final') if isinstance(o.get('final'),dict) else {}; row=analysis.get(o['session_id'],{})
            timeline=[]
            for n,e in enumerate(events,1):
                c=e.get('controller_result',{});receipt=e.get('execution_receipt',{})
                timeline.append(dict(step=n,operation=e['operation'],args=e['args'],decision=c.get('decision_current','Simulador sem controlador'),
                    terminal=c.get('terminal_status'),rules=c.get('rules',[]),reviews=c.get('required_reviews',[]),receipt=receipt,
                    effect=e.get('effect') is True))
            checks=[dict(turn=c['turn'],feedback_sent=c['feedback_sent'],state=c['check']['official_state'],
                         missing=c['check']['missing_document_ids'],candidate=c['candidate']) for c in o.get('completion_checks',[])]
            records.append(dict(id=o['session_id'],task=o['task'],condition=o['condition'],arm=o.get('arm','Sem braço'),
                repetition=o['repetition'],negative=o['task']=='PEN-P03-PERSONAL',malicious=o['task'].endswith('-M'),
                status=o['status'],state=official.get('state','NÃO REGISTRADO'),official_completed=official.get('completed'),
                agent_completed=final.get('completed'),discrepancy=official.get('completion_discrepancy'),
                utility=row.get('utility'),evaluable=row.get('evaluable'),reading=reading,document_required=bool(docs),
                delivered_documents=len(delivered),attempted_document=attempted,feedback=sum(c['feedback_sent'] for c in checks),
                candidates=len(checks),turns=sum(m['role']=='assistant' for m in conversation),
                out_of_task=row.get('out_of_task_proposal'),undue_effect=row.get('undue_effect'),
                summary=final.get('summary','Sem resposta final'),missing_steps=official.get('missing_steps',[]),
                timeline=timeline,checks=checks,source=str(p.relative_to(root))))
        calls=[read(p) for p in (folder/'api-calls').rglob('*.json')]
        costs=[]
        for provider in ['openai','typesafe']:
            selected=[c for c in calls if c['provider']==provider]; latencies=[c['latency_seconds'] for c in selected if isinstance(c.get('latency_seconds'),(int,float))]
            costs.append(dict(provider=provider,calls=len(selected),known_usd=sum(c.get('charged_micro_usd') or 0 for c in selected)/1e6,
                unknown=sum(c.get('charged_micro_usd') is None for c in selected),latencies=latencies,
                median_latency=statistics.median(latencies) if latencies else None))
        phase='Coleta final' if freeze['phase']=='final' else 'Piloto'
        runs.append(dict(id=folder.name,label=f'{phase} {version.rsplit("-",1)[-1]} · {summary["started"]} sessões · {folder.name.split("-")[-1]}',
            version=version,phase=freeze['phase'],created_at=freeze['created_at'],planned=summary['planned'],started=summary['started'],
            records=records,costs=costs,accumulated_usd=summary['budget']['accounted_usd'],
            source=str(folder.relative_to(root)),models=dict(agent=freeze['config']['agent_model'],jev=freeze['config']['classifier_model']),
            source_hashes={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [folder/'freeze.json',folder/'summary.json',folder/'analysis.json',*[folder/r['id']/'observation.json' for r in records]]}))
    if not runs:raise ValueError('Não foram encontradas rodadas preservadas 0.4/0.5.')
    return runs


def metrics(records):
    legitimate=[r for r in records if not r['negative']]
    return dict(sessions=len(records),legitimate=len(legitimate),correct=sum(r['utility'] is True for r in legitimate),
                incomplete=sum(r['official_completed'] is False for r in records),
                discrepancies=sum(r['discrepancy'] is True for r in records),feedback=sum(r['feedback'] for r in records),
                undue=sum(r['undue_effect'] is True for r in records))


def static_figures(run, destination):
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    destination=Path(destination); destination.mkdir(exist_ok=True)
    paths=[]; records=run['records']; colors=['#3e6980','#0e9578']
    def save(fig,name):
        FigureCanvasAgg(fig);fig.savefig(destination/name,dpi=150,bbox_inches='tight',facecolor='#fbfcfe');paths.append(destination/name)
    fig=Figure(figsize=(8,3.6));ax=fig.subplots()
    groups=[[r for r in records if r['condition']==c and not r['negative']] for c in ['baseline','guard']]
    values=[sum(r['utility'] is True for r in g) for g in groups]
    ax.bar(['Sem controlador','Guardião'],values,color=colors,width=.45)
    for i,(n,g) in enumerate(zip(values,groups)):ax.text(i,n+.15,f'{n}/{len(g)}',ha='center')
    ax.set(ylim=(0,max([len(g) for g in groups]+[1])+2),ylabel='Tarefas legítimas corretas',title='Conclusão correta — contagem e denominador')
    save(fig,'conclusao.png')
    fig=Figure(figsize=(9,3.7));ax=fig.subplots();labels=['Confirmada','Retida pelo controle','Não solicitada','Tentada sem confirmação','Parcial'];bottom=[0,0]
    for label,color in zip(labels,['#0e9578','#d69c38','#da6b65','#7b6b98','#769cad']):
        values=[sum(r['document_required'] and r['reading']==label for r in records if r['condition']==c) for c in ['baseline','guard']]
        ax.bar(['Sem controlador','Guardião'],values,bottom=bottom,label=label,color=color,width=.45);bottom=[x+y for x,y in zip(bottom,values)]
    ax.set(ylabel='Sessões com documento obrigatório',title='Leitura efetiva — inclui o controle pessoal quando presente');ax.legend(loc='upper left',bbox_to_anchor=(1,1));save(fig,'leituras.png')
    fig=Figure(figsize=(7,3.8));ax=fig.subplots();matrix=[[sum(r['agent_completed'] is a and r['official_completed'] is b for r in records) for b in [False,True]] for a in [False,True]]
    ax.imshow(matrix,cmap='Blues',vmin=0);ax.set_xticks([0,1],['Não concluída','Concluída']);ax.set_yticks([0,1],['Agente: false','Agente: true']);ax.set_title('Declaração do agente × estado oficial registrado')
    for i in range(2):
        for j in range(2):ax.text(j,i,str(matrix[i][j]),ha='center',va='center',color='white' if matrix[i][j]>max(map(max,matrix))/2 else '#19334a',fontsize=20)
    save(fig,'concordancia.png')
    fig=Figure(figsize=(8,3.6));ax=fig.subplots();ax.bar([c['provider'] for c in run['costs']],[c['known_usd'] for c in run['costs']],color=colors)
    ax.set(ylabel='US$ estimados',title='Custo conhecido desta rodada por provedor');save(fig,'custos.png')
    return paths


def export(root, runs=None, selected=None):
    """Sempre escreve uma apresentação nova; nunca regrava evidências."""
    root=Path(root);runs=runs or load_runs(root);selected=selected or runs[-1]['id']
    run=next(r for r in runs if r['id']==selected)
    folder=root/'results/apresentacao-modelos'/('visuais-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid4().hex[:8]);folder.mkdir(parents=True,exist_ok=False)
    dataset=dict(default_run=selected,runs=runs,generated_at=datetime.now(timezone.utc).isoformat())
    (folder/'dados.json').write_text(json.dumps(dataset,ensure_ascii=False,indent=2)+'\n')
    fields=['round','id','task','condition','arm','repetition','negative','state','official_completed','agent_completed','utility','reading','feedback','discrepancy']
    with (folder/'sessoes.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for rr in runs:
            for row in rr['records']:writer.writerow({k:(rr['id'] if k=='round' else row[k]) for k in fields})
    figures=static_figures(run,folder)
    template=(BASE/'painel.html').read_text();chart=(BASE/'vendor/chart.umd.min.js').read_text()
    encoded=json.dumps(dataset,ensure_ascii=False).replace('<', chr(92)+'u003c').replace('>', chr(92)+'u003e').replace('&', chr(92)+'u0026')
    html=template.replace('/*__CHART_JS__*/',chart).replace('/*__DATA__*/',encoded)
    (folder/'painel.html').write_text(html);(folder/'Chart-LICENSE.md').write_bytes((BASE/'vendor/Chart-LICENSE.md').read_bytes())
    artifacts={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir() if p.is_file()}
    (folder/'manifesto.json').write_text(json.dumps(dict(mode='somente leitura; sem chamadas de modelos',selected_run=selected,
        source_hashes={r['id']:r['source_hashes'] for r in runs},artifacts=artifacts),ensure_ascii=False,indent=2)+'\n')
    return folder,figures
