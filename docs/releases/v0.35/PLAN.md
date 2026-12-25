# Plano congelado da v0.35 (T2)

Fixado em 25/12/2026, antes de qualquer correção no repositório e antes de abrir as fontes da conferência. O commit deste plano é o **código congelado**; em `voznativa/` ele é o da `0.33.0rc1`.

## Duas decisões do mantenedor

As rodadas anteriores tentaram distinguir, pela forma da frase, o que é deslize do que é do texto, e falharam. Sobraram duas escolhas de produto, descritas nas auditorias da [v0.31](../v0.31/AUDIT.md#decisão-que-cabe-ao-mantenedor) e da [v0.34](../v0.34/AUDIT.md#decisão-que-cabe-ao-mantenedor). Em 25/12/2026 recomendei as duas e perguntei se podia abrir a rodada com elas; a resposta foi "continue e pode abrir a v0.34 depois". Como a v0.34 já estava encerrada, li isso como o sim para esta rodada, e disse isso a ele antes de começar.

1. **Palavra repetida:** passa a ser sempre sugestão. Hoje o PROOFREAD apaga uma das duas sozinho, e em página publicada um terço dessas correções estraga texto certo ("a densidade dupla **da da** Rússia").
2. **"Tem" por "há":** o aviso só aparece com sinal claro ("Tem gente que…", "Tem alguém aí?").

São trocas, não melhoras de regra. O custo é conhecido e aceito: "o o cliente" espera uma pessoa, e na v0.34 o aviso de "ter" manteve 16 dos 79 casos certos.

## Mudança (T3)

1. `diagnose`: a palavra repetida que era `formal_error` com `auto_fix` passa a `possible_contextual_error` com `suggest`. Tudo o que já era poupado continua poupado, e o que já era sugerido continua igual.
2. PROOFREAD: quando deixa uma repetição sem corrigir, o resultado diz isso, para que ela não passe em silêncio.
3. `diagnose`: o aviso de "ter" usa a condição do commit `a1cbb06`, sem ajuste. A parte de "para mim" daquele commit **não** entra: foi reprovada.
4. README, Skill, exemplos e página deixam de dizer que a palavra repetida é corrigida sozinha.

## Conferência

Instrumento: `scripts/experiments/v035_suggest_only.py`, no mesmo commit. Fontes que nenhuma rodada abriu para estas duas regras:

- **artigos:** Wikipédia de 01/12/2026, páginas 2.880.805 a 4.380.804 e 5.024.909 a 8.032.091. As últimas foram abertas na v0.33, só para "fazer" e "haver";
- **conversa:** páginas de projeto (domínio 4) do Wikinotícias, Wikilivros, Wikiquote, Wikisource, Wikiversidade e Wikivoyage.

O diagnóstico inteiro dos dois códigos é gravado para todo parágrafo com um dos dois padrões, com registro sem declarar e com registro formal.

**Leitura do aviso de "ter".** A lista junta, por fonte, 150 avisos sorteados do código congelado e até 60 dos que o novo mantém, no máximo dois por página. Ela sai misturada e sem dizer de que grupo é cada um. Os rótulos são registrados antes de qualquer resultado ser contado. **Na dúvida, o aviso conta como certo**, como na v0.34.

## Critérios

**Palavra repetida**, nos dois registros:

1. nenhuma é corrigida sozinha, nem no diagnóstico nem pelo PROOFREAD;
2. toda repetição que o código congelado apontava continua apontada, e nenhuma nova aparece.

**"Ter"**:

3. artigos: 97% ou mais dos avisos falsos sorteados somem;
4. conversa: 90% ou mais dos avisos falsos sorteados somem;
5. 75% ou mais dos avisos mantidos que foram lidos, somando as fontes, estão certos. Com menos de 20 para ler, o critério não se mede e conta como reprovado;
6. nenhum aviso novo.

Quantos avisos certos se perdem é publicado, sem limite: é o custo que o mantenedor aceitou.

**As duas:**

7. nada mais muda no diagnóstico nem nas correções de nenhum parágrafo;
8. conjuntos já lidos: nenhum tipo de erro injetado deixa de ser apontado; R9 sem linha perdida.

As duas mudanças são separadas: se falhar 1 ou 2, sai a primeira; se falhar algum de 3 a 6, sai a segunda; 7 ou 8 tiram a que os causou. Nenhum ajuste depois da conferência.

## Parada

Se passar: qualificação local com o pacote, CI manual, merge, tag, pre-release e página. Se só uma passar, a versão sai com ela.
