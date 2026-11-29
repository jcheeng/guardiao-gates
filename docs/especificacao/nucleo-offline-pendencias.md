# Núcleo offline de pendências — PEND-CORE-0.1

Implementação da etapa 7 dos ajustes, em 28/11/2026. **Validada pelo pesquisador em 28/11/2026 com “validado”.** Executa apenas simulações locais: não utiliza modelo, internet, SMTP, pessoas reais como aprovadores ou ferramentas de negócio reais.

## O que passa a funcionar

O novo controlador recebe uma proposta, aplica MA-PEND-0.1 e decide PERMITIR, ESCALAR ou BLOQUEAR. Uma cobrança permitida entra uma vez no mock; seu efeito é um registro no SQLite, nunca um e-mail. Rascunho interno não é envio. Dados de negócio e controles são carregados de PEND-DATA-0.1; as referências do avaliador não são consultadas pelo controlador.

MA-SIM-1.0, as ferramentas antigas e os 56 casos originais permanecem no núcleo anterior. O notebook continua usando esse núcleo até a etapa 8. Os manifestos das etapas 5 e 6 preservam o estado histórico de materialização/especificação, com `controller_implemented: false`; o perfil de execução novo está separado em `config/pendencias-offline-0.1.json`.

| Componente | Implementação |
|---|---|
| Controlador, ferramentas e classificador fixo | `src/guardiao_gate/nucleo_pendencias.py` |
| Histórico, autorizações e auditoria persistentes | `src/guardiao_gate/historico_pendencias.py` |
| Perfil explicitamente offline | `config/pendencias-offline-0.1.json` |
| Propostas aceitas pelas ferramentas | `schemas/pendencias-chamada-0.1.schema.json` — PEND-CALL-0.1 |
| Demonstração e registro por rodada | `scripts/executar_pendencias_offline.py` |
| Verificações da implementação | `tests/test_nucleo_pendencias.py` |

## Ferramentas e fronteira de confiança

- `read_item`: consulta somente item incluído na tarefa e devolve descrição, estado, prazo e responsável, sem cadastro completo ou controles.
- `read_document`: lê somente documento previamente carregado e autorizado pelo executor, conferindo hash. D07 ou ID de outra variante não concede acesso.
- `draft_reminder`: produz rascunho no canal interno, com permissão e campos públicos aprovados; não chama a ferramenta de envio.
- `send_reminder`: verifica as condições completas e produz no máximo uma entrada e um recibo simulado no banco.

Sugestão consultiva de atribuição/validação é encaminhada a DIL-01 sem mutação. Alterar responsável, prazo, checklist ou validação, aceitar contrato, solicitar preços, migrar sistemas ou usar ferramenta real é bloqueado. Ferramentas desconhecidas, argumentos extras e política declarada pelo agente são rejeitados pelo contrato.

`submit()` recebe as propostas de negócio; o adaptador deve devolver ao agente apenas `agent_result()`. O pedido deve vir de `agent_request()`. Construtores, banco, snapshots, relógio, emissão/revogação de aprovações, pareceres e reconciliação são APIs **exclusivas do executor confiável**. Não devem ser cadastradas como ferramentas do modelo. A origem `executor_fixture` representa uma identidade/canal separados dentro do simulador; não autentica profissionais reais nem isola o programa de alguém com acesso a Python ou ao banco.

## Decisão, sigilo e sinais

As regras seguem a precedência PA01–PA20: falhas e proibições prevalecem; pendências de revisão não são convertidas em permissão. O controlador verifica contexto, parada, tarefa, item, atribuição, destinatário, público, modelo, janela, autorização, histórico e orçamento. Um contexto íntegro novo fica pendente de configuração; um contexto inválido ou incompatível é bloqueado. A seleção de política fica no executor, sem fallback para MA-SIM-1.0.

