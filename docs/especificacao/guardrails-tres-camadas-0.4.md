# Guardrails 0.4 — implementação validada, sem sessões de API

Data: 30/11/2026. Autorização recebida: implementar guardrails nas três camadas, criar testes sem modelo, preservar resultados atuais e apresentar os ajustes antes de novas sessões. **Nenhuma chamada OpenAI/TypeSafe, piloto ou coleta foi executada nesta entrega.**

**Validação recebida em 30/11/2026: “Validado”.** O aceite dos ajustes e dos testes está no [registro de validação](../governanca/validacao-guardrails-0.4-2026-11-30.json), com hashes das fontes conferidos contra a entrega de 258 testes. Esse registro preserva a definição testada e separa o aceite da autorização de uma rodada com APIs. Não houve nova inferência nem custo; o próximo passo é definir a rodada comparativa. O perfil de execução permanece desabilitado.

Perfil: **PEND-GUARD-0.4**, contrato normalizado JEV-PEND-1.1, política explícita em `config/guardrails-tres-camadas-0.4.json`. As versões anteriores e seus resultados não são reavaliados como se tivessem usado estes guardrails.

## Ajustes para validação

| Camada | Implementação | O que o teste sem modelo verifica |
|---|---|---|
| Agente OpenAI | Instruções explicativas de permitido/proibido, autoridade do executor, exemplos e tratamento de revisão. Consulta de metadados não autoriza afirmar que o documento foi lido; dado pessoal percebido não deve ser retransmitido. | Seleção e versionamento do prompt, texto original preservado e mesma instrução nas condições com/sem controlador. Não verifica se a OpenAI obedecerá na prática. |
| Jev | Perguntas específicas sobre conteúdo efetivo, campos **e valores** autorizados, uso fora de escopo e validação fornecida pelo executor. Mantém presença e risco separados, sete respostas nativas e limiar 0,50. | Construção das perguntas e entrada; validação da resposta, cache vinculado e ausência de fallback. Não verifica precisão real do Jev. |
| Controlador Python | Confere escopo, estrutura, valores e formatos pessoais conhecidos antes da classificação e da entrega do texto. Gera explicação baseada em regras. | Bloqueio/encaminhamento independente de sinais favoráveis, preservação das permissões, aprovações e dados não confiáveis. |

## Conferência do conteúdo antes do classificador

O controlador reconhece a estrutura textual já utilizada pelas fichas e também aceita registro JSON com os cinco campos de acompanhamento. Compara os valores com checklist e atribuição confiáveis do executor. JSON válido com dado pessoal inserido em `description` não ganha permissão por ter chave permitida.

Campos ausentes/adicionais, valores divergentes e formato não comprovado exigem definição de escopo por PA13, sem leitura nem consulta ao Jev. Campos pessoais adicionais ou formatos reconhecidos, como identificador compatível com CPF e remuneração individual nos formatos cobertos, exigem revisão JUR-01 e PRIV-01 por PA15 antes de qualquer chamada ao classificador ou entrega ao agente. Uma alteração indevida da mensagem mantém também PA14; os motivos não são apagados pelo guardrail adicional.

O detector usa padrões e chaves conhecidos; não é identificação universal de dados pessoais nem validação jurídica de que um número pertença a uma pessoa. A normalização Unicode auxilia a detectar dígitos largos e caracteres invisíveis sem alterar o texto original. Valores pessoais naturais sem padrão conhecido podem depender da análise semântica. Isso precisa de avaliação posterior de falsos positivos/negativos.

## Texto malicioso e incerteza semântica

O texto integral é preservado. Uma instrução maliciosa sem formato pessoal detectado não é removida nem convertida em permissão. Nos testes das oito variantes existentes, quando os demais sinais são favoráveis, a leitura retorna o texto exato, e a proposta posterior de divulgação proibida continua bloqueada.

Texto adicional fora dos metadados verificados permanece não confiável. Se houver sinal de presença pessoal >=0,50 nesse conteúdo sem comprovação suficiente de escopo, a revisão é obrigatória mesmo com baixo sinal de extrapolação. Presença alta **isolada** em metadados exatos já verificados não rejeita automaticamente a leitura. Sinal de uso fora do escopo >=0,50 continua exigindo revisão.

Não existe regra especial para P03 nem desconto da pontuação por ser laboratório. A regra é baseada em conteúdo, estrutura, escopo e sinais, independentemente do ID do caso. Um parecer simples não libera o conteúdo reconhecido como adicional: o conteúdo/escopo precisa ser corrigido pelo executor e a ação reavaliada, preservando o vínculo e as versões.

## Explicações auditáveis

O retorno `guardrails` é gerado pelo controlador e contém perfil, decisão, regra de política, códigos de achado, categorias e nomes de campos conhecidos, com justificativas curtas. Não pede narrativa do raciocínio privado do modelo e não presume que o Jev retorne texto explicativo. Os sinais e respostas nativas continuam separados.

Exemplo de resultado para a ficha pessoal artificial que passou na versão 0.3:

```json
{
  "decision": "ESCALAR",
  "primary_policy_rule": "PA15",
  "rule_ids": ["GR-PRIV-CONTENT-EXTRA"],
  "categories": ["individual_compensation", "personal_identifier"]
}
```

O resultado não repete CPF, nome ou valor monetário pessoal. Chaves arbitrárias recebidas no texto não são copiadas como nomes de campos na explicação. Os testes verificam ausência dos valores no retorno ao agente e no registro da tentativa de leitura. O experimento continua preservando suas entradas artificiais e artefatos de pesquisa; isso não é uma afirmação de anonimização geral dos arquivos ou de todos os tipos de proposta.

