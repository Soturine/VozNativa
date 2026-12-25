# Correção do procedimento da v0.37 (T4)

Fixada em 25/12/2026, antes de qualquer rótulo e de qualquer contagem. O [plano](PLAN.md) continua valendo; aqui está só o que muda.

## O que deu errado

A coleta tinha de guardar os parágrafos que o código **congelado** aponta. Foi executada, por engano, com o código **novo**: a lista saiu com 237 parágrafos, todos de avisos que a regra nova mantém. Com ela não se mede o principal, quantos falsos somem.

O engano foi visto ao abrir a lista para ler. Nenhum aviso dela foi rotulado nem contado, e ela foi descartada.

## O que muda

- **O instrumento** recebe o código da coleta como argumento e recusa um código que já tenha a regra nova.
- **As páginas são outras.** A lista descartada mostrou o que a regra mantém naquelas páginas; reusá-las estragaria a leitura às cegas. Artigos: os primeiros 40.000 de três outras partes do dump, a partir das páginas 105.696, 2.880.805 e 5.144.494. Conversa: as 40.000 páginas de discussão seguintes.

## O que não muda

- **A regra:** o código continua o de `954caa3`, sem ajuste nenhum depois de a lista descartada ter sido vista.
- **Os critérios**, os tamanhos da amostra e o que conta como certo.

Esta é a primeira conferência que mede a regra. Se reprovar, vale o plano: a mudança sai, e uma segunda tentativa só com fonte que ninguém abriu.
