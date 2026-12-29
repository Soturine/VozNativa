# Auditoria da v0.81

## O problema

A regra de uma prova muda de um ano para outro, e quem responde de memória mistura os anos. O registro do VozNativa tinha só o nome da cartilha do Enem de 2025, parte da de 2026 e as instruções de uma revista. Quem perguntasse sobre 2019 recebia "nenhuma edição valia nessa data".

## O que muda

- **Onze edições da redação do Enem** (2013, 2016 a 2020, 2022 a 2026), Encceja 2026, Fuvest 2027, diretrizes da Unicamp, e os manuais da UFMG, UFPR, UFRJ e UFV. Cada uma tem o endereço oficial, o dia da leitura e o `sha256` do arquivo lido.
- **Basta o ano:** `rubric redacao.txt --document-type redacao-enem --event-year 2019`.
- **`standards changes`** mostra o que entrou, saiu ou mudou entre duas edições.
- **`--own <pasta>`** lê o manual do curso junto com os registrados. Ele só fica no lugar de outro se a pessoa disser.
- Cada causa de nota zero diz se zera a redação inteira.
- **Início mais rápido:** cada comando carrega só o que usa. Uma comparação curta foi de 464 para 321 milissegundos, e `standards list`, de 384 para 230 (mediana de três, na mesma máquina).

O guia é [Regras de provas e manuais](../../guide/STANDARDS.md).

## Resultado

Fiz ao agente (Sonnet) seis perguntas novas sobre provas e TCC, três vezes cada, e li as respostas ao lado da regra registrada:

| | Sem a Skill | Com a Skill |
|---|---|---|
| respostas certas | 8 de 18 | 17 de 18 |

Nessas sessões a Skill tinha uma descrição que cita provas. **Essa descrição não entrou.** Com ela, os pedidos apressados que chamam a Skill caíram de 87 para 83 em 96, mais que os 2 pontos combinados. Uma descrição anterior já tinha reprovado (73 contra 86). Fica a da v0.80.

Na prática: quem chama a Skill pelo nome, ou já está nela, recebe a regra do ano certo. Quem só pergunta "o que zera no Enem?" ainda pode receber uma resposta de memória: com a descrição que fica, a ferramenta foi chamada em 5 de 18 perguntas desse tipo.

## Limites

- **Nota de 29/12/2026:** nas sessões sem a Skill, a busca na web estava bloqueada. A comparação justa, com a web liberada, foi feita na [v0.84](../v0.84/AUDIT.md#resultado).
- Li e resumi cada documento sozinho. Ninguém de fora conferiu.
- Faltam o Enem de 1998 a 2012, 2014, 2015 e 2021, a Vunesp, a UERJ e os concursos. O programa diz que não tem a regra e não usa a de outro ano.
- Não há nota, nem estimativa dela.
- Curso e programa de pós-graduação podem ter regras próprias, que vêm antes da do sistema de bibliotecas.
- As respostas foram lidas por quem escreveu as perguntas.

## Decisão que cabe ao mantenedor

Trocar a descrição para citar provas ganha perguntas de prova (de 5 em 18 para todas as 18, em conjuntos diferentes) e pode perder alguns pedidos apressados (4 em 96, que também pode ser acaso). A regra combinada antes de medir disse não.
