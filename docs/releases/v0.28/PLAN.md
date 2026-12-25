# Plano congelado da v0.28 (T2)

Fixado antes de qualquer correção e antes de qualquer leitura do décimo quinto conjunto. O commit deste plano é o **código congelado**.

## O problema

Uma citação que abre num parágrafo e fecha em outro não é protegida: o PROOFREAD a corrige e o `compare` quase nunca aponta uma mudança nela. A [v0.27](../v0.27/AUDIT.md) tentou uma regra, e a conferência a reprovou: em 1 de 3 aspas esquecidas ela juntou narração e fala.

## O que foi visto

Li as 111 passagens desse tipo que os textos já lidos têm. Em 100 é uma citação; em 11 alguém esqueceu de fechar as aspas, e a abertura casa com o fim da fala seguinte.

| Como os parágrafos seguintes começam | Citação | Aspa esquecida |
|---|---|---|
| nenhum reabre as aspas | 59 | 1 |
| todos reabrem | 35 | 2 |
| uns sim, outros não | 6 | 8 |

As duas esquecidas da segunda linha têm um verbo de fala antes do último parágrafo ("afirmou Macron", "mencionou a nota"); entre as 94 citações das duas primeiras linhas, só uma tem ("me contou"). A regra antiga procurava esse verbo só depois de pontuação. A esquecida da primeira linha tem uma segunda fala aberta com dois apóstrofos (`‘‘`).

## Mudança (T3)

Uma aspa que sobra aberta casa com o fechamento num parágrafo seguinte quando:

1. **todos** os parágrafos seguintes reabrem com o mesmo sinal, ou **nenhum** reabre (como na v0.27);
2. antes do último parágrafo não há verbo de fala no passado, com ou sem pontuação antes, e no último, até o fechamento, não há atribuição ("..., disse o chefe");
3. nenhum outro sinal abre no meio, e isso inclui os dois apóstrofos.

Unir os parágrafos, com ou sem o sinal que reabre, não conta como mudança da citação. Consequência aceita: algumas citações legítimas continuam sem proteção, como hoje. Entre deixar de proteger uma fala e tomar narração por fala, a regra escolhe o primeiro erro.

Teste vermelho antes; no máximo duas tentativas.

## Conjuntos

| Papel | Corpora |
|---|---|
| Desenvolvimento (já lidos) | os 48 até a v0.27 |
| Conferência dirigida (nunca lida) | `cross-news`: todas as notícias da Wikinotícias com essa forma ainda não usadas (até 121); `cross-source`: 100 passagens do Wikisource |
| Conferência por sorteio (nunca lida) | `news-seventeenth`: 120 notícias; `source-random`: o começo de 120 obras do Wikisource |

A regra está em `scripts/v028_build_conference_corpora.py`, no mesmo commit. As páginas vêm dos arquivos completos que a Wikimedia publica, lidos por um script que só mostra contagens. Nada disso é o holdout independente da 1.0.

**Leitura antes da medida.** O instrumento (`scripts/experiments/v027_quotes.py`, sem mudança) lista as passagens, eu leio cada uma e registro as que não são citação, com o hash da lista, antes de medir qualquer versão.

## Critérios

Uma vez por conjunto, código congelado contra o novo:

1. **Citações legítimas:** cada tipo de mudança com 20 casos ou mais é apontado como mudança de citação em 80% deles ou mais.
2. **Aspa esquecida:** no máximo uma em cada dez é juntada à fala seguinte. Com menos de dez, nenhuma.
3. **Precisão:** das passagens que o código novo junta, 97% ou mais são citações. Leio todas, também as que o instrumento não lista.
4. **Controles:** texto igual não gera alerta de citação. Unir os parágrafos não gera alerta nas citações protegidas, nem alerta novo nas outras. Com uma palavra tirada da prosa logo depois da citação, os alertas não aumentam.
5. **Citações comuns, de sinais misturados e aninhadas:** nenhuma citação legítima perde alerta. Leio toda diferença.
6. **R9:** nenhuma linha perdida.
7. **PROOFREAD:** nenhuma citação que ele deixava igual passa a ser alterada; com uma palavra dobrada dentro dela, a citação protegida sai igual em todos os casos.

**Se qualquer critério falhar, a mudança sai da versão.** Nenhum ajuste depois da conferência.

## Parada

Depois da conferência, a rodada fecha: qualificação local com o pacote, CI manual, merge, tag, pre-release e página.
