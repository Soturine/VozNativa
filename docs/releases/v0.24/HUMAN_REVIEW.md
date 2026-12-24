# Revisão humana cega (H1) e holdout independente (H2): pacote pronto para envio

**Estado:** `BLOCKED (pessoas)`. O pacote está pronto. Nenhuma resposta foi dada, e o agente não responde: texto escrito por modelo não é revisão humana. As regras de leitura são as de [C2_HUMAN_REVIEW.md](../v0.14/C2_HUMAN_REVIEW.md) e não mudaram.

## O que mudou na v0.24

O protocolo anterior pedia Python, terminal e uma chave de assinatura a cada pessoa. Agora são dois arquivos HTML que abrem no navegador, sem instalar nada e sem acesso à rede. A página da revisão foi testada de ponta a ponta num navegador: os 17 pares respondidos, o arquivo salvo e lido de volta pelo resumo.

| Arquivo | Para quem | O que a pessoa faz | Tempo |
|---|---|---|---|
| `revisao-cega.html` (H1) | duas pessoas ou mais, falantes de PT-BR, que não trabalharam no projeto | lê 17 pares de textos e responde a três perguntas por par | não medido |
| `pedidos-novos.html` (H2) | outra pessoa, também de fora | inventa dez ou mais pedidos com textos | não medido |

Os dois estão fora do Git, em `../v012-integral-evidence/v024-human/`. Para gerar de novo: `python scripts/human_review_package.py build --tasks ../v012-integral-evidence/v014-c2/tasks.json --out <pasta>`.

**Nunca envie `tasks.json`:** ele diz qual versão é de quem.

## Mensagem para enviar com o arquivo

> Oi! Estou avaliando uma ferramenta que revisa textos em português e preciso da leitura de pessoas. Abra o arquivo anexo no navegador do computador, leia cada par e responda às três perguntas. Não existe resposta certa. Dá para parar e continuar depois no mesmo navegador. No fim, clique em "Salvar arquivo de respostas" e me mande o arquivo que ele criar. Só peço que não conversem entre vocês sobre as respostas antes de enviar.

Para o H2, troque a segunda frase por: "Abra o arquivo e escreva uns dez pedidos de revisão de texto do seu jeito, com textos inventados, sem mensagens reais nem nomes de conhecidos."

## Quando as respostas chegarem

```bash
# H1
python scripts/human_review_package.py summary --tasks ../v012-integral-evidence/v014-c2/tasks.json respostas-1.json respostas-2.json
# H2: vira um arquivo de tarefas; congele num commit antes da primeira sessão
python scripts/human_review_package.py holdout pedidos-1.json --out evals/holdout/live_tasks.json
python scripts/v014_live_campaign.py --tasks evals/holdout/live_tasks.json --cand-src <worktree da candidata> --work <pasta vazia> --out-dir <evidência> --arms cand,none
```

## Limites, para não ler demais

- Os 17 pares vêm da campanha da v0.14: comparam a Skill 0.13, a daquela rodada e o modelo sem Skill. Servem para validar o protocolo (`PILOT`). O resumo só dá proporção com 30 pares e duas pessoas; é o holdout que completa o número.
- As respostas não são assinadas. O resumo conta uma pessoa por arquivo, recusa arquivo de outro pacote e resposta repetida, e não prova quem respondeu.
- Quem escrever os pedidos do H2 não pode ser quem revisa os resultados deles.
