# v0.96: o que ainda passava, e os avisos falsos da segunda leitura

## Por que esta rodada

Na v0.94 li 60 parágrafos de fórum sem ver a saída do programa: de 36 descuidos, ele apontava 18. Na v0.93, 15 dos 33 avisos falsos em artigos vinham da própria regra. Esta rodada trata os dois lados.

## O que passa a ser apontado

| O que passava | Sugestão | Tipo |
|---|---|---|
| "Será listado os pedidos", "está sendo usado duas mesas" | Serão listados, estão sendo usadas | `participle_number` |
| "Nenhuma das soluções deram certo" | deu | `verb_agreement` |
| "Caso ele quiser vir" | queira | `future_subjunctive` |
| "De onde vem essas informações?" | vêm | `plural_accent` |
| "O forno sempre esta dando defeito" | está | `esta_estar` |
| "O jornal trás novidades" | traz | `tras_traz` |
| "Vou te ajuda", "gostaria de sabe" | ajudar, saber | `lost_r` (novo) |
| "Chegou os livros" | Chegaram | `verb_first` |
| "bem sucedida" | bem-sucedida | `written_apart` |

Tudo é **só sugestão**.

## O que deixa de ser apontado

"Até que esta coincida com o eixo", "esta influencia a outra", "uma letra maior que o normal foi utilizada", "crescimento de pelos masculino", "associada a menor confiança", "exigiam do candidato a identificação", "a noção de das Ding" e outros seis casos do mesmo gênero. Em 2.110 textos publicados já usados, saem 14 avisos, todos falsos.

## Conferência

O desenvolvimento usou as partes `dev` e `conf` do fórum e os textos publicados já lidos. Nada do que vem abaixo foi aberto até a data deste commit.

1. **Texto sem revisão.** 40.000 parágrafos do fórum, 20.000 de `second` e 20.000 de `kept`, semente 98, sem os das três conferências anteriores. Comparo com a v0.95 e sorteio 200 dos avisos novos. É **falso** o aviso em texto certo e também o que oferece a forma errada. Caso duvidoso conta como falso.
2. **Artigos.** Nos 180 artigos do sorteio `eleventh`, leio todos os avisos que entram e todos os que somem.
3. **O que ainda passa.** 60 parágrafos novos, semente 99: leio sem ver a saída, anoto os descuidos e só então comparo com a v0.93 e a v0.96. O número sai como der.

### Critérios

1. Fórum: no máximo **5%** de falsos entre os 200, e nenhum tipo com 15 ou mais lidos passa de **10%**.
2. Artigos: entre os avisos que entram, no máximo **8%** de falsos, ou no máximo dois se houver menos de 25. Entre os que somem, no máximo **um** podia ter ficado.
3. Nenhuma correção automática nova.
4. Tempo do `diagnose`: no máximo **5%** a mais que na v0.95.
5. A suíte inteira passa.

O tipo que passar de 10% sai da versão. Se o total passar de 5%, ficam só os tipos com 15 ou mais lidos e até 5% de falsos.

## Resultado

| Critério | Resultado | |
|---|---|---|
| 1. fórum | 107 avisos novos, todos lidos: 3 falsos (2,8%), limite 5% | passou |
| 2. artigos, avisos que entram | **4 de 4 falsos**, limite 2 | **reprovado** |
| 2. artigos, avisos que somem | 2, os dois falsos | passou |
| 3. correção automática nova | nenhuma | passou |
| 4. tempo | igual ao da v0.95; limite 5% a mais | passou |
| 5. suíte | passa | passou |

**O que reprovou.** Três dos quatro falsos em artigos vieram de "Preciso de um pratos": "O topos", "O lógos" e "um pênis" são singulares que terminam em "s". Somando fórum e artigos, essa regra errou 4 de 30 (13%), acima dos 10% por tipo, e **saiu da versão**.

O quarto falso foi "Todas e cada uma dessas situações foram combinadas", apontado por "nenhuma das… deram". Sem a primeira regra, sobra só ele, dentro do limite de dois. Depois da medida, ganhou exceção e teste.

**O que ficou.** 80 avisos novos no fórum, 2 falsos (2,5%): nos dois, quem escreveu trocou "que" por "quer" ("um gerente quer cuida").

**O que ainda passa.** Em 60 parágrafos novos anotei 27 descuidos sem olhar a saída. A v0.94 e a v0.95 apontam 9; a v0.96, 10. O ganho em texto apressado é pequeno.

## O que isso não prova

- Quem lê os avisos é quem escreveu a regra.
- O fórum é de programação. "Vou te ajuda" e "caso ele quiser" são comuns ali e podem ser raros em outro tipo de texto.
