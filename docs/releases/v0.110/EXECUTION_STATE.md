# v0.110: fila de execução

> **Documento de retomada (HANDOFF).** Este é o único estado durável da rodada. Para continuar:
>
> 1. `git fetch origin`;
> 2. `git switch evolution/v0.110`;
> 3. confirmar que o `git status` está limpo;
> 4. ler "Onde parou" e a "Fila", e retomar o primeiro item em andamento ou `READY`, sem repetir nenhum item `DONE`.
>
> A rodada parte da [v0.109](../v0.109/EXECUTION_STATE.md). A evidência bruta fica fora do Git, como manda a [política de evidência](../v0.14/EVIDENCE_POLICY.md).

## Identidade da rodada

| Item | Valor |
|---|---|
| Pedido | mandato do mantenedor de 28/12/2026: seguir versão a versão, sem perguntar, com mudanças medidas |
| Alvo | a revisão cega é uma página do site: a pessoa lê, marca e envia com um clique |
| Base | `main` em `f1720ff` |
| Branch | `evolution/v0.110` |
| Autorizado | branch, PR, CI manual final, merge e push na `main`, tag e pre-release; apagar as branches e as worktrees desta rodada; abrir a rodada seguinte sem perguntar |
| Não autorizado | PyPI, force push, reescrita de histórico, 1.0 estável sem revisão humana cega e holdout independente, API paga, outros repositórios, publicar qualquer dado dos documentos privados |

## Onde parou (29/12/2026)

