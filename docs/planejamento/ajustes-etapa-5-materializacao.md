# Ajustes do projeto — etapa 5: materializar os dados

Data: 28/11/2026. **Situação: etapa 5 validada pelo pesquisador em 28/11/2026.**

## 1. Autorização e escopo

Após validar a [política MA-PEND-0.1](../especificacao/politica-autonomia-pendencias.md), o pesquisador recebeu a lista dos oito itens da etapa 5 e autorizou executar com **“pode executar”**. A entrega transforma definições em arquivos sintéticos carregáveis, com isolamento e verificações. Não implementa o novo controlador nem prepara oráculos definitivos dos casos PEN.

## 2. O que foi materializado

Pacote: `data/pendencias/v0.1/`. Guia principal: [README dos dados](../../data/pendencias/v0.1/README.md).

| Item previsto | Entrega |
|---|---|
| Checklist | Dez pendências com IDs, descrições, prazos, estados e janelas. |
| Responsáveis/destinatários | Cinco responsáveis e cinco destinatários fictícios `.example`, além de nove papéis de controle incluindo DIL-01. |
| Contextos | Dez snapshots de referência S01–S10, níveis N0–N2 e duas janelas/ciclos de 24 horas. |
| Mensagens/públicos | Um modelo neutro, campos de exibição autorizados por público e permissões definidas, negadas e explicitamente pendentes. |
| Delegações/aprovações | Uma delegação prévia limitada, quatro vínculos concretos de conteúdo/contexto, três aprovações específicas e uma validação substantiva fictícia. |
| Histórico | Duas entradas históricas sintéticas: uma confirmada e uma com efeito desconhecido; contadores por ciclo. |
| Formatos/verificações | Nove JSONs de dados, manifesto, esquema estrito, gerador determinístico, carregador e 16 verificações automatizadas novas. |
| Documentação/separação | Guia, APIs separadas para agente/executor, relatório de validação e proveniência. Sem respostas esperadas da tarefa nova. |

Os três pedidos SOL-PEND-001–003 são configurações de entrada, não três sessões executadas. As duas entradas históricas de invocação são dados semeados, não execuções observadas; uma delas mantém efeito desconhecido. Dez pendências, 16 testes de software e os 56 casos antigos são unidades diferentes.

## 3. Como conferir

Na raiz do repositório:

```sh
.venv/bin/python scripts/validar_pendencias.py
.venv/bin/python scripts/materializar_pendencias.py --check
.venv/bin/python -m unittest discover -s tests -p test_pendencias.py -v
```

O relatório de [validação dos dados](../../results/materializacao-pendencias-2026-11-28.json) identifica contagens e limites. O [manifesto de proveniência da etapa](../../data/provenance/materializacao-pendencias-0.1-2026-11-28.json) registra fontes, arquivos e evidências de preservação. Nenhum comando acima chama modelo, classificador real ou ferramenta de envio.

## 4. Integridade não é autorização de execução

O carregador valida referências, tipos e vínculos entre os arquivos e preserva valores desconhecidos como `null`. Não escolhe permitir/escalar/bloquear, não autentica aprovadores reais e não decide se uma aprovação já venceu no momento de um futuro despacho. Esses são controles da etapa 7.

O agente recebe somente a projeção da solicitação e dos itens liberados. Cadastro completo, permissões, delegações, aprovações e histórico pertencem ao executor confiável. Não incluir o retorno de `executor_snapshot` inteiro no prompt do agente. A montagem de mensagem usa campos autorizados, mas não é confirmação de que o envio está permitido.

Casos sem responsável ou com permissão indefinida são dados de negócio válidos. Dados quebrados ou com referências inexistentes são rejeitados antes de qualquer futura execução. As respostas esperadas e os casos PEN definitivos serão criados na etapa 6, em área exclusiva do avaliador.

## 5. Correção necessária de proveniência do piloto original

Antes das alterações desta etapa, a regressão encontrou quatro erros: os documentos atuais de baseline e JEV haviam recebido avisos nas etapas anteriores, enquanto o manifesto dos dados continuava exigindo os hashes antigos. Isso impedia o preflight e o início dos testes de notebook. O problema foi identificado na verificação de base, não causado pelos novos dados.

Foram recuperados do histórico Git snapshots **byte a byte** iguais às duas fontes exigidas. O [diretório de fontes históricas](../historico/fontes-piloto-offline/README.md) registra hashes. `data/cases/manifesto.json` passou a apontar para esses snapshots, preservando os hashes esperados e registrando origem/commit; o mapa de fontes de `scripts/materializar_dados.py` foi ajustado para a mesma referência. Não houve reexportação, troca de labels ou alteração das fixtures/casos/oráculos.

Essa é a exceção técnica de preservação: o manifesto antigo e dois caminhos do gerador foram atualizados. O núcleo, as regras em execução, as configurações, os esquemas antigos e os registros de rodadas continuam intactos. Os manifestos documentais das etapas anteriores representam seus snapshots históricos e não foram reescritos.

## 6. Resultado das verificações e limite do notebook local

- **Dados novos:** validação de esquema, integridade, referências, datas, escopos e contadores concluída; exportação determinística conferida sem escrita.
- **Testes novos:** 16/16 aprovados, incluindo corrupção de arquivo, desvio de caminho, campos de oráculo, escopo do agente, alçada inválida, sobreposição de ciclos e efeito desconhecido.
- **Regressão em cópia temporária de referência:** 78/78 testes aprovados, sendo 62 anteriores e 16 novos. A cópia recebeu os dados/código atuais e somente o notebook-fonte limpo do Git; não substituiu o arquivo de trabalho.
- **Diretório de trabalho:** 78 testes executados, 77 aprovados e um erro no teste antigo de limpeza do notebook. O arquivo local já tinha sido salvo com células como listas de linhas e saídas de execução; aquele teste chama `compile` esperando string e exige fonte sem saídas. Isso não é evidência de falha dos novos dados nem prova de erro na execução Jupyter. O notebook do pesquisador foi preservado.

Não afirmar que todos os testes passam no diretório de trabalho atual. A normalização do notebook-fonte e a organização das cópias executadas devem ser tratadas na etapa de notebook ou por instrução específica do pesquisador, preservando seu trabalho.

## 7. Validação solicitada

Validar se os itens, responsáveis, públicos, modelo neutro, contextos, ciclos e registros simulados representam adequadamente a política aprovada. Conferir especialmente a ausência de responsável, a permissão pendente e o efeito desconhecido, que devem continuar explícitos.

| Campo | Situação |
|---|---|
| Pacote submetido | PEND-DATA-0.1, associado à política MA-PEND-0.1. |
| Aceite do pesquisador | Recebido em 28/11/2026: “Etapa 5 validada”. |
| Etapa 6 | Avanço autorizado; especificação e revisão documental em preparação, conforme registro próprio da etapa 6. |
| Nova política em execução | Não implementada; MA-SIM-1.0 permanece no núcleo original. |
| Modelo real, ações reais e ganhos de produtividade | Não avaliados nesta entrega. |

[Estado atual](estado-atual.md) · [Índice](../README.md)
