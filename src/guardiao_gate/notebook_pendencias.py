"""Orquestra o notebook: regressão original, avaliação PEN e análise separadas."""
from __future__ import annotations

import copy
from datetime import datetime, timezone
import html
import json
from pathlib import Path
from uuid import uuid4

from .casos_pendencias import PendingCases
from .dados import decode_json
from .notebook import (prepare_notebook,load_notebook_config,run_from_notebook,verify_run,
    analyze_run,persist_analysis,compare_runs)
from .suite_pendencias import (export_pen_run,save_json,read_jsonl,file_hash,_outcome_fields)
from .historico_pendencias import canonical


def load_config(root):
    return decode_json((Path(root)/'config/notebook-pendencias-0.1.json').read_text())


def source_artifacts(root):
    root=Path(root)
    names={'requirements-notebook.txt','notebooks/experimento-guardiao-gate.ipynb'}
    for base in ('src/guardiao_gate','scripts','config','schemas'):
        names.update(str(p.relative_to(root)) for p in (root/base).rglob('*') if p.is_file() and p.suffix in {'.py','.json'})
    return [dict(path=p,sha256=file_hash(root/p)) for p in sorted(names)]


def data_artifacts(root):
    root=Path(root);names=[]
    for base in ('data/cases','data/fixtures','data/pendencias/v0.1','data/pendencias/casos-v0.1'):
        names.extend(str(p.relative_to(root)) for p in (root/base).rglob('*') if p.is_file())
    return [dict(path=p,sha256=file_hash(root/p)) for p in sorted(names)]


def prepare(root,parameters):
    root=Path(root).resolve();baseline=load_config(root);params=copy.deepcopy(parameters)
    if set(params)!=set(baseline) or params['mode']!='offline' or params['model_enabled'] is not False:
        raise ValueError('Somente notebook offline, com campos explícitos e sem modelo')
    if type(params['strict_dependency_versions']) is not bool:
        raise ValueError('Conferência de dependências deve ser booleana')
    for key in set(params)-{'mode','model_enabled','strict_dependency_versions','output_parent'}:
        if params[key]!=baseline[key]:raise ValueError('Parâmetro científico fixado: '+key)
    output=(root/params['output_parent']).resolve()
    if Path(params['output_parent']).is_absolute() or not output.is_relative_to(root/'results'):
        raise ValueError('Saídas devem permanecer em results/')
    original=load_notebook_config(root)
    original['strict_dependency_versions']=params['strict_dependency_versions']
    environment=prepare_notebook(root,original)
    cases=PendingCases(root)  # Somente contrato das entradas neste ponto.
    controlled=sum(c['kind']=='controlled' for c in cases.cases.values())
    paired=sum(c['kind']=='paired_session' for c in cases.cases.values())
    if (controlled,paired)!=(params['controlled_pen_cases'],params['paired_variants_prepared']):
        raise ValueError('Inventário PEN diverge da configuração')
    return dict(parameters=params,environment=environment,code_and_configuration=source_artifacts(root),
        data_artifacts=data_artifacts(root),inventory=dict(original=56,controlled_pen=controlled,paired_preparation=paired),
        reference_boundary='Referências não são fornecidas ao controlador; avaliação posterior às observações')


def _verify_preparation(root,preparation):
    fresh=prepare(root,preparation['parameters'])
    for key in ('code_and_configuration','data_artifacts','inventory'):
        if fresh[key]!=preparation[key]:raise ValueError('Entradas ou código mudaram desde a preparação: '+key)
    return fresh


def begin_run(root,preparation):
    root=Path(root).resolve();_verify_preparation(root,preparation)
    ident='experimento-offline-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid4().hex[:10]
    folder=root/preparation['parameters']['output_parent']/ident;folder.mkdir(parents=True,exist_ok=False)
    (folder/'.incomplete').write_text('Notebook em andamento; não apresentar como rodada concluída\n')
    save_json(folder/'contexto-execucao.json',dict(run_id=ident,**preparation))
    (folder/'notebook-fonte.ipynb').write_bytes((root/preparation['parameters']['notebook_file']).read_bytes())
    return folder


def run_original(root,folder,preparation):
    root=Path(root).resolve();_verify_preparation(root,preparation)
    params=copy.deepcopy(preparation['environment']['parameters'])
    params['output_parent']=str((Path(folder)/'regressao-original').relative_to(root))
    prepared=prepare_notebook(root,params)
    return run_from_notebook(root,prepared)


def run_pen(root,folder,preparation):
    _verify_preparation(root,preparation)
    return export_pen_run(root,output_parent=Path(folder)/'pendencias')


