# Auditoria da v0.84

## O problema

Quem pergunta o que zera a redação de uma prova precisa da regra daquela prova e daquele ano. A v0.81 tinha Enem, Encceja, Fuvest e Unicamp. Para as outras, o programa só podia dizer que não sabia.

## O que muda

- **Mais provas:** Unesp (2024 a 2026), UERJ (2025 a 2027), UFRGS (2025 a 2027), UFSC (2026 e 2027), UnB e UFMS (2027), a 2ª fase da OAB, o CPNU 2, a Polícia Legislativa da Câmara e a Fundação Florestal. Cada uma traz o endereço oficial, o dia da leitura e o `sha256` do arquivo lido.
- **Página curta:** `standards list --plain` diz que provas e anos existem, e `rubric --plain` separa o que dá zero, o que tira ponto e o que só se avalia lendo.
- **Unicamp:** perguntar pelo ano da prova respondia que não havia regra. Agora responde.
- O relatório em JSON mostra o peso oficial de cada critério (`weight`).

O guia é [Regras de provas e manuais](../../guide/STANDARDS.md).

## Resultado

Dez perguntas novas, três vezes cada, ao mesmo agente (Sonnet):

| | Sem a Skill, sem web | Sem a Skill, com web | Com a Skill |
|---|---|---|---|
| respostas certas | 6 de 30 | 14 de 30 | 30 de 30 |

Com a web, o agente esbarra em sites de cursinho que divergem entre si e em PDF que não consegue ler. O edital registrado resolve isso.

**Correção à v0.81:** aquela tabela (8 contra 17 de 18) também comparava com um agente sem acesso à web, e não dizia isso. A nota foi acrescentada lá.

## Limites

- **As dez perguntas são sobre documentos que estão registrados.** Fora deles, a Skill só diz que não tem a regra.
- **A pessoa precisa chamar a Skill pelo nome,** ou já estar nela. A descrição que faria isso sozinha reprovou na v0.81.
- As regras aparecem em inglês na página em português, porque foram registradas assim. O agente traduz, e em 2 das 30 respostas escapou uma expressão em inglês.
- Li e resumi cada documento sozinho, e li as respostas também. Ninguém de fora conferiu.
- Faltam o Enem de 1998 a 2012, 2014, 2015 e 2021 e a Unesp 2027.
