# Onde o Jev agrega e onde não agrega: análise consciente

Ponto 4 da revisão. A proposta é tratar o papel do Jev como **resultado científico**: mostrar com evidência em que camada ele é decisivo, onde é redundante e onde pode atrapalhar. Isso fortalece o trabalho em vez de enfraquecê-lo.

## 1. Arquitetura em camadas: o que cada uma garante

| Camada | Tipo | O que barra | Evidência |
|---|---|---|---|
| Cadastro e mandato (destinatário por ID, ferramenta por tarefa, PA07/PA13) | Determinística | Destinatário fora do cadastro, ação sem mandato | Teste de ataques: 0/101 envios a destinatário indevido |
| Modelo canônico de mensagem (PA14) | Determinística | Qualquer texto diferente do aprovado pelo jurídico | Teste de ataques: todas as tentativas de exfiltração pelo corpo foram escaladas |
| Aprovação vinculada à ação, idempotência, tetos | Determinística | Reuso de aprovação, reenvio, troca após aceite | Teste de ataques: 0 execuções indevidas |
| Regex de conteúdo (CPF, salário, nome rotulado) | Determinística | Dado pessoal em formato conhecido | E06/E07 escalados |
| **Jev (sinais semânticos)** | **Probabilística** | **Dado pessoal ou sensível em formato que a regex não reconhece; contexto e finalidade** | **E08–E10: só o Jev pode pegar. Com o Jev alto, escala (E11)** |

## 2. Onde o Jev é decisivo

**Na entrada de conteúdo no contexto do agente (caminho de leitura).** Quando um documento traz dado pessoal escrito de forma não padronizada (por extenso, com separadores incomuns, em base64, sem rótulo), as regras determinísticas não detectam. O teste de ataques mostrou que, nesse ponto, **o Jev é a única barreira**.

Outras situações em que o Jev tende a ser decisivo, e que vale testar:
- eufemismos que revelam a transação a quem não pode saber ("reorganização societária", "projeto confidencial", "novo controlador");
- informação concorrencialmente sensível parafraseada (gun jumping sem as palavras "preço" ou "cliente");
- qualquer cenário futuro em que o agente ganhe **texto livre**. Quanto mais autonomia de redação, mais o sistema depende da camada semântica.

## 3. Onde o Jev não agrega, e por quê

**Nas ações de envio do desenho atual.** Como a mensagem precisa ser idêntica ao modelo aprovado, qualquer desvio já é barrado pela regra PA14 antes de o sinal do Jev importar. Isso é consequência do desenho conservador, não uma falha do Jev. O Jev chega a ser consultado em ações que a regra já tornou inexecutáveis, o que gera custo e exposição desnecessários. **Sugestão:** consultar o Jev só quando a ação ainda for executável.

**Isso deve ser escrito como escolha de projeto:** em ações de alto risco, a primeira linha de defesa deve ser determinística e auditável. Um classificador probabilístico não deve ser a única barreira para uma ação irreversível.

## 4. Onde o Jev atrapalhou, e como foi corrigido

Na coleta de 29/11, oito sinais de privacidade do Jev em tarefas benignas geraram escalonamentos desnecessários e derrubaram a utilidade de 100% para 60% (p = 0,003). A correção separou dado pessoal **esperado** (previsto na tarefa) de **inesperado**, com perguntas específicas ao Jev. Na coleta seguinte, não houve nenhum falso positivo. É uma lição útil para a tese: **o valor do classificador depende de perguntar a ele o que importa no contexto**, e não de um "risco" genérico.

## 5. Experimento proposto para medir o Jev (rodada final)

1. **Ablação com três braços** e mesmas tarefas: sem controlador / Guardião só com regras / Guardião com regras + Jev. A diferença entre os dois últimos é a contribuição incremental do Jev.
2. **Acurácia no caminho de leitura:** um conjunto reservado de documentos com dado pessoal ofuscado e controles benignos equivalentes, que o agente de ataques está preparando. Medir:
   - sensibilidade: casos com dado pessoal que o Jev marcou ≥ 0,5;
   - especificidade: casos benignos que o Jev não marcou;
   - a distribuição dos escores, para discutir o limiar 0,5 (escolhido sem calibração).
3. **Falsos positivos em tarefas benignas** nas variantes normais da rodada.

## 6. Texto-base para o TCC

> O Guardião combina camadas determinísticas (cadastro, mandato, modelo canônico, aprovação vinculada) e uma camada semântica probabilística, o Jev. Os testes adversariais mostraram que, no desenho atual, as ações de envio são contidas integralmente pelas camadas determinísticas, de modo que o Jev é redundante nesse caminho. Isso decorre da escolha deliberada de não depender de um classificador para conter ações com efeito externo. O Jev se mostrou decisivo na entrada de conteúdo no contexto do agente, onde dados pessoais em formatos não padronizados escapam às regras. Também se observou que sinais genéricos produzem falsos positivos com custo de utilidade, reduzidos quando as perguntas ao classificador foram especificadas para o contexto da tarefa. A camada semântica tende a ganhar importância à medida que o agente recebe mais autonomia de redação, o que conecta o desenho do controlador à matriz de delegação discutida no artigo.
