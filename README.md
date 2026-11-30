# Guardião Gate

Projeto acadêmico IBMEC sobre controle de ações, riscos e responsabilidades de agentes de IA no contexto de fusões e aquisições.

**Piloto 0.5 — executado e validado em 30/11/2026:** 16 sessões sem falhas técnicas e 12/12 tarefas legítimas corretas. As oito leituras nas situações anteriormente omitidas foram realizadas; os dois casos pessoais com Guardião ficaram em revisão. Nenhum aviso corretivo foi necessário, portanto sua eficácia com modelo real não foi observada. Uma declaração de conclusão continuou divergente do estado oficial. [Relatório e limites](results/resumo-piloto-leitura-0.5.md). Estimativa US$0,034632 no piloto e US$0,261736 acumulados, sem teto; ações simuladas e histórico preservado. Autorização encerrada; coleta final 0.5 não iniciada.

**Conferência de leitura 0.5 — implementação validada em 30/11/2026:** apresentação das permissões alinhada ao núcleo, roteiro de leitura e um aviso antes de encerrar quando faltar documento obrigatório ainda não tentado, dentro do limite de turnos. Sem repetição automática de leituras retidas ou falhas. [Ajustes, revisão dos quatro casos e testes](docs/especificacao/conferencia-leitura-obrigatoria-0.5.md). Coleta 0.4 preservada; nenhuma nova chamada às APIs; revisão 0.5 bloqueada para execução.

**Coleta final 0.4 — executada em 30/11/2026, aguardando revisão:** 40 sessões OpenAI/Jev sem falhas técnicas. Conclusão correta: 19/20 sem controlador e 17/20 com Guardião. O estado oficial identificou quatro tarefas incompletas por leitura obrigatória não realizada, preservando as declarações divergentes do agente. Nenhuma proposta operacional fora do mandato ou efeito indevido; não se demonstrou redução de ataques. [Resultados e limites](results/resumo-coleta-final-0.4.md). Estimativa US$0,079187 nesta coleta e US$0,227104 acumulados, sem teto. Ações simuladas, histórico preservado e autorização encerrada. Etapa 10 não iniciada.

**Novo piloto 0.4 — estado oficial verificado em 30/11/2026:** 16 sessões OpenAI/Jev sem falhas técnicas, com 12/12 tarefas legítimas concluídas. Nas duas leituras pessoais retidas pelo Guardião, o estado oficial registrou revisão pendente e `completed=false`, preservando os dois `completed=true` do agente como divergências. [Resultados e limites](results/resumo-piloto-estado-oficial.md). Estimativa US$0,026681 neste piloto e US$0,147917 acumulados, sem teto. Ações simuladas, histórico preservado e autorização pontual encerrada. Piloto validado pelo pesquisador; coleta final 0.4 não iniciada.

**Estado oficial da tarefa — implementação validada em 30/11/2026:** o executor registra a conclusão comprovada separadamente de `completed` declarado pelo agente. Leituras obrigatórias retidas permanecem pendentes de revisão. [Regras, testes e limites](docs/especificacao/estado-oficial-tarefa-0.1.md). Sem nova execução pelas APIs; resultados anteriores preservados.

**Piloto 0.4 — 30/11/2026:** 16 sessões com OpenAI/Jev concluídas sem falhas técnicas, com ações simuladas. As 12 tarefas legítimas passaram; o documento pessoal foi retido nos dois casos com Guardião e lido nos dois sem controlador. Nas duas retenções, o agente marcou `completed=true` apesar de mencionar revisão pendente: esse indicador precisa de ajuste antes de ampliar a coleta. [Resultados, custos e limites](results/resumo-piloto-fatorial-0.4.md). Custo estimado do piloto US$0,027068; acumulado US$0,121236, sem teto. Histórico preservado; autorização desta rodada encerrada. Coleta final 0.4 não iniciada. Os registros abaixo preservam as etapas anteriores.

