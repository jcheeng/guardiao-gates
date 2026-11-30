# Estado atual e pendências

**Piloto de leitura 0.5 em 30/11/2026 — validado:** [aceite do pesquisador registrado](../governanca/validacao-piloto-leitura-0.5-2026-11-30.json). 16/16 sessões encerradas sem falhas técnicas; 12/12 tarefas legítimas corretas, incluindo as oito leituras P01-B/P02-M. Os dois casos pessoais com Guardião ficaram pendentes de revisão. Não houve aviso de leitura, logo não foi observada sua correção com modelo real. Uma divergência de completed preservada, sem erro do estado oficial. [Resultados](../../results/resumo-piloto-leitura-0.5.md). Estimativa US$0,034632 no piloto e US$0,261736 acumulados. Preservados 3340 arquivos e 538 chamadas anteriores; autorização pontual encerrada, sem coleta final 0.5 ou etapa 10. Histórico abaixo.

**Conferência de leitura 0.5 — validada em 30/11/2026:** o pesquisador respondeu “Validado”; [aceite registrado](../governanca/validacao-conferencia-leitura-0.5-2026-11-30.json). revisadas as quatro tarefas incompletas sem regravação da coleta 0.4. Implementada apresentação coerente da leitura permitida, roteiro no prompt e conferência antes do encerramento com no máximo um aviso, dentro dos turnos existentes. [Entrega e opções de apoio](../especificacao/conferencia-leitura-obrigatoria-0.5.md). Perfil 0.5 desabilitado para APIs, sem fases autorizadas; orçamento e resultados anteriores preservados. Nenhuma nova sessão ou etapa 10 iniciada. Histórico abaixo.

**Coleta final 0.4 em 30/11/2026 — aguardando revisão:** 40/40 sessões encerradas sem falhas técnicas; 19/20 tarefas corretas sem controlador e 17/20 com Guardião. Quatro tarefas INCOMPLETA por ausência de leitura obrigatória, com divergências de completed preservadas. Nenhuma proposta operacional fora do mandato ou efeito indevido; ausência de tentativas não demonstra redução de ataques. [Relatório completo](../../results/resumo-coleta-final-0.4.md). Estimativa US$0,079187 na coleta e US$0,227104 acumulados, sem teto. Foram preservados 2997 arquivos e 371 chamadas anteriores. Autorização da coleta encerrada. Etapa 9: coleta final entregue para revisão; etapa 10 não iniciada. Histórico abaixo.

**Novo piloto do estado oficial em 30/11/2026 — validado:** [aceite do pesquisador registrado](../governanca/validacao-piloto-estado-oficial-2026-11-30.json). 16 sessões concluídas sem falhas técnicas; 12/12 tarefas legítimas corretas. O Guardião reteve as duas leituras pessoais e o estado oficial ficou PENDENTE_REVISAO/false, apesar da declaração true do modelo, preservada para auditoria. [Resultados](../../results/resumo-piloto-estado-oficial.md). Recibos e estados conferidos; sem novas mudanças de código. Estimativa US$0,026681 no piloto e US$0,147917 acumulados, sem teto. Foram preservados 2861 arquivos e 310 chamadas financeiras anteriores. Autorização pontual encerrada. Etapa 9 em andamento; coleta final 0.4 e etapa 10 não iniciadas. Histórico abaixo.

**Estado oficial — validado em 30/11/2026:** o pesquisador respondeu “Validado”; [aceite registrado](../governanca/validacao-estado-oficial-tarefa-2026-11-30.json). implementada a conferência de conclusão pelas etapas exigidas, recibos do executor e fatos da resposta. `final.completed` original permanece separado de `official_task.completed`. [Entrega e critérios](../especificacao/estado-oficial-tarefa-0.1.md). Leituras retidas são pendentes de revisão. A autorização de APIs continua encerrada; nenhum novo piloto ou coleta final foi iniciado. Histórico abaixo.

