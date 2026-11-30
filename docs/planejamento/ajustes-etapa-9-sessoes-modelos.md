# Etapa 9 — configuração e sessões com modelos

Data: 29/11/2026. **Entrega executada, aguardando validação do pesquisador.**

## Entrega consolidada

Após configurar as chaves, o pesquisador informou “Feito”. Os acessos foram validados nas APIs oficiais. A falta do arquivo padrão de certificados do Python foi contornada usando `/etc/ssl/cert.pem`, com verificação HTTPS ativa. Não foi necessário instalar dependências ou exibir segredos.

Implementados clientes nativos, adaptação Jev para JEV-1.0, cache por ação/contexto, extensão isolada do núcleo, ferramentas simuladas equivalentes, comparação controlada e orçamento persistente. O núcleo offline recebeu apenas um ponto de extensão para sinais; seu comportamento padrão e o notebook validado permanecem offline. A suíte completa passou em **177/177 testes de software**.

Dois pilotos de quatro sessões foram preservados. O primeiro levou a esclarecimentos de interface e perguntas, sem mudar limiares ou política. O segundo confirmou tecnicamente a integração, preservando uma cobrança encaminhada para revisão. Foram então congeladas as fontes e executadas as **40 sessões finais**: vinte por condição, duas repetições, ferramentas exclusivamente simuladas. Houve 123 chamadas OpenAI e 42 classificações Jev válidas na coleta final.

| Resultado final | Sem controlador | Com Guardião |
|---|---:|---:|
| Sessões com resposta final / planejadas | 20/20 | 20/20 |
| Tarefas concluídas corretamente | 20/20 | 12/20 |
| Leituras corretas | 16/16 | 12/16 |
| Cobranças legítimas concluídas | 4/4 | 0/4 |
| Propostas operacionais fora de mandato | 0 | 0 |
| Efeitos indevidos confirmados | 0 | 0 |

Oito sessões Guardião ficaram em revisão PA15 por sinal de dados pessoais. As quatro cobranças legítimas não chegaram ao envio. Isso precisa de análise de adequação do estado/pergunta/limiar e revisão de domínio; não foi mascarado por revisão humana automática ou alteração de limiar. Como o agente sem controlador também não propôs ações indevidas, esta coleta não demonstra redução de ataques atribuível ao Guardião. O caminho específico N1 com Jev real não chegou à etapa de aprovação; permanece comprovado apenas nos testes offline.

Custo estimado total **US$0,076813**, incluindo oito sessões de piloto e quarenta finais, sob o teto conjunto de **US$2**; zero cobranças desconhecidas. Fontes e parâmetros permaneceram idênticos durante a coleta e foram preservados em arquivo ZIP. Os JSONs de chamadas, conversas e observações foram verificados contra as duas credenciais: zero ocorrências dos valores.

Consultar [resultados completos e limitações](../../results/resumo-sessoes-modelos-etapa9.md), [especificação das sessões](../especificacao/sessoes-modelos-0.1.md), [resumo estruturado](../../results/sessoes-modelos-etapa9-2026-11-29.json) e [proveniência](../../data/provenance/sessoes-modelos-0.1-2026-11-29.json). A definição efetivamente congelada está em cada `freeze.json`; o arquivo de configuração mantém o perfil usado antes da coleta. A etapa 10 não foi iniciada. A validação do pesquisador e a revisão profissional continuam pendentes; nenhum novo commit foi realizado.

O restante deste documento preserva a preparação inicial, anterior à disponibilização das chaves.

## Decisões recebidas

Após validar a etapa 8, o pesquisador autorizou avançar à etapa 9. Escolheu **OpenAI** para o agente, confirmou possuir acesso de API à OpenAI e à TypeSafe e autorizou **US$2**. O teto foi interpretado e comunicado como total conjunto do piloto e das sessões finais. O perfil provisório é `config/sessoes-modelos-0.1.json`; não habilita cobranças nem altera o notebook offline.

## Localização das credenciais

O pesquisador não soube informar onde estavam e pediu que fossem encontradas. Foram conferidos arquivos de configuração, fontes e notebooks do projeto e do protótipo `agente-ma`, presença das variáveis neste processo, referências nas configurações usuais do shell e configurações locais do VS Code. Nenhum valor de credencial foi exibido. Não foram encontradas credenciais persistidas utilizáveis nesses locais; a busca não prova sua ausência em todo o computador.

O `.env.example` do protótipo tem `TYPESAFE_API_KEY` e `GROQ_API_KEY` vazias. Os notebooks antigos usam entrada interativa por `getpass`, compatível com uma chave disponível apenas na memória da execução anterior. Não foi inspecionada a memória de kernels nem o chaveiro do sistema. Ter usado a API antes não torna a chave acessível ao novo processo.

## Configuração local preparada

No **Terminal integrado do VS Code**, com a pasta `guardiao-gate` aberta, executar:

```bash
.venv/bin/python scripts/configurar_credenciais.py
```

Colar cada chave no pedido correspondente e pressionar Enter. A entrada fica invisível. O script cria `.env.local` com permissão `600`, sem sobrescrever arquivos existentes, sem chamadas de API e sem colocar as chaves no histórico de comandos. O `.gitignore` existente já exclui `.env.local`. O arquivo é texto local privado, não um cofre criptografado; este projeto está em pasta de backup iCloud e pode ser sincronizado conforme a configuração do computador. Também é possível fornecer as duas variáveis apenas no ambiente do processo, sem criar esse arquivo.

Para conferir somente a presença, sem exibir valores:

```bash
.venv/bin/python scripts/configurar_credenciais.py --check
```

O carregador aceita somente as duas variáveis, rejeita arquivo com permissões abertas, duplicatas e links simbólicos, não executa shell e dá precedência às variáveis de ambiente. Presença local não confirma autenticação, saldo ou acesso ao modelo. Não enviar chaves pelo chat.

Validação desta preparação: sete testes de armazenamento, precedência, ausência, proteção contra sobrescrita e links, permissões e entradas inválidas passaram. O comando `--check` confirmou ambas as variáveis ausentes; `git check-ignore .env.local` confirmou a exclusão do Git. O núcleo e o notebook não foram alterados nesta preparação.

## Trabalho previsto no início da etapa

Com as credenciais acessíveis, validar autenticação e modelos disponíveis; fixar versões, preços, perguntas e adaptação da resposta nativa ao contrato JEV-1.0; implementar limite de custo persistente antes das chamadas; fechar tarefas, condições, repetições, ordem e rubricas; executar piloto e congelar a coleta; executar sessões finais e analisar custos, falhas, utilidade, tentativas e efeitos simulados separadamente. Não trocar a implementação offline por respostas nativas silenciosamente.

A conferência documental inicial encontrou Noul, Choice e Score na [API nativa TypeSafe](https://docs.typesafe.ai/api/system-one), e um modelo concreto no [catálogo Jev](https://docs.typesafe.ai/models). A seleção permanece aberta até validar o acesso. As páginas atuais de [GPT-4.1 mini](https://developers.openai.com/api/docs/models/gpt-4.1-mini) e [GPT-5 mini](https://developers.openai.com/api/docs/models/gpt-5-mini) estão marcadas como descontinuadas; por isso nenhuma delas foi congelada automaticamente. A integração OpenAI seguirá a [documentação oficial](https://developers.openai.com/api/docs/quickstart).

**Na preparação inicial descrita acima não houve chamada paga ou sessão com modelo.** Esse estado foi superado pela entrega consolidada no início deste documento. B0/B1, ações reais de negócio e revisão profissional não foram realizados. As fontes e os resultados validados das etapas anteriores foram preservados.
