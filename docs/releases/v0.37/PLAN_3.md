# Segunda e última tentativa da v0.37 (T5)

Fixada em 25/12/2026, antes do commit da regra nova e antes de abrir as fontes. O [plano](PLAN.md) continua valendo; aqui está só o que muda.

## A primeira conferência reprovou

427 avisos lidos às cegas, com os rótulos registrados antes da contagem (`evals/v037/LABELS.json`).

| Critério | Resultado | Limite | |
|---|---|---|---|
| 1. falsos que somem, artigos | 192 de 192 | 97% | passou |
| 2. falsos que somem, conversa | 100 de 100 | 97% | passou |
| 3. certos que continuam | **6 de 13 (46,2%)** | 60% | **reprovou** |
| 4. mantidos que estão certos | 51 de 60 (85,0%) | 75% | passou |
| 5. nada mais muda | 0 aviso novo, 0 outra mudança | 0 | passou |
| 6. conjuntos já lidos | nenhum tipo de erro e nenhuma linha perdidos | 0 | passou |

A regra calava demais: a lista de verbos era curta, e só data com ano ou "depois" valia como marca.

## O que muda na regra

- **Mais verbos quando há data na frente** ("Em 2006, **atua** em…", "Em 22 de maio, **lança**…"). Sem data, eles continuam de fora, porque costumam descrever.
- **Mais formas de data:** dia e mês, "em novembro", "no mesmo ano", "em seguida".
- **"Começa a", "passa a" e "volta a"** com outro verbo contam como acontecimento.
- **Menos falsos:** não vale a data de um particípio ("fundado em 1988, realiza"), nem ano entre parênteses, nem frase que já descreve antes do verbo. Se a frase anterior já estava no presente, nada mudou de tempo, e o aviso não sai.

A regra foi ajustada no material da primeira conferência. O resultado ali (54 de 58 certos mantidos, 2 falsos de 369) não prova nada.

## Conferência

O mesmo instrumento e o mesmo código congelado (`a397b70`). Páginas que ninguém abriu para este aviso: em cada uma das quatro partes, as 40.000 seguintes às da primeira conferência.

O grupo dos que abrem com marca sobe de 120 para 240, porque 13 certos lidos são poucos para medir o critério 3. O resto da amostra não muda.

## Critérios

Os seis do [plano](PLAN.md#critérios), com os mesmos limites. O critério 6 é medido de novo com a regra nova. Falhou um, a mudança sai e a rodada fecha sem versão. Não há terceira tentativa.