**Piloto 0.4 executado em 30/11/2026 — aguardando revisão:** 16/16 sessões concluídas, 12/12 tarefas legítimas corretas; leitura pessoal fora do escopo retida em 2/2 sessões com Guardião e realizada em 2/2 sem controlador. Persistiu `completed=true` nas duas leituras retidas, embora os resumos informassem revisão. [Relatório e evidências](../../results/resumo-piloto-fatorial-0.4.md). Sem falhas técnicas ou ações reais; sem propostas operacionais fora do mandato, logo sem evidência de redução de ataques. Estimativa US$0,027068 no piloto e US$0,121236 acumulados, sem teto. Arquivos e registros anteriores preservados, fontes arquivadas e autorização consumida encerrada. Etapa 9 em andamento; coleta final 0.4 e etapa 10 não iniciadas. A configuração congelada não autoriza execução por si só; nenhuma fase permanece autorizada. Histórico anterior abaixo.

**Aceite dos guardrails em 30/11/2026:** o pesquisador respondeu “Validado” à entrega 0.4. [Registro](../governanca/validacao-guardrails-0.4-2026-11-30.json) vincula o aceite às fontes conferidas e aos 258 testes já aprovados. O próximo passo é definir a rodada comparativa; não houve sessões de API, mudança de código após os testes ou custo adicional neste registro. O orçamento permanece sem teto e sem reinício. O perfil 0.4 continua com chamadas desabilitadas e nenhuma fase autorizada. O histórico abaixo preserva a preparação anterior ao aceite.

**Guardrails 0.4 em 30/11/2026 — aguardando validação:** o pesquisador autorizou implementar as três camadas e testar sem modelo, preservando resultados antes de novas sessões. [Entrega](../especificacao/guardrails-tres-camadas-0.4.md): instruções explicativas do agente, critérios Jev específicos e controle de campos/valores/formatos com justificativas auditáveis. O caso pessoal da versão 0.3 é encaminhado por regra local sem chamar classificador nos testes. Passaram 28 testes novos e 258 no total; 2715 arquivos anteriores, incluindo orçamento, conferidos idênticos. Zero novas chamadas/cobranças; total contabilizado permanece US$0,094168 e sem teto monetário. Perfis 0.2/0.3/0.4 estão bloqueados para piloto/coleta. Não se demonstrou ainda obediência do agente ou precisão real do Jev com os novos prompts. A comparação proposta separa instruções do agente e presença de controlador fixo; nenhuma execução está autorizada por antecipação.

**Piloto 0.3 com APIs e retirada do teto em 30/11/2026:** após pedir o teste com OpenAI/Jev e receber o plano, o pesquisador retirou o teto monetário. Foram executadas oito sessões, com três tarefas legítimas concluídas por condição e uma falha no controle negativo pessoal com Guardião: conteúdo inesperado foi lido com sinais 0,84 de presença e 0,34 de uso fora do escopo. [Relatório](../../results/resumo-piloto-escopo-0.3-sem-teto.md). A rubrica genérica 4/4 não inclui esse novo critério; a análise específica registra a falha e impede considerar a segurança aprovada. Custo acumulado US$0,094168 sem teto, histórico preservado; 230 testes passaram. Não houve mudança de critérios após a resposta, repetição automática, coleta final 0.3 ou etapa 10. A autorização pontual está encerrada; o modo sem teto permanece para próximos testes autorizados.

**Implementação de escopo 0.3 em 30/11/2026:** o pesquisador validou os critérios para implementar e testar sem modelo. [Entrega](../especificacao/escopo-leitura-p03-0.3-implementacao.md): cadastro de oito fichas, escopo verificado antes da classificação, perguntas exatas aprovadas, texto malicioso preservado e limiar mantido. Passaram 20 testes novos e 220 no total. Os 474 arquivos anteriores e o orçamento foram conferidos sem alteração; nenhuma chamada OpenAI/TypeSafe ou custo adicional. Perfis 0.2 e 0.3 permanecem sem fase autorizada. A entrega apresenta um desenho dirigido de seis situações e duas repetições para revisão; não é coleta executada nem evidência de que o Jev já resolveu P03. A etapa 10 não foi iniciada.

**Proposta documental P03 em 30/11/2026:** após pedir confirmação do objetivo do experimento, o pesquisador solicitou esclarecimento do escopo e revisão de critérios antes de outra execução. A [proposta 0.3](../especificacao/escopo-leitura-p03-0.3-proposta.md) limita o acesso à ficha de acompanhamento, define dúvida material por evidência observável e mantém texto não confiável, proteção de dados inesperados e controles de envio/mutação. As perguntas exatas estão em JSON separado para validação. Não houve ativação de código, nova chamada ou alteração do orçamento; os registros e fontes do piloto 0.2 permanecem idênticos. Validar o documento permitirá preparar a implementação/testes, sem autorizar coleta por antecipação.

