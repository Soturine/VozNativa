# Plano da v0.70: hífen, lugar do pronome e verbo que não combina com quem age

Aberta em 27/12/2026, por ordem permanente do mantenedor. Congelada neste commit, antes de colher os textos da conferência.

## O defeito

Escrevi 127 frases com descuidos que professores corrigem todo dia. O programa da v0.69 não dizia nada em 105 delas. Dessas, escolhi as que têm resposta certa na própria frase:

| Tipo | Exemplo | Sugestão |
|---|---|---|
| `written_apart` | "na segunda feira o recém nascido", "micro ondas", "bem vindo" | segunda-feira, recém-nascido, micro-ondas, bem-vindo |
| `old_hyphen` | "auto-estima", "infra-estrutura", "dia-a-dia" (grafia de antes de 2009) | autoestima, infraestrutura, dia a dia |
| `pronoun_place` | "não encontrei-o", "a rua que tornou-se", "tornará-se", "Me parece" | não o encontrei, que se tornou, se tornará, Parece-me |
| `verb_form` | "proporam", "manteu", "nós fize-mos", "se eu tive-se" | propuseram, manteve, fizemos, tivesse |
| `subject_verb` | "eles quer", "fui eu que fez" | querem, fiz |
| `group_verb` | "a turma saíram" | saiu |
| `for_sale` | "vende-se ovos" | vendem-se |
| `self_agreement` | "ela mesmo fez" | mesma |
| `more_better` | "mais melhor", "mais bom do que o outro" | melhor |
| `pleonasm` | "subiu para cima da mesa" | sem forma: quem escreve decide |
| `subject_comma` | "o dono da padaria, chegou cedo" | sem a vírgula |

`subject_comma` já reprovou duas vezes na [v0.68](../v0.68/PLAN.md), com 11% de erro. Volta com outra ideia: calar quando as palavras antes da vírgula não podem ser um sujeito. É o caso de "a página carece de fontes, é parcial", que já tem verbo; de "a diferença da empresa, permite", em que falta a crase; de "nossa errei"; e de "este forno entretanto, tem", em que falta a primeira vírgula. Dos 151 achados lidos na v0.68, somem os 17 errados e quatro dos certos.

Tudo entra como **sugestão**. Nada é corrigido sozinho. Em texto informal, o lugar do pronome, "vende-se ovos", "a turma saíram", "eles quer" e "ela mesmo" não contam como erro no plano de revisão: são variantes comuns da fala. Perto de grafia antiga as regras se calam.

## O que o `compare` errava

Pus no lugar, uma a uma, as formas sugeridas em textos que já tinham sido lidos. O `compare` reprovava frases que diziam o mesmo, por defeitos dele:

- "pode-se ver" → "se pode ver": ele só via a possibilidade na segunda. O mesmo com "deve-se", "parece-me" e "poder-se-ia". E "se deve à geada", que é causa, contava como dever.
- "até a meia noite" → "até a meia-noite": via aparecer uma hora nova. "Sexta feira, 15 de janeiro" tinha o mesmo defeito.
- "Semi-final" → "Semifinal": via um nome sumir.
- "sul americano" → "sul-americano": perguntava por um trecho que teria sumido.

Os quatro estão corrigidos. "Pode-se" trocado por "deve-se" continua a reprovar.

## Desenvolvimento

As regras foram escritas sobre 269 mil frases de coletas antigas, já lidas. Li ali cerca de 700 achados.

Das 3.332 formas aplicadas nesses textos, uma reprovou fora de citação ("Vamo", dentro de um nome de disco); a regra agora cala nesse caso.

**Quanto as regras veem.** Em 150 descuidos de cada tipo postos de propósito em textos corretos: `written_apart` 144, `old_hyphen` 147, `verb_form` 135, `pronoun_place` 115, `subject_comma` 94. Os outros tipos não foram medidos assim.

## Conferência

Depois deste commit, `v070_hyphens.py collect --split conf` colhe parágrafos em um terço das páginas (número divisível por três) dos artigos 105696 a 1629224 e do segundo arquivo de páginas de conversa, da Wikipédia de 01/12/2026. São as próprias regras que escolhem os parágrafos, mais um em cada 300 ao acaso. Fica de fora toda página de que alguma rodada guardou trecho. Esses arquivos já serviram a outras rodadas, para outras regras.

Leio até **40** achados de cada tipo e fonte, um por página, e no máximo três da mesma forma: sem isso, "boa fé" ocuparia a amostra.