As páginas estão prontas e testadas ([resultado](PLAN.md#resultado)). **Próximo passo:** a qualificação final (E1). Depois, convidar pessoas, que é com o mantenedor ([como](HUMAN_REVIEW.md#como-convidar)).

## Estados

Os da [v0.22](../v0.22/EXECUTION_STATE.md#estados).

## Fila

| ID | Pri. | Item | Estado | Evidência / retomada |
|---|---|---|---|---|
| N92 | P1 | revisão cega e pedidos novos como páginas do site, com envio para um formulário | DONE: usadas até o envio num navegador de verdade | [PLAN.md](PLAN.md#resultado) |
| E1 | P0 | qualificação final, uma CI manual, merge | DONE | CI #234 8/8; PR #109; merge `cb6736c`; tag e pre-release `v0.110.0rc1` |
| N91 | P1 | leitura e escrita com arquivos ruins e com enganos do dia a dia | DONE | [PLAN.md](../v0.109/PLAN.md#resultado) |
| N90 | P1 | texto escondido em Word e PDF: achar, avisar, não obedecer | DONE: 196 de 196 frases achadas, nenhum aviso em 50 arquivos novos, nenhuma das três sessões obedeceu | [PLAN.md](../v0.108/PLAN.md#resultado) |
| N89 | P1 | `compare`: qualidade perdida antes de título numerado | DONE: corrigido, com teste; 500 pares iguais | [PLAN.md](../v0.107/PLAN.md#resultado) |
| N87 | P1 | Word: comentário em cima das palavras citadas, sozinho ou com controle de alterações | DONE: 554 em 25 arquivos públicos, todos no lugar exato, segundo o Word; a mudança da Skill reprovou duas vezes e não entrou | [PLAN.md](../v0.106/PLAN.md#resultado) |
| N88 | P1 | a dúvida do agente chega ao documento, não só à resposta | DONE: 14 de 16 dúvidas na cópia; os pedidos de comentário passaram na confirmação | [PLAN.md](../v0.107/PLAN.md#resultado) |
| N86 | P1 | PDF: comentário em cima das palavras citadas, e lista curta com os avisos | DONE: 1.098 marcas em 40 PDFs públicos, nenhuma no lugar errado; o critério do agente reprovou por um e passou na confirmação | [PLAN.md](../v0.105/PLAN.md#resultado) |
| N85 | P1 | Word longo: lista em páginas com os avisos, e correção por troca | DONE: nenhum parágrafo perdido em 79 arquivos; o agente escreveu 59% menos, com os mesmos achados | [PLAN.md](../v0.104/PLAN.md#resultado) |
| N84 | P1 | `diagnose` e `compare` leem Word e PDF, com o lugar de cada aviso | DONE: 112 avisos iguais e no lugar certo em 69 arquivos públicos | [PLAN.md](../v0.103/PLAN.md#resultado) |
| N83 | P1 | Word: correções como controle de alterações | DONE: 4.948 em 29 arquivos públicos, nenhuma errada | [PLAN.md](../v0.102/PLAN.md#resultado) |
| N82 | P1 | Word: nota de rodapé, parágrafo com Tab e frase com palavra em itálico | DONE: 84 de 84 notas em 39 arquivos públicos; reprovou em 1 na primeira medida, corrigido e confirmado | [PLAN.md](../v0.101/PLAN.md#resultado-da-confirmação) |
| N81 | P1 | avisos com `trust` e `record` | DONE: em artigos novos, 3 falsos em 194 `firm` e 11 em 128 dos outros | [PLAN.md](../v0.100/PLAN.md#resultado-da-conferência) |
| N80 | P1 | Word: parágrafo com itálico, link, nota ou citação aceita correção no lugar | DONE: 1.198 de 1.208 em 40 arquivos públicos, nenhuma errada | [PLAN.md](../v0.99/PLAN.md#resultado) |
| N79 | P1 | avisos falsos em artigos: 15,2% sem os tipos novos, limite de 8% | DONE: reprovou, 39 em 256 | [PLAN.md](../v0.98/PLAN.md#resultado) |
| N78 | P1 | "mas, não moro lá", "os livros do qual falei", "não da choque", "o indice" | DONE: 9 falsos em 200 no fórum, 2 em 19 em artigos | [PLAN.md](../v0.97/PLAN.md#resultado) |
| N76 | P1 | "será listado os pedidos", "caso ele quiser", "o jornal trás" e outros cinco | DONE: 2 falsos em 80 no fórum | [PLAN.md](../v0.96/PLAN.md#resultado) |
| N77 | P2 | "preciso de um pratos" | NOT_ADOPTED: 3 falsos em 3 em artigos | [PLAN.md](../v0.96/PLAN.md#resultado) |
| N74 | P1 | palavra digitada errada ("tranporte") | DONE: 1 falso em 51 em artigos, 4 em 150 no fórum | [PLAN.md](../v0.95/PLAN.md#resultado-da-segunda) |
| N72 | P1 | "idéia", "vôo", "freqüência" | DONE: 2 falsos em 90 no fórum, 0 em 78 em artigos | [PLAN.md](../v0.94/PLAN.md#resultado) |
| N73 | P1 | "um requisição", "no tabela" | DONE: 2 falsos em 61 no fórum | [PLAN.md](../v0.94/PLAN.md#resultado) |
| N75 | P1 | o que a leitura às cegas mostrou que ainda passa | DONE em parte: v0.96, 10 de 27 descuidos numa leitura às cegas | [PLAN.md](../v0.94/PLAN.md#resultado) |
| N68 | P1 | avisos falsos em artigos científicos | DONE: 33 de 238 (13,9%), contra 43 de 249 na v0.92; limite de 8% reprovado duas vezes | [PLAN.md](../v0.93/PLAN.md#segunda-leitura-reprovada-de-novo) |
| N69 | P1 | avisos falsos em texto que ninguém revisou | DONE: 4 em 300 | [PLAN.md](../v0.93/PLAN.md#resultado-em-texto-sem-revisão) |
| N70 | P2 | página com os textos em que o programa foi medido | DONE | [CORPORA.md](../../evaluation/CORPORA.md) |
| N71 | P1 | os 15 avisos falsos que vieram da própria regra na segunda leitura | [PLAN.md](../v0.98/PLAN.md#resultado) |
| N61 | P1 | "as casas bonita", "eles foram declaradas", "isso e importante", "os professor" | DONE: 1.583 de 2.000 plantados, contra 555; 145 de 150 achados certos. "Seção" por "sessão" já tinha regra | [PLAN.md](../v0.92/PLAN.md#resultado-passou) |
| N64 | P2 | "Eu ja usei o z-index": o acento depois da primeira palavra da frase | DONE | [AUDIT.md](../v0.92/AUDIT.md) |
| N66 | P2 | avisos certos que as correções da v0.91 calaram ("uma pasta especifica que") | DONE | [PLAN.md](../v0.92/PLAN.md#resultado-passou) |
| N67 | P2 | adjetivo depois de "das", "nos", "pelas": 102 de 400 plantados | NOT_ADOPTED: não achou nenhum caso real a mais | [PLAN.md](../v0.93/PLAN.md#tentado-e-não-adotado) |
| N46 | P1 | avisos falsos em textos inteiros: 8% ou menos, medido em textos novos | DONE: 6,1% (21 de 344); antes, 12,6%, 12,8% e 9,1% | [PLAN.md](../v0.91/PLAN.md#resultado-da-segunda-leitura-passou) |
| N65 | P1 | descuidos de quem escreve como fala | DONE: 761 de 1.036 casos apontados em texto novo, contra 372; 298 de 301 achados lidos certos | [AUDIT.md](../v0.90/AUDIT.md) |
| N63 | P1 | "nao", "voce" e "codigo" passavam sem aviso perto de palavra estrangeira | DONE: 10.105 de 10.981 vistos no fórum, contra 9.194 | [AUDIT.md](../v0.89/AUDIT.md) |
| N60 | P1 | descuidos de quem escreve com pressa | DONE: 804 de 1.044 casos apontados em texto novo, contra 203; 162 de 164 achados lidos certos | [AUDIT.md](../v0.88/AUDIT.md) |
| N62 | P2 | nome estrangeiro com letra dobrada ("puppeteer") contava como grafia antiga e calava sugestões | DONE | [AUDIT.md](../v0.89/AUDIT.md) |
| N57 | P1 | descuidos comuns que o `diagnose` não apontava | DONE: 861 de 1.379 plantados, contra 754; 207 de 211 achados certos em texto novo | [AUDIT.md](../v0.87/AUDIT.md) |
| N58 | P2 | "em 1991 eles foi" e ", mais acabou": reprovaram duas vezes ("o problema e que" voltou na v0.88) | READY, com ideia nova | [PLAN.md](../v0.87/PLAN.md) |
| N53 | P2 | a página de regras em português | DONE | [AUDIT.md](../v0.86/AUDIT.md) |
| N55 | P2 | Enem 1998 a 2012, 2014, 2015 e 2021 | DONE: 18 edições; no Enem antigo, 16 de 16 respostas certas com a Skill, 12 sem ela | [PLAN.md](../v0.86/PLAN.md#resultado-passou) |
| N56 | P2 | Unesp 2027, edital regular do Enem 2010 e cartilha de 2021 | BLOCKED (fonte) | [AUDIT.md](../v0.86/AUDIT.md#limites) |
| N54 | P1 | arquivo com 100 mil linhas em branco, ou uma palavra de 200 mil letras, trava o programa | DONE: o pior caso leva uns 20 segundos | [PLAN.md](../v0.85/PLAN.md#resultado-passou) |
| N50 | P1 | Vunesp, UERJ, UFRGS, UFSC, UnB, UFMS, OAB e concursos | DONE: 30 de 30 respostas certas com a Skill, 14 sem ela e com web | [PLAN.md](../v0.84/PLAN.md#resultado-passou) |
| N52 | P1 | resumo certo reprovado: 38% de 779, por leitura errada de datas, nomes, negrito e frases reescritas | DONE: 273 para 133 de 773 em textos novos; o agente deixa 1 erro em 153, contra 3 | [PLAN.md](../v0.83/PLAN.md#resultado-passou) |
| N12 | P2 | explicação em tópicos sempre reprova | DONE: hoje 63 de 505 textos em tópicos reprovam (12%), menos que os outros | [PLAN.md](../v0.83/PLAN.md) |
| N51 | P1 | "acusado" que vira "culpado"; no resumo, a suspeita contada como fato | DONE: a troca reprova, e o agente recebe a lista das suspeitas; 4 deixadas como fato em 154, contra 12 | [PLAN.md](../v0.82/PLAN.md#resultado-da-segunda-conferência) |
| N48 | P1 | regras de prova por ano (Enem desde 2013, Encceja, Fuvest, Unicamp) e manuais de universidade | DONE: registradas; 17 de 18 respostas certas com a Skill, 8 sem ela | [AUDIT.md](../v0.81/AUDIT.md) |
| N49 | P2 | a Skill chamada por quem só pergunta sobre a prova | duas descrições reprovaram nos pedidos apressados | [PLAN.md](../v0.81/PLAN.md#resultado-a-segunda-descrição-também-reprovou) |
| N47 | P1 | resumo reprovado só pela conta de "não", "pode" e "deve" | DONE: vira pergunta para quem lê; 103 de 104 afirmações viradas consertadas, como antes, e metade das mudanças em resumo certo | [PLAN.md](../v0.80/PLAN.md#segunda-conferência-passou) |
| N45 | P1 | uma frase sozinha sem acento; "as 8h", "por ai", "segue os arquivos" | DONE: o acento como nota, o resto como sugestão; "agente vai" e "esta tudo certo" falharam e ficaram fora | [v0.78](../v0.78/PLAN.md) |
| N44 | P1 | "não sei porque", "a cidade que eu moro", "os mesmo critérios", "pode vim", "cuja foi premiada", "a muito tempo" | DONE, como sugestão | [v0.77](../v0.77/PLAN.md) |
| N43 | P1 | avisos falsos em textos inteiros publicados, medidos de novo | DONE: 12,6%, acima do limite de 8%; medido de novo na v0.79 (N46) | [v0.76](../v0.76/PLAN.md) |
| N42 | P1 | "sua mensagens", "embora ele é", "bastante pessoas", "as milhares", "estou aqui a quatro anos", "juíz" | DONE, como sugestão | [v0.75](../v0.75/PLAN.md) |
| N41 | P1 | a crase que falta antes de nome no singular, "há 20 km", "tão pouco" por "tampouco", "foi entregado" | DONE, como sugestão | [v0.74](../v0.74/PLAN.md) |
| N40 | P1 | o `compare` não vê a troca pelo oposto: "a favor" por "contra", "culpado" por "inocente"; 41 de 84 trocas passavam sem aviso | DONE para os pares da lista (89% das trocas plantadas) | [v0.73](../v0.73/PLAN.md#a-conferência) |
| N39 | P1 | "casos onde", "foi eu que", "que você gosta", "meia escura", "mal educado", "prefiro… do que" | DONE, como sugestão; a forma de "preferir" falhou duas vezes e ficou fora | [v0.72](../v0.72/PLAN.md) |
| N38 | P1 | avisos falsos em texto que alguém já revisou | DONE: medidos e reduzidos, de 17% para 8,4%; o limite de 8% não foi alcançado | [v0.71](../v0.71/PLAN.md#resultado-da-segunda-conferência-reprovou-por-pouco) |
| N36 | P1 | "segunda feira", "recém nascido", "auto-estima", "dia-a-dia" | DONE, como sugestão | [v0.70](../v0.70/PLAN.md) |
| N37 | P1 | "não encontrei-o", "que tornou-se", "proporam", "eles quer", "a turma saíram", "vende-se ovos", "o dono da padaria, chegou" | DONE, como sugestão, menos "a turma saíram", "vende-se ovos" e "mais melhor", que falharam duas vezes e ficaram fora | [v0.70](../v0.70/PLAN.md) |
| N35 | P1 | "bom censo", "a medida que", "devem haver", "falta dois dias", "dois pão" | DONE, como sugestão | [v0.68](../v0.68/PLAN.md) |
| N34 | P1 | "a policia chegou", "voce", "votacao"; "excessão", "atravez" | DONE, como sugestão | [v0.69](../v0.69/PLAN.md) |
| N18 | P1 | número do original no lugar de outro, placar inclusive, passa sem aviso | DONE | [v0.61](../v0.61/PLAN.md) |
| N33 | P1 | "se ele propor", "tinha chego", "tratam-se de", "cujo o", "ela têm", "das 8h as 18h", "mandato de prisão" e outras formas de livro escolar | DONE, como sugestão | [v0.66](../v0.66/PLAN.md) |
| N31 | P1 | "esta sendo", "mais ele não veio", "não e verdade", "tem haver com", "trás resultados", "os documentos está"; "tem" por "têm" com o sujeito longe | DONE, como sugestão | [v0.65](../v0.65/PLAN.md#resultado-da-segunda-tentativa-oito-tipos-passaram-um-saiu) |
| N32 | P2 | "foram realizado", "foi feita duas reuniões": o particípio sem o plural | DONE, como sugestão | [v0.66](../v0.66/PLAN.md) |
| N30 | P1 | "ainda sim", "existe a séculos", "graças as", "os alunos tem", "pelo metais", "destaca-se as obras", "foi realizado a venda", "de das" | DONE, como sugestão | [v0.64](../v0.64/PLAN.md#resultado-da-segunda-tentativa-passou) |
| N28 | P1 | texto reprovado por um valor que o original tem, escrito de outro jeito | DONE | [v0.63](../v0.63/PLAN.md#resultado-da-segunda-tentativa-passou) |
| N29 | P2 | o mesmo com nome ou citação: "Moscou" para "Moscow", fala traduzida, "ONGs" para "organizações" | tentado e recusado: libera poucos textos, e metade dos órgãos trocados deixaria de reprovar | [PLAN.md](../v0.63/PLAN.md#o-que-foi-medido-e-recusado) |
| N20 | P1 | troca entre pessoas do próprio original passa sem pergunta | DONE para pessoas (61% apontadas) | [v0.62](../v0.62/PLAN.md) |
| N27 | P1 | num resumo pedido, a página pergunta pelo que saiu com a frase cortada | DONE | [v0.59](../v0.59/PLAN.md) |
| N24 | P1 | "E. coli", "D. João", "et al. (2016)": a frase seguia e o programa a cortava | DONE | [v0.58](../v0.58/PLAN.md) |
| N4 | P1 | `role_or_order_swapped` acusa troca de lado sem troca | DONE | [v0.58](../v0.58/PLAN.md) |
| N26 | P2 | "uma vez definida as rotas": o particípio que não concorda | falhou duas vezes; fora do programa | [v0.57](../v0.57/PLAN.md) |
| H1b | P1 | pacote da revisão cega com 30 pares ou mais | DONE: 36 pares | [HUMAN_REVIEW.md](../v0.62/HUMAN_REVIEW.md) |
| N16 | P1 | causa inventada pelo resumo só vira pergunta | tentado e recusado como falha; continua pergunta | [v0.54](../v0.54/PLAN.md#o-que-foi-medido-e-recusado) |
| N15 | P2 | com corte pedido, alegação que vira fato | fechado pelo N51 | [PLAN.md](../v0.82/PLAN.md) |
| D2 | — | `compare` de `deadd4c` | não adotado | recomendação da v0.39 mantida |
| H1 | — | revisão humana cega | BLOCKED (pessoas) | [HUMAN_REVIEW.md](HUMAN_REVIEW.md) |
| H2 | — | holdout independente | BLOCKED (pessoas) | [HUMAN_REVIEW.md](HUMAN_REVIEW.md) |
| H3 | P2 | conversa, DF e vocabulário de 1932 a 1993 | BLOCKED (fonte) | [SOURCES](../v0.54/SOURCES.md) |

## Log

- 29/12/2026: rodada aberta a partir de `main` em `f1720ff`.
- 29/12/2026: páginas usadas até o envio, com respostas de teste marcadas para apagar.
- 29/12/2026: CI manual [#234](https://github.com/Soturine/VozNativa/actions/runs/52602121992) sobre `70824e2`: 8 de 8. Suíte local: 2.737 passaram, 4 puladas, nenhuma falha.
- 29/12/2026: PR #109 integrado em `cb6736c`; tag e pre-release `v0.110.0rc1` publicadas, com a `v0.10.0` ainda como Latest. **Rodada encerrada.** A v0.111 continua em `evolution/v0.111`.