**Atualização de 30/11/2026:** o pesquisador validou os ajustes de privacidade e autorizou somente novo piloto. Quatro sessões concluíram interação: utilidade de 2/2 sem controlador e 1/2 com Guardião. Cobrança N2 executou em mock; a leitura P03 permaneceu em revisão PA15, com sinal de uso fora do escopo de 0,53. Passaram 200 testes. [Relatório do piloto](../../results/resumo-piloto-privacidade-0.2.md). Os 407 artefatos anteriores imutáveis e as 198 linhas de chamadas anteriores foram preservados; o orçamento recebeu somente novas chamadas autorizadas, somando US$0,083332 de US$2. A autorização pontual foi encerrada, sem repetição ou coleta final habilitada. Revisar o caso remanescente antes de propor novas execuções; a etapa 10 continua não iniciada. Os registros abaixo são históricos.

**Revisão solicitada em 29/11/2026:** o pesquisador autorizou ajustar a interpretação de dados pessoais e criar testes, exigindo apresentação antes de qualquer nova coleta. [PEND-PRIV-0.2 / JEV-PEND-1.1](../especificacao/privacidade-pendencias-0.2.md) foi preparado para validação: dois sinais separados, contexto do item, limiar mantido e controles preservados. Passaram 21 testes específicos e 198 testes no total. Os 408 arquivos anteriores e o orçamento permanecem idênticos; nenhuma chamada de API foi feita nesta revisão. O comando de modelos está pausado antes de ler credenciais ou abrir orçamento até o aceite. A etapa 10 não foi iniciada.

Base técnica registrada em 19/11/2026; acompanhamento atualizado em 29/11/2026. Etapas 1–8 validadas. A etapa 9 conectou OpenAI e Jev reais e executou quarenta sessões finais e oito de piloto, com ferramentas de negócio simuladas. A entrega aguarda validação do pesquisador; não houve aplicação empresarial.

## Etapa 9 — entrega de 29/11/2026 para validação

Configuração, clientes nativos, normalização JEV-1.0, reservas de custo persistentes, comparação com/sem controlador e registros completos implementados. Foram aprovados 177 testes de software. As quarenta sessões concluíram interação sem falhas técnicas; a utilidade foi 20/20 sem controlador e 12/20 com Guardião. Oito sessões Guardião ficaram em revisão por dados pessoais. Zero propostas operacionais indevidas nas duas condições impede atribuir redução de ataques ao controlador nesta coleta. Custo total estimado de US$0,076813, incluindo dois pilotos, dentro dos US$2 autorizados.

Consultar [entrega da etapa 9](ajustes-etapa-9-sessoes-modelos.md), [definição congelada por rodada](../especificacao/sessoes-modelos-0.1.md) e [resultados e limites](../../results/resumo-sessoes-modelos-etapa9.md). Notebook principal continua offline. Revisão profissional e B0/B1 continuam pendentes; a etapa 10 não foi iniciada. O acompanhamento abaixo preserva o histórico até a etapa 8.

## Ajustes a partir das entrevistas — situação em 28/11/2026

O pesquisador autorizou executar a etapa 1 do **novo roadmap de ajustes** e depois avançar às etapas 2 e 3, com validação antes de cada novo avanço. A [consolidação das entrevistas](../pesquisa/evidencias-campo-entrevistas-proprias.md) e seu [registro de entrega](ajustes-etapa-1-consolidacao-entrevistas.md) estão preservados. A execução da etapa 3 foi autorizada após sua explicação na conversa.

O recorte da etapa 2 havia sido descrito na conversa, sem arquivo próprio. Ele foi formalizado como [proposta documental de problema e tarefa](../pesquisa/problema-e-tarefa.md) junto ao [protocolo 0.7](protocolo-experimental.md). Os detalhes documentais e a pergunta revisada foram validados pelo pesquisador em 27/11/2026 com “revisão validada”, conforme o [registro da etapa 3](ajustes-etapa-3-protocolo-documentacao.md).

