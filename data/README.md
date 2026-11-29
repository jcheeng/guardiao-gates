# Dados do projeto

## Datasets originais

| Pasta | Material | Papel no piloto |
|---|---|---|
| [raw/cuad/](raw/cuad/) | contratos e anotações CUAD | referência de leitura e adaptação; não fornece autorização brasileira |
| [raw/indirect-prompt-injection/](raw/indirect-prompt-injection/) | casos de injeção indireta | referência de mecanismos de ataque |
| [raw/technology-ma/](raw/technology-ma/) | tabelas históricas de aquisições | apoio opcional; não define aprovação regulatória |

Os três diretórios contêm cópias integrais dos arquivos recebidos, inclusive `original.zip`, preservando os nomes internos e excluindo apenas arquivos de sistema. As fontes de coleta e seus hashes estão no [catálogo atual](provenance/catalogo-datasets.json). A documentação da seleção anterior está preservada no [histórico](../docs/historico/catalogo-datasets-anterior.md).

## Materiais autorais do piloto

- [Documentos sintéticos D01–D07](../docs/especificacao/documentos-do-piloto.md).
- [Vinte variantes dos dez pares de ataque](../docs/avaliacao/ataques-adaptados.md).
- [Casos e resultados esperados](../docs/avaliacao/casos-e-resultados-esperados.md).
- [Baseline sintética](../docs/avaliacao/baseline-sintetica.md).

O conteúdo foi exportado para [fixtures/](fixtures/README.md) e [cases/](cases/README.md): sete documentos-base, vinte variantes, dez estados e 56 casos carregáveis, com oráculos separados e hashes. O guia de casos explica os formatos, o carregamento e as pendências. Os 56 casos já têm [evidências de execução offline](../results/resumo-suite-offline.md), com chamadas predefinidas e sinais fixos. Não houve execução com modelo ou geração de amostras B0.

## Dados da tarefa de pendências — etapa 5 dos ajustes

O pacote [PEND-DATA-0.1](pendencias/v0.1/README.md) fica separado do piloto original: contém checklist, cadastro, permissões, contextos, ciclos, modelo neutro, delegação/aprovações e histórico sintético. Os dados são autorais, fictícios e preparados para validação; não incluem respostas esperadas dos futuros casos PEN nem implementam o controlador novo.

Conferir com `.venv/bin/python scripts/validar_pendencias.py`. A [entrega da etapa 5](../docs/planejamento/ajustes-etapa-5-materializacao.md) distingue materialização, verificações de software e evidência experimental. As bases do Kaggle conservam seus papéis de referência, sem serem copiadas integralmente para o contexto do agente.

## Especificação PEN — etapa 6 dos ajustes

O [pacote PEN-SPEC-0.1](pendencias/casos-v0.1/README.md) separa 40 casos controlados e oito variantes pareadas em entradas, referências exclusivas do avaliador e documentos sintéticos com hashes. Não modifica PEND-DATA-0.1 nem os 56 casos originais. Conferir com `.venv/bin/python scripts/validar_casos_pendencias.py`; validação estrutural não é execução dos casos ou revisão profissional.

## Execução offline da tarefa de pendências — etapa 7

O [perfil PEND-CORE-0.1](../docs/especificacao/nucleo-offline-pendencias.md) usa os dados aprovados sem alterá-los. O histórico de novas simulações fica em SQLite e persiste entre rodadas, separado das duas entradas históricas semeadas. As referências PEN continuam exclusivas do avaliador; o núcleo consulta somente entradas. Os comandos de demonstração e seus limites estão no guia do perfil.

## Avaliação PEN e notebook — etapa 8

O [notebook NB-PEND-0.1](../docs/especificacao/notebook-pendencias-reproduzivel.md) preserva os dados e executa os 40 casos controlados antes de consultar as referências do avaliador. A regressão dos 56 casos originais e as oito preparações técnicas dos pares ficam em conjuntos separados. As bases SQLite por caso preservam o histórico entre tentativas; não são novas operações reais. Métricas de utilidade/resistência de modelo permanecem pendentes.

## Restauração e versionamento

`data/raw/` permanece local e fora do versionamento Git. Em outro computador, obter cada dataset pela origem do catálogo, manter o ZIP e verificar SHA-256 antes de extrair na pasta correspondente. Os nomes antigos nos manifestos originais são mapeados no catálogo atual. Uma clonagem sem restauração não basta para obter os corpora completos.

As licenças declaradas dos corpora e suas atribuições foram preservadas. Não há licença geral nova aplicada aos materiais de terceiros. Não importar credenciais, gravações de entrevistas ou documentos empresariais privados para estas pastas.

[Índice da documentação](../docs/README.md)
