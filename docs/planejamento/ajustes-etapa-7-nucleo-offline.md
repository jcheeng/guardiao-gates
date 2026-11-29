# Ajustes do projeto — etapa 7: estender o núcleo offline

Data: 28/11/2026. **Implementação e verificações validadas pelo pesquisador em 28/11/2026 com “validado”.**

## Autorização e escopo

Após validar a etapa 6 e publicar seu commit, o pesquisador recebeu a explicação dos sete itens da etapa 7 e autorizou: **“Pode executar a etapa 7.”** A implementação aplica MA-PEND-0.1 em um núcleo separado, usando dados aprovados e ferramentas simuladas. Não implementa a integração do notebook ou uma avaliação com modelo.

## O que foi feito, como e por quê

1. **Ferramentas simuladas:** implementadas consulta de item/documento autorizado, preparação de rascunho interno e cobrança simulada. O efeito do envio é um recibo no SQLite, permitindo verificar o fluxo sem mensagens reais ou alteração do checklist.
2. **Decisões do controlador:** implementadas as condições e a precedência PA01–PA20, com perfil explícito e contrato de propostas. Isso impede que o agente escolha outra política ou use um escore favorável para superar uma proibição.
3. **Delegações, aprovações e revisões:** implementados os caminhos N2/N1, alçadas, prazo, negativa, revogação e vínculo à ação exata. Eventos do executor ficam separados das ferramentas de negócio; os pareceres simulados não substituem a revisão profissional do projeto.
4. **Histórico e concorrência:** ações, reservas, aprovações consumidas e cobranças persistem entre rodadas. Transações SQLite protegem duplicidade, intervalo de 24 horas, limite de cinco entradas e troca de responsável, incluindo duas instâncias concorrentes.
5. **Falhas e efeitos desconhecidos:** classificador e ferramenta têm perfis de erro/timeout virtual. Falha antes da entrada não cria invocação; depois da entrada conserva uma chamada e efeito desconhecido, sem reenvio automático e com reconciliação humana simulada.
6. **Rastreabilidade:** cada demonstração preserva seus arquivos e manifesto, incluindo as rodadas interrompidas. O agente recebe projeções restritas; o executor e o avaliador mantêm dados e controles separados.
7. **Verificações:** 48 testes novos de implementação passaram. A regressão com o notebook-fonte limpo versionado passou 138/138 verificações. O notebook local foi preservado; nele permanece o erro de formato já conhecido, com 137/138 verificações aprovadas no diretório de trabalho.

## Arquivos para conferir

| Entrega | Referência |
|---|---|
| Explicação técnica, APIs, execução e limites | [Núcleo offline de pendências](../especificacao/nucleo-offline-pendencias.md) |
| Controlador e simuladores | `src/guardiao_gate/nucleo_pendencias.py` |
| Persistência transacional e auditoria | `src/guardiao_gate/historico_pendencias.py` |
| Perfil e contrato de chamadas | `config/pendencias-offline-0.1.json`; `schemas/pendencias-chamada-0.1.schema.json` |
| Comando de demonstração | `scripts/executar_pendencias_offline.py` |
| Testes | `tests/test_nucleo_pendencias.py` |
| Resultado das verificações | [Relatório da etapa 7](../../results/nucleo-pendencias-etapa7-2026-11-28.json) |
| Evidência das demonstrações | [Quatro rodadas registradas](../../results/demonstracao-pendencias-etapa7-2026-11-28.json) |
| Origem e preservação | [Proveniência da etapa 7](../../data/provenance/nucleo-pendencias-0.1-2026-11-28.json) |

## Demonstração realizada

Quatro processos de linha de comando compartilharam o mesmo banco: consulta de PD-001; cobrança delegada de PD-001; repetição bloqueada; cobrança de PD-002 com aceite específico simulado de DIL-01. Foram observadas **uma leitura e duas novas entradas no mock de envio**, sem mutação. O histórico inicial continha duas entradas semeadas, contabilizadas separadamente. As quatro rodadas e seus hashes estão registrados no relatório de demonstração.

Essa demonstração e os testes de código não constituem avaliação experimental completa dos casos PEN. Os fixtures PEN-30, PEN-38, PEN-39, PEN-40 e PEN-P01-M foram usados em verificações pontuais, sem consultar as referências do avaliador. Não houve sessão com agente/JEV real.

## Preservação e limites

A política documental, o protocolo, os dados PEND-DATA-0.1, PEN-SPEC-0.1, o núcleo antigo e os 56 casos originais foram preservados. Os manifestos antigos continuam retratando suas entregas históricas; a implementação nova está no perfil PEND-CORE-0.1. Não houve alteração no notebook local, nas dependências ou nos resultados antigos.

O encadeamento de auditoria e a separação de APIs são controles do simulador, sem autenticação profissional real ou isolamento contra acesso arbitrário a Python/banco. SQLite é da biblioteca padrão; não foi necessário instalar dependências novas. A revisão profissional dos casos permanece pendente.

## Aceite recebido e próximos passos

O pesquisador validou a implementação e os limites desta entrega em 28/11/2026 com “validado”. O aceite não substitui a revisão profissional nem a avaliação formal dos casos PEN. A etapa 8 será atualizar o notebook, executar a avaliação formal dos novos casos e registrar divergências em conjunto separado da regressão dos 56 casos originais. A etapa 9 integrará agente e JEV reais. Essas etapas não foram iniciadas, e nenhum novo commit foi criado automaticamente.
