# v0.97: a oração escrita às pressas

## Por que esta rodada

Três leituras às cegas de 60 parágrafos de fórum, feitas nas versões 0.94 a 0.96, mostraram o que o programa ainda não via. Na última, de 27 descuidos anotados, a v0.96 apontava 10. Esta rodada trata os que se repetem e têm uma causa que se pode descrever.

## O que passa a ser apontado

| O que passava | Sugestão | Tipo |
|---|---|---|
| "Gosto do bairro mas, não moro lá" | a vírgula vem antes de "mas" | `comma_after_joint` (novo) |
| "Os livros do qual falei" | dos quais | `which_number` (novo) |
| "Onde esta o casaco?", "ela esta saindo" | está | `esta_estar` |
| "O chuveiro não da choque" | dá | `accent_in_context` |
| "Veja o indice", "o bilhete é valido", "a caixa contem um relógio" | índice, válido, contém | `accent_in_context` |
| "Alguém pode me da uma ajuda?", "não sei como faze isso" | dar, fazer | `lost_r` |
| "Segue algumas fotos", "ainda falta algumas cadeiras" | Seguem, faltam | `verb_first` |
| "Os clientes também pode reclamar" | podem | `subject_verb` |
| "Abrimos um nova loja" | uma | `article_gender` |
| "Embora eu não acho bom" | ache | `subjunctive` |

Tudo é **só sugestão**. A vírgula depois de "mas" não é apontada quando abre um comentário entre duas vírgulas ("Mas, como eu disse, não moro lá").

Nas partes de desenvolvimento do fórum, as regras novas acham cerca de 4.900 casos em 313 mil parágrafos. Nos 2.110 textos publicados já lidos, entram 45 avisos; os falsos que apareceram ali viraram exceções com teste.

## Conferência

O desenvolvimento usou as partes `dev` e `conf` do fórum e os textos publicados já lidos. Nada do que vem abaixo foi aberto até a data deste commit.

1. **Texto sem revisão.** 40.000 parágrafos do fórum, 20.000 de `second` e 20.000 de `kept`, semente 100, sem os das conferências anteriores (sementes 94, 96, 97 e 98) nem os das leituras às cegas. Comparo com a v0.96 e sorteio 200 dos avisos novos. É **falso** o aviso em texto certo e também o que oferece a forma errada. Caso duvidoso conta como falso.
2. **Artigos.** Nos 180 artigos do sorteio `eleventh`, ainda não lidos, leio todos os avisos que entram e todos os que somem em relação à v0.96.
3. **O que ainda passa.** 60 parágrafos novos, semente 101: leio sem ver a saída, anoto os descuidos e só então comparo com a v0.96 e a v0.97. O número sai como der.

### Critérios

1. Fórum: no máximo **5%** de falsos entre os 200, e nenhum tipo com 15 ou mais lidos passa de **10%**.
2. Artigos: entre os avisos que entram, no máximo **8%** de falsos, ou no máximo dois se houver menos de 25. Entre os que somem, no máximo **um** podia ter ficado.
3. Nenhuma correção automática nova.
4. Tempo do `diagnose`: no máximo **5%** a mais que na v0.96.
5. A suíte inteira passa.

O tipo que passar de 10% sai da versão. Se o total passar de 5%, ficam só os tipos com 15 ou mais lidos e até 5% de falsos.

## Resultado

| Critério | Resultado | |
|---|---|---|
| 1. fórum | 356 avisos novos, 200 lidos: 9 falsos (4,5%), limite 5% | passou |
| 1. por tipo, com 15 ou mais lidos | acento 5 em 124; vírgula depois de "mas" 2 em 34; "esta" por "está" 0 em 25; limite 10% | passou |
| 2. artigos | entram 19, 2 falsos; não some nenhum; limite 2 | passou |
| 3. correção automática nova | nenhuma | passou |
| 4. tempo | 3% a mais, limite 5% | passou |
| 5. suíte | passa | passou |

Cinco dos nove falsos do fórum acham o descuido e oferecem a forma errada: "se alguém puder me da uma luz" recebia "dá" e agora recebe "dar". Também eram falsos "Mas, voltando aos Frameworks: …" e, nos artigos, "o onde, o quê e o quando" e "o conectivo causal porque , …". Cada caso ganhou teste depois da medida.

**Um erro meu.** A exceção que protege "pois, ó senhores" também calava "Mas, o portão não abriu". Corrigi depois da medida e li os oito avisos que isso trouxe de volta nos mesmos 40.000 parágrafos: todos certos.

**O que ainda passa.** Em 60 parágrafos novos anotei 21 descuidos sem olhar a saída. A v0.94, a v0.96 e a v0.97 apontam 9. **Nesta amostra, a versão não viu nada a mais.** O volume existe (356 avisos em 40.000 parágrafos), mas é menos de 1 em cada 100 parágrafos. Com a correção de "Mas, o…", feita depois, são 10. O que faltou: "estou tento", "precisam ser avaliado", "são motor de busca", "differente", "não da" antes de vírgula.

## O que isso não prova

- Quem lê os avisos é quem escreveu a regra.
- O fórum é de programação: "indice", "contem" e "não da erro" são comuns ali e podem ser raros em outro tipo de texto.
- "Mas," no começo da frase, sem comentário depois, é comum em jornal e em tradução. A gramática normativa não aceita essa vírgula; quem a usa de propósito vai ver a sugestão.
