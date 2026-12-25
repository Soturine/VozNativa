# Plano congelado da v0.36 (T2)

Fixado em 25/12/2026, antes de qualquer correção no repositório e antes de abrir as fontes da conferência. O commit deste plano é o **código congelado**; em `voznativa/` ele é o da `0.35.0rc1`.

## O problema

O `diagnose` avisa que "para mim" antes de infinitivo pede "para eu": "mandou o contrato **para mim assinar**". O aviso só sugere, mas quase sempre erra. Dos 192 lidos na [v0.34](../v0.34/AUDIT.md), 162 eram falsos, e a regra daquela rodada só calou 89.

Os 162 falsos são de três tipos, e a regra da v0.34 só conhecia parte do terceiro:

- **não é infinitivo:** "envie para mim **por** e-mail", "para mim **qualquer** um serve";
- **opinião em começo de oração:** "**Para mim** apagar isso é um absurdo";
- **avaliação antes:** "é difícil **para mim** aceitar", "foi um milagre **para mim** vencer".

## Mudança (T3)

O aviso deixa de aparecer nesses três casos:

1. a palavra seguinte tem de ser um verbo: "por", "qualquer", "quer", nomes em -or e os adjetivos em -ar que a regra da crase já conhece não contam;
2. "para mim" no começo da frase, ou logo depois de pontuação ou de conjunção ("e", "mas", "que", "porque"…), não é apontado;
3. com uma avaliação na mesma oração ("difícil", "honra", "sentido"…), ou com "ser", "ficar", "tornar", "parecer" até quatro palavras antes, não é apontado. "Grande **demais** para mim julgar" continua apontado.

Nenhum aviso novo pode aparecer. O teste da v0.10 que exige o aviso em "É difícil para mim aceitar essa proposta" muda: a própria mensagem dizia que a frase é gramatical.

**Custo previsto:** o deslize em começo de oração ("Colega, **para mim dizer** algo…") deixa de ser apontado, porque a forma é a mesma da opinião.

No desenvolvimento, que são os 192 casos da v0.34, com um protótipo ajustado neles: somem 160 de 162 falsos, continuam 19 de 30 certos, e 19 dos 21 que restam estão certos.

## Um limite diferente do da v0.34

Lá, 80% dos avisos certos tinham de continuar. Aqui o mínimo é 50%. O motivo: onze dos trinta certos estão em começo de oração ou têm a forma da avaliação, e nada na frase os separa dos falsos. O número foi fixado agora, antes de abrir as fontes, e não depois de ver um resultado. É a mesma troca que o mantenedor aceitou para o aviso de "Tem" na [v0.35](../v0.35/AUDIT.md): menos avisos, e mais certos.

## Conferência

Instrumento: `scripts/experiments/v036_para_mim.py`, no mesmo commit. Fontes que ninguém abriu para este aviso:

- **artigos:** Wikipédia de 01/12/2026, páginas 2.880.805 a 5.024.908;
- **conversa:** as páginas de discussão da Wikipédia (de artigos, de usuários e do projeto), páginas 220 a 4.946.062. É texto público de pessoas: fica fora do repositório, e nada dele é citado com autoria.

A lista junta, por fonte, até 100 avisos de artigos e 200 de conversa sorteados do código congelado, e até 60 dos que o novo mantém, no máximo dois por página. Ela sai misturada e sem dizer de que grupo é cada um. Leio tudo e registro os rótulos antes de contar qualquer resultado. **Na dúvida, o aviso conta como certo.**

## Critérios

Uma vez, código congelado contra o novo:

1. artigos: 95% ou mais dos falsos sorteados somem;
2. conversa: 90% ou mais dos falsos sorteados somem;
3. 50% ou mais dos certos sorteados continuam, somando as fontes;
4. 75% ou mais dos mantidos que foram lidos estão certos, somando as fontes. Com menos de 20 para ler, conta como reprovado;
5. nenhum aviso novo, e nada mais muda no diagnóstico, com registro sem declarar e com registro formal;
6. conjuntos já lidos: nenhum tipo de erro injetado deixa de ser apontado; R9 sem linha perdida.

Falhou um, a mudança sai. Uma segunda tentativa só com fonte que ninguém abriu. Nenhum ajuste depois da conferência.

## Parada

Se passar: qualificação local com o pacote, CI manual, merge, tag e pre-release; a página se publica sozinha. Se não passar: merge só do registro.
