# Auditoria da v0.26

O mantenedor abriu a rodada em 24/12/2026 ("pode abrir a v0.26 começando pelas citações longas no compare"). O plano ([PLAN.md](PLAN.md)) foi fixado antes de qualquer correção. A evidência bruta fica fora do repositório, em `../v012-integral-evidence/v026-*`, com selo de hashes.

## Resumo

Uma mudança por vez dentro da citação, em 300 textos nunca lidos. "Apontada" quer dizer alerta grave ou crítico sobre a citação.

| Mudança numa citação de mais de 300 caracteres | Antes | Depois |
|---|---|---|
| palavra apagada | 6 de 83 | 83 de 83 |
| palavra trocada | 1 de 83 | 83 de 83 |
| acento tirado | 0 de 83 | 83 de 83 |
| vírgula tirada | 1 de 83 | 83 de 83 |
| número trocado | 0 de 31 | 31 de 31 |
| aspas tiradas | 0 de 83 | 83 de 83 |

| Mudança numa citação curta | Antes | Depois |
|---|---|---|
| palavra apagada | 145 de 145 | 145 de 145 |
| palavra trocada | 145 de 145 | 145 de 145 |
| acento tirado | 117 de 117 | 117 de 117 |
| vírgula tirada | 69 de 69 | 69 de 69 |
| número trocado | 17 de 17 | 17 de 17 |
| aspas tiradas | 145 de 145 | 145 de 145 |

Os controles, em que nada muda dentro de uma citação, não geraram nenhum alerta de citação. O R9 não perdeu linha: 1.540 de 1.541 antes, 1.540 de 1.541 depois.

## O defeito

A [SKILL](../../../SKILL.md) promete que citações não mudam. O `compare` só reconhecia citação de até 300 caracteres, e a maioria das citações mais longas é fala em notícia. Uma palavra trocada nelas passava, na maioria das vezes, sem **nenhum** alerta (231 de 274 nos textos já lidos). Um número trocado era visto, mas não como mudança de citação. Nos 4.055 textos já lidos, 372 de 5.344 citações (7%) são mais longas que isso.

Com aspas retas havia um segundo efeito: a citação longa não reconhecida desalinhava os pares, e a ferramenta protegia a prosa entre duas citações no lugar das curtas seguintes.

## A correção (`29ac552`)

- O `compare` passa a usar a definição de citação da v0.25: da marca que abre até a que fecha, dentro do parágrafo. O bloco `>` continua como estava.
- Se o original cita a mesma frase com duas grafias, as duas valem. Antes, editar qualquer outro ponto do texto gerava alerta grave falso.

Uma tentativa bastou.

**Consequência aceita:** números, datas e nomes dentro de uma citação longa passam a ser protegidos pela citação inteira, como já acontecia nas curtas. Se um deles também aparece fora dela e muda ali, o alerta pode dizer "não está no original" em vez de "aparece 2 vezes". A gravidade é a mesma.

## Medidas

**Desenvolvimento, 37 conjuntos já lidos.** Palavra apagada em citação longa: 15 → 274 de 274; os outros tipos também vão a todos os casos. Nenhuma curta deixa de ser apontada, e as poucas que faltavam aparecem. Em 1.750 textos com citação, os controles não geram alerta de citação; um alerta falso que existia, o da frase citada com duas grafias, some. R9: 19.640 linhas, nenhuma perdida. As medidas da v0.25 são idênticas nos dez conjuntos em que foram refeitas.

**Instrumento.** O controle que apaga uma palavra fora da citação costumava pegar o mês de uma data. A notícia já reprovava por isso, e um alarme novo ficaria escondido. Foi corrigido antes de qualquer medida em texto novo e refeito nos 37 conjuntos.

**Conferência, uma vez por conjunto, `e950eda` contra `29ac552`:**

| Conjunto novo | Citações longas testadas | Palavra apagada: apontada | Textos nos controles |
|---|---|---|---|
| `news-fourteenth` | 22 | 1 → 22 | 76 |
| `science-2025d` | 1 | 0 → 1 | 44 |
| `long-quotes` | 60 | 5 → 60 | 60 |

| Critério | Resultado |
|---|---|
| 1. citação longa, 95% por tipo | cumprido: todos os casos |
| 2. citação curta | nenhum tipo caiu |
| 3. controles | nenhum alerta de citação; nenhum resultado mudou com a palavra apagada fora dela |
| 4. R9 | nenhuma linha perdida |
| 5. ganhos da v0.25 | medidas idênticas |

O `long-quotes` foi escolhido pela forma: diz se a regra funciona, e não com que frequência o caso ocorre. Fora dele, quase todas as citações longas estão nas notícias.

## Registrado, sem correção

| Padrão | Nota |
|---|---|
| citação que atravessa parágrafos | a definição para no fim do parágrafo; não medido |
| trecho estrangeiro no meio de uma frase em português, sem aspas | herdado da v0.25; nenhum dano em texto publicado |

## O que esta rodada não prova

Nenhum conjunto daqui é o holdout independente: o projeto escreveu as regras de todos. As mudanças foram postas por um script, não por um modelo reescrevendo. Não houve revisão humana. A 1.0 continua dependendo de H1 e H2, com o [pacote da v0.24](../v0.24/HUMAN_REVIEW.md) pronto para envio.
