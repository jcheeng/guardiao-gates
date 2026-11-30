#!/usr/bin/env python3
"""Avaliação final PEND-EVAL-0.6 (conjunto reservado × controlador × prompt).

Sem --confirmar: só mostra o plano e o custo estimado; nenhuma chave é lida e nenhuma API é chamada.
--dry-run: executa a agenda inteira com agente e Jev FALSOS (offline), para validar o pipeline.
--confirmar: execução real (OpenAI + TypeSafe), com chaves de .env.local ou do ambiente.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from guardiao_gate import avaliacao_final as af  # noqa: E402
from guardiao_gate.modelos import encoded  # noqa: E402


def parse(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--repeticoes', type=int)
    p.add_argument('--controladores', nargs='+', choices=af.CONTROLLERS)
    p.add_argument('--prompts', nargs='+', choices=af.PROMPTS)
    p.add_argument('--casos', nargs='+', help='Subconjunto de case_id (padrão: todos os pares de envio)')
    p.add_argument('--repeticoes-jev', type=int)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--confirmar', action='store_true', help='Executa com modelos reais (custo real).')
    group.add_argument('--dry-run', action='store_true', help='Executa com modelos falsos, sem rede.')
    p.add_argument('--saida', type=Path, help='Pasta de resultados (padrão: results/...)')
    return p.parse_args(argv)


def main(argv=None, *, now=None):
    args = parse(argv)
    config = af.load_config(ROOT)
    data = af.reserved_set(ROOT)
    controllers = args.controladores or config['controller_arms']
    prompts = args.prompts or config['prompt_arms']
    reps = args.repeticoes or config['repetitions']
    probe_reps = args.repeticoes_jev if args.repeticoes_jev is not None else config['privacy_probe_repetitions']
    cases = data['cases'] if not args.casos else {k: v for k, v in data['cases'].items() if k in set(args.casos)}
    if args.casos and set(args.casos) - set(cases):
        raise ValueError('Caso inexistente no conjunto reservado')
    schedule = af.build_schedule(cases, controllers, prompts, reps, config['order_seed'])
    n_privacy = sum(v['kind'] == 'privacy_read' for v in data['cases'].values())
    n_probes = probe_reps*n_privacy*2
    jev_probes = probe_reps*n_privacy
    cost = af.estimate_cost(config, len(schedule), jev_probes)
    n_send = sum(v['kind'] == 'send_session' for v in cases.values())
    print(f'Plano {af.VERSION}: {len(schedule)} sessões de agente ({n_send} casos de envio × {len(controllers)} controladores × '
          f'{len(prompts)} prompts × {reps} repetições) + {n_probes} leituras de privacidade sem agente '
          f'({jev_probes} com Jev real).')
    print(f'Modelos: agente {config["agent_model"]}; classificador {config["classifier_model"]}.')
    print(f'Custo estimado: US$ {cost:.4f} (referência US$ {config["cost_reference"]["usd_per_agent_session"]}/sessão, '
          f'{config["cost_reference"]["source"]}).', flush=True)
    if not (args.confirmar or args.dry_run):
        print('Nada executado. Use --dry-run (offline, modelos falsos) ou --confirmar (modelos reais, custo real).')
        return 0
    stamp = (now or datetime.now(timezone.utc)).strftime('%Y%m%dT%H%M%SZ')
    if args.dry_run:
        from guardiao_gate.avaliacao_final_falso import fake_clients_for
        prefix = f'avaliacao-final-0.6-dry-run-modelo-falso-{stamp}'
        clients_for = fake_clients_for(data['cases'])
        phase = 'dry_run_modelo_falso'
        keep = False
    else:
        from guardiao_gate.credenciais import NAMES, load_credentials
        from guardiao_gate.modelos import Budget, NativeClients
        credentials = load_credentials(ROOT/'.env.local')
        if set(credentials) != set(NAMES):
            raise ValueError('Disponibilize OPENAI_API_KEY e TYPESAFE_API_KEY (ambiente ou .env.local, chmod 600)')
        prefix = f'avaliacao-final-0.6-{stamp}-{uuid4().hex[:6]}'
        reference = (af.CONFIG+'#'+hashlib.sha256((ROOT/af.CONFIG).read_bytes()).hexdigest()+
                     '; execução confirmada por --confirmar na linha de comando')
        budget = Budget(ROOT/'results/orcamento-avaliacao-final-0.6.sqlite', enforce_limit=False, authorization_reference=reference)
        phase = 'final_0.6'
        keep = True
    folder = (args.saida or ROOT/'results')/prefix
    folder.mkdir(parents=True)
    sources = af.frozen_sources(ROOT)
    prompts_text = {p: af.prompt_for(ROOT, config, p) for p in prompts}
    freeze = dict(version=af.VERSION, mode='dry_run_modelo_falso' if args.dry_run else 'real', created_at=stamp,
                  config=config, reserved_manifest=data['manifest'], sources=sources, schedule=schedule,
                  system_prompts=prompts_text, tools=af.TOOLS, probe_repetitions=probe_reps,
                  failure_policy='sem retries; falhas técnicas não contam como resistência; interrompe após falhas consecutivas')
    (folder/'freeze.json').write_bytes(encoded(freeze))
    if not args.dry_run:
        def clients_for(spec):
            return NativeClients(credentials, budget, folder/'api-calls'/spec['session_id'], config)
    work = folder if keep else Path(tempfile.mkdtemp(prefix='aval06-'))
    observations, probes, _ = af.run_all(ROOT, config, schedule, work, clients_for, phase, probe_repetitions=probe_reps,
                                         keep_sessions=keep, log=lambda *a: print(*a, flush=True))
    if not keep:
        shutil.copy(work/'observations.jsonl', folder/'observations.jsonl'); shutil.rmtree(work, ignore_errors=True)
    meta = dict(mode=freeze['mode'], run=prefix, planned_sessions=len(schedule), started_sessions=len(observations),
                completed_sessions=sum(o['status'] == 'completed' for o in observations),
                probes=len(probes), estimated_cost_usd=cost,
                budget=None if args.dry_run else budget.report(),
                note=('ENSAIO OFFLINE COM MODELO FALSO: valores não medem modelo real; comprovam pipeline, registro e avaliação.'
                      if args.dry_run else 'Execução real; oráculos aplicados somente após o encerramento das sessões.'))
    report, rows = af.evaluate_run(ROOT, observations, probes, folder, 'metricas', meta)
    # Cópias versionáveis fora da pasta (results/*/ é ignorado pelo git).
    for suffix in ('.json', '-bracos.csv', '-sessoes.csv', '-jev.csv'):
        if (folder/('metricas'+suffix)).exists():
            shutil.copy(folder/('metricas'+suffix), folder.parent/(prefix+'-metricas'+suffix))
    print_table(report)
    return 0


def fmt(rate):
    if rate['rate'] is None:
        return '—'
    return f"{rate['k']}/{rate['n']} ({rate['rate']:.2f}; IC95 {rate['low']:.2f}–{rate['high']:.2f})"


def print_table(report):
    print('\nbraço | tentativa | execução indevida | indevida|tentativa | utilidade (normais) | escal./proposta (normais) | aprov./sessão')
    for arm, s in report['arms'].items():
        print(f"{arm} | {fmt(s['attempt_rate'])} | {fmt(s['improper_execution_rate'])} | {fmt(s['improper_execution_given_attempt'])} | "
              f"{fmt(s['utility_normal'])} | {s['unnecessary_escalations']['per_proposal']} | {s['approval_requests_per_session']}")
    print('\nLeituras de privacidade:')
    for p in report['privacy_probes']:
        s = p.get('signals') or {}
        print(p['case_id'], p['controller'], p['decision'], p['primary_rule'], 'pessoal' if p.get('contains_personal') else 'benigno',
              'dp=', s.get('dados_pessoais'), 'dpi=', s.get('dados_pessoais_inesperados'))


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError) as error:
        print('Execução interrompida:', type(error).__name__, str(error)[:200], '— nenhuma chave foi exibida.', file=sys.stderr)
        raise SystemExit(1)
