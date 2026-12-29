# Plano da v0.92: a concordância que se perde depois do nome

Aberta em 29/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de abrir os textos da conferência.

## O problema

O `diagnose` vê "os menino", mas não via descuidos parecidos e muito comuns em texto de aluno e em mensagem:

| Exemplo | O que faltava |
|---|---|
| "as casas bonita", "uns livros velho" | o plural do adjetivo |
| "as crianças ficaram feliz", "os pratos estavam sujo" | o plural depois do verbo |
| "a reunião foi adiado", "ela ficou cansado", "eles foram declaradas" | o gênero do particípio |
| "os professor", "as mulher", "os lugar" | nomes em -r e -z, que a regra antiga evitava por causa de "os ver" e "as fez" |
| "as duas chave" | o nome depois do número |
| "isso e importante", "a resposta e simples" | o verbo sem acento |
| "Eu ja usei" | o acento que falta depois da primeira palavra da frase |

As regras estão em `voznativa/agreement.py`. Todas são sugestão. Quando o adjetivo pode ser de outro nome ("a vida das pessoas mais fácil"), o programa cala.

Também entram consertos de avisos certos que a v0.91 perdeu: "uma pasta especifica que", "buttons de 1 à 250", "todas forma".

## O que os textos conhecidos mostram

`scripts/experiments/v092_agreement.py` põe um descuido em cada frase certa da Wikipédia, escolhendo a palavra pela forma e não pelas listas do programa. Na metade de desenvolvimento a v0.91 aponta 595 de 2.000, e a v0.92 aponta 1.580. O tipo mais difícil é o adjetivo (97 de 400), porque muitas vezes ele pode ser de outro nome.

Nos 5.711 textos publicados já conhecidos, as regras novas falam 31 vezes. Na parte `dev` do fórum falam 144 vezes, quase sempre com razão. **Isso não é medida**: as regras foram corrigidas olhando para esses textos.

## Conferência

1. **Alcance**: a outra metade dos parágrafos da Wikipédia, com descuidos plantados do mesmo jeito.
2. **Acerto**: as partes `conf`, `second` e `kept` do fórum. Leio 150 achados sorteados das regras novas. Nenhuma dessas partes foi aberta procurando concordância.
3. **Regressão**: a v0.91 e a v0.92 nas últimas 30 mil linhas de cada parte do fórum.

### Critérios

| | Limite |
|---|---|
| 1. plantados apontados, na soma | pelo menos **65%**, e pelo menos o dobro da v0.91 |
| 2. achados certos, dos 150 | pelo menos **95%** |
| 3. forma oferecida errada em achado certo | no máximo 3 de 150 |
| 4. avisos da v0.91 que somem | leio todos; no máximo 10% podiam ter ficado (com menos de dez, no máximo um) |
| 5. tempo do `diagnose` | no máximo 5% a mais que na v0.91 |
| 6. suíte inteira; nada corrigido sozinho | passa |

É **certo** o achado em que há mesmo descuido naquele ponto. Caso duvidoso conta como erro. Se o critério 2 reprovar, a regra que mais errou sai ou muda, e há uma segunda leitura com outros 150 achados.

## O que isso não prova

Descuido plantado é mais regular que descuido de gente. O fórum é de programação, e quem lê os achados é quem escreveu as regras.
