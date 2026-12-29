# Auditoria da v0.96

## O que muda

O `diagnose` passa a sugerir correção em casos que uma leitura às cegas mostrou que passavam:

| No texto | Sugestão |
|---|---|
| **Será listado** os pedidos do dia. | Serão listados |
| Nenhuma das soluções **deram** certo. | deu |
| Caso ele **quiser** vir, me avise. | queira |
| De onde **vem** essas informações? | vêm |
| O jornal **trás** novidades. | traz |
| Vou te **ajuda** amanhã. | ajudar |
| **Chegou** os livros novos. | Chegaram |
| A operação foi **bem sucedida**. | bem-sucedida |
| O forno sempre **esta** dando defeito. | está |

Nada disso é corrigido sozinho.

Treze tipos de frase certa deixam de ser apontados, como "o nível cai até que esta coincida com a margem" e "o risco foi escrito em baixo, moderado e alto".

## Resultado

| Texto novo | Avisos que entram | Falsos |
|---|---|---|
| 40.000 parágrafos de fórum | 80 | 2 |
| 180 artigos científicos | 1 | 1 |

Nos artigos, somem 2 avisos, os dois falsos.

**O que não entrou.** O aviso para "Preciso de um pratos" errou nos três casos que achou em artigos ("O topos", "O lógos", "um pênis"). Saiu, pela regra escrita antes.

As contagens estão no [plano](PLAN.md#resultado).

## Limites

- **O ganho em texto apressado é pequeno.** Em 60 parágrafos novos anotei 27 descuidos sem olhar a saída do programa. Ele aponta 10; a versão anterior, 9.
- O tempo é o mesmo.
- Fui só eu que li.