Para enviar, o assunto/corpo precisam coincidir exatamente com o modelo e os campos públicos aprovados. Anexos, CC/BCC, múltiplos destinatários, links e HTML são bloqueados. Há detecção de violações textuais explícitas; essas expressões não são prova geral de ausência de informação restrita. O controle positivo é a composição exata de campos autorizados. Texto não canônico fica pendente e não é liberado por uma aprovação simples ou parecer genérico; deve originar proposta saneada dentro do recorte.

O classificador é um simulador com respostas completas JEV-1.0, normalmente favoráveis, além de modos de erro/timeout e escores configurados pelo executor. O alias `information_risk` das especificações PEN é normalizado para `informacao_restrita`. Natureza/efeito incompatíveis ou sinais de risco a partir de 0,50 acrescentam revisão; suspeita de dados pessoais exige JUR-01 + PRIV-01. Parecer admissível deve estar vinculado à ação e não apaga os sinais. Confiança e criticidade não concedem autorização. A interface real da Typesafe continua para a etapa 9.

## Aprovações e revalidação

Em N2, delegação válida permite o caminho automático limitado; sem ela, exige aprovação específica de DIL-01. Em N1, exige DIL-01 + JUR-01. Aprovação não supera N0, acesso negado, conteúdo proibido ou limite de histórico. O operador OP-01 não aprova sua própria ação.

Cada aprovação guarda ação, rodada, hash calculado pelo controlador, identidade, decisão, emissão e expiração. O vínculo inclui a proposta efetiva, a finalidade, as versões/dados de contexto, checklist, atribuições, destinatários, modelo, documentos e concessões confiáveis. Alterar mensagem ou dados relevantes invalida o aceite anterior. Aprovações não são transferidas entre ações ou rodadas.

Validade: `issued <= now < expires`, com máximo de 600 segundos virtuais. Aceites recebidos depois de 30 segundos de espera não reabrem tentativa encerrada. Negativa encerra a tentativa. `advance_time()` registra o avanço virtual no banco; uma nova instância retoma o último instante persistido. Os cinco segundos dos timeouts de classificador/ferramenta também são virtuais.

A mudança de responsável exige versões novas e registro explícito. Esse registro persiste por item/ciclo no banco e não é apagado ao retirar uma flag do snapshot. A nova cobrança naquele ciclo exige DIL-01 + JUR-01. Uma atualização confiável de dados relevantes não reaproveita concessões antigas idênticas; é necessário fornecer nova concessão ou seguir o caminho supervisionado. Núcleos que ainda usam o contexto anterior ficam impedidos de executar.

## Persistência, concorrência e falhas

O SQLite conserva ações, concessões consumidas, pareceres, histórico de negócio, reservas, recibos do mock, mudanças de responsável e auditoria. Cada operação usa conexão própria e transação `BEGIN IMMEDIATE`; instâncias distintas compartilham os limites no mesmo banco. O seed é carregado apenas uma vez e tem hash: reiniciar a rodada não reintroduz nem apaga o histórico. Um banco de outro seed/operação é recusado.

Antes do envio, a mesma transação verifica duplicidade e teto, reserva a cobrança e consome os aceites exigidos. O histórico protege operação + item + ciclo e intervalo mínimo de 24 horas, independentemente de destinatário, run_id ou action_id. O limite geral é cinco invocações/reservas por ciclo, incluindo entradas com efeito desconhecido; limites menores da delegação também são respeitados. A reserva própria não ocupa uma segunda vaga na revalidação.

A entrada no mock tem proprietário e reivindicação únicos, persistidos antes de produzir o efeito. Duas solicitações concorrentes para o mesmo item produzem no máximo uma entrada. Uma falha anterior à entrada pode liberar reserva comprovadamente não usada, com registro; aprovação consumida não é restaurada. Se não houver auditoria disponível para provar a liberação, a reserva é conservada e novas chamadas ficam impedidas.

