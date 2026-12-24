# Auditoria da v0.24

O mantenedor abriu a rodada em 23/12/2026 ("pode abrir a v0.24 começando pela crase") e a ampliou em 24/12/2026 para fidelidade, privacidade, atlas, condensação, matriz e pacote humano. Cada parte teve critério escrito antes da medida: [PLAN.md](PLAN.md) e [PLAN_2.md](PLAN_2.md) para a crase, [PLAN_3.md](PLAN_3.md) para o resto. A evidência bruta fica fora do repositório, em `../v012-integral-evidence/v024-*`, com selo de hashes.

## Resumo

| Área | Antes | Depois |
|---|---|---|
| crase certa que a correção automática tira, segunda conferência (240 textos e 11 parágrafos novos) | 6 | 1, numa citação em francês |
| primeira frase do texto apagada: aviso que nomeia o corte (117 cortes, notícias novas) | 1 | 117 |
| "0x1F" trocado, apagado ou acrescentado | passa sem aviso | apontado |
| alertas graves falsos ao corrigir "à" antes de verbo (516 frases reais) | 373 | 21 |
| segredos inventados da sonda que ficavam numa mensagem gravada | 29 de 37 | 0 |
| vocabulário regional datado antes de 1994 | 1 obra, 109 registros | 4 obras, 206 registros |

## Crase (T3 a T6)

**Causa.** O diagnóstico tomava toda palavra em -ar, -er e -ir depois de "à" por infinitivo, e a exceção da v0.22 tomava por adjetivo toda palavra seguida de feminino. Resultado: "relacionadas à escolar" perdia a crase, e "à tomar vacina" passava sem aviso.

**Primeira conferência** (`88edaa6` contra `9f4c4f7`, 252 textos): crases certas tiradas, 6 → 1; falsos alarmes, 11 → 6; deslizes reais apontados, 7 → 8; crases injetadas percebidas, 224 → 234 de 240; R9 1.264 de 1.264. O critério 6 falhou pela letra (um nome, "cumprir a cautelar", contado como verbo perdido), e "à super terça-feira" foi dano novo. A mensagem do commit `9f4c4f7` fala em 3.513 casos injetados; o número certo é 3.512.

**Segunda conferência** (`88edaa6` contra `a26ea4a`), autorizada pelo mantenedor, com critérios escritos antes da correção:

| Conjunto novo | Textos | Crases certas tiradas, antes → depois | Crase injetada percebida, antes → depois | R9 |
|---|---|---|---|---|
| `news-twelfth` | 120 | 0 → 0 | 56 → 62 de 62 | 564 de 564 |
| `science-2025b` | 120 | 0 → 0 | 129 → 140 de 143 | 648 de 648 |
| `crase-science` (só parágrafos com a forma) | 11 | **6 → 1** | 1 → 1 de 1 | 33 de 33 |

| Critério | Resultado |
|---|---|
| 1. erros injetados | nenhum tipo caiu |
| 2. sinais em texto publicado | os 10 deslizes reais continuam apontados; alarmes falsos, 11 → 6 |
| 3. gênero e planner | sem mudança fora da crase |
| 4. R9 | 1.245 de 1.245 |
| 5. crase publicada | 6 → 1 tirada, nenhum dano novo |
| 6. crase injetada | nenhum caso deixou de ser percebido |

**Os seis passaram, e a correção entra na candidata.** As cinco crases salvas são "à auxiliar", "à líder", "à nuclear" (família), "à inter-relação" e "à super-representação". Os quatro erros reais do conjunto dirigido continuam apontados: "à assegurar", "à saber", "à rememorar" e "cortadoras à laser".

**O que sobra.** Numa citação em francês, "J'ai tendance à regarder", a correção automática troca "à" por "a". O código antigo fazia o mesmo. Não houve ajuste depois da conferência; o caso fica registrado.

**Tamanho.** O conjunto dirigido parou em 11 parágrafos dos 40 previstos, no limite de 2.400 artigos lidos. Ele mostra se a regra funciona e não diz com que frequência o caso ocorre.

## Fidelidade

