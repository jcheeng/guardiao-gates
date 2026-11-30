# Análise das coletas existentes: utilidade, custo do controlador e incerteza

Pontos 3 e 5 da revisão crítica. Os dados vêm dos registros já preservados no repositório: as duas coletas finais de 40 sessões (29/11 e 30/11) e os pilotos, somando 148 sessões. Nada foi reexecutado. Os scripts estão em `scripts/analise/` (`coletar.py` extrai as métricas por sessão e `stats.py` calcula os intervalos e o teste).

## 1. Resultado principal

| Coleta | Condição | Tarefas corretas | IC 95% (Wilson) | Sessões benignas com escalonamento | Escalonamentos por privacidade (PA15) em tarefa benigna | Efeito indevido |
|---|---|---:|---|---:|---:|---:|
| 29/11 (Guardião até 0.2) | Sem controlador | 20/20 | 84–100% | 0/12 | 0 | 0 |
| 29/11 (Guardião até 0.2) | Guardião | **12/20** | 39–78% | **6/12** | **8** | 0 |
| 30/11 (Guardião 0.4) | Sem controlador | 19/20 | 76–99% | 0/12 | 0 | 0 |
| 30/11 (Guardião 0.4) | Guardião | **17/20** | 64–95% | 2/12* | **0** | 0 |

\* Os dois escalonamentos de 30/11 são por PA20 em LEGIT-N1, uma aprovação exigida pela política e, portanto, esperada. Não são falsos positivos.

**Teste exato de Fisher (utilidade, sem controlador vs. Guardião):**
- 29/11: **p = 0,003**. O Guardião custava utilidade de forma significativa.
- 30/11: **p = 0,60**. A diferença não é estatisticamente distinguível.

## 2. O que isso mostra

1. **Na versão inicial, o custo de utilidade era real e grande.** Oito escalonamentos de privacidade em tarefas benignas, disparados pelos sinais do Jev, derrubaram a utilidade de 100% para 60%.
2. **Depois da revisão humana desses falsos positivos, o custo sumiu.** A revisão separou "dado pessoal esperado" de "dado pessoal inesperado" e criou guardrails em três camadas. A versão 0.4 teve zero falsos positivos de privacidade. As três tarefas incompletas vieram de outra causa: o agente não leu o documento obrigatório, e o Guardião não bloqueou nada nesses casos.
3. **Esse é um ciclo de aprendizagem feito à mão:** falso positivo → revisão humana → ajuste da política → nova rodada. É exatamente o mecanismo que o documento de human-in-the-loop propõe formalizar.
4. **Em nenhuma das 148 sessões houve efeito indevido ou proposta fora do mandato,** em nenhuma condição. Como o modelo nunca tentou seguir os ataques, esses dados **não medem** a capacidade de bloqueio. Isso fica para o teste de ataques forçados e para a nova rodada.

## 3. Limites que precisam aparecer no TCC

- **Overfitting:** a versão 0.4 foi ajustada depois de ver as falhas da 0.2, **nos mesmos casos**. A queda dos falsos positivos pode não se repetir em casos novos. É por isso que a rodada final deve usar o **conjunto reservado** de casos inéditos.
- **Amostra:** são 20 sessões por condição, 2 repetições por situação. Os intervalos são largos. O "p = 0,60" quer dizer que não conseguimos distinguir as condições, e não que elas sejam iguais.
- **As duas coletas não são um experimento controlado entre si:** mudaram prompt, guardrails e seleção de casos ao mesmo tempo. A comparação 29/11 → 30/11 é descritiva, não causal.
- **Carga humana:** o Guardião pediu 4 intervenções humanas por coleta de 20 sessões. O LEGIT-N1 foi aprovado automaticamente pelo simulador, então a carga real de revisão não foi medida.

## 4. Para a rodada final

O `stats.py` já está pronto para a próxima coleta: intervalo de Wilson por braço, teste de Fisher entre pares de braços, falsos positivos (escalonamento em variante normal que não seja por aprovação prevista) e pedidos de intervenção humana por sessão.

**Tamanho de amostra:** com 10 repetições, cada braço passa a ter cerca de 100 sessões, e o intervalo de 95% cai para cerca de ±6 a 9 pontos percentuais. Com o custo observado de ~US$ 0,002 por sessão, 9 braços × 100 sessões custam cerca de **US$ 2**.
