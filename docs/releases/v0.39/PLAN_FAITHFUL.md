# Plano congelado da v0.39, frente C9: reescrita fiel que o `compare` reprova

Fixado em 25/12/2026, antes de escrever a mudança e antes de sortear os textos da conferência.

## O problema, medido

As 240 reescritas da frente C3 (Wikipédia e Wikivoyage, modelo pequeno, "mantenha todo o conteúdo") foram feitas para contar alertas novos. Elas mostraram outra coisa: o `compare` **reprova 97 das 240 (40%)**. Li as 97. Em cerca de quatro de cada cinco, nada mudou de sentido. No produto a reprovação é final: o motor descarta o texto e nem o juiz a reverte. Então isto não é excesso de zelo, é texto bom jogado fora.

As causas são poucas:

| Causa | Exemplo |
|---|---|
| o mesmo valor em outra grafia | "1 de abril" e "1º de abril"; "3°" e "3.º"; "12 500" e "12.500"; "anos 80" e "anos 1980"; "5:45h" e "5h45"; "3 de agosto e 4 de agosto" e "3 e 4 de agosto" |
| palavra lida como o que não é | "na Segunda Guerra" e "na sexta posição" como dia da semana; "a prova dos 100 metros" como marca de certeza; "um segundo turno" como duração |
| valor que continua no texto, citado menos vezes | "nasceu em 1896… nasceu no Canadá em 1896" dito uma vez só |
| nome com outra grafia ou outra forma | "Nova Iorque" e "Nova York"; "da Irlanda" e "irlandesas"; "Randoph" e "Randolph" |
| negação dita de outro jeito | "foi incapaz de" e "não conseguiu" |
| termo curto sem as aspas, ou com outras | "«rodinhas»" e "rodinhas" |

## A hipótese

Reprovar exige prova de que o valor **sumiu ou mudou**. Quando o próprio texto mostra que ele continua lá:

- **mesma grafia normalizada:** sem alerta;
- **continua lá, mas com menos menções, outra forma ou outra leitura:** pergunta (`major`), que o juiz ou a pessoa responde. **Nunca silêncio.**

Nenhum tipo de alerta deixa de existir, e nenhum critério de reprovação muda quando não há essa evidência.

## Conjuntos

- **Desenvolvimento:** as 240 reescritas já lidas, os 2.500 casos de troca da C3 e os 1.121 de `v039_invariants.py`.
- **Conferência:** 200 reescritas novas, de páginas que os dois sorteios anteriores não usaram, tiradas de outra parte da Wikipédia (`pages-articles6`, segunda parte) e do Wikivoyage; 100 com alguma das formas e 100 sem escolha. Mesmo modelo, mesmo pedido.

**Leitura antes da medida.** Para cada reescrita que o código congelado (`537fa8d`) reprova, leio o original e a reescrita e registro: fiel, mudou o sentido, ou dúvida. O registro vai para o repositório antes de eu rodar o código novo nelas.

## Critérios

1. **Reescritas fiéis reprovadas:** caem pela metade ou mais.
2. **Reescritas que mudaram o sentido:** nenhuma passa a sair sem alerta. As que descem de reprovada para pergunta são publicadas uma a uma e ficam em até 20% delas.
3. **Trocas e perdas colocadas de propósito** (os casos da C3 e os invariantes): nenhuma deixa de ser apontada, e até 2% descem de reprovada para pergunta.
4. **R9 e suítes semânticas:** nenhuma linha perdida, nenhum caso a menos.
5. **Citação entre parágrafos (C1):** a conferência dela é feita com o código da C1; no fim, o código final repete a medida e nada pode piorar.

Falhou um, a mudança sai. No máximo duas tentativas, a segunda com textos novos.
