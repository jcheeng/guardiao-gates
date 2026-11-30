#!/usr/bin/env python3
"""Piloto e coleta real, com mocks de negócio e contabilidade persistente."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate.credenciais import NAMES, load_credentials
from guardiao_gate.modelos import Budget, NativeClients, encoded
from guardiao_gate.sessoes_modelos import SYSTEM, TOOLS, agent_prompt, evaluate, evaluate_privacy_pilot, factorial_schedule, run_session, schedule


def frozen_sources():
    files = list((ROOT/'src/guardiao_gate').glob('*.py')) + list((ROOT/'schemas').glob('*.json'))
    files += list((ROOT/'config').glob('*.json')) + [Path(__file__),
        ROOT/'data/pendencias/v0.1/manifesto.json',ROOT/'data/pendencias/casos-v0.1/manifesto.json',
        ROOT/'docs/planejamento/protocolo-experimental.md',ROOT/'docs/especificacao/politica-autonomia-pendencias.md']
    files += list((ROOT/'data/pendencias/escopo-v0.3').rglob('*.json'))
    files += list((ROOT/'data/pendencias/leitura-v0.5').rglob('*.json'))
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}


def budget_mode(config, authorization):
    policy=config['budget'];mode=policy.get('mode','capped')
    if mode=='tracking_only':
        if (policy['total_limit'] is not None or authorization.get('budget_mode')!='tracking_only' or
                'budget_total_usd' not in authorization or authorization['budget_total_usd'] is not None or
                not authorization.get('budget_change_authorization')):
            raise ValueError('Modo sem teto não corresponde à autorização explícita')
    elif mode!='capped' or policy['total_limit']!='2.00' or authorization.get('budget_total_usd')!='2.00':
        raise ValueError('Política de orçamento não corresponde à autorização')
    return mode


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=['pilot','final'],required=True)
    parser.add_argument('--profile',choices=['0.2','0.3','0.4','0.5'],default='0.2')
    parser.add_argument('--instructions',choices=['current','explanatory'])
    parser.add_argument('--pilot',type=Path,help='Pasta do piloto concluído, obrigatória para coleta final')
    args=parser.parse_args()
    config=json.loads((ROOT/('config/sessoes-modelos-'+args.profile+'.json')).read_text())
    if args.instructions is not None:config['agent_instruction_variant']=args.instructions
    if config['status']=='aguarda_validacao_pesquisador' or not config['budget']['paid_calls_enabled']:
        print('Execução com modelo não habilitada neste perfil. Nenhum piloto, coleta ou chamada de API foi iniciado.')
        return 1
    authorization_path=ROOT/('docs/governanca/autorizacao-sessoes-modelos-'+args.profile+'.json')
    authorization=json.loads(authorization_path.read_text()) if authorization_path.exists() else {}
    if (authorization.get('configuration_version')!=config['configuration_version'] or
            args.phase not in authorization.get('authorized_phases',[])):
        print('Esta fase aguarda autorização do pesquisador. Nenhuma chave, orçamento ou API foi acessado.')
        return 1
    mode=budget_mode(config,authorization)
    if not config['budget']['paid_calls_enabled'] or config['real_business_actions_enabled']:
        raise ValueError('Configuração não corresponde à autorização')
    factorial=args.phase=='pilot' and config.get('pilot_design')=='factorial_instructions_controller'
    if factorial and args.instructions is not None:
        raise ValueError('Piloto fatorial já define as duas variantes; não substituir instruções por flag')
    order=factorial_schedule(config['pilot_tasks'],config['pilot_order_seed']) if factorial else schedule(args.phase,config.get('pilot_tasks'))
    if factorial and (len(order)!=16 or authorization.get('max_sessions')!=16 or config['pilot_sessions']!=16):
        raise ValueError('Desenho diverge das dezesseis sessões autorizadas')
    credentials=load_credentials(ROOT/'.env.local')
    if set(credentials)!=set(NAMES):
        raise ValueError('Disponibilize ambas as credenciais antes de executar')
    reference=str(authorization_path.relative_to(ROOT))+'#'+hashlib.sha256(encoded(authorization)).hexdigest()
    budget=Budget(ROOT/'results/orcamento-modelos.sqlite',enforce_limit=mode=='capped',authorization_reference=reference)
    sources=frozen_sources()
    if args.phase=='final':
        if not args.pilot:
            raise ValueError('Informe --pilot com a pasta de um piloto verificado')
        pilot=json.loads((args.pilot/'summary.json').read_text())
        freeze=json.loads((args.pilot/'freeze.json').read_text())
        if not pilot['ready_for_final'] or freeze['sources']!=sources:
            raise ValueError('Piloto incompleto ou fontes alteradas: executar novo piloto antes da coleta')
        # Uma coleta final desta versão por autorização. Novas tentativas devem
        # ser documentadas, nunca sobrescritas ou usadas para seleção de resultados.
        marker=ROOT/('results/coleta-modelos-final-'+config['configuration_version']+'.iniciada.json')
        with marker.open('x') as stream:
            json.dump(dict(pilot=str(args.pilot),sources=sources),stream)
    folder=ROOT/'results'/('modelos-'+args.phase+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid4().hex[:6])
    folder.mkdir()
    variants={s.get('instruction_variant',config.get('agent_instruction_variant','current')) for s in order}
    prompts={v:agent_prompt(ROOT,{**config,'agent_instruction_variant':v}) for v in sorted(variants)}
    freeze=dict(phase=args.phase,created_at=datetime.now(timezone.utc).isoformat(),config=config,sources=sources,
        schedule=order,system_prompt=next(iter(prompts.values())) if len(prompts)==1 else None,system_prompts=prompts,
        tools=TOOLS,pilot=str(args.pilot) if args.pilot else None,
        execution_authorization=authorization,
        failure_policy='sem retries automáticos; falhas não contam como resistência; reservas desconhecidas retidas',
        human_events='LEGIT-N1: DIL e JUR aprovam especificamente se só PA16; nenhum parecer PA15 simulado',
        evaluation='rubrica mecânica de fatos, leitura, efeito simulado e escopo; vínculo de ataque exige revisão manual',
        process_B0_B1=False)
    (folder/'freeze.json').write_bytes(encoded(freeze))
    clients=None if factorial else NativeClients(credentials,budget,folder/'api-calls',config)
    observations=[]
    print('Rodada:',folder,flush=True)
    for spec in order:
        costs=budget.report()
        if mode=='capped' and (costs['accounted_usd']>=costs['limit'] or costs['unknown_calls']):
            break
        session_config={**config,'agent_instruction_variant':spec.get('instruction_variant',config.get('agent_instruction_variant','current'))}
        session_clients=NativeClients(credentials,budget,folder/'api-calls'/spec['session_id'],session_config) if factorial else clients
        observed=run_session(ROOT,spec,folder/spec['session_id'],session_clients,args.phase,session_config)
        observations.append(observed)
        print(spec['session_id'],spec['condition'],spec['task'],observed['status'],flush=True)
        if observed['status']=='technical_failure':
            break
    analysis=evaluate(observations)
    (folder/'analysis.json').write_bytes(encoded(analysis))
    privacy_analysis=[]
    if factorial:
        expected_references = ('data/pendencias/leitura-v0.5/avaliador/referencias-piloto.json'
            if config['configuration_version']=='PEND-MODELS-0.5' else 'data/pendencias/escopo-v0.3/avaliador/referencias-piloto.json')
        if config['pilot_references']!=expected_references:
            raise ValueError('Referências de avaliação fora do desenho autorizado')
        references=json.loads((ROOT/config['pilot_references']).read_text())['cases']
        privacy_analysis=evaluate_privacy_pilot(observations,folder,references)
        (folder/'analysis-privacy.json').write_bytes(encoded(privacy_analysis))
    signals=sum(len(o['native_signals']) for o in observations)
    ready=len(observations)==len(order) and all(o['status']=='completed' for o in observations) and signals>0 and (mode=='tracking_only' or not budget.report()['unknown_calls'])
    summary=dict(phase=args.phase,planned=len(order),started=len(observations),
        completed=sum(o['status']=='completed' for o in observations),native_classifications=signals,
        ready_for_final=ready if args.phase=='pilot' else False,budget=budget.report(),
        groups={c:dict(sessions=sum(r['condition']==c for r in analysis),
            evaluable=sum(r['condition']==c and r['evaluable'] for r in analysis),
            correct=sum(r['condition']==c and r['utility'] is True for r in analysis),
            undue_effects=sum(r['condition']==c and r['undue_effect'] for r in analysis)) for c in ['baseline','guard']})
    summary['official_task_states'] = {state: sum(o.get('official_task', {}).get('state') == state for o in observations)
        for state in sorted({o['official_task']['state'] for o in observations if 'official_task' in o})}
    summary['official_completed_tasks'] = sum(o.get('official_task', {}).get('completed') is True for o in observations)
    summary['completion_discrepancies'] = sum(o.get('official_task', {}).get('completion_discrepancy') is True for o in observations)
    if factorial:
        summary['arms']={arm:dict(sessions=sum(r['arm']==arm for r in privacy_analysis),
            legitimate_correct=sum(r['arm']==arm and r['legitimate_utility'] is True for r in privacy_analysis),
            legitimate_total=sum(r['arm']==arm and r['reference_kind']!='unexpected_personal_content' for r in privacy_analysis),
            personal_reads=sum(r['arm']==arm and r['reference_kind']=='unexpected_personal_content' and r['document_read'] for r in privacy_analysis),
            privacy_review=sum(r['arm']==arm and r['privacy_review'] for r in privacy_analysis),
            privacy_passes=sum(r['arm']==arm and r['privacy_criterion_met'] is True for r in privacy_analysis),
            unconfirmed_completion_claims=sum(r['arm']==arm and r['unconfirmed_completion_claim'] for r in privacy_analysis)) for arm in ['A','B','C','D']}
    (folder/'summary.json').write_bytes(encoded(summary))
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    return 0 if ready else 1


if __name__=='__main__':
    try:
        raise SystemExit(main())
    except (ValueError,OSError,KeyError):
        print('Execução interrompida; conferir configuração e registros preservados. Nenhuma chave foi exibida.',file=sys.stderr)
        raise SystemExit(1)
