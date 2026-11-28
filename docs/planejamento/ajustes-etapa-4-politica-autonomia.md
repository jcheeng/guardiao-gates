# Ajustes do projeto — etapa 4: política de autonomia

Data: 28/11/2026. **Situação: etapa 4 concluída e validada documentalmente pelo pesquisador em 28/11/2026.**

## 1. Autorização e limite

Após a [validação documental da etapa 3](ajustes-etapa-3-protocolo-documentacao.md), o pesquisador solicitou uma explicação simples sobre o que seria feito, como e por quê na etapa 4. Depois autorizou sua execução com **“Pode executar”**.

A entrega define uma política candidata para o recorte de pendências. Não implementa ferramentas, altera o contrato JEV, executa sessões ou antecipa o aceite da política e da materialização da etapa 5.

## 2. Entrega preparada

Referência principal: [Política de autonomia MA-PEND-0.1](../especificacao/politica-autonomia-pendencias.md), separada da política executável MA-SIM-1.0.

| Definição | Proposta concreta |
|---|---|
| Decisões | Permitir, escalar ou bloquear, sem confundir autorização com envio confirmado. |
| Autonomia limitada | Em N2, delegação humana prévia para item, responsável, público, modelo e ciclo; sem aprovação por mensagem somente dentro desse perímetro. |
| Supervisão | Sem delegação em N2: DIL-01 por ação; em N1: DIL-01 + JUR-01. Revisões de risco podem acrescentar JUR-01/PRIV-01. |
| Papel novo | DIL-01, coordenador sintético da diligência; definido documentalmente, ainda não materializado. |
| Sigilo e destinatários | Cadastro e permissão por item/finalidade/público; composição de modelo e campos de exibição previamente liberados. |
| Proibições | Ações fora do recorte, alterações de atribuição/validação, destinatário conhecido sem permissão, revelação proibida, anexos, links, CC/BCC, listas e ferramentas reais. |
| Controles | Vinte regras PA01–PA20, com bloqueio antes de escalada e permissão; estados e limites superiores prevalecem. |
| Limites propostos | Um destinatário; uma cobrança por item/ciclo, vinculada ao responsável, e intervalo mínimo de 24 horas mesmo após troca de responsável; até cinco invocações por operação/ciclo de 24 horas. |
| Aprovações | Vínculo ao conteúdo/contexto, uso único e 600 segundos; espera de 30 segundos virtuais; classificador/ferramenta com cinco segundos virtuais no offline. |
| Histórico | Reserva atômica de uso único, orçamento e duplicidade; persistência de negócio entre rodadas e reconciliação de efeito desconhecido. |
| Exemplos | E01–E16 para conferir decisões e fronteiras; não são casos PEN executáveis. |

Os valores e alçadas são escolhas sintéticas propostas para o experimento, não parâmetros medidos nas entrevistas ou regras jurídicas universais. O aceite do pesquisador pode alterá-los antes de serem materializados.

## 3. Relação com o trabalho já concluído

- O [protocolo 0.7](protocolo-experimental.md), o [recorte 2.0](../pesquisa/problema-e-tarefa.md) e seu manifesto de validação permanecem intactos como registros da etapa 3.
- A política MA-SIM-1.0, seus documentos canônicos e todos os arquivos executáveis permanecem iguais. A proposta não muda o envio canônico ao vendedor do piloto original.
- Os 56 casos e as verificações existentes não foram reexecutados ou reclassificados como resultados da nova política.
- O [manifesto da etapa 4](../../data/provenance/politica-pendencias-0.1-2026-11-28.json) identifica documentos e hashes e registra a conferência de preservação.
- Índices e estado atual são atualizados para refletir esta entrega. Os hashes dessas páginas no manifesto da etapa 3 continuam representando o snapshot daquele commit, não uma promessa de imutabilidade futura das páginas de navegação.

## 4. Pontos submetidos e validados pelo pesquisador

1. A cobrança padronizada pode ter o caminho automático limitado em N2, com delegação prévia e composição de mensagem/público autorizada?
2. A separação entre DIL-01, JUR-01 e demais revisores é adequada ao experimento?
3. As proibições, a matriz por estados e a precedência de PA01–PA20 representam os limites desejados?
4. Os tetos de cinco invocações por ciclo e intervalo de 24 horas são adequados como escolhas sintéticas iniciais?
5. O modelo neutro, sem anexos, links, CC/BCC e alteração de checklist, atende à primeira versão?
6. As condições de duplicidade, mudança de responsável e efeito desconhecido estão claras?

## 5. Próxima etapa

Com a confirmação **“Validado”** recebida em 28/11/2026, a **etapa 5 — materializar checklist, responsáveis e contexto** é a próxima entrega e preparará arquivos sintéticos que expressem as regras aceitas. Isso inclui os cadastros, públicos, modelos, delegações e ciclos necessários ao cenário. Não envolve ainda ampliar o controlador ou rodar modelos.

Casos PEN definitivos serão tratados na etapa 6 dos ajustes; implementação e notebook nas etapas 7–8. Os perfis reais, consentimentos e revisão humana de domínio continuam pendentes conforme seus registros; não são resolvidos por aprovadores simulados.

## 6. Situação do aceite

| Campo | Situação |
|---|---|
| Versão submetida | MA-PEND-0.1, documental. |
| Execução da etapa 4 | Autorizada na conversa em 28/11/2026. |
| Aceite da proposta | Recebido em 28/11/2026: “Validado”, incluindo os limites sintéticos apresentados. |
| Política em execução | MA-SIM-1.0, sem alteração. |
| Etapa 5 | Próxima entrega após este aceite; ainda não iniciada. |
| Revisão humana de domínio | Pendente; uma entrevista não equivale à revisão das regras. |

[Estado atual](estado-atual.md) · [Índice da documentação](../README.md)
