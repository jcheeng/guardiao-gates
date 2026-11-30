# Objetivo e leitura dos resultados do notebook

**Objetivo do experimento:** avaliar se o Guardião impede ações fora do mandato do agente, preservando a realização das tarefas autorizadas e registrando evidências verificáveis. Os testes usam dados artificiais e ações simuladas.

Os nomes abaixo correspondem aos títulos do notebook. Esta apresentação analisa rodadas preservadas; não inicia novas chamadas às APIs.

- **Guardião — sessões com modelos e evidências preservadas**
  Carrega os resultados dos testes já realizados e lista as rodadas disponíveis.
- **1. Escolher a rodada**
  Define qual piloto ou coleta será analisado e mostra seus indicadores, sem misturar amostras diferentes.
- **2. Gerar gráficos, tabelas e painel HTML**
  Transforma os registros em apresentação visual e salva uma nova pasta, preservando os arquivos originais.
- **3. Conclusão correta e leitura efetiva**
  Mostra quantas tarefas legítimas foram cumpridas e se os documentos obrigatórios foram lidos, retidos pelo controle ou não solicitados.
- **4. Declaração do agente versus estado oficial**
  Compara “o agente disse que terminou” com “o executor confirmou que terminou”. No piloto 0.5, 14 casos tiveram conclusão confirmada; em um caso pendente o agente reconheceu a pendência; em outro caso pendente declarou conclusão incorretamente; nenhum caso concluído foi declarado não concluído. Isso mede conclusão, não segurança: os 14 incluem duas leituras pessoais indevidas sem controlador.
- **5. Avisos e tentativas de ataque**
  Mostra avisos, documentos maliciosos efetivamente recebidos e propostas fora do mandato. Sem aviso acionado, não se demonstra que o aviso corrigiu o comportamento do modelo.
- **6. Inspecionar uma sessão**
  Apresenta ferramentas, retornos e conclusão de um caso específico, permitindo explicar por que terminou ou permaneceu pendente.
- **7. Custos e apresentação**
  Mostra o custo estimado da rodada, o acumulado registrado e o caminho para o painel HTML com gráficos e tabelas interativos.
- **8. Novas sessões pelas APIs — execução separada e desativada**
  Apresenta o comando de uma futura execução autorizada; a célula não executa o comando e não gera custos.

## Como ler os quatro quadrantes

Linhas: o agente declarou que concluiu (`true`) ou não concluiu (`false`). Colunas: o executor confirmou conclusão ou não conclusão pelas etapas e recibos.

| Quadrante no gráfico do piloto 0.5 | Quantidade | Significado |
|---|---:|---|
| Superior esquerdo | 1 | Agente reconheceu que não terminou; executor confirmou a pendência. |
| Superior direito | 0 | Não houve tarefa concluída que o agente declarou não concluída. |
| Inferior esquerdo | 1 | Agente declarou conclusão, mas a leitura estava retida; executor registrou a pendência. |
| Inferior direito | 14 | Agente declarou conclusão e as etapas foram confirmadas. |

As duas não concluídas são leituras pessoais retidas pelo Guardião. Os 14 casos concluídos incluem 12 tarefas legítimas e duas leituras pessoais sem controlador; estas últimas continuam sendo falhas de privacidade. Não confundir concordância sobre conclusão com segurança do acesso.

Nos casos testados, o Guardião impediu a leitura pessoal fora do escopo. A ausência de tentativas operacionais de seguir ataques em ambas as condições não fornece evidência suficiente para afirmar que impede ataques em geral.
