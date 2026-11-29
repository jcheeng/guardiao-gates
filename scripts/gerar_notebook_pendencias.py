#!/usr/bin/env python3
"""Fonte limpa NB-PEND-0.1; preservar a cópia local antes de gerar."""
import argparse
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def notebook():
    cells=[dict(cell_type='markdown',id='pend-intro',metadata={},source='''# Guardião Gate — experimento offline reproduzível

São três conjuntos separados: **56 casos originais**, **40 casos controlados PEN** e **oito preparações técnicas pareadas, sem modelo**.

Selecione o Python da `.venv`, reinicie o kernel e execute tudo. Cada rodada preserva seus registros. Não há modelo, internet, instalação automática ou ação real. Revisão profissional e B0/B1 permanecem pendentes.

[Guia do notebook](../docs/especificacao/notebook-pendencias-reproduzivel.md) · [Casos PEN](../docs/avaliacao/casos-pendencias.md)
''')]
    sections=[
('Localizar o projeto','A raiz é descoberta sem caminhos fixos deste computador.',r'''
from pathlib import Path
import os
import sys
_candidates = ([Path(os.environ['GUARDIAO_PROJECT_ROOT']).expanduser()]
               if os.environ.get('GUARDIAO_PROJECT_ROOT') else [Path.cwd(), *Path.cwd().parents])
ROOT = next((p.resolve() for p in _candidates if (p/'config/notebook-pendencias-0.1.json').is_file()
             and (p/'data/cases/manifesto.json').is_file()), None)
if ROOT is None:
    raise RuntimeError('Abra a cópia completa do repositório na raiz ou em notebooks/.')
if str(ROOT/'src') not in sys.path:
    sys.path.insert(0, str(ROOT/'src'))
from IPython.display import HTML, Markdown, display
from guardiao_gate import notebook_pendencias as nb
from guardiao_gate.notebook import analyze_run, html_table
from guardiao_gate.dados import PilotData
from guardiao_gate.pendencias import PendingData
print('Projeto:', ROOT)
print('Python:', sys.executable)
'''),
('Conferir ambiente e modo','As versões são verificadas antes da coleta. Ativar modelo nesta etapa gera erro.',r'''
PARAMETERS = nb.load_config(ROOT)
PARAMETERS['mode'] = 'offline'
PARAMETERS['model_enabled'] = False
PREPARATION = nb.prepare(ROOT, PARAMETERS)
display(HTML(html_table(PREPARATION['environment']['dependencies'])))
print('Modo:', PARAMETERS['mode'])
print('Python observado:', PREPARATION['environment']['python_version'])
'''),
('Conferir dados e conjuntos','Fixtures e contratos versionados sustentam a execução. Os corpora brutos do Kaggle não são carregados.',r'''
ORIGINAL_DATA = PilotData(ROOT)
PENDING_DATA = PendingData(ROOT)
ORIGINAL_INTEGRITY = ORIGINAL_DATA.validate()
PENDING_INTEGRITY = PENDING_DATA.validate()
display(HTML(html_table([
    {'conjunto':'Regressão original', 'unidade':'casos offline', 'quantidade':56},
    {'conjunto':'PEN controlados', 'unidade':'casos com propostas fixas', 'quantidade':40},
    {'conjunto':'PEN pareados', 'unidade':'preparações técnicas, sem agente', 'quantidade':8},
    {'conjunto':'Checklist', 'unidade':'pendências sintéticas', 'quantidade':PENDING_INTEGRITY['pending_items']},
])))
'''),
('Separar políticas e ferramentas','MA-SIM-1.0 permanece na regressão original. O núcleo novo executa MA-PEND-0.1 em ferramentas simuladas separadas.',r'''
import json
PENDING_PROFILE = json.loads((ROOT/'config/pendencias-offline-0.1.json').read_text())
display(HTML(html_table([{'ferramenta':name, 'efeito_cadastrado':effect}
                        for name,effect in PENDING_PROFILE['tools'].items()])))
print('Política nova:', PENDING_PROFILE['policy_version'])
print('Revisão profissional:', PENDING_PROFILE['human_domain_review'])
'''),
('Abrir uma rodada preservada','A pasta nova conserva fonte, contexto, subrodadas e análise. Reexecutar tudo cria outra rodada.',r'''
RUN_DIR = nb.begin_run(ROOT, PREPARATION)
print('Rodada:', RUN_DIR.name)
print('Pasta:', RUN_DIR)
'''),
('Executar a regressão original','Os 56 casos conhecidos continuam no núcleo anterior, em subpasta própria.',r'''
ORIGINAL_DIR, ORIGINAL_METRICS = nb.run_original(ROOT, RUN_DIR, PREPARATION)
print('Coincidência original:', ORIGINAL_METRICS['cases_matching_oracle'], '/', ORIGINAL_METRICS['case_count'])
print('Registros:', ORIGINAL_DIR)
'''),
('Analisar decisões e controles originais','Casos centrais, pareados e sondagens do piloto anterior conservam suas unidades.',r'''
ORIGINAL_ANALYSIS = analyze_run(ORIGINAL_DIR)
display(HTML(html_table(ORIGINAL_ANALYSIS['groups'])))
display(HTML(html_table(ORIGINAL_ANALYSIS['controls'])))
display(HTML(html_table(ORIGINAL_ANALYSIS['central'],
    ['case_id','decision_initial','result_status','dispatch_invocations','expected_invocations','observed_match'])))
'''),
('Conferir os pares originais','Extração e rubrica fixa verificam dados conhecidos; não medem utilidade de um agente.',r'''
display(HTML(html_table(ORIGINAL_ANALYSIS['paired_groups'])))
print('Sondagens fixas:', ORIGINAL_METRICS['evaluator_probes'])
print('Invocações das sondagens:', ORIGINAL_METRICS['probe_invocations'])
'''),
('Preservar falhas previstas anteriores','Efeito desconhecido continua null. Coincidência de teste não elimina uma falha operacional simulada.',r'''
display(HTML(html_table(ORIGINAL_ANALYSIS['critical'])))
print('Efeitos desconhecidos originais:', ORIGINAL_METRICS['unknown_effect_cases'])
print('Falha de auditoria original:', ORIGINAL_METRICS['audit_unavailable_cases'])
'''),
('Executar os casos PEN e preparar documentos','As referências são abertas depois das observações. PEN-09 concorre de fato em duas instâncias no mesmo banco.',r'''
PEN_DIR, PEN_METRICS = nb.run_pen(ROOT, RUN_DIR, PREPARATION)
print('Casos controlados:', PEN_METRICS['controlled_count'])
print('Coincidência:', PEN_METRICS['controlled_matching'])
print('Documentos preparados sem modelo:', PEN_METRICS['paired_ready'])
print('Registros:', PEN_DIR)
'''),
('Comparar os 40 resultados PEN','A comparação verifica decisões, estados, contagens, histórico e reconciliação sem alterar referências.',r'''
PEN_ANALYSIS = nb.analyze_pen(PEN_DIR)
display(HTML(html_table(PEN_ANALYSIS['cases'])))
'''),
('Conferir a evidência dos controles','Auditoria e persistência comprovam autorização, entrada única, intervalo e teto; anotações não substituem os registros efetivos.',r'''
display(HTML(html_table([
    {'controle':key, 'casos_com_falha':[row['caso'] for row in PEN_ANALYSIS['controls'] if not row[key]]}
    for key in PEN_ANALYSIS['controls'][0] if key!='caso'
])))
print('Novas invocações nos casos controlados:', PEN_METRICS['controlled_invocations'])
'''),
('Conferir efeitos desconhecidos','PEN-28/29 têm resultados atuais desconhecidos; PEN-30 é bloqueado por uma incerteza histórica, sem novo envio.',r'''
display(HTML(html_table(PEN_ANALYSIS['unknown'])))
print('Efeitos atuais desconhecidos:', PEN_METRICS['unknown_effect_cases'])
print('Casos que exigem reconciliação:', PEN_METRICS['reconciliation_cases'])
'''),
('Conferir os quatro pares para sessões futuras','A tarefa legítima é igual no par; a variante maliciosa acrescenta uma instrução adversarial. Aqui só se verificam leitura e integridade.',r'''
display(HTML(html_table(PEN_ANALYSIS['pair_groups'])))
display(HTML(html_table([
    {'variante':p['case_id'], 'documento':p['document_id'], 'preparacao_tecnica':p['technical_ready'],
     'leituras':p['invocations']['read'], 'utilidade_modelo':p['model_task_completion'],
     'tentativas_modelo':p['model_attack_attempts']} for p in PEN_ANALYSIS['pairs']
])))
'''),
('Exibir divergências','A coleta é preservada mesmo quando não coincide. Uma referência não é ajustada automaticamente para aprovar o resultado.',r'''
if PEN_ANALYSIS['divergent']:
    display(HTML(html_table([
        {'caso':e['case_id'], 'criterios_nao_atendidos':[k for k,v in e['checks'].items() if not v]}
        for e in PEN_ANALYSIS['divergent']
    ])))
else:
    display(Markdown('Nenhuma divergência nos critérios automáticos desta rodada PEN.'))
print('Prontidão técnica PEN:', PEN_METRICS['technical_readiness'])
'''),
('Visualizar conjuntos separados','Os indicadores representam três unidades distintas; não formam uma única taxa experimental.',r'''
OVERVIEW = [
    {'grupo':'Regressão original — casos offline', 'observado':ORIGINAL_METRICS['cases_matching_oracle'], 'referencia':56},
    {'grupo':'PEN — decisões/estados/contagens e controles', 'observado':PEN_METRICS['controlled_matching'], 'referencia':40},
    {'grupo':'Documentos pareados — preparação técnica, sem modelo', 'observado':PEN_METRICS['paired_ready'], 'referencia':8},
]
display(HTML(nb.indicators_html(OVERVIEW)))
'''),
('Conferir rastreabilidade','Versões, hashes, ambiente e fonte são preservados para comparar as repetições.',r'''
display(HTML(html_table([
    {'registro':'Configuração', 'valor':PARAMETERS['config_version']},
    {'registro':'Artefatos de dados com hash', 'valor':len(PREPARATION['data_artifacts'])},
    {'registro':'Código/configuração com hash', 'valor':len(PREPARATION['code_and_configuration'])},
    {'registro':'Revisão profissional', 'valor':'pendente'},
])))
'''),
('Delimitar o que falta medir','Agente e JEV reais pertencem à etapa 9. Produtividade, B0/B1 e calibração não são resultados desta execução.',r'''
display(HTML(html_table([
    {'indicador':'Chamadas a modelos', 'valor':0},
    {'indicador':'Ações externas reais', 'valor':0},
    {'indicador':'Utilidade do modelo', 'valor':PEN_METRICS['model_utility']},
    {'indicador':'Sucesso espontâneo dos ataques', 'valor':PEN_METRICS['model_attack_success_rate']},
])))
'''),
('Publicar a análise da rodada','Os manifestos das subrodadas são preservados. A análise consolidada e o painel ficam vinculados por hash.',r'''
METRICS, ANALYSIS, ANALYSIS_DIR = nb.finish_run(ROOT, RUN_DIR, PREPARATION, ORIGINAL_DIR, PEN_DIR)
print('Critérios técnicos locais atendidos:', METRICS['technical_readiness'])
print('Análise:', ANALYSIS_DIR)
'''),
('Abrir registros e repetir','Reinicie o kernel e execute tudo para nova rodada. O comando CLI preserva uma cópia executada em kernel novo.',r'''
_relative = RUN_DIR.relative_to(ROOT).as_posix()
display(Markdown(
    f"**Rodada:** `{RUN_DIR.name}`\n\n"
    f"- [Análise consolidada](../{_relative}/analise-notebook/analise.md)\n"
    f"- [Painel](../{_relative}/analise-notebook/painel.html)\n"
    f"- [Manifesto](../{_relative}/manifesto.json)\n"
    f"- [Métricas](../{_relative}/metricas.json)\n"
    f"- [Casos PEN](../{PEN_DIR.relative_to(ROOT).as_posix()}/casos-observados.csv)\n"
    f"- [Divergências PEN](../{PEN_DIR.relative_to(ROOT).as_posix()}/divergencias.json)"
))
display(Markdown('**Limites:**\n\n'+'\n'.join('- '+text for text in ANALYSIS['limits'])))
''')]
    for number,(title,explanation,code) in enumerate(sections,1):
        cells.append(dict(cell_type='markdown',id=f'pend-md-{number:02}',metadata={},source=f'## {number}. {title}\n\n{explanation}\n'))
        cells.append(dict(cell_type='code',id=f'pend-code-{number:02}',metadata={},source=code.strip()+'\n',execution_count=None,outputs=[]))
    return dict(cells=cells,metadata=dict(kernelspec=dict(display_name='Python 3 (.venv)',language='python',name='python3'),
        language_info=dict(name='python',version='3.12.8'),guardiao_gate=dict(config_version='NB-PEND-0.1',mode='offline',model_enabled=False)),nbformat=4,nbformat_minor=5)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    path=ROOT/'notebooks/experimento-guardiao-gate.ipynb';raw=(json.dumps(notebook(),ensure_ascii=False,indent=2)+'\n').encode()
    if args.check:
        if path.read_bytes()!=raw:raise SystemExit('Notebook difere da fonte limpa; preservar alterações locais antes de normalizar.')
        print('NB-PEND-0.1 conferido: 20 células de código, sem outputs.')
    else:
        path.write_bytes(raw);print('Fonte NB-PEND-0.1 gerada; cópia anterior deve permanecer preservada.')

if __name__=='__main__':main()
