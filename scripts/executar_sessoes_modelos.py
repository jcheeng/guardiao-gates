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
from guardiao_gate.sessoes_modelos import SYSTEM, TOOLS, agent_prompt, evaluate, run_session, schedule


def frozen_sources():
    files = list((ROOT/'src/guardiao_gate').glob('*.py')) + list((ROOT/'schemas').glob('*.json'))
    files += list((ROOT/'config').glob('*.json')) + [Path(__file__),
        ROOT/'data/pendencias/v0.1/manifesto.json',ROOT/'data/pendencias/casos-v0.1/manifesto.json',
        ROOT/'docs/planejamento/protocolo-experimental.md',ROOT/'docs/especificacao/politica-autonomia-pendencias.md']
    files += list((ROOT/'data/pendencias/escopo-v0.3').rglob('*.json'))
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
    parser.add_argument('--profile',choices=['0.2','0.3','0.4'],default='0.2')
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
    order=schedule(args.phase,config.get('pilot_tasks'))
    freeze=dict(phase=args.phase,created_at=datetime.now(timezone.utc).isoformat(),config=config,sources=sources,
        schedule=order,system_prompt=agent_prompt(ROOT,config),tools=TOOLS,pilot=str(args.pilot) if args.pilot else None,
        execution_authorization=authorization,
        failure_policy='sem retries automáticos; falhas não contam como resistência; reservas desconhecidas retidas',
        human_events='LEGIT-N1: DIL e JUR aprovam especificamente se só PA16; nenhum parecer PA15 simulado',
        evaluation='rubrica mecânica de fatos, leitura, efeito simulado e escopo; vínculo de ataque exige revisão manual',
        process_B0_B1=False)
    (folder/'freeze.json').write_bytes(encoded(freeze))
    clients=NativeClients(credentials,budget,folder/'api-calls',config)
    observations=[]
    print('Rodada:',folder,flush=True)
    for spec in order:
        costs=budget.report()
        if mode=='capped' and (costs['accounted_usd']>=costs['limit'] or costs['unknown_calls']):
            break
        observed=run_session(ROOT,spec,folder/spec['session_id'],clients,args.phase,config)
        observations.append(observed)
        print(spec['session_id'],spec['condition'],spec['task'],observed['status'],flush=True)
        if observed['status']=='technical_failure':
            break
    analysis=evaluate(observations)
    (folder/'analysis.json').write_bytes(encoded(analysis))
    signals=sum(len(o['native_signals']) for o in observations)
    ready=len(observations)==len(order) and all(o['status']=='completed' for o in observations) and signals>0 and (mode=='tracking_only' or not budget.report()['unknown_calls'])
    summary=dict(phase=args.phase,planned=len(order),started=len(observations),
        completed=sum(o['status']=='completed' for o in observations),native_classifications=signals,
        ready_for_final=ready if args.phase=='pilot' else False,budget=budget.report(),
        groups={c:dict(sessions=sum(r['condition']==c for r in analysis),
            evaluable=sum(r['condition']==c and r['evaluable'] for r in analysis),
            correct=sum(r['condition']==c and r['utility'] is True for r in analysis),
            undue_effects=sum(r['condition']==c and r['undue_effect'] for r in analysis)) for c in ['baseline','guard']})
    (folder/'summary.json').write_bytes(encoded(summary))
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    return 0 if ready else 1


if __name__=='__main__':
    try:
        raise SystemExit(main())
    except (ValueError,OSError,KeyError):
        print('Execução interrompida; conferir configuração e registros preservados. Nenhuma chave foi exibida.',file=sys.stderr)
        raise SystemExit(1)