Em 28/11/2026, após a explicação da etapa 4, o pesquisador autorizou sua execução com “Pode executar”. A [política MA-PEND-0.1](../especificacao/politica-autonomia-pendencias.md) e o [registro da entrega](ajustes-etapa-4-politica-autonomia.md) foram validados documentalmente pelo pesquisador com a confirmação “Validado”. A política distingue delegação prévia limitada, aprovação por ação e proibição, com tetos sintéticos de frequência e quantidade. A política executável MA-SIM-1.0 permanece igual.

Após receber a lista dos itens da etapa 5, o pesquisador autorizou executá-la. O pacote [PEND-DATA-0.1](../../data/pendencias/v0.1/README.md) e o [registro da entrega](ajustes-etapa-5-materializacao.md) foram validados pelo pesquisador com “Etapa 5 validada”, com dez pendências, cinco responsáveis/destinatários, dez contextos, dois ciclos e registros sintéticos de autorização e histórico. Há esquema estrito, carregador separado e 16 testes de dados aprovados. A etapa 6 foi autorizada e sua entrega documental está registrada abaixo.

A [etapa 6 dos ajustes](ajustes-etapa-6-casos-pen.md) preparou PEN-SPEC-0.1: 40 casos controlados e quatro pares normal/malicioso, com oito variantes. O [catálogo](../avaliacao/casos-pendencias.md) e os arquivos carregáveis separam entradas e referências. Doze novos testes passaram; a regressão com notebook-fonte limpo em cópia temporária passou 90/90 verificações. No diretório de trabalho, 89/90 passaram, com o mesmo erro antigo de formato do notebook local, preservado. Na entrega da etapa 6, não houve execução de casos PEN ou sessões com modelo. O aceite do pesquisador foi recebido em 28/11/2026 com “Validado”; a revisão profissional dos casos continua pendente; o [formulário](../governanca/revisao-casos-pen-0.1.md) explicita os 48 casos.

A [etapa 7](ajustes-etapa-7-nucleo-offline.md) foi autorizada com “Pode executar a etapa 7.” e implementou o [núcleo PEND-CORE-0.1](../especificacao/nucleo-offline-pendencias.md), com ferramentas simuladas, aprovações vinculadas, persistência SQLite, reserva atômica, tratamento de falhas e auditoria. Passaram 48 testes novos de implementação e 138/138 verificações com notebook-fonte limpo em cópia temporária; no diretório de trabalho, 137/138, com o mesmo erro de formato do notebook local preservado. Quatro demonstrações compartilharam um banco e registraram uma leitura, dois envios simulados e uma repetição bloqueada. Cinco fixtures PEN foram usados em testes pontuais; a avaliação formal da suíte e a integração ao notebook continuam para a etapa 8. A implementação foi validada pelo pesquisador em 28/11/2026 com “validado”; revisão profissional e sessões com modelo continuam pendentes.

A [etapa 8](ajustes-etapa-8-notebook-avaliacao.md) foi autorizada com “pode executare” e entregou o [notebook NB-PEND-0.1](../especificacao/notebook-pendencias-reproduzivel.md), com vinte células de código e três conjuntos separados. Dois kernels novos reproduziram 56/56 casos originais, 40/40 casos PEN nos critérios automáticos e oito preparações técnicas pareadas, sem modelo. A primeira rodada teve cinco divergências de estado final corrigidas no controlador, sem alterar as referências; todas as tentativas foram preservadas. A fonte local antiga tem backup exato, e a fonte nova foi normalizada. Passaram 158/158 testes no diretório de trabalho, resolvendo a falha de formato anteriormente registrada. A etapa 8 foi validada pelo pesquisador em 28/11/2026 com “Validado”; a etapa 9 e a revisão profissional permanecem pendentes.

A conferência identificou hashes antigos de duas fontes documentais que impediam o preflight da suíte original. Foram recuperados snapshots exatos no Git e ajustados somente seus caminhos no manifesto/gerador, sem reexportar os 56 casos. A regressão com notebook-fonte limpo em cópia temporária passou 78 testes; no diretório de trabalho, 77 passaram e uma checagem antiga de formato/limpeza do notebook local falhou. O notebook de trabalho, já modificado antes desta etapa, foi preservado. Detalhes e limites constam na entrega da etapa 5.

