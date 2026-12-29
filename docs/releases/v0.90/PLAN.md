# Plano da v0.90: quem escreve como fala

Aberta em 29/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de abrir os textos da conferência.

## O problema

Contei descuidos na parte do fórum que uso para desenvolver, depois da v0.89. Estes ainda passavam quase sempre:

| Descuido | Casos | Passavam |
|---|---|---|
| "referente **a** linha", "acesso **a** página", "devido **a** quantidade" | 199 | 192 |
| "o código **em baixo**" | 158 | 148 |
| "um projeto **aonde** uso" | 259 | 214 |
| "o exemplo **a cima**", "o código **a baixo**" | 171 | 94 |
| "**as vezes** demora" | 238 | 87 |
| "cheguei **a** conclusão" | 40 | 40 |
| "**haviam** erros", "se **houverem** mudanças" | 46 | 21 |
| "ao **invez**" | 13 | 13 |

## O que muda

Cada um recebe sugestão, com os tipos que o programa já tem. Também "dentro da pasta **existe** outras pastas" e "não sei se isso **e** possível".

O programa se cala onde a frase pode estar certa: "quando eu acesso a página" (verbo), "aonde ele vai", "os alunos haviam chegado", "em baixo nível", "todas as vezes que ele caiu".

**Em Portugal, "em baixo" se escreve separado.** Se o texto tem "ficheiro", "utilizador", "facto" ou outra marca de lá, o programa não avisa. Isso vale também para a regra antiga, que avisava.

## Conferência

`scripts/experiments/v090_spoken.py`, em dois textos que ninguém abriu:

- **Fórum**: a parte `kept`, a última das quatro, 157 mil parágrafos.
- **Artigos da Wikipédia**: um parágrafo em cada quatro de outro arquivo de 01/12/2026, escolhido por número, sem as páginas usadas antes.

Leio até **40** achados novos de cada tipo e texto, um por página ou conversa.

### Critérios

1. Cada tipo, somando os dois textos: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com texto novo. Caso duvidoso conta como errado, e "em baixo" em texto de Portugal também.
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos.
3. Achado da v0.89 que some: só "em baixo" em texto de Portugal.
4. Forma oferecida que o `compare` reprova: **zero**.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.89.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

## O que isso não prova

- Eu leio sozinho, sabendo qual regra apontou.
- "Aonde" no lugar de "onde" é comum na fala, e nem todo gramático condena. O aviso segue a norma dos manuais.
- As marcas de Portugal são uma lista curta: um texto de lá sem nenhuma delas ainda recebe o aviso.

## Resultado da primeira conferência: "em baixo" reprovou, os outros passaram

| Tipo | Errados | |
|---|---|---|
| "referente a linha", "devido a falta" | 2 de 66 | 3% |
| "aonde" | 1 de 68 | 1% |
| "a cima", "a baixo" | 0 de 40 | 0% |
| "as vezes", "a procura de" | 0 de 36 | 0% |
| "ao invez" | 0 de 25 | 0% |
| "haviam erros" | 0 de 17 | 0% |
| "existe outras" | 0 de 10 | 0% |
| "isso e possível" | 0 de 1 | medida pequena |
| **"em baixo"** | **pelo menos 9 de 53** | **17%** |

**Causa.** Os nove textos são de Portugal, sem nenhuma marca da minha lista: "a fazer este percurso", "gostava de fazer", "aceder à máquina".

**O que mudei.** A regra nova de "em baixo" só avisa quando o texto mostra que é do Brasil, com "você", "usuário", "arquivo", "tela" ou "está usando". Os três outros erros também foram consertados: "aonde quer que eu **vá**", "a questão a que se refere **a** nota" e "devido **a** variável ser nula".

## Segunda conferência

Só para "em baixo", com os mesmos limites, na parte `conf` do fórum. Ela foi aberta na v0.88 para outros tipos, mas ninguém procurou "em baixo" nela.
