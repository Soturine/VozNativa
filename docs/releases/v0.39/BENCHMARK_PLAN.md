# Plano congelado da v0.39, frente C5: o `diagnose` ao lado do LanguageTool

Fixado em 25/12/2026, antes de rodar. Script: `scripts/experiments/v039_tools_benchmark.py`.

## A pergunta

O que um corretor de português acha que o VozNativa não acha, quanto alarme falso isso custa, e se compensa oferecê-lo como verificador **opcional**. Não é uma disputa: o VozNativa confere se uma reescrita mudou o sentido, e o LanguageTool não faz isso; o LanguageTool corrige ortografia, e o VozNativa não.

## Ferramentas

| Braço | O que é | Situação |
|---|---|---|
| C1 | `diagnose` deste commit, sem registro informado | roda |
| C2 | LanguageTool 6.6 (27/03/2025, LGPL 2.1+), `pt-BR`, regras padrão, servidor nesta máquina; `LanguageTool-6.6.zip`, sha256 `53600506…11631` | roda |
| D | a união dos dois | calculada |
| A e B | agente sem e com a Skill | não aqui: a v0.24 mediu 6 tarefas, com empate; ver C8 |
| — | CoGrOO 4, Vale, spaCy, Stanza, Hunspell | **não executados**; o motivo de cada um vai no registro |

Nenhum texto sai da máquina.

## Textos

Três conjuntos **já lidos** em rodadas anteriores: `news-seventeenth` (Wikinotícias), `science-2025d` (SciELO) e `speech-2024` (plenário). As regras do VozNativa já foram ajustadas olhando textos assim, o que o favorece. O resultado é exploratório, não holdout.

## Medidas

1. **Deslizes colocados.** Até 40 por tipo e conjunto, um por texto, semente 39. Oito tipos que o VozNativa diz cobrir (`v013_injected_errors.py`) e seis que ele **não** cobre: letra trocada, acento e cedilha perdidos, verbo no singular com sujeito plural, artigo do gênero errado, "mais" por "mas", "a" por "há". Conta como achado o alerta que cai sobre a mudança e que o texto original não tinha.
2. **Texto publicado.** Alertas por mil palavras. De cada ferramenta sorteio 80, embaralhados e sem o nome da ferramenta, e leio: certo, falso ou dúvida. Os rótulos vão para o repositório antes de eu abrir a chave.
3. **Tempo** para os três conjuntos.

Do LanguageTool ficam fora os alertas que ele próprio chama de estilo, registro, variante regional, espaço e formatação.

## Critério para oferecer o LanguageTool como opção

Os três, sem ajuste depois:

1. nos seis tipos que o VozNativa não cobre, ele acha 70% ou mais do total;
2. dos alertas lidos dele em texto publicado, 70% ou mais dos que não ficaram em dúvida estão certos;
3. roda em até 60 segundos por 100 mil palavras nesta máquina.

Se passar, a proposta é um verificador que a pessoa liga, com servidor local dela, que só sugere. Se falhar, fica o registro. Em nenhum caso ele vira dependência, e nenhuma regra dele é copiada.
