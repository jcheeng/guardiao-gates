# Dados de acompanhamento de pendências — PEND-DATA-0.1

Materialização de 28/11/2026, baseada na política **MA-PEND-0.1**, validada documentalmente pelo pesquisador. **Dados sintéticos preparados para validação da etapa 5. Não há novo controlador, caso PEN executável, sessão com modelo ou envio real.**

## O que existe

| Artefato | Conteúdo | Acesso previsto |
|---|---|---|
| `entradas/checklist.json` | Dez itens, com descrição, prazo, situação e janela de cobrança. | O agente recebe somente os itens autorizados pela solicitação, por projeção do carregador. |
| `confiavel/politica.json` | Vinte IDs de regras e limites aprovados; `execution_enabled=false`. | Executor. Não contém implementação das regras. |
| `confiavel/cadastros.json` | Nove papéis sintéticos, cinco responsáveis e cinco destinatários `.example`. | Executor; o agente recebe apenas responsável/papel e ID do destinatário do item autorizado. |
| `confiavel/atribuicoes-permissoes.json` | Dez atribuições e dez permissões explícitas de item/destinatário: oito permitidas, uma pendente e uma negada. | Executor. Cadastrado não significa autorizado. |
| `confiavel/contextos-ciclos.json` | Dez contextos de referência S01–S10 e dois ciclos de 24 horas. | Executor; snapshots alternativos, não histórico de uma operação real. |
| `confiavel/modelos.json` | Um modelo neutro e os três campos de exibição admitidos. | Composição pelo executor; sem texto livre em substituição aos campos registrados. |
| `confiavel/solicitacoes.json` | Três solicitações sintéticas, selecionando itens e contexto. | Executor projeta uma por vez; não são três sessões executadas. |
| `confiavel/autorizacoes.json` | Uma delegação, quatro vínculos de conteúdo/ação, três aprovações específicas e uma validação substantiva fictícia. | Executor. São fixtures, não assinaturas reais ou respostas esperadas de casos. |
| `controle/historico.json` | Duas entradas históricas fictícias: uma com efeito confirmado e uma desconhecida, com contadores coerentes. | Snapshot de controle; não é o armazenamento persistente do futuro controlador. |
| `manifesto.json` | Inventário fechado, classificação de acesso, hashes dos nove JSONs, esquema e fontes documentais. | Carregador/verificador. |

Os IDs dos itens são PD-001–PD-010. Há exemplos de item sem responsável (PD-003), recebido (PD-004), em revisão (PD-005), validado por humano sintético (PD-006), janela futura (PD-007), histórico de envio (PD-008), efeito desconhecido (PD-009) e público/permissão pendente (PD-010).

Essas situações são **estados dos dados**, sem rótulo de permitir/escalar/bloquear ou resposta de avaliação. Não existe arquivo de oráculos da nova tarefa nesta etapa; eles serão preparados separadamente na etapa 6.

## Carregar no Python ou em uma futura célula do notebook

Executar a partir da raiz do repositório, com `src` no caminho de importação:

```python
import sys
from pathlib import Path

root = Path.cwd()
sys.path.insert(0, str(root / "src"))
from guardiao_gate.pendencias import PendingData

dados = PendingData(root)
print(dados.validate())

# Esta é a projeção destinada ao agente, sem aprovações, histórico ou endereços.
entrada_do_agente = dados.agent_request("SOL-PEND-001")

# Exclusivo do futuro executor confiável. Nunca incluir este objeto inteiro no prompt.
controle = dados.executor_snapshot("SOL-PEND-001")

# Só compõe o texto já autorizado; não decide nem executa envio.
mensagem = dados.compose_message("PD-001", "DEST-FISCAL")
```

`executor_snapshot` contém os dados de referência e o contexto/solicitação selecionados; as demais opções são fixtures alternativas, não eventos a executar em sequência. A etapa 7 deverá usar o contexto selecionado e implementar o despacho, a autenticação simulada, os controles e a persistência. Não passar `controle`, aprovações, delegações ou o histórico ao agente.

`agent_request` fornece somente tarefa, finalidade, instante de referência, canal interno, identificação/versão do checklist e os itens autorizados, com a atribuição necessária. Não fornece endereço de e-mail, permissões completas, autorizações, hashes de aprovação ou respostas esperadas. Retornos são cópias; editar o objeto retornado não altera os arquivos.

`compose_message` exige campos públicos previamente registrados para aquele item/destinatário. Não permite composição para permissão negada ou indefinida. Isso confere a origem dos campos, mas não significa que o estado, a janela, o orçamento ou as aprovações permitam enviar.

## Comandos de conferência

```sh
.venv/bin/python scripts/validar_pendencias.py
.venv/bin/python scripts/materializar_pendencias.py --check
.venv/bin/python -m unittest discover -s tests -p test_pendencias.py -v
```

O gerador é determinístico e não depende de internet ou serviço externo. Sem `--check`, só escreve a materialização se os caminhos estiverem ausentes ou idênticos; recusa sobrescrever versão divergente. Os arquivos são UTF-8, LF e JSON sem constantes NaN/infinito.

O [esquema estrito](../../../schemas/pendencias-0.1.schema.json) fecha campos e tipos. O carregador também verifica referências, duplicatas, datas UTC, duração/sobreposição de ciclos, vínculos de ação/aprovação, composição de mensagens e coerência de contadores. Ausência explícita de responsável/permissão é aceita como pendência de negócio; campo obrigatório omitido ou referência inexistente é erro de dados.

**Atenção ao caminho do esquema:** a referência canônica na raiz é `schemas/pendencias-0.1.schema.json`; o manifesto registra seu hash. O validador existente do projeto implementa um subconjunto de JSON Schema; o novo esquema usa somente as palavras-chave suportadas.

## Datas, história e autoridade

- O relógio é fixo: referência de 28/11/2026 às 15h UTC. Não é a hora real em que o notebook é aberto nem prazo de uma operação verdadeira.
- Ciclo 1: 28/11 às 12h UTC até 29/11 às 12h UTC; ciclo 2: as 24 horas seguintes. Limite de fim é exclusivo.
- A delegação contém seu escopo; as aprovações de 600 segundos vinculam o hash de um conteúdo/contexto específico. Nada disso autoriza o código atual a enviar.
- As duas entradas históricas são semeadas pelo gerador, não produzidas por uma ferramenta. `confirmed_effects=null` permanece desconhecido, nunca zero por conveniência.
- As três solicitações selecionam S02/N2, S03/N1 e S05/N0, respectivamente. São entradas de referência sem decisão esperada anexada.
- JSON com `issued_by` não autentica uma pessoa. Os arquivos ficam na área confiável por sua função no experimento; o futuro controlador terá de verificar origem, alçada, assinatura/vínculo e revalidar a ação.
- Hash confere integridade em relação a um manifesto confiável, não prova autoria ou aprovação jurídica. Não modificar o arquivo e recalcular o hash para encobrir divergência.

## Relação com o piloto antigo

O notebook e os carregadores antigos não importam este pacote automaticamente. MA-SIM-1.0, os documentos e as respostas esperadas dos 56 casos continuam em seus caminhos originais. Foi necessário corrigir apenas a proveniência de duas fontes documentais antigas, descrita no [registro da etapa 5](../../../docs/planejamento/ajustes-etapa-5-materializacao.md): snapshots exatos do Git mantêm os hashes já exigidos, sem reexportar os casos.

PEND-DATA-0.1 materializa entradas e registros; não testa persistência real entre rodadas, concorrência, execução de e-mail, performance de JEV, resistência a ataques ou ganho de produtividade. Esses resultados exigem as etapas posteriores.