### F1: trecho apagado nas pontas (`efa5889`)

De 2.008 cortes em textos já lidos, 30 passavam sem nenhum aviso, 29 deles no começo ou no fim do texto. O alinhamento exigia um vizinho dos dois lados. Em `news-twelfth`, texto que a F1 nunca tinha medido:

| Corte | Casos | Nomeados antes | Nomeados depois | Silêncios antes → depois |
|---|---|---|---|---|
| primeira frase | 117 | 1 | 117 | 0 → 0 |
| última frase | 119 | 113 | 119 | 1 → 0 |
| meio, 1 a 8 frases | 455 | 452 | 455 | 0 → 0 |
| controle: duas frases unidas, nada perdido | 26 | 1 | 1 | igual |

Em ciência nova (`science-2025b` e `crase-science`), a primeira frase já era nomeada em 123 de 123. A última foi de 116 para 121 de 121, e o meio, de 573 para 580 de 580. O controle (49 uniões) não mudou.

O controle mostra que o aviso não cresce onde nada sumiu. R9 idêntico em 1.969 casos de cinco conjuntos e, com o código final, nos 1.245 da segunda conferência.

### F2: hexadecimal (`c9f46bb`)

"0x1F" mistura algarismo e letra e não era lido como dado. Agora troca, sumiço e acréscimo são apontados. Nenhum texto lido tem um hexadecimal desses, então a prova é só sintética.

### F9: "começa a partir de" e "começou à falar" (`665226c`)

Achado numa sessão ao vivo. O agente corrigiu certo "começa à partir de 12/04", e o `compare` acusou duas mudanças graves. "Começa a partir de" era lido como "começar a partir", o que também escondia a perda do limite: trocar por "começa em" aparecia como mudança de aspecto. E "começou à falar" não era lido como "começou a falar".

Em 516 frases publicadas com "a" antes de infinitivo, pus a crase errada e comparei com a frase certa. Alertas graves falsos: 373 antes, 21 depois. Quase todos os que restam (18) são mudança dentro de citação, que é regra do produto; os outros 3 são palavras que também são adjetivo, como "à circular". Sinais, gênero e planner idênticos em 31 conjuntos; R9 idêntico em 2.849 casos.

## F3: privacidade da redação (`c9f46bb`)

Sonda com segredos inventados e montados em execução. Antes, vazavam numa mensagem de erro gravada: JWT, `GITHUB_TOKEN=…`, senha em URL, cabeçalho `Basic`, cookie, bloco de chave privada, "senha: …" e tokens de GitLab, npm, PyPI, Hugging Face, Stripe e Google. Eram 29 de 37 formas. Na linha de comando, vazavam 16 de 22. A frase do usuário só era removida quando repetida letra por letra: mudar caixa, espaço ou aspas bastava para ela ficar. O nome da pessoa ficava quando o caminho era a própria pasta dela.

Depois, nenhuma mensagem da sonda vaza. Na linha de comando resta uma forma, `-p <valor>`, deixada de propósito: em `claude -p` ela não é senha, e mascarar esconderia o comando gravado. Controle: nenhuma máscara em 11,5 milhões de caracteres de texto publicado.

**Limites.** A redação reconhece formatos e nomes, não segredos em geral: uma senha solta no meio de uma frase passa. Quatro palavras seguidas iguais às do texto do usuário já são removidas, então uma mensagem de erro pode perder um trecho comum.

## Atlas (F4 e F5, `f72bfa6`)

**F4.** "Histórico" queria dizer "mais de cem anos antes de hoje". Um registro de 1928 seria lido como uso atual até 2029, e um pedido de "século XX" não leria nada de 1901 a 1925. O limite agora é fixo, 1950, e um registro antigo é lido quando o período pedido também é antigo ou o cobre. O ano é uma convenção. O teste usa relógio controlado em 2026, 2030 e 2100, com as fronteiras de 1949 e 1950.

**F5.**