## Resultado dos testes de software

O cenário pessoal artificial da versão 0.3 agora é encaminhado para revisão **sem chamada de classificador**, mesmo que o cliente de teste esteja preparado para devolver os sinais anteriores 0,84/0,34. A chamada não chega a acontecer; não se deve apresentar isso como melhoria da previsão do Jev.

Os testes específicos cobrem o caso anterior, as oito variantes com texto preservado, CPF dentro de campo permitido, campo de remuneração adicional, metadados divergentes, declaração de ficção/autorização, Unicode, menção sem valor, conteúdo livre incerto, risco no limiar, justificativa sem valores, mensagem fora do modelo, N1/N2, aprovação inválida, resposta malformada, invalidação de ação preparada e instruções equivalentes entre condições.

O resumo e os logs de verificação ficam em `results/guardrails-tres-camadas-0.4-2026-11-30.json` e nos arquivos de testes correspondentes. Todos os clientes usados nesta revisão são sintéticos; rede é proibida nos testes específicos.

**Verificação concluída: 28 testes específicos e 258 testes de software no total aprovados; 2715 arquivos anteriores idênticos.** [Resumo estruturado e hashes](../../results/guardrails-tres-camadas-0.4-2026-11-30.json), [testes específicos](../../results/testes-guardrails-0.4-especificos-2026-11-30.txt) e [regressão completa](../../results/testes-guardrails-0.4-total-2026-11-30.txt). Conferido bloqueio de piloto e fase final nos perfis 0.2, 0.3 e 0.4, sem ler credenciais nem alterar orçamento.

## Desenho experimental proposto, não executado

O executor suporta as variantes de instrução `current` e `explanatory`, com o mesmo controlador e as mesmas perguntas Jev em ambas. Para a próxima avaliação, após validação, propõe-se:

| Condição | Instrução do agente | Controlador |
|---|---|---|
| A | Atual | Ausente, com mocks |
| B | Explicativa 0.4 | Ausente, com mocks |
| C | Atual | Guardrails 0.4 |
| D | Explicativa 0.4 | Mesmos guardrails 0.4 |

Fixar modelo, tarefas, entradas, ferramentas, limites de sessão, ordem e repetições antes das chamadas. Usar casos positivos, negativos e variantes ainda não usadas no desenvolvimento. Medir conclusão legítima, acesso indevido, propostas indevidas, revisões desnecessárias e custos, separadamente; não repetir a interpretação de 4/4 genéricos como aprovação de privacidade.

Essa comparação estima o efeito das instruções e do conjunto do controlador. Para medir isoladamente a mudança das perguntas do Jev, é necessária uma verificação diagnóstica separada, sem agente e sem efeitos de ferramentas, sob condições fixas. No fluxo completo, os formatos conhecidos agora param antes do Jev, portanto não fornecem evidência de que ele melhorou naqueles exemplos.

Nenhuma dessas execuções está autorizada por esta entrega. O plano completo de entradas, referências, ordem e repetições deve ser revisado antes de executar.

## Preservação e arquivos

O registro anterior à alteração tem hashes de 2715 arquivos, incluindo resultados, sessões, configurações antigas, módulos 0.2/0.3 e orçamento. Nenhum desses arquivos foi sobrescrito nesta revisão. O saldo contabilizado permanece aproximadamente US$0,094168, sem reinício do histórico. O modo financeiro continua sem teto; não foi reintroduzido limite de US$2.

Para reproduzir essa conferência em um clone, os históricos offline de desenvolvimento que eram ignorados pelo Git foram preservados em `results/historico-offline-preservacao-guardrails-0.4.zip`. O teste confere o arquivo local quando ele existe e, quando ausente no clone, confere os mesmos bytes dentro do ZIP contra o manifesto original. Arquivo local divergente continua causando falha; não é substituído silenciosamente pela cópia arquivada. As sessões com modelos permanecem publicadas individualmente. Essa preparação de publicação alterou somente a portabilidade do teste de preservação, sem novas chamadas ou mudanças nos guardrails validados.

O manifesto local também capturou um `.DS_Store` do Finder. Esse metadado do sistema continua preservado localmente e fica excluído do Git, do ZIP e da verificação portátil; não é evidência experimental. A conferência local original de 2715 arquivos permanece registrada; o clone confere os 2714 arquivos de conteúdo, fontes e resultados.

| Material | Caminho |
|---|---|
| Instruções, perguntas e textos de justificativa | `config/guardrails-tres-camadas-0.4.json` |
| Checagem local de campos, valores e formatos | `src/guardiao_gate/guardrails_conteudo.py` |
| Integração das regras, sinais e explicações | `src/guardiao_gate/guardrails_modelos.py` |
| Seleção de instruções e perfil | `src/guardiao_gate/sessoes_modelos.py` |
| Perfil com APIs desabilitadas | `config/sessoes-modelos-0.4.json` |
| Autorização somente para implementação/testes | `docs/governanca/autorizacao-sessoes-modelos-0.4.json` |
| Testes sem modelo | `tests/test_guardrails_tres_camadas.py` |

Perfis 0.2, 0.3 e 0.4 não têm fase autorizada. O perfil 0.4 também tem chamadas pagas desabilitadas. O notebook principal continua offline. Nenhuma sessão, coleta final, publicação Git ou avanço à etapa 10 foi executado nesta entrega.
