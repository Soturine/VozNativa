# Plano congelado da v0.34 (T2)

Fixado em 25/12/2026, antes de qualquer correção no repositório e antes de abrir as fontes da conferência. O commit deste plano é o **código congelado**; em `voznativa/` ele é o da `0.33.0rc1`.

## Como o alvo foi escolhido

Procurei primeiro outra correção automática que estrague texto publicado. Não há: em 4,45 milhões de palavras (metade dos livros do Project Gutenberg e uma amostra da Wikipédia), fora a palavra repetida, li 15 casos distintos. Catorze estão certos, e um cai dentro de uma frase em espanhol.

Depois li as sugestões em 1,16 milhão de palavras da Wikipédia. Dois avisos erram quase sempre:

- **"Ter" por "haver".** O `diagnose` diz que "Tem" em começo de frase é o "ter" de "Tem muita gente na fila". Os 77 avisos são falsos, todos: "Tem uma licenciatura em Direito.", "Teve dois filhos.". A frase continua falando de quem já foi citado.
- **"Para mim" antes de infinitivo.** O aviso lembra que a norma pede "para eu fazer". Em nove de cada dez dos 43 casos lidos, porém, a frase já é a da norma: "é difícil **para mim aceitar**", "foi uma honra **para mim conhecer**".

Nenhum dos dois muda o texto. O dano é outro: o aviso ensina errado e gasta a atenção de quem revisa.

## Mudança (T3)

1. **"Ter"** só é apontado quando o que vem depois mostra existência: gente, pessoas, alguém ou ninguém ("Tem muita gente", "Tem alguém aí?"); um nome sem artigo seguido de "que" ("Tem médico que usa", "Teve vez que"); "algo errado", "algo acontecendo"; ou a frase que acaba em "aí", "ali", "aqui", "lá", "rolando". Tempo composto ("Tem ido lá") e qualidade ou sentimento ("Tem medo que") não contam.
2. **"Para mim"** não é apontado quando a palavra de avaliação vem até três palavras antes ("difícil", "fácil", "importante", "honra", "sonho"…), nem diante da preposição "por", que hoje é lida como infinitivo.

Nenhum aviso novo pode aparecer. A regra é a mesma em qualquer registro. Teste vermelho antes; no máximo duas tentativas.

**O teste da v0.10 que exige o aviso em "É difícil para mim aceitar essa proposta" muda:** a mensagem do próprio aviso já dizia que a frase é gramatical.

Custo aceito: existência sem nenhum desses sinais ("Tem sal na mesa.") deixa de ser apontada, porque a frase sozinha não diz se é "há sal" ou "ele tem sal".

No desenvolvimento, com um protótipo ajustado nele: de 1.497 avisos em artigos, 3 ficam; de 118 em falas e entrevistas do Wikiquote, 19, quase todos certos.

## Conferência

Fontes que nenhuma rodada abriu para estes avisos, em `scripts/experiments/v034_ter.py`, no mesmo commit:

- **artigos:** as partes 1, 2 e 3 da Wikipédia de 01/12/2026;
- **discussão:** as páginas do projeto (domínio 4) de todas as partes, onde os editores conversam.

Entram, na ordem de um hash, 150 avisos de "ter" por fonte, no máximo dois por página, e todos os de "para mim".

**Leitura antes da medida:** leio cada aviso e registro, com o hash da lista, os que estão certos: "ter" que quer dizer "haver", e "para mim" no lugar de "para eu". **Na dúvida, o aviso conta como certo**, o que pesa contra a mudança. Só depois rodo o código novo.

## Critérios

Uma vez, código congelado contra o novo:

1. **"Ter", artigos:** 97% ou mais dos avisos falsos somem.
2. **"Ter", discussão:** 90% ou mais dos avisos falsos somem.
3. **"Ter", avisos certos:** 50% ou mais continuam, somando as duas fontes.
4. **"Ter", precisão:** 75% ou mais dos avisos que restam, somando as duas fontes, estão certos.
5. **"Para mim":** 85% ou mais dos avisos falsos somem, e 80% ou mais dos certos continuam. Os números devem ser pequenos; publico as contagens.
6. **Nada novo:** nenhum parágrafo coletado passa a ter mais avisos.
7. **Conjuntos já lidos:** nenhum tipo de erro injetado cai em percepção; R9 sem linha perdida.

O critério 3 é brando de propósito. O aviso é uma preferência de estilo, não um erro, e perder um caso custa menos que um aviso falso em quase todo texto.

As duas regras são separadas: se só o critério 5 falhar, sai "para mim"; se falhar algum de 1 a 4, sai "ter"; 6 ou 7 tiram as duas. Nenhum ajuste depois da conferência.

## Parada

Se passar: qualificação local com o pacote, CI manual, merge, tag, pre-release e página. Se não passar: uma segunda tentativa só com fontes que ninguém abriu; sem elas, merge só do registro.
