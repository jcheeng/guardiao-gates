# Revisão crítica e avaliação final 0.6

Branch de proposta para avaliação dos pesquisadores. Não altera código de produção existente nem resultados anteriores.

| Arquivo | Conteúdo |
|---|---|
| [0-relatorio-redteam.md](0-relatorio-redteam.md) | 101 ataques forçados contra o controlador (offline). Testes em `tests/test_redteam_pendencias.py` |
| [1-analise-utilidade-e-estatistica.md](1-analise-utilidade-e-estatistica.md) | Utilidade, custo do controlador, intervalos e teste de Fisher sobre as 148 sessões já coletadas |
| [2-onde-o-jev-agrega.md](2-onde-o-jev-agrega.md) | Em que camada o Jev é decisivo, redundante ou fonte de falso positivo |
| [3-human-in-the-loop-e-aprendizagem.md](3-human-in-the-loop-e-aprendizagem.md) | Proposta de ciclo de feedback e escada de autonomia limitada pela fase |
| [4-perguntas-para-o-rodrigo.md](4-perguntas-para-o-rodrigo.md) | Decisões pendentes antes da rodada final |
| [../tcc/secao-experimental-esqueleto.md](../tcc/secao-experimental-esqueleto.md) | Esqueleto da seção 2.4 do TCC |
| [../../apresentacao/](../../apresentacao/README.md) | Slides, página de apresentação e protótipo do painel |
| [../especificacao/avaliacao-final-0.6.md](../especificacao/avaliacao-final-0.6.md) | Rodada final: conjunto reservado, braços e comando único |

Reproduzir a análise: `python3 scripts/analise/coletar.py results /tmp/sessoes.json && python3 scripts/analise/stats.py /tmp/sessoes.json`.
