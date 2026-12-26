# Plano congelado da v0.39, frente C10: "disse que que há"

Fixado em 25/12/2026, antes de escrever a regra e antes de abrir as fontes da conferência.

## O problema

O [benchmark](BENCHMARK.md) mostrou que o VozNativa não aponta 25 de 120 palavras repetidas de propósito. **As 25 são "que que".** O `diagnose` cala sempre nesse par, por causa da fala legítima ("o que que é isso?").

Desenvolvimento: 226 ocorrências em cerca de 191 mil páginas (artigos, discussões, notícias, livros). Quase todas são deslize ("disse que que há contradições", "documento que que congregava"). As da fala vêm depois de "o", "do", "no", "por", no começo da frase, ou numa pergunta.

A outra falha do benchmark, "nós entende", fica como está: nas mesmas páginas só três ocorrências eram erro, e não há como conferir uma regra com isso.

## A regra

"Que que" passa a ser apontado como palavra repetida, **só como sugestão**, salvo:

- depois de "o", "do", "no", "ao", "pelo", "por";
- no começo da frase ou logo depois de aspas, dois-pontos, travessão ou parêntese;
- em frase que termina em interrogação;
- em texto literário, verso ou registro informal declarado.

## Conferência

Fontes locais nunca abertas para este par: a parte 4 da Wikipédia (60 mil artigos), a segunda metade das páginas de conversa (40 mil páginas) e a Wikiversidade inteira. Junto **todas** as ocorrências de "que que", leio-as embaralhadas, sem saber quais a regra aponta, e registro as que são da fala ou do texto. Na dúvida, conta como certa, isto é, contra a regra. Só depois rodo a regra.

| Critério | Limite |
|---|---|
| 1. dos avisos novos, são deslize | 95% ou mais |
| 2. dos deslizes, são apontados | 80% ou mais |
| 3. outro aviso que muda | nenhum |
| 4. correção automática que muda | nenhuma |

Vale com 50 ocorrências ou mais. Falhou um, a regra sai. Duas tentativas no máximo, a segunda com fontes novas.
