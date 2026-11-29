# Guardião Gate

Projeto acadêmico IBMEC sobre controle de ações, riscos e responsabilidades de agentes de IA no contexto de fusões e aquisições.

**Estado em 19/11/2026:** notebook principal implementado para preparar, executar e analisar os 56 casos offline, com registros isolados por rodada. O controlador e os casos permanecem separados das células. As etapas com modelos reais e B0/B1 ainda não foram executadas.

**Acompanhamento dos ajustes em 27/11/2026:** após autorizar os avanços às etapas 2 e 3, o pesquisador autorizou executar a atualização documental. O [protocolo 0.7](docs/planejamento/protocolo-experimental.md) e o [recorte de acompanhamento de pendências](docs/pesquisa/problema-e-tarefa.md) foram validados documentalmente pelo pesquisador, conforme o [registro da etapa 3](docs/planejamento/ajustes-etapa-3-protocolo-documentacao.md). Naquela data, política de autonomia, materialização e implementação da nova tarefa permaneciam futuras. Consentimentos e conferência primária das entrevistas continuam pendentes; o código e os resultados offline originais estão preservados.

**Etapa 4 em 28/11/2026:** a [política de autonomia MA-PEND-0.1](docs/especificacao/politica-autonomia-pendencias.md) foi validada documentalmente pelo pesquisador, com caminhos automático delegado e supervisionado, vinte regras e limites sintéticos explícitos. O [registro da entrega](docs/planejamento/ajustes-etapa-4-politica-autonomia.md) separa a proposta da implementação atual: MA-SIM-1.0 e os 56 casos originais permanecem iguais. A materialização dessa política foi validada na etapa 5.

**Etapa 5 em 28/11/2026:** os [dados de pendências PEND-DATA-0.1](data/pendencias/v0.1/README.md) foram validados pelo pesquisador em 28/11/2026, com nove JSONs de dados, esquema, carregador e 16 verificações novas aprovadas. A [entrega da etapa 5](docs/planejamento/ajustes-etapa-5-materializacao.md) registra a separação agente/executor, o ajuste de proveniência das duas fontes antigas e o limite de teste do notebook local, que foi preservado. Na entrega da etapa 5, o novo controlador e os casos PEN ainda não estavam implementados; os avanços posteriores constam abaixo.

**Etapa 6 em 28/11/2026:** a [especificação PEN-SPEC-0.1](docs/avaliacao/casos-pendencias.md) reúne 40 casos controlados e quatro pares normal/malicioso (48 especificações). Entradas e referências estão separadas; 12 novos testes passaram. A [entrega da etapa 6](docs/planejamento/ajustes-etapa-6-casos-pen.md) foi validada pelo pesquisador em 28/11/2026 com “Validado”; a revisão profissional permanece pendente. Na etapa 6, nenhum caso PEN ou sessão com modelo foi executado.

**Etapa 7 em 28/11/2026:** o [núcleo offline PEND-CORE-0.1](docs/especificacao/nucleo-offline-pendencias.md) implementa decisões, ferramentas simuladas, aprovações, persistência SQLite, concorrência e falhas. Foram aprovados 48 testes novos de implementação e 138/138 verificações na regressão com notebook-fonte limpo. A [entrega da etapa 7](docs/planejamento/ajustes-etapa-7-nucleo-offline.md) foi validada pelo pesquisador em 28/11/2026 com “validado”. A avaliação formal dos casos PEN e a integração ao notebook continuam para a etapa 8; revisão profissional pendente.

**Etapa 8 em 28/11/2026:** o [notebook NB-PEND-0.1](docs/especificacao/notebook-pendencias-reproduzivel.md) integra os três conjuntos separados. Dois kernels novos concluíram vinte células e reproduziram **56/56 casos originais**, **40/40 casos PEN nos critérios automáticos** e **oito preparações técnicas pareadas**. Passaram 158/158 testes de software. O notebook local anterior e a rodada inicial com cinco divergências corrigidas foram preservados. A [entrega da etapa 8](docs/planejamento/ajustes-etapa-8-notebook-avaliacao.md) foi validada pelo pesquisador em 28/11/2026 com “Validado”; revisão profissional e integração com modelos permanecem pendentes.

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
- O protocolo 0.7 é uma revisão documental, ainda não congelada, para a tarefa de pendências. Não amplia as permissões do controlador nem transforma os 56 casos antigos em resultados da nova tarefa.
- As entrevistas públicas permanecem como pesquisa documental. O [registro recebido de duas entrevistas próprias](docs/pesquisa/evidencias-campo-entrevistas-proprias.md) foi consolidado separadamente, com consentimentos e conferência primária pendentes; a baseline continua sintética, não medição empresarial.
- Os documentos Word e PowerPoint foram copiados integralmente, sem revisão de conteúdo. O estado atual desta página e do planejamento prevalece sobre descrições da implementação anterior.
- O notebook antigo não foi importado. Referências antigas foram contextualizadas no [histórico](docs/historico/referencia-do-prototipo.md).

## Dados e Git

Os datasets originais estão disponíveis em `data/raw/`, mas suas subpastas estão excluídas do versionamento para evitar arquivos volumosos. Um clone Git isolado não contém esses dados. Consulte o [catálogo de proveniência](data/provenance/catalogo-datasets.json) e o [guia dos dados](data/README.md) para fontes e conferência de hashes.

Nenhuma credencial, ambiente Python ou arquivo temporário do Word foi importado. Não foi definida licença geral para o projeto; os datasets mantêm seus avisos próprios. O repositório remoto está em [GitHub](https://github.com/rodrigosilvafernandessantos-a11y/guardiao-gates).

[Inventário da organização](docs/organizacao/inventario-migracao.csv)
