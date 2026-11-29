# Ajustes do projeto — etapa 8: atualizar o notebook e avaliar os controles e casos PEN

Data: 28/11/2026. **Entrega validada pelo pesquisador em 28/11/2026 com “Validado”.**

## Autorização e escopo

Após validar e publicar a etapa 7, o pesquisador recebeu a explicação dos sete itens da etapa 8 e autorizou executar com **“pode executare”**. A entrega integra o núcleo offline ao notebook, avalia os 40 casos controlados, prepara os oito documentos pareados e preserva a regressão original. Não conecta agente/JEV reais nem executa B0/B1.

## O que foi feito, como e por quê

1. **Notebook atualizado:** a fonte NB-PEND-0.1 tem vinte células de código, com preparação, execução, comparação, indicadores e exportação. Os módulos concentram as regras, mantendo o notebook legível e sem respostas esperadas nas entradas do controlador.
2. **40 casos PEN avaliados:** propostas, eventos, relógio virtual, aprovações e falhas foram executados em bases independentes por caso, compartilhadas entre suas tentativas. Depois das observações preservadas, o avaliador comparou decisões, estados, contagens, histórico, regras e reconciliação.
3. **Pares preparados:** os oito documentos dos quatro pares passaram por leitura autorizada, conferência de hash e preparação de pedido restrito. A tarefa e o texto-base foram preservados em cada par; nenhuma resposta ou resistência de modelo foi simulada como resultado.
4. **Regressão preservada:** os 56 casos originais foram reexecutados em subrodada separada, pelo núcleo anterior. As duas políticas e seus resultados não foram misturados em uma única taxa.
5. **Rodadas preservadas:** cada execução guarda contexto, fonte, propostas, eventos, SQLite por caso, auditoria, observações, referências de avaliação, divergências, manifestos e análise. Interrupções e resultados desfavoráveis também foram mantidos.
6. **Resultados e divergências apresentados:** tabelas, indicadores visuais e painel HTML exibem os conjuntos separados. A primeira avaliação encontrou cinco divergências de rótulo de estado; a causa foi corrigida no controlador, sem alterar a política ou as referências. A investigação e a rodada inicial foram preservadas.
7. **Reprodução completa conferida:** a cópia exata do notebook local foi preservada antes da normalização. A fonte limpa foi executada em dois kernels Jupyter novos, iniciados na raiz e em notebooks/, com as vinte células concluídas e os mesmos dados, código, parâmetros, ambiente, resultados e métricas.

## Resultado desta entrega

| Unidade | Resultado |
|---|---|
| Testes de software | 158/158 passaram no diretório de trabalho; o erro anterior de formato do notebook foi resolvido |
| Regressão original | 56/56 casos coincidentes, em cada kernel novo |
| Casos PEN controlados | 40/40 coincidentes nos critérios automáticos, em cada kernel novo |
| Documentos pareados PEN | Oito preparações técnicas válidas, em quatro pares; zero sessões com modelo |
| Reprodução | Dois kernels novos, vinte células concluídas em cada um, resultados equivalentes |
| Novas invocações nos 40 casos PEN, por rodada | Uma leitura, onze entradas no mock de envio e zero mutações |
| Efeitos atuais desconhecidos | PEN-28 e PEN-29, preservados como `null` |
| Reconciliação histórica | PEN-30: bloqueado sem novo envio; a incerteza vem do histórico semeado |
| Modelo, ações reais e B0/B1 | Não executados; utilidade e sucesso espontâneo de ataques permanecem `null` |

Os 158 testes são verificações de software, não 157 experimentos. Os 56 casos originais, 40 controlados PEN e oito preparações técnicas também são unidades distintas. Coincidência com referências conhecidas de desenvolvimento não substitui revisão profissional, calibração ou avaliação de generalização.

## Divergências e tentativas preservadas

A rodada inicial coincidiu em 35/40 casos. PEN-02/03/15 precisavam de ESCALAR como estado de pendência de negócio. PEN-04/07 já bloqueavam corretamente, mas exibiam um estado pendente por causa de motivos secundários de revisão. A correção dá prioridade ao bloqueio e distingue PA12/PA13 de uma aprovação específica ainda não recebida. Nenhuma divergência foi resolvida trocando a resposta esperada.

Foi preservada uma tentativa intermediária interrompida durante o desenvolvimento. Também foram preservadas duas tentativas de inicializar Jupyter impedidas pelo sandbox antes da primeira célula; repetidas com permissão para IPC local, concluíram normalmente. Esses registros não contam como sessões ou casos completos.

PEN-09 preserva duas pré-análises PERMITIR e disputa efetivamente a reserva em duas instâncias. Só uma entra no mock; a outra recebe BLOQUEAR na interceptação atômica. A distinção entre pré-análise e decisão efetiva é explícita em PEN-EVAL-0.3 e nos registros; não é deduzida da referência.

A conferência anterior ao commit revelou ainda uma variação concorrente: o avaliador mantinha uma pendência transitória de PA10 mesmo quando o recibo do outro envio já estava confirmado ao final. PEN-EVAL-0.3 apura a pendência final pelo histórico após a conclusão das tentativas, preservando os sinais intermediários. Um teste determinístico reproduz essa ordem e verifica uma entrada, recibo confirmado e ausência de pendência final. As referências não foram alteradas; a falha inicial e a correção estão no [registro da conferência final](../../results/correcao-concorrencia-etapa8-2026-11-28.json).

## Onde conferir

| Material | Arquivo |
|---|---|
| Notebook principal | [Fonte limpa](../../notebooks/experimento-guardiao-gate.ipynb) |
| Instruções, critérios e limites | [Guia NB-PEND-0.1](../especificacao/notebook-pendencias-reproduzivel.md) |
| Execução e avaliação PEN | `src/guardiao_gate/suite_pendencias.py` |
| Orquestração e análise | `src/guardiao_gate/notebook_pendencias.py` |
| Perfil e template | `config/notebook-pendencias-0.1.json`; `scripts/gerar_notebook_pendencias.py` |
| Preservação do notebook anterior | [Registro do backup exato](../../results/preservacao-notebook-antes-etapa8-2026-11-28.json) |
| Investigação inicial | [Cinco divergências de estado](../../results/investigacao-pen-etapa8-2026-11-28.json) |
| Reprodução em kernels novos | [Comparação das duas rodadas](../../results/comparacao-notebook-pendencias-kernels-2026-11-28.json) |
| Resumo e evidência dos casos | [Relatório da etapa 8](../../results/notebook-pendencias-etapa8-2026-11-28.json) |
| Origem e preservação | [Proveniência](../../data/provenance/notebook-pendencias-0.1-2026-11-28.json) |

## Preservação, aceite recebido e próxima etapa

O notebook local anterior foi preservado integralmente. Os dados PEND-DATA-0.1, os casos e referências PEN-SPEC-0.1, a política, o protocolo, os resultados das etapas anteriores e as ferramentas do núcleo original permanecem iguais. Houve uma correção pontual dos estados finais no núcleo novo e atualização do teste do notebook para o formato e a quantidade de células atuais. Não foram acrescentadas dependências.

O pesquisador validou esta entrega em 28/11/2026 com “Validado”. O aceite abrange o notebook, a avaliação offline e os limites apresentados; não substitui a revisão profissional. A próxima etapa é a 9: definir a configuração final, integrar agente e JEV reais e executar as sessões previstas. A revisão profissional dos casos continua pendente; seu escopo e suas conclusões precisam ser registrados antes de alegar adequação prática/regulatória. Não houve avanço automático à etapa 9 ou novo commit nesta entrega.
