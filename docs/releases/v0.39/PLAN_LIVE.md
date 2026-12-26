# Plano congelado da v0.39, frente C8: sessões reais com e sem a Skill

Fixado em 25/12/2026, antes da primeira sessão. As tarefas estão em `evals/v039/live_tasks.json`.

Em v0.24, com e sem a Skill deram o mesmo resultado em seis tarefas fáceis. Estas oito são mais difíceis: relatório longo com condições, resumo curto, fala com erro dentro de citação que atravessa parágrafos, carta de 1911, resultado de estudo para leigo. Duas não são trabalho da Skill.

- **Braços:** Claude Code com a Skill desta branch e sem Skill; modelo `haiku`; uma sessão por braço, projeto vazio, texto sintético; nenhum texto de pessoa.
- **O que se conta:** conferências mecânicas cumpridas por braço (valores, condições, fala intacta); se a Skill foi acionada; se o texto entregue passou pelo `compare`. Sessão que falha fica como `NOT_RUN`, com o motivo, e não é repetida.
- **O que não se conclui:** são 16 sessões. O resultado é descritivo e não sustenta superioridade. Se empatar, digo que empatou.