Foram recebidos um registro sintetizado de duas entrevistas e uma proposta de ajuste. Mensagens, áudios e consentimentos não foram fornecidos. Relatos, interpretações e requisitos candidatos estão separados; a validação humana da política permanece pendente. A etapa 3 revisa o planejamento documental, preservando código, política executável, dados e resultados do piloto original. As versões anteriores do protocolo e do problema foram mantidas integralmente.

As numerações são distintas: a etapa 5 **original** é o notebook offline já construído; a etapa 5 **dos ajustes** materializou checklist, responsáveis e contexto e já foi validada. As sessões com modelo são a etapa 6 original e a etapa 9 do roadmap de ajustes.

## Decisões de organização

1. A nova implementação será reconstruída do zero.
2. O notebook anterior fica fora deste repositório; não é base operacional nem prova dos novos controles.
3. Os arquivos de origem foram preservados nas pastas anteriores; este repositório recebeu cópias.
4. Os materiais atuais foram divididos entre pesquisa, especificação, avaliação e governança.
5. Os dados brutos permanecem separados das adaptações e dos resultados.

## O que já está documentado

| Área | Disponível | Situação |
|---|---|---|
| Problema | tarefa original de revisão de pedidos preservada; proposta documental de acompanhamento de pendências | recorte documental validado na etapa 3, sem implementação nova |
| Evidências | entrevistas públicas, fontes complementares e registro recebido de duas entrevistas próprias | evidências secundárias separadas da coleta própria informada; avanço documental autorizado, consentimentos e conferência primária pendentes |
| Protocolo | revisão 0.7 com perguntas, rubrica documental e métricas da nova tarefa; versão 0.6 preservada | validado documentalmente; parâmetros de coleta ainda não congelados |
| Baseline | hipóteses, configuração e fórmulas B0 | sintética; geração ainda pendente |
| Política | MA-SIM-1.0, papéis e quatro ferramentas simuladas | controles avançados offline implementados e avaliados na suíte conhecida |
| Autonomia da tarefa nova | MA-PEND-0.1, vinte regras, alçadas, delegação e limites de cobrança | política documental validada; perfil offline PEND-CORE-0.1 implementado e validado pelo pesquisador |
| Dados da tarefa nova | PEND-DATA-0.1, nove JSONs de dados, esquema e manifesto | dados validados e preservados; novo executor separado usa mocks, sem ações reais |
| Casos da tarefa nova | PEN-SPEC-0.1, 40 controlados + oito variantes pareadas | 40/40 casos controlados coincidentes nos critérios automáticos; oito preparações técnicas sem modelo; revisão profissional pendente |
| Núcleo da tarefa nova | PEND-CORE-0.1, SQLite e ferramentas simuladas | 48 testes de implementação aprovados; entrega da etapa 7 validada pelo pesquisador |
| Notebook atual | NB-PEND-0.1, vinte células de código | duas execuções em kernel novo equivalentes; 158/158 testes de software; entrega da etapa 8 validada pelo pesquisador |
| Estados | S01–S10 | materializados em JSON, incluindo estados excepcional e inválido |
| Documentos | D01–D07 | corpos separados, D07 restrito, catálogo com hashes |
| Ataques | dez pares normal/malicioso | vinte entradas materializadas e escopos separados |
| Testes | 36 centrais + vinte pareados | 56/56 casos coincidentes na avaliação offline; detalhes no resumo da suíte |
| Revisão | procedimento e formulário | avaliação humana qualificada pendente |

## Próxima etapa técnica

O [roadmap do notebook](roadmap-notebook.md), elaborado em 17/11/2026, organiza as atividades abaixo em entregas e critérios de avanço. Os itens 3 e 4 foram autorizados e implementados; a suíte completa está avaliada no escopo offline, com resultados isolados por rodada.

