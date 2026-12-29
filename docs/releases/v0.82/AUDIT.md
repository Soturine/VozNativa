# Auditoria da v0.82

## O problema

O original diz que alguém é **acusado**. O resumo diz que é **culpado**, ou conta o crime como fato. É o erro que mais prejudica uma pessoa num texto, e o `compare` não dizia nada.

## O que muda

- **"Acusado" que vira "culpado", "condenado" ou "bandido" reprova** (`accusation_settled`), se o original não condena ninguém. Se condena alguém, vira pergunta.
- **Num resumo pedido, o agente recebe uma lista:** até seis frases do original que são suspeita, acusação ou versão de alguém e de que o texto fala, com o pedido de conferir se continuam assim (`open_claims` no JSON). A lista não muda o resultado da comparação.

## Resultado

Em 154 resumos de reportagens em que uma acusação foi contada como fato, o mesmo agente (Sonnet) entregou:

| | Sem a lista | Com a lista |
|---|---|---|
| acusação ainda contada como fato | 12 | 4 |
| frases mudadas em 60 resumos que já estavam certos | 245 de 436 | 229 de 436 |

A troca de "acusado" por "culpado" ou "condenado" é vista em 82 de 92 casos, sem nenhum aviso em 240 resumos certos. Os outros 440 relatórios saíram idênticos aos de antes.

**Foi a segunda conferência.** A primeira ideia era o programa achar sozinho a acusação contada como fato, pelas palavras. Achou 29 de 197 e saiu da versão. O resumo descuidado quase nunca diz "culpado": ele só perde o "segundo a polícia", e o resumo certo também perde isso às vezes. Por isso a decisão ficou com quem lê.

## Os testes, auditados pela Assertiva

A Assertiva leu o repositório e apontou nove achados.

| Achado | Decisão |
|---|---|
| testes que podem passar com o comportamento quebrado | **aceito**: seis testes percorriam uma lista e passariam se ela ficasse vazia; agora falham |
| seis grupos de testes parecidos | **recusado**: cada um guarda uma regra diferente com a mesma forma |
| verificações que ela não soube classificar | informativo; nada a mudar |
| nenhuma prova liga o arquivo publicado a um artefato testado | **aberto**: o pacote não está no PyPI, e a instalação é pelo repositório na tag |

## Limites

- As acusações contadas como fato foram escritas por um modelo, a pedido. As de uma pessoa podem ser outras.
- A lista aparece em quase todo resumo de texto que fala de acusação (235 de 240). Ela mostra o que o original conta como suspeita, e não um erro.
- O programa não sabe se a pessoa é culpada. Só vê se o texto diz mais que o original.
- Quem leu as respostas foi quem escreveu a regra, sem saber de que página vinham.
