# Segunda conferência da v0.24: plano

Escrito depois da primeira conferência e **antes** da nova correção e de qualquer texto do conjunto novo. O [PLAN.md](PLAN.md) não muda; este plano registra por que há uma segunda conferência e como ela decide.

## O que a primeira conferência mostrou

- Das 6 crases certas que a correção automática do código congelado (`88edaa6`) tirava nos textos novos, o código novo (`9f4c4f7`) manteve as 6.
- **Dano novo:** em "com vistas à super terça-feira", o código novo tira uma crase certa. O congelado não tirava. O plano supunha que não havia adjetivo em -er, e "super" escrito separado é um.
- **O critério 6 falhou pela letra.** Ele dizia que o total percebido não podia cair em nenhum conjunto. Em `crase-speech`, com um caso só, caiu de 1 para 0. O caso, "cumprir a cautelar", é um nome, e não apontar é o certo. O critério contava como perda o que a mudança procura fazer.

O mantenedor decidiu em 24/12/2026: corrigir "super" e conferir de novo, em texto novo. Isso é uma tentativa além das duas do mandato, autorizada por ele.

## Mudança

Em -er e -ir, a palavra depois de "à" pode ser também:
- um prefixo escrito separado ("super", "hiper"), que acompanha um nome feminino;
- um nome estrangeiro que o português usa no feminino ou nos dois gêneros ("newsletter", "designer"), reconhecido por uma lista curta e por terminações que nenhum verbo português tem (-ker, -wer, -nner, -gger, -gner, -sher).

Nesses casos não há sinal. A lista de adjetivos em -ar ganha os que faltavam nos textos já lidos. "À ser usada" e os outros verbos continuam sendo erro.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento | os 27 do [PLAN.md](PLAN.md), mais `news-eleventh`, `science-2025`, `crase-news` e `crase-speech`, já lidos |
| Segunda conferência (nunca lidos) | `news-twelfth` e `science-2025b` |
| Segunda conferência dirigida (nunca lida) | `crase-science`: o primeiro parágrafo com "à" antes de palavra em -ar, -er ou -ir de cada artigo que o tem, escolhido pela forma |

A regra está em `scripts/v024_build_second_conference.py`, no mesmo commit deste plano.

## Critérios: uma vez, `88edaa6` contra o código novo

1. **Erros injetados** (semente 18): nenhum tipo cai em nenhum conjunto.
2. **Sinais em texto publicado:** o novo não perde deslize real que o congelado pega, e os falsos alarmes não aumentam no total.
3. **Gênero e planner:** sem mudança fora da crase.
4. **R9:** nenhuma linha perdida.
5. **Crase publicada:** as crases certas tiradas pela correção automática são menos que no congelado, somados os conjuntos. Se o congelado não tirar nenhuma, o novo também não pode tirar. **Nenhum dano novo:** o novo não tira nenhuma crase certa que o congelado mantém.
6. **Crase injetada:** leio cada caso que deixa de ser percebido. Falha se em algum deles a palavra for verbo no contexto. Nome e adjetivo não contam como perda.

**Se algum critério falhar, a correção não entra na candidata**, sem terceira conferência nesta rodada, e a rodada fecha só com a medição. Nenhum ajuste depois da conferência.