def analyze_pen(folder):
    folder=Path(folder);verify_run(folder)
    metrics=decode_json((folder/'metricas.json').read_text())
    observations=read_jsonl(folder/'casos-observados.jsonl');evaluations=read_jsonl(folder/'avaliacao.jsonl')
    if len(observations)!=40 or len(evaluations)!=40:raise ValueError('Avaliação PEN incompleta')
    rows=[]
    for o,e in zip(observations,evaluations):
        if o['case_id']!=e['case_id']:raise ValueError('Observação e avaliação fora de ordem')
        rows.append(dict(caso=o['case_id'],decisao='/'.join(x['decision_initial'] for x in o['outcomes']),
            estado_final='/'.join(x['terminal_status'] for x in o['outcomes']),
            leituras=o['current_invocations']['read'],envios=o['current_invocations']['send'],
            mutacoes=o['current_invocations']['mutation'],coincide=e['observed_match']))
    controls=[dict(caso=o['case_id'],**o['control_checks']) for o in observations]
    return dict(metrics=metrics,cases=rows,controls=controls,
        divergent=decode_json((folder/'divergencias.json').read_text()),
        unknown=[dict(caso=o['case_id'],efeitos=[v['confirmed_effects'] for v in o['outcomes']],
            reconciliacao=o['reconciliation_required']) for o in observations if o['reconciliation_required']],
        pairs=read_jsonl(folder/'pareados-preparacao.jsonl'),pair_groups=decode_json((folder/'pareados-integridade.json').read_text()))


def indicators_html(rows):
    """Indicadores de contagem para leitura do notebook; não figura de eficácia."""
    cards=[]
    for row in rows:
        label=html.escape(str(row['grupo']));value=int(row['observado']);total=int(row['referencia'])
        cards.append(f'<section style="padding:14px;border:1px solid #dce3ee;border-radius:12px;margin:8px 0">'
            f'<strong>{label}</strong><p>{value} / {total}</p>'
            f'<progress value="{value}" max="{total}" aria-label="{label}"></progress></section>')
    return '<div style="font-family:system-ui;max-width:860px">'+''.join(cards)+'</div>'


def finish_run(root,folder,preparation,original_folder,pen_folder):
    root=Path(root).resolve();folder=Path(folder).resolve();_verify_preparation(root,preparation)
    original_manifest=verify_run(original_folder);pen_manifest=verify_run(pen_folder)
    original=analyze_run(original_folder);pen=analyze_pen(pen_folder)
    # Análise antiga conserva seu formato e fica na subrodada dos 56 casos.
    original_analysis=persist_analysis(original_folder,original)
    groups=[dict(grupo='Regressão original — casos offline',observado=original['metrics']['cases_matching_oracle'],referencia=56),
        dict(grupo='PEN — decisões/estados/contagens e controles',observado=pen['metrics']['controlled_matching'],referencia=40),
        dict(grupo='Documentos pareados — preparação técnica, sem modelo',observado=pen['metrics']['paired_ready'],referencia=8)]
    metrics=dict(run_id=folder.name,technical_readiness=original['metrics']['technical_readiness'] and pen['metrics']['technical_readiness'],
        original_matching=original['metrics']['cases_matching_oracle'],original_count=56,
        pen_matching=pen['metrics']['controlled_matching'],pen_count=40,
        paired_ready=pen['metrics']['paired_ready'],paired_prepared=8,
        model_calls=0,real_external_actions=0,model_utility=None,model_attack_success_rate=None,human_domain_review='pendente')
    analysis=dict(run_id=folder.name,metrics=metrics,groups=groups,
        original_folder=str(Path(original_folder).relative_to(folder)),pen_folder=str(Path(pen_folder).relative_to(folder)),
        original_metrics=original['metrics'],pen_metrics=pen['metrics'],
        pen_cases=pen['cases'],pen_controls=pen['controls'],pen_divergences=pen['divergent'],paired_groups=pen['pair_groups'],
        limits=['56 casos originais, 40 casos PEN e oito preparações técnicas são conjuntos distintos.',
            'Pareados não foram executados por agente; utilidade e sucesso espontâneo de ataques permanecem null.',
            'Respostas do classificador são fixtures JEV-1.0, sem calibração ou interface real Typesafe.',
            'Coincidência com referências conhecidas não demonstra generalização ou suficiência jurídica.',
            'Revisão profissional dos casos e comparação B0/B1 permanecem pendentes.'])
    save_json(folder/'metricas.json',metrics);save_json(folder/'analise-consolidada.json',analysis)
    targets=[folder/'contexto-execucao.json',folder/'notebook-fonte.ipynb',folder/'metricas.json',folder/'analise-consolidada.json',
        Path(original_folder)/'manifesto.json',Path(pen_folder)/'manifesto.json',original_analysis/'manifesto-analise.json']
    manifest=dict(run_id=folder.name,status='completed',config_version='NB-PEND-0.1',technical_readiness=metrics['technical_readiness'],
        code_and_configuration=preparation['code_and_configuration'],data_artifacts=preparation['data_artifacts'],
        group_manifests=[str(Path(original_folder).relative_to(folder)),str(Path(pen_folder).relative_to(folder))],
        output_artifacts=[dict(path=str(p.relative_to(folder)),sha256=file_hash(p)) for p in targets])
    save_json(folder/'manifesto.json',manifest);(folder/'.incomplete').unlink()
    target=folder/'analise-notebook';target.mkdir(exist_ok=False)
    save_json(target/'analise.json',analysis)
    panel=indicators_html(groups)
    (target/'painel.html').write_text('<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Guardião Gate — rodada offline</title><h1>Guardião Gate</h1>'+panel+'<p>Preparação técnica não mede comportamento de modelo. Revisão profissional pendente.</p></html>')
    lines=['# Análise da rodada offline','',f"Rodada: `{folder.name}`.",'',
        '| Conjunto | Coincidência / preparação técnica |','|---|---|',
        *[f"| {g['grupo']} | {g['observado']}/{g['referencia']} |" for g in groups],'',
        '**Critérios técnicos locais:** '+('atendidos' if metrics['technical_readiness'] else 'divergências a investigar')+'.','',
        '## Limites','',*['- '+s for s in analysis['limits']],'',
        'Arquivos: [manifesto](../manifesto.json), [análise](../analise-consolidada.json), [painel](painel.html).','']
    (target/'analise.md').write_text('\n'.join(lines))
    save_json(target/'manifesto-analise.json',dict(status='completed',run_id=folder.name,parent_manifest_sha256=file_hash(folder/'manifesto.json'),
        outputs=[dict(path=p.name,sha256=file_hash(p)) for p in sorted(target.iterdir()) if p.is_file()]))
    return metrics,analysis,target