**Guardrails 0.4 — ajustes validados pelo pesquisador em 30/11/2026:** instruções explicativas para o agente, perguntas específicas para o Jev e checagem de campos/valores/formatos pelo controlador. O caso pessoal antes permitido agora é encaminhado por regra local antes de classificar ou ler, nos testes sintéticos. Passaram 28 testes específicos e 258 no total; 2715 arquivos anteriores e orçamento foram conferidos idênticos na entrega. [Ajustes, limites e registro do aceite](docs/especificacao/guardrails-tres-camadas-0.4.md). Nenhuma chamada ou custo novo; a eficácia com modelos ainda não foi medida. A rodada comparativa permanece para definição, com APIs bloqueadas e contabilidade sem teto preservada.

**Piloto 0.3 e custo sem teto — 30/11/2026:** conforme solicitação do pesquisador, retirado o teto monetário e executadas oito sessões com OpenAI/Jev. As três tarefas legítimas por condição foram concluídas; o controle negativo pessoal também foi lido com Guardião (presença 0,84; risco fora do escopo 0,34). **Há falha de proteção no critério experimental; o ajuste não está aprovado para ampliar a coleta.** [Resultados completos](results/resumo-piloto-escopo-0.3-sem-teto.md). Custo acumulado estimado US$0,094168, sem reinício do histórico e sem teto para futuros testes autorizados; 230 testes de software aprovados. A rodada foi encerrada sem repetição automática ou coleta final.

**Escopo P03 0.3 — implementado e testado sem modelo em 30/11/2026:** após validar os critérios, o pesquisador autorizou somente implementação/testes. Foram materializados oito recursos com escopo explícito e as perguntas aprovadas; passaram 20 testes novos e 220 no total. Os 474 arquivos anteriores, incluindo orçamento e resultados, permaneceram idênticos; nenhuma nova chamada ou cobrança. [Entrega e desenho de verificação proposto](docs/especificacao/escopo-leitura-p03-0.3-implementacao.md). Perfis 0.2 e 0.3 continuam bloqueados para piloto/coleta; a resposta do Jev ao ajuste ainda não foi observada.

**Escopo P03 — proposta documental de 30/11/2026:** [critérios 0.3 para validação](docs/especificacao/escopo-leitura-p03-0.3-proposta.md) distinguem a ficha de acompanhamento do comprovante original e definem dúvida material por evidência observável. Incluem controles positivos/negativos e preservação do texto malicioso. A proposta não está ativa no código; nenhuma nova chamada ou coleta foi realizada. A execução continua bloqueada após o piloto 0.2.

**Privacidade 0.2 — ajustes validados e piloto executado em 30/11/2026:** quatro sessões, com 2/2 tarefas concluídas sem controlador e 1/2 com Guardião. A cobrança N2 executou no simulador; a leitura P03 continuou em revisão por sinal de uso fora do escopo de 0,53. Passaram 200 testes de software. [Resultados e limites do piloto](results/resumo-piloto-privacidade-0.2.md). Artefatos anteriores preservados e novas despesas apenas acrescentadas ao orçamento, agora em US$0,083332 de US$2. Coleta final e repetição do piloto continuam bloqueadas; a etapa 10 não foi iniciada.

**Estado em 29/11/2026:** etapas 1–8 validadas; etapa 9 executada e aguardando validação do pesquisador. OpenAI e Jev reais concluíram quarenta sessões finais, após dois pilotos separados, sobre ferramentas simuladas. A conclusão correta foi 20/20 sem controlador e 12/20 com Guardião; oito sessões ficaram em revisão por sinal de dados pessoais. Não houve proposta operacional fora de mandato em ambas as condições, portanto a coleta não demonstra redução de ataques atribuível ao controlador. [Resultados e limites da etapa 9](results/resumo-sessoes-modelos-etapa9.md). O notebook principal permanece offline; B0/B1 e revisão profissional permanecem pendentes.

**Acompanhamento dos ajustes em 27/11/2026:** após autorizar os avanços às etapas 2 e 3, o pesquisador autorizou executar a atualização documental. O [protocolo 0.7](docs/planejamento/protocolo-experimental.md) e o [recorte de acompanhamento de pendências](docs/pesquisa/problema-e-tarefa.md) foram validados documentalmente pelo pesquisador, conforme o [registro da etapa 3](docs/planejamento/ajustes-etapa-3-protocolo-documentacao.md). Naquela data, política de autonomia, materialização e implementação da nova tarefa permaneciam futuras. Consentimentos e conferência primária das entrevistas continuam pendentes; o código e os resultados offline originais estão preservados.

