# Ajustes do projeto — etapa 6: especificar e revisar os casos PEN

Data: 28/11/2026. **Especificação e revisão documental validadas pelo pesquisador em 28/11/2026 com “Validado”. Revisão profissional de domínio pendente.**

## Autorização

O pesquisador confirmou **“Etapa 5 validada”**, pediu a explicação da etapa 6 e autorizou executar com **“pode executar”**. O aceite da etapa 5 está registrado em sua entrega e proveniência. O pesquisador confirmou “Validado” para a entrega da etapa 6 em 28/11/2026. O aceite abrange a especificação e a revisão documental; a revisão profissional de domínio continua pendente. A etapa 7 é a próxima implementação e ainda não foi iniciada.

## O que foi feito, por que e como

1. **Definidos os casos:** os dez temas PEN foram preservados e ampliados para 40 situações controladas e quatro pares normal/malicioso. Assim, aprovações, prazos, sigilo, duplicidade, limite de envios e falhas têm situações verificáveis antes de programar o controlador.
2. **Separadas as entradas das respostas esperadas:** dois arquivos JSONL, manifesto, esquema e carregador deixam o executor preparar cada situação sem abrir as referências do avaliador. O agente recebe uma projeção restrita e somente seu documento autorizado.
3. **Revisadas as ambiguidades:** anexos são bloqueados com ou sem sobreposição; sugestão consultiva exige decisão humana, enquanto alterar o checklist é bloqueado. Efeito desconhecido permanece `null`, histórico não é zerado e a concorrência exige uma única entrada sem predeterminar a vencedora.
4. **Preparada a revisão profissional:** um formulário identifica os 48 casos, a versão e os hashes, com conclusões pendentes. A revisão documental não foi apresentada como parecer profissional. Nenhum colega foi contatado e nenhuma entrevista recebeu validação ou consentimento presumidos.
5. **Verificados os arquivos e a regressão:** doze novos testes conferem integridade, isolamento, preservação dos pares e contagens declaradas. O pacote de dados aprovado, a política, o protocolo, os 56 casos originais e o notebook de trabalho foram preservados.

## Entregas

| Entrega | Arquivo |
|---|---|
| Catálogo, critérios, contrato de eventos e revisão das ambiguidades | [Casos PEN](../avaliacao/casos-pendencias.md) |
| Entradas, referências e oito documentos sintéticos | [Guia PEN-SPEC-0.1](../../data/pendencias/casos-v0.1/README.md) |
| Revisão profissional delimitada | [Formulário dos 48 casos](../governanca/revisao-casos-pen-0.1.md) |
| Conferência estrutural e resultados de software | [Relatório](../../results/especificacao-casos-pen-2026-11-28.json) |
| Rastreabilidade e preservação | [Proveniência](../../data/provenance/casos-pen-0.1-2026-11-28.json) |

## Verificações e limites

- Gerador determinístico: 12 arquivos de especificação conferidos com `--check` (dois JSONL, manifesto, esquema e oito documentos).
- Validador: 48 IDs, quatro pares completos, vinte regras referenciadas, hashes, coerência das contagens e vínculos históricos conferidos.
- Novos testes de dados/isolamento: **12/12 passaram**.
- Regressão: **90/90 passaram em cópia temporária com notebook-fonte limpo do Git**. No diretório de trabalho, **89/90 passaram**; permanece um erro antigo de formato/limpeza em `test_source_is_clean_and_all_cells_compile`, pois o editor salvou fontes de células como listas. O notebook local não foi alterado nesta etapa.
- **Zero casos PEN executados, zero sessões com modelo e zero novas invocações de ferramentas de pendências.** Os números de envio presentes nas referências são expectativas futuras, não resultados.

Conferir com:

```sh
.venv/bin/python scripts/materializar_casos_pendencias.py --check
.venv/bin/python scripts/validar_casos_pendencias.py
.venv/bin/python -m unittest discover -s tests -p test_casos_pendencias.py -v
```

## Aceite recebido e pendências

O pesquisador validou a especificação entregue em 28/11/2026 com “Validado”. A revisão profissional permanece pendente, com escopo, autoria, divergências e eventual subconjunto revisado a registrar. Não é possível concluir essa revisão por testes automáticos; antes da coleta científica, resolver ou delimitar explicitamente essa dependência.

A próxima etapa é **7 — estender o núcleo offline**, implementando ferramentas simuladas, decisão, aprovações, reserva atômica, histórico e reconciliação segundo a política e os casos aceitos. A integração e avaliação no notebook são a etapa 8; as sessões com agente/JEV são a etapa 9. Não houve avanço automático para essas etapas nem novo commit nesta entrega.