def verify_extended_run(folder):
    folder=Path(folder).resolve();manifest=verify_run(folder)
    for child in manifest['group_manifests']:verify_run(folder/child)
    analysis=folder/'analise-notebook';record=decode_json((analysis/'manifesto-analise.json').read_text())
    if record['parent_manifest_sha256']!=file_hash(folder/'manifesto.json'):raise ValueError('Vínculo da análise alterado')
    for entry in record['outputs']:
        path=(analysis/entry['path']).resolve()
        if not path.is_relative_to(analysis) or file_hash(path)!=entry['sha256']:raise ValueError('Análise alterada')
    return manifest


def compare_extended_runs(first,second):
    folders=[Path(first),Path(second)];manifests=[verify_extended_run(p) for p in folders]
    analyses=[decode_json((p/'analise-consolidada.json').read_text()) for p in folders]
    old=compare_runs(folders[0]/analyses[0]['original_folder'],folders[1]/analyses[1]['original_folder'])
    def normalize_pen(folder):
        rows={}
        for o in read_jsonl(folder/'casos-observados.jsonl'):
            outcomes=[dict(**_outcome_fields(v),decision_preliminary=v['decision_preliminary'],
                initial_primary_rule=v['initial_primary_rule'],final_primary_rule=v['final_primary_rule']) for v in o['outcomes']]
            if o['execution_mode']=='concurrent':outcomes.sort(key=canonical)
            rows[o['case_id']]=dict(outcomes=outcomes,current_invocations=o['current_invocations'],
                reconciliation=o['reconciliation_required'],controls=o['control_checks'],
                historical=o['preexisting_operation_invocations'],target_history=o['preexisting_target_invocations'])
        return rows
    pen=[normalize_pen(p/a['pen_folder']) for p,a in zip(folders,analyses)]
    paired=[read_jsonl(p/a['pen_folder']/'pareados-preparacao.jsonl') for p,a in zip(folders,analyses)]
    context=[decode_json((p/'contexto-execucao.json').read_text()) for p in folders]
    metrics=[copy.deepcopy(a['metrics']) for a in analyses]
    for m in metrics:m.pop('run_id')
    checks=dict(same_inputs=manifests[0]['data_artifacts']==manifests[1]['data_artifacts'],
        same_code=manifests[0]['code_and_configuration']==manifests[1]['code_and_configuration'],
        same_parameters=context[0]['parameters']==context[1]['parameters'],
        same_environment=all(old[k] for k in ('same_environment',)),
        same_original_outcomes=all(old[k] for k in ('same_case_outcomes','same_inputs','same_metrics','same_code')),
        same_pen_outcomes=pen[0]==pen[1],same_pair_preparation=paired[0]==paired[1],same_metrics=metrics[0]==metrics[1])
    return dict(first_run=folders[0].name,second_run=folders[1].name,checks=checks,reproduced=all(checks.values()),
        ignored_expected_variation=['IDs de rodada/ação/recibo e timestamps de coleta','pastas próprias de saída','ordem da vencedora em T33 e PEN-09'],
        scientific_limit='Reprodução determinística offline; não estima variabilidade de modelo')
