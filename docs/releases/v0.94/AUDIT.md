# Auditoria da v0.94

## O que muda

O `diagnose` passa a sugerir correção em dois casos que antes passavam sem aviso:

| No texto | Sugestão |
|---|---|
| A **idéia** é boa e a **freqüência** do **vôo** aumentou. | ideia, frequência, voo |
| Eles **crêem** no **heróico** capitão. | creem, heroico |
| As canoas que **vêem** da outra margem são novas. | vêm |
| Falta **um** resposta do cliente. | uma |
| O nome está **no** tabela de preços. | na |
| Ele tem **uma** problema no carro. | um |

Nada disso é corrigido sozinho. Continuam sem aviso "os papéis e os anéis do herói", "cada um consulta o médico", "o guarda chegou ao caixa do banco" e o nome "Müller". Livro antigo também fica como está.

## Resultado

| Tipo | Fórum, sem revisão | Artigos científicos |
|---|---|---|
| acento de antes de 2009 | 2 falsos em 90 | 0 em 78 |
| artigo do outro gênero | 2 falsos em 61 | 1 em 2 |

O limite era 8%. Os textos eram novos, e todos os avisos foram lidos.

**O que não entrou.** A sugestão para palavra digitada errada ("tranporte") acertou 119 de 120 no fórum, mas errou 10 de 21 em artigos, onde acusava termo raro e certo. Saiu, pela regra escrita antes.

As contagens estão no [plano](PLAN.md#resultado).

## Limites

- **Metade dos descuidos ainda passa.** Em 60 parágrafos novos, anotei 36 descuidos sem olhar a saída do programa, e ele aponta 18, como a v0.93. O que mais falta é palavra digitada errada e vírgula depois do sujeito.
- O tempo sobe 7,9%.
- Fui só eu que li.