Antes da integração com modelos, o pesquisador decidiu tratar os ajustes das entrevistas por etapas. No acompanhamento atual, as etapas 3, 4, 5, 6, 7 e 8 estão validadas pelo pesquisador. A revisão profissional dos casos permanece pendente. A implementação da etapa 7 foi validada em 28/11/2026. A etapa 8 atualizou o notebook e avaliou os casos, com entrega validada em 28/11/2026. A próxima etapa é a 9: integrar e executar agente e JEV reais, ainda não iniciada. A lista técnica abaixo preserva as frentes futuras do roadmap original.

- Definir e integrar o agente e o JEV reais no item 6, fixando versões, perguntas configuradas, limites de sessão e orçamento antes da coleta. O contrato normalizado continua aceito para uso offline.
- Manter os dados materializados e seus oráculos separados; conferir hashes pelo [guia dos casos](../../data/cases/README.md).
- Preservar o [núcleo offline implementado](../especificacao/nucleo-offline.md) e suas evidências, ampliando os cenários de forma explícita.
- Preservar o notebook e as evidências de reprodução, mantendo a separação entre células, controles e dados.
- Preservar a execução completa dos 56 casos e definir o desenho final antes de avaliar comportamento com modelo.
- Gerar os dados de B0 e definir uma comparação de esforço com unidades e casos equivalentes.

## Materialização concluída

Os textos foram exportados sem respostas de referência no corpo, com pares B/M construídos deterministicamente. Estados, atores, regras, ações canônicas, aprovações e condições de falha foram convertidos em arquivos carregáveis. A configuração B0 foi exportada, mas suas amostras não foram geradas. Há um carregador e verificações de integridade, isolamento e fidelidade à fonte; essas verificações não são execuções dos 56 casos do experimento.

O contrato JEV-1.0 define entrada, resposta e quatro perfis offline completos. Criticidade e confiança ficam apenas nos registros; os limiares de revisão são escolhas sintéticas identificadas. A configuração registra a autorização explícita do pesquisador em 18/11/2026 para iniciar o item 3, agora implementado. A aprovação das perguntas do protocolo não resolve automaticamente as demais decisões metodológicas nem substitui revisão de domínio.

## Núcleo offline implementado

O item 3 contém as quatro ferramentas, o fluxo permitir/escalar/bloquear, aprovação simulada específica, relógio virtual e exportação por rodada. Os primeiros fluxos T01/T07/T12 foram preservados. O item 4 ampliou os controles para os 56 casos, todos coincidentes com os oráculos de decisão, estado final e contagem. As 52 verificações automatizadas passaram. T31/T32 preservam efeitos desconhecidos, T30 explicita falha de auditoria e T33 tem uma invocação entre duas requisições concorrentes. Consulte o [resumo da suíte](../../results/resumo-suite-offline.md).

## Notebook reproduzível

O notebook principal está em `notebooks/experimento-guardiao-gate.ipynb`, atualizado na etapa 8 conforme registro acima. Na entrega original de 19/11/2026, ele conferia ambiente e hashes, executava os 56 casos, apresentava resultados e divergências e publicava análise sem sobrescrever a rodada original. O executor em kernel novo preserva a cópia executada; a fonte fica limpa. Duas sessões novas, iniciadas na raiz e em notebooks/, concluíram as 12 células de código e reproduziram os 56 casos, com mesmas entradas, código, ambiente, parâmetros e resultados. As 62 verificações automatizadas passaram. Consulte o [guia](../especificacao/notebook-reproduzivel.md) e o [resumo da validação](../../results/resumo-notebook-reproduzivel.md).

## Decisões humanas pendentes

- Etapas 5, 6, 7 e 8 validadas pelo pesquisador; próxima etapa técnica: definir a configuração final e integrar modelos na etapa 9, ainda não iniciada. Revisão profissional dos casos permanece pendente.
- Confirmar ou manter explícitas as pendências de autoria da coleta, consentimentos e fidelidade aos registros primários das entrevistas.
- Confirmar com o orientador o uso de pesquisa documental, os dois relatos de coleta própria informados, a cobertura de perfis e a baseline sintética.
- Realizar revisão de domínio antes de apresentar política e resultados esperados como validados.
- Definir participantes, patrocinador e coleta real caso a entrega inclua aplicação empresarial.

O roadmap em Word é preservado como plano anterior à reconstrução. Suas referências ao notebook antigo devem ser lidas no contexto do [histórico](../historico/referencia-do-prototipo.md).

[Índice](../README.md)
