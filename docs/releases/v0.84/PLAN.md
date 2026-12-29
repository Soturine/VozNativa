# v0.84: a regra de mais provas, numa página curta

Quem treina para uma prova quer saber o que zera a redação **naquela** prova. Cada banca tem a sua regra, e ela muda de um ano para outro. A v0.81 registrou Enem, Encceja, Fuvest e Unicamp. Faltavam as outras.

## O que entra

| Prova | Edições | Documento lido |
|---|---|---|
| Unesp | 2024, 2025, 2026 | Manual do Candidato |
| UERJ | 2025, 2026, 2027 | edital do Exame Discursivo |
| UFRGS | 2025, 2026, 2027 | manual (2025) e editais |
| UFSC | 2026, 2027 | editais |
| UnB, UFMS | 2027 | edital e critérios de avaliação |
| 2ª fase da OAB | 46º, 47º e 48º Exame | editais, iguais nestes itens |
| CPNU 2, Polícia Legislativa da Câmara, Fundação Florestal | 2025 e 2026 | editais (FGV, Cebraspe, FCC) |

Ler os originais mostrou diferenças que ninguém adivinha: a Unesp passou a descontar texto curto em dois critérios em 2026; a UERJ passou a zerar por palavrão em 2026; fugir ao tema dá nota 100 na UFMS, e não zero.

**Dois consertos no caminho:**

- Perguntar pela Unicamp com o ano da prova respondia que não havia regra. Um documento sem ano próprio agora diz em que anos uma fonte oficial o usa (`event_years`), e só nesses vale.
- O agente lia 22 mil caracteres para saber que provas existem. `standards list --plain` diz o mesmo em menos de 3 mil, e `rubric --plain` separa o que dá zero do resto.

## Conferência

Dez perguntas novas, escritas antes de qualquer sessão, sobre as provas que entram. Três vezes cada, em sessões reais do Claude Code (Sonnet), com a Skill e sem ela. A pessoa chama a Skill pelo nome, porque a descrição que faria isso sozinha reprovou na v0.81. Leio as respostas sem saber de que lado vêm.

### Critérios, fixados antes de medir

1. Com a Skill, a ferramenta é consultada em pelo menos **90%** das sessões.
2. Com a Skill, pelo menos **80%** das respostas estão certas, e mais que sem ela.
3. Com a Skill, no máximo **1** resposta inventa regra que o documento não tem.
4. Cada edição registrada responde pelo seu ano, e ano sem documento fica sem regra (teste automático).
5. Os relatórios em JSON continuam iguais para as provas que já existiam, salvo o peso oficial, que passa a aparecer em cada critério.
6. A suíte inteira passa.

## Resultado: passou

| critério | limite | medido |
|---|---|---|
| 1. sessões com a Skill que consultam a ferramenta | 90% | **30 de 30** |
| 2. respostas certas com a Skill | 80%, e mais que sem ela | **30 de 30**; sem ela, 6 de 30 |
| 3. respostas com a Skill que inventam regra | no máximo 1 | **1**: "só uma palavra basta", sobre palavrão na UERJ 2027 |
| 4. cada edição responde pelo seu ano | teste automático | passa |
| 5. relatórios em JSON iguais, salvo o peso oficial | iguais | em 20 consultas, só a da Unicamp 2027 muda: é o conserto descrito acima |
| 6. suíte inteira | passa | passa |

**Uma medida que o plano não previa.** Nas sessões sem a Skill, a busca na web estava bloqueada, e 17 das 30 tentaram usá-la. Comparar com um agente sem internet favorece a Skill. Repeti as dez perguntas sem a Skill e com a web liberada: **14 de 30** certas, contando como certas as que acertam com ressalva. Essas eu li sabendo de onde vinham.

A leitura cega também não foi perfeita: as respostas com a Skill citam o documento, e isso as denuncia.

## O que isso não prova

As regras foram resumidas por mim, e ninguém de fora conferiu. Dez perguntas são poucas. Saber a regra não melhora a redação.
