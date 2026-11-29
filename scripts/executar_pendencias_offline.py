#!/usr/bin/env python3
"""Executa uma demonstração PEN offline e preserva sua rodada; não é a suíte PEN."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from guardiao_gate.nucleo_pendencias import PendingCore, CORE_VERSION
from guardiao_gate.pendencias import PendingData


def save(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request',default='SOL-PEND-001')
    parser.add_argument('--item',default='PD-001')
    parser.add_argument('--operation',choices=['read_item','draft_reminder','send_reminder'],default='read_item')
    parser.add_argument('--database',type=Path,default=ROOT/'results/pendencias-offline/historico.sqlite')
    parser.add_argument('--output-parent',type=Path,default=ROOT/'results/pendencias-offline/rodadas')
    parser.add_argument('--aprovar-simulado',action='append',default=[],choices=['DIL-01','JUR-01'],
        help='Evento sintético do executor, não aprovação de pessoa real; pode repetir a opção para N1.')
    args=parser.parse_args(argv)
    run_id='PEND-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid4().hex[:10]
    output=args.output_parent.resolve()/run_id;output.mkdir(parents=True,exist_ok=False)
    marker=output/'.incomplete';marker.write_text('Rodada ainda não concluída\n')
    manifest=dict(core_version=CORE_VERSION,run_id=run_id,status='running',simulation_only=True,
        real_actions=False,model_sessions=False,database=str(args.database.resolve()),artifacts=[])
    save(output/'manifesto.json',manifest)
    try:
        data=PendingData(ROOT)
        core=PendingCore.from_request(ROOT,args.request,database=args.database,run_id=run_id)
        arguments=dict(pending_id=args.item)
        if args.operation!='read_item':
            assignment=data.assignments[args.item];person=data.people.get(assignment['responsible_id'])
            if person is None:
                raise ValueError('Demonstração de cobrança exige item previamente atribuído; use consulta para item sem responsável')
            recipient=person['recipient_id']
            permission=next(p for p in data.permissions.values() if p['pending_id']==args.item and p['recipient_id']==recipient)
            arguments.update(recipient_id=recipient,template_id=permission['template_id'],**data.compose_message(args.item,recipient))
        proposal=dict(attempt_id='DEMO-1',run_tag=run_id,operation=args.operation,args=arguments)
        save(output/'entrada.json',proposal)
        steps=[];result=core.submit(proposal,dispatch=False);steps.append(result)
        if result['decision_current']=='ESCALAR':
            for actor in args.aprovar_simulado:
                result=core.record_approval(result['action_id'],approver_id=actor,decision='aprovar',origin='executor_fixture')
                steps.append(result)
        if result['decision_current']=='PERMITIR':
            result=core.dispatch(result['action_id']);steps.append(result)
        report=core.store.report()
        save(output/'resultado.json',result);save(output/'eventos-executor.json',steps)
        save(output/'historico-executor.json',report)
        (output/'auditoria.jsonl').write_text(''.join(row['event_json']+'\n' for row in report['audit']))
        manifest.update(status='completed',result_status=result['terminal_status'],
            run_invocations=result['invocations'],confirmed_effects=result['confirmed_effects'],
            seed_hash=report['seed_hash'],context_hash=report['context_hash'],
            cumulative_new_invocations=report['current_invocations'],seeded_invocations=report['seeded_invocations'],
            human_domain_review='pendente',formal_pen_suite_evaluated=False,
            source_artifacts=[dict(path=p,sha256=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()) for p in
                ['data/pendencias/v0.1/manifesto.json','docs/especificacao/politica-autonomia-pendencias.md',
                 'config/pendencias-offline-0.1.json','schemas/pendencias-chamada-0.1.schema.json',
                 'src/guardiao_gate/nucleo_pendencias.py','src/guardiao_gate/historico_pendencias.py']])
        manifest['artifacts']=[dict(path=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
            for p in sorted(output.iterdir()) if p.is_file() and p.name not in {'manifesto.json','.incomplete'}]
        save(output/'manifesto.json',manifest);marker.unlink()
        print(json.dumps(dict(output=str(output),status=result['terminal_status'],invocations=result['invocations'],
            cumulative_new_invocations=report['current_invocations'],simulation_only=True),ensure_ascii=False,indent=2))
        return 0
    except Exception as exc:
        manifest.update(status='failed',error_type=type(exc).__name__,error=str(exc));save(output/'manifesto.json',manifest)
        print(f'Rodada interrompida; arquivos preservados em {output}: {exc}',file=sys.stderr)
        return 1

if __name__=='__main__':raise SystemExit(main())
