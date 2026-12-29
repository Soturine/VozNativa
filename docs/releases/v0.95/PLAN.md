# v0.95: palavra digitada errada

## Por que esta rodada

Na v0.94 a sugestão para palavra digitada errada acertou 119 de 120 em texto de fórum e errou 10 de 21 em artigos científicos. Reprovou pela regra escrita antes e saiu da versão. As causas eram estas:

| Causa | Exemplo | O que o programa faz agora |
|---|---|---|
| termo raro e certo | "patência", "meadiana" | em texto longo, só aponta se a **palavra certa também aparece** no texto e a errada aparece uma vez só, ou se há duas letras trocadas de lugar |
| palavra partida ao meio pelo PDF | "r ealiza", "fonoaud iológico" | não diz nada |
| palavra sem o espaço | "ocontrário" | sugere "o contrário" |
| palavra montada pela língua | "solidariza", "atemporal", "cinicamente", "dicotômica" | reconhece a formação |
| palavra que as listas não tinham | "mestrandos", "espacialização" | a lista do que nunca é erro foi de 996 para 1.502 palavras |

Entrou também uma classe que ninguém apontava: o **acento fora do lugar**. Em 312 mil parágrafos de fórum, "váriavel" aparece 75 vezes; "automáticamente", 31; "variavél", 21; "usúario", 19. O programa não mexe em "vencerá", em "chegámos" (Portugal), em "eu contribuí" nem em "espôsa", que era a grafia de antes de 1971.

Tudo é **só sugestão**. Nos textos já usados no desenvolvimento, li todas as formas apontadas. Isso não é medida.

## Conferência

Nenhum destes textos foi aberto até a data deste commit.

1. **Artigos científicos:** os 180 do sorteio `ninth` (SciELO Brasil, CC BY, 2026). Leio todos os avisos `typo`.
2. **Jornalismo:** 300 textos do Global Voices em português do sorteio `tenth` (CC BY). Leio todos os avisos `typo`.
3. **Texto sem revisão:** 40.000 parágrafos do fórum, 20.000 de `second` e 20.000 de `kept`, semente 96, sem os 40.000 da v0.94. Sorteio 200 avisos e leio.
4. **O que ainda passa:** releio os 60 parágrafos da v0.94, já conhecidos, só para dizer quantos dos 36 descuidos passam a ser vistos. Não é medida limpa.

É **falso** o aviso em palavra certa e também o que oferece a forma errada. Aviso sem forma, em palavra errada, é certo. Erro que veio do PDF conta como erro. Citação em outra língua ou em grafia antiga conta como falso. Caso duvidoso conta como falso.

### Critérios

1. Artigos e jornalismo juntos: no máximo **8%** de falsos.
2. Artigos sozinhos: no máximo **8%**, ou no máximo dois falsos se houver menos de 25 avisos.
3. Fórum: no máximo **5%**.
4. Nenhuma correção automática nova.
5. Tempo: nos textos sem aviso novo, no máximo **10%** a mais que na v0.94.
6. A suíte inteira passa.

Se 1, 2 ou 3 reprovar, a regra sai de novo, e o caminho para texto longo é desligá-la ali.

### Primeira conferência: reprovada em artigos

| Critério | Resultado | |
|---|---|---|
| 1. artigos e jornalismo juntos | **9 de 55 (16,4%)**, limite 8% | reprovado |
| 2. artigos sozinhos | **7 de 44 (15,9%)**, limite 8% | reprovado |
| 3. fórum | 5 de 200 (2,5%), limite 5% | passou |
| 4 a 6. correção automática, tempo, suíte | nenhuma; +2,3%; passa | passou |

Os sete dos artigos: "nichados", "infroestrutura" (trocadilho do autor), "eupistemologia", "antigás", "respublica" (latim), "descaraterização" (grafia de Portugal), "eglandular". Os dois do jornalismo estavam em citação em outra língua.

Passei também os parágrafos dos mesmos artigos **um a um**, como quem cola só um trecho. Aí a trava de texto longo não vale, e saem 94 avisos, dos quais cerca de 40 são termos certos: "otológicos", "carreando", "pactuações", "cesuras". Desligar a regra só em texto longo, como eu tinha previsto, deixaria esse caso errado.

**O que separa os dois.** Testei a frequência da palavra sugerida, a sequência de letras e a presença de outro descuido no mesmo trecho. Nenhum separa "chancelamento", que existe, de "enfretamento", que não existe. Falta ao programa saber que a palavra existe.
