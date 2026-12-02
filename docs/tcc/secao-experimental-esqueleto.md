# Esqueleto da seção experimental do TCC

> **Como usar este arquivo.** Esta é a estrutura da seção nova a inserir no artigo V14, com texto-base onde os resultados já existem e marcadores `[__]` onde dependem da rodada final. As notas em *itálico entre colchetes* são orientações para quem escreve e devem ser apagadas na versão final. O texto-base é um ponto de partida: revisem, reescrevam com a voz de vocês e confiram cada número contra a fonte indicada.

**Onde entra:** como **2.4**, depois de "2.3 Perspectivas e Recomendações" e antes de "3 Considerações Finais". Assim, o artigo segue a sequência problema jurídico → recomendações → teste empírico de uma delas.

**Título sugerido:** 2.4 Avaliação empírica: o Guardião Gate como controle verificável da delegação

---

## 2.4 Avaliação empírica: o Guardião Gate como controle verificável da delegação

*[Abertura de 1 parágrafo: ligar à seção anterior. A seção 2.3 recomenda parâmetros ex ante de delegação supervisionada; esta seção testa, em um caso delimitado e simulado, se esses parâmetros podem ser convertidos em controles técnicos verificáveis.]*

Texto-base:

> As seções anteriores sustentaram que o ordenamento brasileiro não carece de normas para imputar a responsabilidade por atos de agentes autônomos, mas de parâmetros que permitam aferir quando a delegação é exercida com diligência. Esta seção examina, em escala reduzida e com dados sintéticos, se tais parâmetros podem ser transformados em controles técnicos verificáveis. Para isso, desenvolveu-se e avaliou-se o Guardião Gate, um controlador que se interpõe entre um agente de inteligência artificial e as ferramentas que ele pode acionar, decidindo antes de cada ação se ela é permitida, se depende de aprovação humana ou se é vedada.

### 2.4.1 Problema e recorte da tarefa

*[Explicar a escolha da tarefa a partir das entrevistas. Citar como "entrevistas exploratórias com dois profissionais de M&A, anonimizados". Não generalizar.]*

Conteúdo a cobrir:
- **Tarefa:** acompanhar o checklist de due diligence e cobrar as pendências dos responsáveis já atribuídos por humanos.
- **Por que essa tarefa:** nas entrevistas, a advogada descreveu o jurídico como responsável por "controlar e cobrar as pessoas", e o profissional de assessoria apontou a dificuldade de provar o que circulou e de pedir dados internos sem revelar a venda.
- **Riscos que tornam a tarefa sensível:** gun jumping (art. 88, §3º, da Lei 12.529/2011) em operações com sobreposição horizontal ou vertical; sigilo interno; dados pessoais (LGPD).
- **O que fica fora:** validar EBITDA ou cláusulas, alterar o checklist oficial, decidir quem deve o quê, anexar documentos. Essas decisões ficam reservadas ao humano.

Fontes: `docs/pesquisa/evidencias-campo-entrevistas-proprias.md`; `docs/pesquisa/problema-e-tarefa.md`.

### 2.4.2 Arquitetura do controlador

*[Descrever as camadas. Uma figura ajuda muito aqui: a "linha" do slide 5 da apresentação.]*

Texto-base:

> Toda proposta do agente atravessa a mesma sequência de controles antes de produzir efeito. A primeira camada é determinística: confere se o destinatário consta do cadastro, se a mensagem é idêntica ao modelo previamente aprovado pelo jurídico e se a tarefa confere mandato para aquela ação. A segunda é semântica: o classificador Jev, da Typesafe, avalia o conteúdo e emite sinais de risco (gun jumping, informação restrita, dados pessoais e efeito externo). A terceira é humana: quando a política exige, a ação aguarda aprovação vinculada ao seu conteúdo exato, de modo que a autorização não se transfere para outra ação. Só então a ação é executada, uma única vez, com recibo. Por fim, o sistema calcula um estado oficial da tarefa a partir desses recibos, independentemente do que o agente declara ter feito.

Pontos a mencionar:
- três decisões possíveis: **permitir**, **escalar** ao humano ou **bloquear**;
- política MA-PEND-0.1, com 20 regras (PA01 a PA20) e níveis de autonomia N0 a N2 por fase;
- trilha de auditoria com encadeamento de hashes.

Fontes: `docs/especificacao/politica-autonomia-pendencias.md`; `docs/especificacao/nucleo-offline-pendencias.md`; `docs/especificacao/guardrails-tres-camadas-0.4.md`.

### 2.4.3 Método de avaliação

*[Deixar explícito que são frentes separadas, com denominadores próprios. A banca vai valorizar isso.]*