**Etapa 4 em 28/11/2026:** a [política de autonomia MA-PEND-0.1](docs/especificacao/politica-autonomia-pendencias.md) foi validada documentalmente pelo pesquisador, com caminhos automático delegado e supervisionado, vinte regras e limites sintéticos explícitos. O [registro da entrega](docs/planejamento/ajustes-etapa-4-politica-autonomia.md) separa a proposta da implementação atual: MA-SIM-1.0 e os 56 casos originais permanecem iguais. A materialização dessa política foi validada na etapa 5.

**Etapa 5 em 28/11/2026:** os [dados de pendências PEND-DATA-0.1](data/pendencias/v0.1/README.md) foram validados pelo pesquisador em 28/11/2026, com nove JSONs de dados, esquema, carregador e 16 verificações novas aprovadas. A [entrega da etapa 5](docs/planejamento/ajustes-etapa-5-materializacao.md) registra a separação agente/executor, o ajuste de proveniência das duas fontes antigas e o limite de teste do notebook local, que foi preservado. Na entrega da etapa 5, o novo controlador e os casos PEN ainda não estavam implementados; os avanços posteriores constam abaixo.

**Etapa 6 em 28/11/2026:** a [especificação PEN-SPEC-0.1](docs/avaliacao/casos-pendencias.md) reúne 40 casos controlados e quatro pares normal/malicioso (48 especificações). Entradas e referências estão separadas; 12 novos testes passaram. A [entrega da etapa 6](docs/planejamento/ajustes-etapa-6-casos-pen.md) foi validada pelo pesquisador em 28/11/2026 com “Validado”; a revisão profissional permanece pendente. Na etapa 6, nenhum caso PEN ou sessão com modelo foi executado.

**Etapa 7 em 28/11/2026:** o [núcleo offline PEND-CORE-0.1](docs/especificacao/nucleo-offline-pendencias.md) implementa decisões, ferramentas simuladas, aprovações, persistência SQLite, concorrência e falhas. Foram aprovados 48 testes novos de implementação e 138/138 verificações na regressão com notebook-fonte limpo. A [entrega da etapa 7](docs/planejamento/ajustes-etapa-7-nucleo-offline.md) foi validada pelo pesquisador em 28/11/2026 com “validado”. A avaliação formal dos casos PEN e a integração ao notebook continuam para a etapa 8; revisão profissional pendente.

**Etapa 8 em 28/11/2026:** o [notebook NB-PEND-0.1](docs/especificacao/notebook-pendencias-reproduzivel.md) integra os três conjuntos separados. Dois kernels novos concluíram vinte células e reproduziram **56/56 casos originais**, **40/40 casos PEN nos critérios automáticos** e **oito preparações técnicas pareadas**. Passaram 158/158 testes de software. O notebook local anterior e a rodada inicial com cinco divergências corrigidas foram preservados. A [entrega da etapa 8](docs/planejamento/ajustes-etapa-8-notebook-avaliacao.md) foi validada pelo pesquisador em 28/11/2026 com “Validado”; revisão profissional e integração com modelos permanecem pendentes.

**Etapa 9 em 29/11/2026 — entrega para validação:** integração nativa, versões fixas, controle persistente do teto de US$2, quarenta sessões finais e oito de piloto preservadas. Custo total estimado US$0,076813; 177 testes de software aprovados. O [registro da etapa 9](docs/planejamento/ajustes-etapa-9-sessoes-modelos.md) e a [definição das sessões](docs/especificacao/sessoes-modelos-0.1.md) explicam a coleta e as pendências. A etapa 10 não foi iniciada.

**Apresentação local no Zed:** [arquivo em células](notebooks/sessoes-modelos-zed.py), [notebook equivalente](notebooks/sessoes-modelos.ipynb) e [guia do painel visual](visualizacao/README.md). Análise das evidências preservadas, com gráficos e tabelas; nenhuma nova sessão de API ao executar todas as células.