| Obra | Registros | Lugar | Digitalizações | Base legal |
|---|---|---|---|---|
| Costa Rubim, 1853 | 20 | BA, MG, PE, PI, RJ, RS | 2, com verbetes concordantes | autor morto em 1870 ou 1871 (as fontes divergem) |
| Romaguera Corrêa, 1898 | 34 | RS | 2, com verbetes concordantes | autor morto em 1910 |
| Callage, 1928 | 43 | RS | 1 | autor morto em 1931 |

- São presença anotada por um lexicógrafo: sem frequência, sem exclusividade, e nunca viram opção de troca.
- Callage diz no prefácio que Romaguera foi seu guia. Os dois registros **não são independentes**.
- Dois terços do ganho são do Rio Grande do Sul. O atlas histórico ficou mais fundo num estado, não mais largo.
- Amadeu Amaral, *O dialecto caipira* (1920): sem cópia acessível. O PDF indicado pela busca não existe mais (404). O interior de São Paulo continua sem vocabulário próprio.
- Continua sem fonte: de 1929 a 1993, conversa e comunidades digitais.

## F6: condensação

Fica `NOT_ADOPTED`, sem campanha nova. Foram duas tentativas medidas: na v0.11 o bloco piorou o engine (de 1 para 5,5 erros críticos em 10), e na v0.13 deu 13 contra 12 em 24, com 8 fatos necessários omitidos contra nenhum. O motivo completo está no [PLAN_3.md](PLAN_3.md#b4-condensação).

## F7: tarefas ao vivo

Claude Code, modelo `haiku`, pedidos sintéticos congelados antes. Leitura descritiva.

| Série | Sessões | Entrega certa | Skill acionada em pedido de texto | Acionada em pedido alheio |
|---|---|---|---|---|
| 1, com a Skill | 6 | 6 | **2 de 4** | 0 de 2 |
| 1, sem a Skill | 6 | 6 | — | — |
| 2, descrição com época e região | 4 | 4 | 2 de 2 | **1 de 2** |

- **Com e sem a Skill, o resultado foi o mesmo** nas seis tarefas. Elas são fáceis para o modelo e não mostram ganho.
- O critério de acionamento falhou na série 1. A descrição ampliada resolveu os dois casos, mas acionou a Skill numa pergunta de história. Pela regra congelada, ela foi desfeita.
- O valor da série foi outro: ela revelou o defeito da F9.

## F8: matriz e pacote humano

- [PROMISE_MATRIX.md](PROMISE_MATRIX.md): uma linha por ID original, com teste que acusa ID perdido, repetido ou sem estado.
- [HUMAN_REVIEW.md](HUMAN_REVIEW.md): a revisão cega e o pedido de holdout em páginas de navegador, prontas para envio. Nenhuma pessoa respondeu ainda.

## Trade-offs da v0.23 revistos

| Item | Decisão |
|---|---|
| "Deus as pessoa ama" deixa de ser apontado | mantido: as 5 vezes em que "Deus/Senhor os/as" aparece nos textos lidos são o pronome certo |
| nome científico no começo da frase | mantido: é informação, sem correção automática |
| placar, medida e "4x4" | sondados sem defeito |
| `s10-0023`, frase apagada sem aviso | corrigido pela F1: o R9 de `science-2015` vai de 649 para 650 de 650 |

## Padrões registrados, sem correção

| Padrão | Casos |
|---|---|
| "Os media" (latim) e "das hard sciences", "das soft sciences" lidos como erro de plural; só sugestão | 4, em `science-2025` |
| "os define", clítico antes de verbo em -e | 1 |
| a Skill pode não ser acionada em pedido só de época ou região | 2 de 4 na série 1 |
| francês citado, "tendance à regarder": a correção automática tira o acento | 1, em `crase-science` |
| plural falso em palavra estrangeira ("os izibongo"), sigla ("DOs observada") e pronome antes de verbo ("Estas abrangem"); só sugestão | 2, 1 e 1 |
| "voltou à circular": alerta de aspecto ao corrigir, porque a palavra também é adjetivo | 3 |

## O que esta rodada não prova

Nenhum conjunto daqui é o holdout independente: o projeto escreveu as regras de todos. Não houve revisão humana. A 1.0 continua dependendo de H1 e H2.