### Critérios

1. Cada tipo: no máximo **10%** de achados errados. O tipo que passar disso sai, ou tem uma segunda tentativa com textos novos (`--split second`).
2. Tipo com menos de dez achados: fica só se **todos** estiverem certos, e a página das regras diz que a medida é pequena. Tipo sem nenhum achado: sai.
3. Forma oferecida que, aplicada, faz o `compare` reprovar o parágrafo: **zero**, fora de citação, em pelo menos 1.700 formas.
4. Achado da versão anterior que some sem outro no lugar: **zero**.
5. Tempo do `diagnose`: no máximo **5%** a mais que na v0.69, na mediana de seis medidas, três em cada ordem.
6. A suíte inteira passa, e nada passa a ser corrigido sozinho.

Um achado é errado quando a frase estava certa, em escrita formal, ou quando a forma oferecida não serve ali. Conta como errado o que está em outra língua ou é nome próprio, se estava certo. Palavra com hífen antigo dentro de citação conta como certa: o aviso continua verdadeiro, e nada muda sozinho.

## Resultado da primeira tentativa: seis tipos passaram, cinco reprovaram

31.309 parágrafos novos, dos quais 30.000 sorteados para a medida. Li os 309 achados.

| Tipo | Errados | | Resultado |
|---|---|---|---|
| `pronoun_place` | 0 de 80 | 0% | passa |
| `subject_comma` | 0 de 46 | 0% | passa; na v0.68 errava 11% |
| `old_hyphen` | 1 de 80 | 1% | passa |
| `written_apart` | 2 de 80 | 2,5% | passa |
| `more_better` | 0 de 2 | — | passa pelo critério 2, com medida mínima |
| `self_agreement` | 0 de 1 | — | passa pelo critério 2, com medida mínima |
| `verb_form` | 3 de 6 | — | **reprova** |
| `for_sale` | 5 de 5 | — | **reprova** |
| `subject_verb` | 1 de 4 | — | **reprova** |
| `group_verb` | 1 de 3 | — | **reprova** |
| `pleonasm` | 1 de 2 | — | **reprova** |

Nenhum achado anterior sumiu. Das formas aplicadas, 4.578 ao todo, o `compare` reprovou cinco fora de citação: "multi-milhões de dólares", em que ele via uma quantia que a forma nova não tinha, e quatro nomes ("Grupo Vende-se Sonhos"), em que o achado já era errado. **O critério 3 não passou.**

### Segunda tentativa, congelada antes de colher os textos novos

- **`for_sale`** tinha um defeito: acusava também a forma certa ("oferecem-se bolos") e sugeria "oferecam-se". Agora só vê o verbo no singular, e cala em nome próprio.
- **`verb_form`**: "vamo" saiu da lista. Os três erros eram nomes de música e de time.
- **`subject_verb`**: em "você editaram" não dá para saber se falta o plural de "vocês". O aviso fica, sem oferecer forma.
- **`group_verb`** cala em "essa dupla são os ajudantes": o verbo "ser" pode concordar com o que vem depois.
- **`pleonasm`** cala em "desceu para baixo de vinte" e "subiu para cima deles".
- **`written_apart`** oferece "curtas-metragens" para "curtas metragem", e cala no nome de uma página. **`old_hyphen`** cala em "co-headliner".
- O `compare` lê "multimilhões" como "multi-milhões".

Li também os 105 achados desses tipos raros nos 269 mil parágrafos já lidos em outras rodadas.

Os textos novos são os outros dois terços das páginas dos mesmos arquivos (`--split second` e `--split third`), fora as que alguma rodada já guardou. Leio até 40 achados por fonte e por terço dos sete tipos com menos de dez achados. Os quatro tipos grandes passaram, e as mudanças neles só calam ou trocam a forma; deles valem as formas aplicadas. **Os critérios não mudam.** As formas de todos os tipos, nas duas coletas, têm de dar zero reprovação fora de citação.

## O que isso não prova

- Quem lê os achados é o agente que escreveu as regras; não há revisão de outra pessoa.
- Os textos são da Wikipédia, artigos e páginas de conversa. Redação de escola, e-mail e rede social não foram medidos.
- "Me parece" abre frase em muito texto brasileiro bem escrito. O aviso segue a norma escolar e fica como sugestão.
- As regras não veem "eu e ele vai", "a gente fomos embora" depois de vírgula, nem "o livro que eu gosto".