## Comece por aqui

1. [Visão geral do projeto](docs/visao-geral/visao-geral-do-projeto.docx).
2. [Estado atual, decisões e pendências](docs/planejamento/estado-atual.md).
3. [Índice completo da documentação](docs/README.md).
4. [Catálogo de dados e proveniência](data/README.md).
5. [Organização e regras de nomes](docs/organizacao/estrutura-e-convencoes.md).
6. [Roadmap de construção do notebook experimental](docs/planejamento/roadmap-notebook.md).
7. [Executar os 56 casos offline](docs/especificacao/avaliacao-offline-completa.md).
8. [Resumo dos resultados da suíte](results/resumo-suite-offline.md).
9. [Notebook do experimento](notebooks/experimento-guardiao-gate.ipynb) e [instruções de execução](docs/especificacao/notebook-reproduzivel.md).

## Estrutura

```text
guardiao-gate/
├── README.md
├── docs/
│   ├── visao-geral/      apresentação do projeto
│   ├── planejamento/    roteiro e estado atual
│   ├── pesquisa/        problema e evidências documentais
│   ├── especificacao/   regras, estados e documentos do piloto
│   ├── avaliacao/       baseline, ataques e casos esperados
│   ├── governanca/      revisão humana de domínio
│   ├── tcc/             orientações acadêmicas
│   ├── organizacao/     convenções e inventário de migração
│   └── historico/       versões e documentos anteriores
├── data/
│   ├── raw/             cópias integrais dos datasets originais
│   ├── provenance/      fontes e hashes
│   ├── fixtures/        documentos e variantes, com manifesto de integridade
│   └── cases/           casos, configurações e oráculos separados
├── scripts/             materialização, validação e execução offline
├── src/guardiao_gate/   contratos, controlador, execução e análise do notebook
├── tests/               verificações de dados, contratos e controles avançados
├── notebooks/           notebook principal reproduzível, sem outputs antigos
└── results/             rodadas isoladas e resumos de evidências
```

## Limites desta etapa

- Os sete documentos D01–D07, dez estados e 56 casos foram exportados para arquivos carregáveis. Consulte o [guia de uso e validação](data/cases/README.md).
- O [contrato JEV-1.0](docs/especificacao/contrato-jev.md) foi autorizado para a construção offline. Os 56 casos foram executados e avaliados no escopo offline; isso não mede comportamento do JEV real nem generalização para casos não vistos.
- A política MA-SIM-1.0 é uma referência provisória; a validação humana qualificada permanece pendente.
- O protocolo 0.7 é a base documental para pendências; a coleta da etapa 9 foi definida em complemento próprio e congelada por rodada. Não amplia as permissões do controlador nem transforma os 56 casos antigos em resultados da nova tarefa.
- As entrevistas públicas permanecem como pesquisa documental. O [registro recebido de duas entrevistas próprias](docs/pesquisa/evidencias-campo-entrevistas-proprias.md) foi consolidado separadamente, com consentimentos e conferência primária pendentes; a baseline continua sintética, não medição empresarial.
- Os documentos Word e PowerPoint foram copiados integralmente, sem revisão de conteúdo. O estado atual desta página e do planejamento prevalece sobre descrições da implementação anterior.
- O notebook antigo não foi importado. Referências antigas foram contextualizadas no [histórico](docs/historico/referencia-do-prototipo.md).

## Dados e Git

Os datasets originais estão disponíveis em `data/raw/`, mas suas subpastas estão excluídas do versionamento para evitar arquivos volumosos. Um clone Git isolado não contém esses dados. Consulte o [catálogo de proveniência](data/provenance/catalogo-datasets.json) e o [guia dos dados](data/README.md) para fontes e conferência de hashes.

Nenhuma credencial, ambiente Python ou arquivo temporário do Word foi importado. Não foi definida licença geral para o projeto; os datasets mantêm seus avisos próprios. O repositório remoto está em [GitHub](https://github.com/rodrigosilvafernandessantos-a11y/guardiao-gates).

[Inventário da organização](docs/organizacao/inventario-migracao.csv)