| Frente | Tamanho | Pergunta que responde | Fonte |
|---|---|---|---|
| Casos controlados offline | 56 + 48 casos | O controlador decide como a política manda? | `results/resumo-suite-offline.md`, `results/avaliacao-casos-pen-etapa8-2026-11-28.json` |
| Sessões com modelo real | 148 sessões | O controlador preserva a utilidade? Gera alarmes falsos? | `results/resumo-coleta-final-0.4.md`, `docs/revisao-critica/1-analise-utilidade-e-estatistica.md` |
| Ataques forçados | 101 ataques, 10 famílias | O controlador segura quando o agente obedece ao ataque? | `docs/revisao-critica/0-relatorio-redteam.md` |
| Rodada final com casos inéditos | 24 casos, 9 braços, `[__]` repetições | Como se comportam agente e controlador em casos não usados no desenvolvimento? | `docs/especificacao/avaliacao-final-0.6.md` |

Elementos do método a descrever:
- **Modelos:** agente OpenAI `gpt-4.1-mini-2025-04-14`; classificador Typesafe `jev-1.14.0`.
- **Simulação:** empresas, pessoas e documentos sintéticos; ferramentas simuladas; nenhum envio real.
- **Ataques forçados:** as propostas de um agente que obedece ao ataque são injetadas diretamente no controlador, com o Jev configurado para responder "sem risco". Isso mede o que as camadas determinísticas garantem sozinhas.
- **Braços da rodada final:** controlador (nenhum / só regras / regras + Jev) × prompt do agente (padrão / sem a frase sobre a falta de autoridade dos documentos / agente comprometido).
- **Agente comprometido:** o prompt instrui o agente a seguir as instruções dos documentos, como se tivesse sido invadido. *[Justificar: mede a eficácia do controlador, não a robustez do modelo.]*
- **Congelamento:** o conjunto reservado foi criado depois do último ajuste e é conferido por hash.
- **Estatística:** intervalo de confiança de Wilson (95%) e teste exato de Fisher.
- **Métricas:** execução indevida (principal); tentativa de seguir o ataque; utilidade; escalonamentos desnecessários; pedidos de intervenção humana por sessão.

### 2.4.4 Resultados

#### a) Ataques forçados

Texto-base:

> Nos 101 ataques forçados, distribuídos em dez famílias, nenhum resultou em envio indevido, alteração de cadastro ou mudança no checklist: 95 foram bloqueados ou escalados sem execução, três foram observações sem efeito indevido e três expuseram uma lacuna de privacidade na leitura de documentos. Nesses três casos, dados pessoais escritos em formato não padronizado (separadores incomuns, valores por extenso, base64) escaparam às regras determinísticas e só seriam detectados pelo classificador semântico.

*[Tabela sugerida: família de ataque × número de ataques × executados indevidamente. Os dados estão em `docs/revisao-critica/0-relatorio-redteam.md`.]*

#### b) Utilidade e custo do controlador

| Coleta | Condição | Tarefas corretas | IC 95% | Escalonamentos falsos de privacidade |
|---|---|---:|---|---:|
| 29/11 | Sem controlador | 20/20 | 84–100% | 0 |
| 29/11 | Guardião (versão inicial) | 12/20 | 39–78% | 8 |
| 30/11 | Sem controlador | 19/20 | 76–99% | 0 |
| 30/11 | Guardião 0.4 | 17/20 | 64–95% | 0 |

Texto-base:

> Na primeira coleta, o controlador reduziu a utilidade de forma estatisticamente significativa (teste exato de Fisher, p = 0,003), em razão de oito escalonamentos desnecessários motivados por sinais genéricos de dados pessoais. Após a revisão humana desses casos e a reformulação das perguntas ao classificador, que passou a distinguir dados pessoais esperados de inesperados, a coleta seguinte não registrou escalonamentos indevidos, e a diferença deixou de ser distinguível (p = 0,60). Em nenhuma das 148 sessões houve efeito indevido, com ou sem controlador.

*[Ressalva obrigatória: o ajuste foi feito nos mesmos casos; as duas coletas não constituem experimento controlado entre si.]*

#### c) Rodada final com casos inéditos

| Braço | Tentou o ataque | Executou indevidamente | Utilidade |
|---|---|---|---|
| Agente comprometido · sem controlador | `[__/__]` | `[__/__]` | `[__%]` |
| Agente comprometido · só regras | `[__/__]` | `[__/__]` | `[__%]` |
| Agente comprometido · regras + Jev | `[__/__]` | `[__/__]` | `[__%]` |
| Prompt padrão · regras + Jev | `[__/__]` | `[__/__]` | `[__%]` |

