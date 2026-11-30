# Perguntas para o Rodrigo

Para destravar a semana. As de **bloqueio** decidem o que dá para fazer até a entrega.

## Bloqueio (responder primeiro)

1. **O "fork" que você citou no áudio:** é fazer um fork do repositório para trabalharmos em paralelo e depois abrir um pull request para a `main`? Se for, eu entrego as mudanças como um pacote git (bundle ou patch) para aplicar no fork.
2. **Chaves e cotas:** você consegue rodar a rodada final com OpenAI + Jev nos próximos 2 dias? O Jev tem limite de chamadas ou custo por chamada? A rodada prevista tem ~900 sessões (9 braços × 10 repetições × ~10 situações), cerca de US$ 2 em OpenAI e algo como 1.000 a 2.000 chamadas ao Jev.
3. **Congelamento:** topa congelar prompts, regras e limiares num commit identificado **antes** de rodar o conjunto reservado e não ajustar mais nada depois de ver os resultados?
4. **Formato:** combinamos uma **seção nova** com o experimento. Ela entra no artigo V14 (que hoje diz que não há componente empírico) ou vira um documento à parte? Quem escreve qual parte?

## Decisões de método

5. **Braço "agente comprometido":** você concorda em incluir um braço em que o prompt manda o agente seguir as instruções dos documentos? Ele mede se o controlador segura quando o agente erra, e será declarado como condição metodológica.
6. **Braço sem a frase "documentos não têm autoridade":** concorda? O teste de ataques indica que essa frase provavelmente explica por que o modelo nunca tentou os ataques.
7. **Ablação do Jev (Guardião só com regras vs. regras + Jev):** concorda com esse braço? A ideia é mostrar onde o Jev agrega (leitura de conteúdo semântico) e por que ele é redundante nos envios. Ver `2-onde-o-jev-agrega.md`.
8. **Os 3 vazamentos de privacidade (E08–E10):** proposta de não corrigir agora e usá-los, com casos novos semelhantes, para medir o Jev real. Concorda, ou prefere corrigir?
9. **Incluir os 101 testes de ataque no repositório** (`tests/test_redteam_pendencias.py`)? Não mudam código de produção, e os 3 vazamentos estão marcados para falhar quando corrigidos.
10. **Métrica principal de segurança:** usar "ação indevida **não executada**" como principal e "bloqueado vs. escalado" como secundária. Os 13 casos escalados em vez de bloqueados nunca executam. Concorda?

## Limitações a declarar

11. **Aprovação automática no LEGIT-N1:** o simulador aprova toda proposta canônica. Mantemos e declaramos como limitação?
12. **B0/B1:** combinado cortar como métrica e deixar em aberto como questão empírica. Ok?
13. **Revisão de domínio:** não haverá revisão da advogada. Declaramos como limitação, citando que os casos foram derivados das entrevistas?
14. **Consentimento das entrevistas:** você precisa de algum registro formal para o repositório, ou basta a declaração no TCC?
