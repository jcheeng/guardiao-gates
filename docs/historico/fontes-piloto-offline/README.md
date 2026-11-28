# Fontes imutáveis do piloto offline original

Preservadas em 28/11/2026 para corrigir a referência de fontes no manifesto dos dados originais.

| Arquivo | SHA-256 exigido pelo piloto |
|---|---|
| `baseline-sintetica.md` | `9ae3ad16a6d34ec574333f4d10fd2baec967dc1a30cfa5bf12686b264cf651bf` |
| `contrato-jev.md` | `c0a125747de154673502bfc14fab16ac1747414491bc7aac78bb831fbdfaea78` |

Os bytes foram recuperados de revisões Git e conferidos contra os hashes que já constavam em `data/cases/manifesto.json`. O manifesto registra `original_path` e `snapshot_commit`. As páginas atuais receberam avisos de acompanhamento nas etapas anteriores; seus bytes já não coincidiam com as fontes fixadas, impedindo a validação dos dados.

A correção muda somente o caminho dessas duas fontes no manifesto e no gerador original. Não reexporta fixtures/casos, não troca respostas esperadas nem recalcula hashes para aceitar uma fonte diferente. As referências internas dos snapshots foram preservadas byte a byte e devem ser lidas no contexto dos caminhos de origem; para navegação atual, usar [baseline](../../avaliacao/baseline-sintetica.md) e [contrato](../../especificacao/contrato-jev.md).

Esses snapshots não são documentos extras para o agente ou novos casos experimentais. A [entrega da etapa 5](../../planejamento/ajustes-etapa-5-materializacao.md) registra a correção e sua verificação.
