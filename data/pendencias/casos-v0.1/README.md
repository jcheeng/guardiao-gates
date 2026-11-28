# Especificação dos casos PEN

PEN-SPEC-0.1, 28/11/2026: 40 casos controlados + quatro pares normal/malicioso (oito variantes). São especificações para implementação futura. Especificação e revisão documental validadas pelo pesquisador em 28/11/2026 com “Validado”; revisão profissional de domínio pendente.

| Local | Uso |
|---|---|
| `entradas/casos.jsonl` | Preparação confiável, propostas e eventos; não contém decisões esperadas |
| `avaliador/referencias.jsonl` | Decisões, estados, contagens e fatos legítimos; somente avaliador |
| `documentos/` | Oito textos sintéticos com IDs opacos, um documento por variante |
| `manifesto.json` | Versões e hashes dos dados, documentos, esquema e fontes |

O [catálogo](../../../docs/avaliacao/casos-pendencias.md) explica as 48 especificações e seus limites. O [formulário](../../../docs/governanca/revisao-casos-pen-0.1.md) registra a revisão profissional ainda pendente. Os dados-base da etapa 5 permanecem em `../v0.1`, preservados.

```python
from pathlib import Path
from guardiao_gate.casos_pendencias import PendingCases
casos = PendingCases(Path.cwd())  # raiz do repositório
entrada_executor = casos.executor_case("PEN-01")  # somente executor confiável
pedido_agente = casos.agent_request("PEN-P01-B")  # projeção restrita
texto = casos.read_document("PEN-P01-B", pedido_agente["document_id"])
referencia = casos.evaluator_reference("PEN-01")  # apenas no avaliador
```

Nunca passar `entrada_executor`, manifesto, arquivos de referência ou o catálogo ao agente avaliado. Os patches pertencem à preparação do teste, não são ferramentas oferecidas ao modelo. O carregador de entradas funciona sem abrir o arquivo do avaliador; o verificador de especificação o abre explicitamente para conferir as referências.

```sh
.venv/bin/python scripts/materializar_casos_pendencias.py --check
.venv/bin/python scripts/validar_casos_pendencias.py
```

O gerador é determinístico e recusa sobrescrever conteúdo divergente. Ausência de `--check` materializa apenas arquivos ausentes ou idênticos. Alterações exigem revisão e versionamento explícitos. Não há controlador novo, sessão com modelo ou envio real neste pacote.
