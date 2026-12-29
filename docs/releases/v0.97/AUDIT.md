# Auditoria da v0.97

## O que muda

O `diagnose` passa a sugerir correção em descuidos de quem escreve com pressa:

| No texto | Sugestão |
|---|---|
| Gosto do bairro **mas,** não moro lá. | a vírgula vem antes de "mas" |
| Os livros **do qual** falei sumiram. | dos quais |
| Onde **esta** o casaco? | está |
| O chuveiro não **da** choque. | dá |
| Veja o **indice** do livro. | índice |
| A caixa **contem** um relógio. | contém |
| Alguém pode me **da** uma ajuda? | dar |
| **Segue** algumas fotos da festa. | Seguem |
| Abrimos **um** nova loja. | uma |
| Embora eu não **acho** bom, vou. | ache |

Nada disso é corrigido sozinho. "Mas, como eu disse, não moro lá" continua sem aviso, porque ali a vírgula abre um comentário.

## Resultado

| Texto novo | Avisos lidos | Falsos | Limite |
|---|---|---|---|
| 40.000 parágrafos de fórum (356 avisos novos) | 200 | 9 (4,5%) | 5% |
| 180 artigos científicos | 19 | 2 | 2 |

Cinco dos nove falsos achavam o descuido e ofereciam a forma errada. Foram corrigidos depois da medida, com teste. As contagens estão no [plano](PLAN.md#resultado).

## Limites

- **Numa leitura às cegas, a versão não viu nada a mais.** Em 60 parágrafos novos anotei 21 descuidos sem olhar a saída; a v0.96 e a versão medida apontam 9. Com uma correção feita depois, são 10.
- "Mas," no começo da frase é comum em jornal e em tradução. A gramática normativa não aceita essa vírgula; quem a usa de propósito vai ver a sugestão.
- O tempo sobe 3%.
- Fui só eu que li.
