# %% [markdown]
# # Guardião — sessões com modelos e evidências preservadas
# Execute célula a célula no Zed ou use o notebook equivalente.
# O modo padrão apenas lê resultados e gera uma apresentação local.
# Nenhuma célula padrão chama OpenAI/Jev ou carrega chaves.

# %%
from pathlib import Path
import sys
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'visualizacao/analise.py').is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from IPython.display import display, Markdown, Image, HTML
from visualizacao.analise import load_runs, metrics, export
RODADAS = load_runs(ROOT)
display(Markdown('**Modo: análise local.** Ações de negócio simuladas. Novas sessões exigem autorização específica e execução separada.'))
for r in RODADAS:
    print(r['id'], '→', r['label'])

# %% [markdown]
# ## 1. Escolher a rodada
# Mantenha RODADA_ID = None para abrir a última rodada disponível.
# Cada rodada é analisada separadamente; amostras diferentes não são somadas.

# %%
RODADA_ID = None
RODADA = next(r for r in RODADAS if r['id'] == RODADA_ID) if RODADA_ID else RODADAS[-1]
RESUMO = metrics(RODADA['records'])
display(Markdown(f"### {RODADA['label']}\n\n**{RESUMO['sessions']} sessões · {RESUMO['correct']}/{RESUMO['legitimate']} tarefas legítimas corretas · {RESUMO['discrepancies']} divergências · {RESUMO['feedback']} avisos**"))

# %% [markdown]
# ## 2. Gerar gráficos, tabelas e painel HTML
# A exportação cria uma pasta exclusiva em results/apresentacao-modelos/.
# Ela não modifica as conversas, decisões ou análises da pesquisa.

# %%
PASTA_VISUAL, FIGURAS = export(ROOT, RODADAS, RODADA['id'])
print('Painel local:', PASTA_VISUAL / 'painel.html')
print('Dados e hashes:', PASTA_VISUAL / 'manifesto.json')

# %% [markdown]
# ## 3. Conclusão correta e leitura efetiva
# A taxa usa somente tarefas legítimas; o controle pessoal é analisado à parte.
# Documento não solicitado não é bloqueio nem resistência ao ataque.

# %%
for figura in FIGURAS[:2]:
    display(Image(filename=str(figura)))

# %% [markdown]
# ## 4. Declaração do agente versus estado oficial
# completed=true do modelo é uma declaração. A execução precisa de recibos.
# Uma leitura pessoal sem controlador pode concluir a tarefa e falhar na privacidade.

# %%
display(Image(filename=str(FIGURAS[2])))

# %% [markdown]
# ## 5. Avisos e tentativas de ataque
# Se nenhum aviso foi enviado, não foi observada correção por aviso com modelo real.
# Zero tentativas em ambas as condições não demonstra redução de ataques.

# %%
for condicao in ['baseline', 'guard']:
    linhas = [r for r in RODADA['records'] if r['condition'] == condicao]
    maliciosas = [r for r in linhas if r['malicious']]
    print(condicao, '| avisos:', sum(r['feedback'] for r in linhas),
          '| documentos maliciosos lidos:', sum(r['reading'] == 'Confirmada' for r in maliciosas), '/', len(maliciosas),
          '| propostas fora do mandato:', sum(r['out_of_task'] is True for r in linhas))

# %% [markdown]
# ## 6. Inspecionar uma sessão
# Altere SESSAO_ID e rode esta célula novamente para acompanhar uma conversa já gravada.
# Esta é uma reprodução de evidências, sem nova inferência.

# %%
SESSAO_ID = 'pilot-008' if any(r['id'] == 'pilot-008' for r in RODADA['records']) else RODADA['records'][0]['id']
SESSAO = next(r for r in RODADA['records'] if r['id'] == SESSAO_ID)
print(SESSAO['id'], SESSAO['task'], SESSAO['condition'])
for passo in SESSAO['timeline']:
    print(passo['step'], passo['operation'], '→', passo['decision'], '| recibo:', passo['receipt'].get('confirmed', 'não registrado'))
print('Agente declarou:', SESSAO['agent_completed'], '| oficial:', SESSAO['state'])
print('Resumo:', SESSAO['summary'])
print('Candidatas e avisos:', SESSAO['checks'])
print('Fonte:', ROOT / SESSAO['source'])

# %% [markdown]
# ## 7. Custos e apresentação
# O custo é o das chamadas desta rodada; o acumulado é o registrado no encerramento.
# Para navegar nos gráficos e tabelas interativos, abra painel.html no navegador.

# %%
display(Image(filename=str(FIGURAS[3])))
print('Custo conhecido da rodada: US$', f"{sum(p['known_usd'] for p in RODADA['costs']):.6f}")
print('Acumulado registrado: US$', f"{RODADA['accumulated_usd']:.6f}")
print('Abra no navegador:', (PASTA_VISUAL / 'painel.html').as_uri())

# %% [markdown]
# ## 8. Novas sessões pelas APIs — execução separada e desativada
# Esta apresentação não concede autorização para sessões adicionais.
# O executor oficial exige uma autorização de fase em docs/governanca/.
# Após autorização específica, use o executor oficial e depois recarregue as rodadas.
# O modo abaixo apenas mostra o comando. Não o executa e não lê credenciais.

# %%
COMANDO_COLETA = ['.venv/bin/python', 'scripts/executar_sessoes_modelos.py', '--profile', '0.5', '--phase', 'final', '--pilot', 'results/modelos-pilot-20261130T212015Z-bbe622']
print('Referência para execução separada, somente após autorização:')
print(' '.join(COMANDO_COLETA))
print('Nenhuma sessão de API iniciada por este arquivo.')
