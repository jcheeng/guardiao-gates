# Human-in-the-loop e ciclo de aprendizagem: autonomia que cresce com evidência

Ponto 6 da revisão. A proposta é mostrar **como o sistema aprende com as decisões humanas** e ganha autonomia aos poucos, **sem nunca ultrapassar o teto legal de cada fase da operação**. Isso conecta o protótipo ao artigo: a matriz N0–N3 e a "curva em vale" deixam de ser só argumento e viram mecanismo.

## 1. Onde o humano já está no loop hoje

| Ponto de contato | Quem | Regra | O que o humano decide |
|---|---|---|---|
| Atribuição de pendências e cadastro | DIL-01 (coordenação da DD) | Entrada confiável | Quem deve o quê; o agente nunca altera |
| Modelos de mensagem e públicos | JUR-01 (jurídico) | Pré-autorização | Texto e audiência permitidos |
| Escalonamento por dúvida ou risco | DIL-01, JUR-01, PRIV-01 | PA13, PA14, PA15 | Se a ação pode seguir |
| Aprovação por ação | DIL-01 + JUR-01 | PA16, PA17 → PA20 | Aprovar ou negar aquela ação específica |
| Delegação prévia limitada | DIL-01 | PA19 (N2) | Liberar cobranças de uma classe, com teto |
| Interrupção | Qualquer papel | — | Parar a rodada |

**O que falta:** hoje cada decisão humana resolve aquela ação e acaba ali. Ela não volta para melhorar o sistema.

## 2. O ciclo proposto

```
 agente propõe → Guardião decide → humano revisa (quando escalado)
        ↑                                     │
        │                                     ▼
 nova versão da política ←─ análise periódica ←─ registro rotulado
   (só com aprovação humana          (falsos positivos, padrões
    e teste de regressão)             de aprovação, incidentes)
```

**Passo 1. Cada decisão humana vira um exemplo rotulado.** O sistema já registra o hash da ação, a regra acionada e os sinais do Jev. Basta acrescentar:
- o veredito humano (aprovou / negou / corrigiu);
- o motivo, escolhido de uma lista curta ("falso alarme", "risco real", "faltou contexto", "destinatário errado");
- a classe da ação (tipo de pendência × modelo de mensagem × papel do destinatário × fase).

**Passo 2. Análise periódica**, por exemplo ao fim de cada ciclo de cobranças:
- **Falsos positivos por regra e por sinal do Jev:** onde o humano sempre aprova, a pergunta ao Jev ou a regra está mal calibrada.
- **Calibração dos limiares do Jev:** com os rótulos humanos, dá para ajustar o limiar de cada sinal (hoje fixado em 0,5 sem calibração).
- **Incidentes:** negativas por risco real indicam regras que precisam endurecer.

**Passo 3. Proposta de mudança, nunca automática.** O sistema **propõe** uma nova versão da política (subir limiar, criar delegação, endurecer regra). Quem publica é o responsável pela política (POL-01), depois de dois portões:
1. **teste de regressão:** os 56 casos originais, os 48 PEN, os 101 ataques forçados e o conjunto reservado precisam continuar passando;
2. **revisão humana** da mudança, com registro.

**Isso já aconteceu uma vez no projeto, feito à mão:** os 8 falsos positivos de privacidade de 29/11 foram revisados, a política e as perguntas ao Jev foram ajustadas, e a coleta de 30/11 teve zero falsos positivos (utilidade de 60% para 85%). O ciclo proposto **formaliza e torna repetível** o que foi feito ali.

## 3. Escada de autonomia por classe de ação

A autonomia não é do agente como um todo, mas de **cada classe de ação**. Exemplo: "cobrança do item trabalhista ao RH com o modelo M-03 na fase de due diligence".

| Nível | Comportamento | Para subir | Para descer |
|---|---|---|---|
| N0 — assistência | O agente só sugere | — | — |
| N1 — execução com aprovação | Cada ação passa por DIL-01 + JUR-01 | ≥ 20 aprovações dessa classe, **zero negativas por risco real** e limite inferior do IC 95% de aprovação ≥ 90% | Qualquer incidente ou negativa por risco real |
| N2 — delegação limitada | Executa sozinho dentro do teto (frequência, quantidade); amostragem humana posterior | Não há subida automática para N3 | Incidente, desvio na amostragem ou mudança de contexto (fase, destinatário, modelo) |
| N3 — autonomia plena | **Fora do escopo** | O artigo argumenta que é incompatível com os deveres dos administradores | — |

**Regras que nunca mudam com aprendizado:**
- **Proibições (PA01–PA11) não "aprendem".** Gun jumping, informação proibida e destinatário fora do cadastro continuam bloqueados mesmo com mil aprovações.
- **O teto vem da fase da operação, não do histórico.** É a "curva em vale" do artigo: na originação e na integração pós-fechamento cabe até N2; na fase de aprovação regulatória e no fechamento, no máximo N0/N1. O aprendizado só move a classe **até o teto da fase**.
- **Mudança de contexto zera a confiança.** Trocou o modelo de mensagem, o destinatário ou a fase? A classe volta para N1.
- **Rebaixamento é automático; promoção exige humano.** Errar para o lado seguro é barato.

## 4. Por que isso responde à crítica do "uso pobre"

Hoje o agente é seguro porque é rígido: mensagem idêntica ao modelo, destinatário por ID. O ciclo de aprendizagem é o **caminho para dar mais liberdade com segurança**. As classes que acumulam evidência ganham autonomia, e onde o agente ganhar texto livre, a camada semântica (Jev) passa a ser exigida, junto com amostragem humana. Ou seja, **a autonomia cresce na medida em que é merecida e permitida pela fase**.

## 5. O que dá para entregar até a semana que vem

| Item | Esforço | Recomendação |
|---|---|---|
| Esta proposta como seção do TCC (desenho + caso real de 29/11 → 30/11) | Baixo | **Fazer** |
| Campos de veredito e motivo no registro de aprovação | Baixo (o registro já existe) | Fazer se o Rodrigo tiver tempo |
| Script que, a partir dos registros, lista falsos positivos por regra/sinal e as classes candidatas a promoção | Médio | Opcional: os dados atuais têm poucas decisões humanas (4 por coleta), e uma demonstração com dados simulados precisa ser declarada como tal |
| Promoção automática de nível implementada no controlador | Alto | **Não fazer agora**: trabalho futuro |

## 6. Texto-base para o TCC

> A supervisão humana no Guardião não se limita a aprovar ou negar ações. Cada decisão humana é registrada com o hash da ação, a regra acionada, os sinais do classificador e o motivo do veredito, formando uma base rotulada. Periodicamente, essa base orienta a recalibração dos limiares do classificador, a revisão de regras com alta taxa de falso positivo e a proposta de delegação para classes de ação com histórico consistente. Nenhuma mudança é aplicada automaticamente: o responsável pela política publica cada nova versão após teste de regressão e revisão. A autonomia cresce por classe de ação, rebaixa-se automaticamente diante de incidentes ou mudanças de contexto, e é limitada pelo teto da fase da operação, conforme a curva de autonomia em vale discutida na seção 2.2. As proibições legais não estão sujeitas a aprendizado. O projeto registrou uma iteração manual desse ciclo: a revisão de oito falsos positivos de privacidade levou a nova versão da política, que eliminou esses escalonamentos na coleta seguinte.
