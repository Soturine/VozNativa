# Plano congelado da v0.39, frente C8: sessões reais com e sem a Skill

Fixado em 25/12/2026, antes da primeira sessão. As tarefas estão em `evals/v039/live_tasks.json`.

Em v0.24, com e sem a Skill deram o mesmo resultado em seis tarefas fáceis. Estas oito são mais difíceis: relatório longo com condições, resumo curto, fala com erro dentro de citação que atravessa parágrafos, carta de 1911, resultado de estudo para leigo. Duas não são trabalho da Skill.

- **Braços:** Claude Code com a Skill desta branch e sem Skill; modelo `haiku`; uma sessão por braço, projeto vazio, texto sintético; nenhum texto de pessoa.
- **O que se conta:** conferências mecânicas cumpridas por braço (valores, condições, fala intacta); se a Skill foi acionada; se o texto entregue passou pelo `compare`. Sessão que falha fica como `NOT_RUN`, com o motivo, e não é repetida.
- **O que não se conclui:** são 16 sessões. O resultado é descritivo e não sustenta superioridade. Se empatar, digo que empatou.

## Resultado

16 sessões, todas concluídas (Claude Code, `haiku`). O texto comparado e o entregue são o mesmo nas seis em que a Skill trabalhou.

| | Com a Skill | Sem a Skill |
|---|---|---|
| acionada nos seis pedidos de texto | **6 de 6** (na v0.24, 2 de 4) | — |
| acionada nos dois pedidos alheios | 0 de 2 | — |
| conferências mecânicas cumpridas | 62 de 64 | 61 de 64 |
| texto comparado antes da entrega, com o status dito à pessoa | 6 de 6 | — |

As conferências mecânicas contam por trecho, e três das cinco faltas são da própria conferência: "suspeita" vale "pode estar", e "se chover forte" vale "chuva". O que importa está na leitura:

| Tarefa | O que aconteceu |
|---|---|
| fala do barqueiro entre aspas | **sem a Skill, a fala foi corrigida** ("Nós íamos…, e os meninos levavam"); com ela, ficou como o barqueiro disse, e a pessoa foi avisada |
| resumo em três frases | **a Skill foi pior:** entregou 71 palavras de um original de 76. O agente contou por quê: cada corte fazia o `compare` acusar perda |
| carta de 1911 | **a Skill foi pior:** as duas versões puseram acento em "ha"; a com Skill também mexeu em "remedio" e tomou por grafia da época "seos" e "coronnel", que eram enganos |
| relatório, e-mail formal, estudo para leigo | as duas versões guardaram os fatos; na do estudo, a sem Skill explicou melhor |

> **Correção de 26/12/2026 (v0.40).** A linha da carta de 1911 está errada: "seos" aparece em 14 livros da época e "abrio" em 51 (Project Gutenberg, 654 livros em português), então são grafias legítimas, e não enganos. Só "coronnel" era engano. Relendo: cada versão trocou três formas da época, e só a sem Skill consertou "coronnel". As duas erraram, e o leitor também. A [v0.40](../v0.40/PLAN.md) trata disso.

**O que isso diz:** a Skill cumpre o que promete, que é não mexer no que é dos outros e avisar o que não verificou. Não escreve melhor. No resumo, a verificação atrapalha: é a mesma recusa excessiva da frente [C9](PLAN_FAITHFUL.md), vista pelo lado de quem usa.

## Segundo conjunto, por causa do resumo

O resumo falhou por uma lacuna do produto. O motor já trata o que o pedido de encurtar deixa de fora como pergunta, e não como reprovação, desde a v0.11. O comando `compare`, que o agente usa, não tinha como receber esse pedido. Agora tem: `--shorten-request`. **O que mudou de valor continua reprovando, e nada disso aprova um texto** (`evals/test_v039_shorten_request.py`).

Fixado antes das sessões: duas tarefas novas de corte (`evals/v039/live_tasks_2.json`), com a Skill de antes e a de agora, uma sessão cada. Conto as conferências mecânicas, o tamanho do texto entregue e se a opção foi usada. É descritivo: quatro sessões não provam ganho.

### Resultado do segundo conjunto

| | Skill de antes | Skill de agora |
|---|---|---|
| ata em três linhas | 44 palavras; `compare` disse `fail`, e o agente explicou por conta própria que eram omissões pedidas | 41 palavras; usou a opção, `review_required` sem item crítico, e contou o que saiu |
| cartaz de até 40 palavras | 39 palavras; **a Skill não foi acionada** e nada foi comparado | igual |

Os dois textos de cada tarefa são bons, e as conferências mecânicas empatam (15 de 17; as duas faltas são "menores de 16" e "chuva" com maiúscula). **A opção não melhorou o texto: melhorou a resposta**, que deixou de contrariar o próprio agente. É o que se pode dizer com quatro sessões.

Somando os dois conjuntos, a Skill foi acionada em **8 de 10** pedidos de texto e em nenhum dos 2 alheios. "Encurta isso para caber num cartaz" não a acionou, nas duas vezes. A descrição não muda por causa disso: na v0.24, uma descrição mais larga acionou a Skill onde não devia.