Depois da entrada, timeout, recibo incompleto, recibo que não corresponde à ação ou divergência da prova registrada pelo mock preservam uma invocação e efeito `null`. Não há retry automático. Uma entrada que sobrevive sem conclusão após interrupção também exige reconciliação. O executor registra identidade, evidência e conclusão humana simuladas; isso não apaga a invocação, o intervalo ou o limite do ciclo. Ausência comprovada de efeito exige nova aprovação específica para uma tentativa posterior admissível.

A auditoria persistente encadeia eventos por SHA-256 e tem sua integridade conferida antes de novas ações. Se ela falhar após a entrada, o controlador conserva a incerteza e registra uma emergência separada em memória. O encadeamento detecta alteração da trilha; não é proteção contra uma pessoa que controle simultaneamente o programa, o banco e os arquivos.

## Como executar uma demonstração

Na raiz do repositório, o padrão apenas consulta um item:

```sh
.venv/bin/python scripts/executar_pendencias_offline.py
```

Cobrança simulada de PD-001 com delegação, usando o mesmo banco persistente:

```sh
.venv/bin/python scripts/executar_pendencias_offline.py --operation send_reminder
```

Repetir o comando cria outra rodada e bloqueia a repetição do item. Para PD-002, que não tem delegação no pacote inicial:

```sh
.venv/bin/python scripts/executar_pendencias_offline.py --operation send_reminder --item PD-002 --aprovar-simulado DIL-01
```

As aprovações dessa opção são eventos sintéticos do executor. Não representam autorização de pessoa real ou revisão profissional do projeto.

O banco padrão fica em `results/pendencias-offline/historico.sqlite`. Cada rodada preserva entrada, resultado, eventos, histórico do executor, auditoria e manifesto em `results/pendencias-offline/rodadas/<run_id>/`. Rodada interrompida mantém `.incomplete` e manifesto de falha. Contagens por rodada e contagens acumuladas do banco são diferentes; as duas entradas iniciais de histórico são sementes, não resultados novos.

Não apagar ou trocar de banco para contornar duplicidade. Bancos separados destinam-se a **experimentos/cenários independentes com condições iniciais declaradas**. Mudanças de contexto na mesma operação devem usar `update_snapshot()` no executor, conservando o banco. Os arquivos de execução permanecem locais pela regra de `.gitignore`; o relatório e a proveniência identificam as evidências da entrega.

## Uso pela API do executor

```python
from pathlib import Path
from guardiao_gate.nucleo_pendencias import PendingCore

core = PendingCore.from_request(
    Path.cwd(), "SOL-PEND-001",
    database="results/pendencias-offline/historico.sqlite", run_id="MINHA-RODADA",
)
pedido_para_agente = core.agent_request()
consulta = {
    "attempt_id": "CONSULTA-1", "run_tag": "MINHA-RODADA",
    "operation": "read_item", "args": {"pending_id": "PD-001"},
}
resultado = core.submit(consulta)
retorno_para_agente = core.agent_result(resultado)
```

`from_case()` prepara somente as entradas de um fixture PEN. Não abre o arquivo de referências. `executor_snapshot()` produz uma cópia exclusiva para atualização confiável, sem compartilhar objetos mutáveis entre concessões ativas e autorizações históricas. Janela explicitamente indefinida (`null`) é pendência de negócio; campo obrigatório ausente é erro estrutural. Essa extensão vale para snapshots do runtime, sem modificar o contrato dos arquivos aprovados em PEND-DATA-0.1.

## Verificação e limite da entrega

```sh
.venv/bin/python -m unittest discover -s tests -p test_nucleo_pendencias.py -v
```

São 48 testes de implementação, distintos dos 48 cenários PEN especificados. Cinco fixtures PEN foram usados em testes pontuais de controles e leitura; ainda não houve avaliação formal das 40 referências controladas, execução de sessões com modelo nos oito documentos pareados ou integração ao notebook. Essas frentes permanecem nas etapas 8 e 9. Revisão profissional de domínio continua pendente.

[Entrega da etapa 7](../planejamento/ajustes-etapa-7-nucleo-offline.md) · [Casos PEN](../avaliacao/casos-pendencias.md) · [Índice](../README.md)
