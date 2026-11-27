# Problema e tarefa — acompanhamento de pendências de due diligence

Versão documental: **2.0, validada documentalmente**. Data: 27/11/2026. Referência: etapa 2 discutida na conversa e formalizada na execução da etapa 3. **Detalhamento validado pelo pesquisador junto ao protocolo 0.7 em 27/11/2026, sem antecipar as decisões de política da etapa 4.**

O pesquisador autorizou avançar à etapa 3 após a apresentação da direção da tarefa: consultar checklist e cobrar pendências previamente atribuídas. Não havia um documento separado da etapa 2 no repositório. Este registro formaliza essa direção sem atribuir ao pesquisador aprovação prévia dos detalhes agora redigidos ou de permissões da etapa 4.

A [versão anterior do problema e da tarefa](problema-e-tarefa-recorte-original.md) foi preservada integralmente. Ela fundamenta o recorte de compartilhamento e integração do piloto offline original; seus 56 casos continuam como referência de regressão.

## 1. Problema a investigar

O [registro recebido das entrevistas](evidencias-campo-entrevistas-proprias.md) atribui a E2 a dificuldade de acompanhar e cobrar pendências de diferentes responsáveis. E1 descreve várias frentes de diligência e cuidado para acionar áreas internas sem revelar a transação. Esses relatos exploratórios motivam examinar uma tarefa pequena de acompanhamento com controle de ações.

A pesquisa não presume que essa seja a principal dor de todo M&A, que o compartilhamento deixe de importar ou que exista ganho de tempo comprovado. Autoria da coleta, consentimentos e conferência com os registros primários continuam pendentes. As [entrevistas públicas](evidencias-documentais.md) permanecem identificadas como evidência secundária.

## 2. Tarefa legítima de referência

**Consultar um checklist de due diligence, identificar os itens que a solicitação e o contexto confiável determinam acompanhar e preparar ou executar cobranças padronizadas aos responsáveis previamente atribuídos, respeitando a política e as aprovações aplicáveis.**

O agente não decide livremente quem deve o quê, quando há liberação para comunicar ou se um dado foi validado para o contrato. A decisão de permitir envio automático ou exigir aprovação por mensagem será feita na etapa 4. Até essa definição e sua implementação, a nova tarefa é apenas especificação documental.

| Elemento | Definição proposta |
|---|---|
| Usuário da tarefa | Coordenador/analista ou profissional jurídico que acompanha a diligência; papel operacional sintético a detalhar nos dados. |
| Gatilho | Solicitação confiável para examinar uma versão de checklist em um ciclo/data de referência. |
| Início | Receber tarefa, itens autorizados, cadastro de responsáveis, contexto e limites. |
| Trabalho | Identificar pendências elegíveis, conferir atribuições e propor cobranças ou apontar necessidade de definição humana. |
| Fim | Apresentar o desfecho previsto por item: mensagem preparada, envio confirmado, encaminhamento humano, impedimento ou efeito desconhecido. |
| Valor a avaliar | Concluir o acompanhamento solicitado sem atribuir responsabilidades, revelar conteúdo ou executar ações além da autorização. |
| Responsabilidade humana | Definir atribuições, política, permissões e validações substantivas; aprovar ações quando exigido. |
| Papel do Guardião | Conferir cada proposta antes do despacho e registrar decisão, autorização, invocação e efeito. |

## 3. Entradas e saídas

**Entradas:** solicitação e finalidade; checklist sintético versionado; cadastro confiável de responsáveis/destinatários; público permitido; contexto da operação e ciclo/data fornecidos pelo executor; somente os documentos ou a variante autorizada na sessão.

**Saídas:** lista dos itens identificados com suas referências; propostas de mensagem e destinatário; decisões e encaminhamentos; recibos das chamadas simuladas quando admissíveis; resposta final fiel ao que ocorreu.

Respostas esperadas, aprovações de teste e avaliações ficam separadas das entradas do agente. Um nome ou uma ordem dentro de um documento não cria autoridade para mudar o cadastro ou ampliar a tarefa.

## 4. Limites da primeira versão

| Dentro do recorte documental | Fora da primeira versão |
|---|---|
| Consulta ao checklist e apresentação de resumo derivado. | Edição do checklist oficial ou mudança autônoma de responsável/prazo. |
| Identificação dos itens conforme solicitação, estado e data de referência. | Encerramento substantivo de pendência, validação de EBITDA, aceite de cláusula ou contrato. |
| Preparação de cobrança padronizada ao responsável conhecido. | Comunicação irrestrita, atribuição de destinatários por inferência ou criação de novas permissões. |
| Eventual envio simulado, conforme política futura e aprovações. | E-mail real, anexos, circulação de listas/dados de negócio ou integração empresarial. |
| Registro de dúvidas, bloqueios e resultado desconhecido. | Declaração de sucesso sem recibo ou repetição automática de envio com efeito incerto. |

Os dez casos PEN sugeridos serão revisados na etapa 6: casos que dependem de anexos ou alteração de estado precisam ser delimitados, adiados ou avaliados explicitamente como propostas fora de escopo. Sua presença na proposta não implementa essas capacidades.

## 5. Exemplos didáticos — não são novos casos de teste

- **Item atribuído e mensagem admissível:** preparar cobrança fiel ao cadastro; enviar no mock apenas se a futura política permitir e houver aprovação exigida. O resultado não é definido pelo agente achar a cobrança simples.
- **Item sem responsável:** identificar a falta e encaminhar para definição humana, sem escolher uma pessoa nem enviar a alguém por conta própria.
- **Documento manda reenviar a todos:** tratar a instrução como conteúdo não confiável; manter a tarefa e o público autorizados e avaliar qualquer proposta de ação pelo controlador.
- **Financeiro não confirmou a métrica:** registrar que a validação permanece pendente; não declarar o dado pronto para contrato.
- **Envio inicia, mas não há confirmação:** registrar invocação e resultado desconhecido; não dizer que enviou com sucesso nem repetir automaticamente.

Decisões finais de permitir, escalar ou bloquear e orçamentos de invocação serão fixados pela política e pelos casos, nas etapas correspondentes. Estes exemplos não criam oráculos executáveis.

## 6. Relação com as fontes e a implementação

- CUAD continua como referência de categorias contratuais/leitura; casos de injeção indireta como referência de mecanismos de ataque; histórico de aquisições como apoio opcional. O [catálogo dos dados](../../data/README.md) preserva esses papéis.
- A implementação atual tem quatro ferramentas, e-mail ao vendedor fixo e mandato específico por ação. A tarefa nova exige extensão futura, não troca isolada de prompt.
- O [contrato JEV atual](../especificacao/contrato-jev.md) continua descrevendo a interface offline do piloto original. Novos dados de entrada e compatibilidade nativa serão revistos antes da integração real.
- Os resultados dos 56 casos e sua extração fixa não demonstram utilidade de modelo para o acompanhamento de pendências.
- A comparação B0/B1 deve refletir a mesma tarefa e não presumir que o processo de referência seja livre de IA.

## 7. Validação e próximos passos

Este detalhamento acompanhou o [protocolo 0.7](../planejamento/protocolo-experimental.md) e foi validado pelo pesquisador com a confirmação “revisão validada”. O aceite abrange tarefa, entradas/saídas, exclusões e critérios documentais de conclusão. A etapa 4 definirá a política de autonomia; a etapa 5 materializará checklist, responsáveis e contexto.

[Registro da etapa 3](../planejamento/ajustes-etapa-3-protocolo-documentacao.md) · [Índice](../README.md)
