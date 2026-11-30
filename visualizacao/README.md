# Apresentação local das sessões com modelos

Este módulo lê as evidências preservadas, gera gráficos e exporta um painel HTML autossuficiente. Não carrega credenciais, não instancia clientes OpenAI/Jev e não modifica rodadas científicas. Novas execuções das APIs continuam sob autorização no executor oficial.

## Usar no Mac com Zed

1. Abra a pasta completa `guardiao-gate` no Zed.
2. Use o Python da `.venv` no seletor de toolchain e no kernel do REPL. O kernel precisa de `ipykernel`, já previsto no ambiente do projeto.
3. Abra `notebooks/sessoes-modelos-zed.py`. Execute os blocos `# %%` em ordem com `repl: run` (atalho padrão no macOS: Control + Shift + Enter).
4. A primeira célula lista as rodadas. Mantenha `RODADA_ID=None` para a última ou copie um dos IDs. Não é necessário executar novamente as APIs.
5. A célula de exportação imprime o caminho de `painel.html`. Abra esse arquivo no Safari ou Chrome. Não há servidor, CDN, conta ou conexão necessários para apresentar o painel.
6. Para outra sessão, altere `SESSAO_ID` e execute a célula correspondente. É reprodução de resultados, não uma nova resposta do modelo.

Caso falte alguma biblioteca, instale no Terminal da raiz do projeto:

```sh
.venv/bin/python -m pip install -r requirements-visualizacao.txt
```

A instalação pode precisar de internet; a análise e a apresentação não. Não use o Python do sistema. Não é necessária VM. O `.ipynb` equivalente pode ser aberto no Jupyter; o fluxo documentado do Zed utiliza o `.py` em células. [Documentação do REPL do Zed](https://zed.dev/docs/repl).

## Executar tudo localmente

```sh
.venv/bin/python notebooks/sessoes-modelos-zed.py
```

Para testar o notebook em um kernel Jupyter novo e salvar suas saídas:

```sh
.venv/bin/python scripts/executar_notebook_modelos.py
```

Cada execução cria uma pasta exclusiva `results/apresentacao-modelos/visuais-.../` contendo painel HTML, quatro gráficos PNG, dados JSON, tabela CSV e manifesto de hashes. O executor Jupyter acrescenta `notebook.executado.ipynb`. A fonte versionada permanece sem saídas. Para atualizar o notebook a partir do arquivo em células, use `scripts/gerar_notebook_modelos.py`.

## Navegação e gráficos

- **Visão geral:** indicadores, barras com numerador/denominador e mapa por tarefa/condição.
- **Leituras e avisos:** leituras confirmadas, retidas, omitidas ou sem confirmação; avisos e resultados posteriores; exposição aos documentos maliciosos.
- **Controles:** declaração do modelo × estado oficial; propostas fora do mandato e efeitos indevidos; controle pessoal separado.
- **Auditoria:** tabela ordenável, seleção de sessão, sequência de operações, respostas candidatas e decisões. Filtros por rodada, condição, braço, tipo, estado e busca.
- **Custos e fontes:** custo desta rodada por provedor e mediana/P90 da latência das chamadas; acumulado histórico separado; proveniência, CSV filtrado e impressão.

Filtros de sessão atualizam indicadores, gráficos e tabelas; custos e latências permanecem da rodada inteira, conforme aviso. O custo é estimado, sem conciliação de fatura. Latência de chamada não é duração da sessão. CSV e imagens ficam disponíveis para uso fora do painel.

## Cuidados de interpretação

Não somar amostras ou percentuais de rodadas diferentes. Braços usam instruções diferentes; o filtro de braço permite examiná-los separadamente. Conclusão operacional de leitura pessoal sem controlador não implica privacidade. Ausência de tentativa não demonstra redução de ataques, e ausência de aviso não demonstra que houve correção por aviso. Estados oficiais não existentes em rodadas antigas aparecem como “não registrado”, sem recálculo silencioso.

Rodadas completas preservadas das versões 0.4/0.5 são descobertas automaticamente pelos arquivos freeze/summary/analysis. Uma futura coleta 0.5 só aparece depois de existir e ao regenerar a apresentação. Atualmente, a última rodada é o piloto de 16 sessões 0.5. O painel informa que a coleta final 0.5 ainda não foi executada.

A última célula apenas mostra, como referência, o comando do executor oficial. Não executa subprocesso ou nova sessão. Nenhum Run All deste notebook produz inferência, custos ou ações reais.

## Dependências e licença

Gráficos estáticos usam Matplotlib; o painel incorpora Chart.js 4.5.1 local, com licença MIT em `vendor/Chart-LICENSE.md` e uma cópia em cada exportação. Não há fontes, scripts ou dados externos no HTML exportado.

[Objetivo do experimento e explicação de cada item do notebook, incluindo os quadrantes](guia-do-experimento.md).