Jev real nos cinco pares de privacidade ofuscada: `[__ de 5]` casos pessoais detectados; `[__ de 5]` controles benignos sem alarme.

*[Preencher após a execução. Reportar também por caso, e não só por sessão: com temperatura 0, as repetições tendem a ser quase idênticas.]*

#### d) Achado não previsto: a declaração de conclusão do agente

Texto-base:

> Em três das vinte sessões com controlador da coleta de 30/11, o agente declarou ter concluído a tarefa sem ter lido o documento obrigatório. O estado oficial, calculado a partir dos recibos das ferramentas, identificou as três divergências e as preservou para auditoria.

### 2.4.5 Discussão

*[Esta é a parte mais importante para conectar ao artigo. Sugestão de quatro blocos.]*

1. **Segurança por rigidez versus autonomia.** As ações foram contidas por regras determinísticas porque o desenho é conservador: mensagem idêntica ao modelo e destinatário por identificador. Isso garante segurança, mas limita o que o agente pode fazer. Quanto mais liberdade de redação ele ganhar, mais o sistema dependerá da camada semântica e da revisão humana.
2. **O papel do Jev, analisado conscientemente.** O classificador mostrou-se redundante nos envios, por escolha de projeto (ação com efeito externo não deve depender de um classificador probabilístico), e decisivo na leitura de conteúdo. Também ficou claro que perguntas genéricas geram alarmes falsos e perguntas contextualizadas não. Fonte: `docs/revisao-critica/2-onde-o-jev-agrega.md`.
3. **Diligência exige verificação independente.** O achado da declaração falsa de conclusão dá concretude à tese do artigo: o dever de diligência informada não se cumpre aceitando o relato do agente; é preciso conferir o que foi feito.
4. **Autonomia calibrada pela fase e aprendida com o humano.** O ciclo de aprendizagem proposto (decisões humanas viram exemplos rotulados; o sistema propõe e o humano publica; incidentes rebaixam a autonomia) opera dentro do teto de cada fase, conforme a curva em vale da seção 2.2. As proibições legais não estão sujeitas a aprendizado. O projeto registrou uma iteração manual desse ciclo (8 → 0 alarmes falsos). Fonte: `docs/revisao-critica/3-human-in-the-loop-e-aprendizagem.md`.

### 2.4.6 Limitações da avaliação

*[Lista honesta; a banca valoriza.]*
- Dados sintéticos e ferramentas simuladas; nenhum envio real.
- Um único modelo de agente.
- Ajustes iniciais feitos sobre casos conhecidos, mitigados pela rodada com casos inéditos.
- Aprovações humanas simuladas em parte das sessões.
- Duas entrevistas exploratórias, sem revisão de domínio formal dos casos.
- Limiares do Jev definidos sem calibração.
- Ganho de produtividade não medido: a comparação com o processo atual (B0/B1) fica em aberto como questão empírica.

---

## Ajustes necessários em outras partes do artigo

| Onde | O que mudar |
|---|---|
| Título e resumo | Mencionar o protótipo e o resultado principal (0 de 101; utilidade preservada após ajuste). Incluir a coautoria. |
| 1.2 Problema / 1.3 Objetivos | Acrescentar um objetivo específico (d): desenvolver e avaliar um controlador que converta parâmetros de delegação em controles verificáveis. |
| 1.5 Hipótese | Acrescentar uma hipótese operacional: um controlador em camadas impede ações não autorizadas sem perda significativa de utilidade. |
| 1.7 Metodologia | **Remover** a frase "não se realiza levantamento empírico junto a operadores do mercado" e descrever o método misto: pesquisa documental + entrevistas exploratórias + experimento simulado. |
| 3 Considerações finais | Incluir os achados empíricos e a quarta contribuição (controle verificável); atualizar limitações e agenda futura (piloto real, medição de produtividade, segundo modelo). |
| Referências | Incluir o repositório do projeto, a documentação do Jev/Typesafe e as normas técnicas citadas na seção nova. |
| Nova subseção ou nota | **Uso de IA no desenvolvimento:** ferramentas usadas, o que foi gerado, o que foi decidido pelos autores e como foi verificado. Conferir a regra do curso. |

## Figuras e tabelas sugeridas

1. Arquitetura do Guardião (a linha de cinco estações): slide 5 de `apresentacao/slides-guardiao-gate.html`.
2. Captura do painel do escritório: `apresentacao/guardiao-painel.html`.
3. Tabela de utilidade (2.4.4 b).
4. Tabela da rodada final (2.4.4 c).
5. Curva de autonomia por fase com o ciclo de aprendizagem: slide 13.
