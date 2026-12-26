# Auditoria da v0.41

Uma coisa só: a Skill passa a consultar a grafia da época **antes** de corrigir um texto antigo. Reprovou na primeira conferência, por um critério, e passou na segunda.

## O que muda para quem usa

| Situação | Antes | Agora |
|---|---|---|
| "revise este texto antigo" | às vezes a grafia era modernizada sem ninguém pedir | os enganos são consertados e a grafia da época fica |
| "architeccto" | o agente dizia de memória que era grafia da época | o comando lista a palavra como desconhecida |
| `atlas orthography` num texto que ele não reconhece como antigo | respondia sem a busca, e sem dizer isso | diz que não procurou e pede o ano |
| palavra que as contagens não têm ("cultivae", "diffunddir") | silêncio | lista à parte, com o aviso de que quase todas estão certas |

As suspeitas de engano são as mesmas da v0.40, palavra por palavra.

## Resultado

Sessões reais (`haiku`) com trechos de livros antigos, dois enganos plantados em cada um. Plano e critérios foram para o repositório antes do sorteio ([PLAN](PLAN.md)).

| | 1ª conferência: antiga | 1ª: nova | 2ª conferência: antiga | 2ª: nova |
|---|---|---|---|---|
| consultou antes de escrever | 2 de 20 | 20 de 20 | 2 de 20 | 20 de 20 |
| enganos consertados | 30 de 40 | 34 de 40 | 31 de 40 | 32 de 40 |
| outros trechos mexidos | 2 | **4** | 8 | 4 |
| rodou o `compare` | 18 | 19 | 18 | 20 |

Em seis controles (cinco textos de hoje e um pedido de atualizar a grafia), as duas versões acertaram tudo, e a nova só consultou no texto antigo.

**O que isso mostra, e o que não mostra.** A Skill agora consulta sempre, e na segunda conferência não mexeu em nenhuma grafia da época; a antiga mexeu em quatro. **O conserto de enganos quase não mudou:** 66 contra 61 de 80, somando as duas, diferença que pode ser acaso.

## Por que a primeira reprovou

"Cultivae" e "allumiae" viraram "cultivai" e "allumiai". O comando não tinha as palavras e não dizia nada; o agente leu o silêncio como engano. A terceira lista responde a isso.

## Coletor de sessões

O hash da Skill incluía o `__pycache__` criado pela própria sessão, e a mesma Skill parecia outra a cada vez. Isso vale para os registros até a v0.40: neles, `skill_sha256` não serve para comparar versões. As sessões continuam válidas, porque a versão usada está no registro da campanha.

## Limites

- Engano que forma outra palavra ("miga" por "meiga", "cera" por "certa") não aparece em lista nenhuma ou aparece com a palavra errada ao lado.
- Mesmo com o engano apontado, o agente às vezes erra: deixou "ollhos" num trecho e escreveu "jaenellas" em outro. E tomou por grafia da época uma palavra da lista de desconhecidas ("suppondaes").
- Um modelo só, enganos plantados por programa, e quem escreveu a instrução escreveu os pedidos. Não houve revisão humana.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.
