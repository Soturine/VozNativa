# Consolidação da v0.24: plano

Escrito em 24/12/2026, depois de o mantenedor ampliar o mandato da rodada e **antes** de cada correção abaixo, menos a F1, que já estava em `efa5889` sem medida em texto não lido. Não muda [PLAN.md](PLAN.md) nem [PLAN_2.md](PLAN_2.md): a crase continua decidida pela segunda conferência.

## O que entra e por quê

Vale o critério de entrada da rodada: furo de fidelidade, furo de privacidade, correção automática que estraga texto certo ou padrão com três ou mais casos.

| ID | Problema reproduzido | Causa |
|---|---|---|
| F1 | trecho apagado no começo ou no fim do texto passa sem aviso (29 de 30 silêncios em 2.008 cortes) | o alinhamento exigia vizinho dos dois lados |
| F2 | "0x1F" trocado por "0x2F", ou apagado, passa sem aviso; "0x10" e "0xFF" não passam | literal hexadecimal que mistura algarismo e letra não é lido como trecho protegido |
| F3 | a redação deixa passar JWT, `GITHUB_TOKEN=…`, chave em JSON, senha em URL, `Basic`, chave PEM e tokens de GitLab, npm, PyPI, Hugging Face e Stripe; deixa passar o texto do usuário quando muda a caixa, o espaço ou as aspas, ou quando ele vem cortado | lista curta de formatos; comparação literal da frase inteira |
| F4 | registro de 1928 contaria como uso atual até 2029, e um pedido de "século XX" não o leria | "histórico" é calculado pelo relógio (ano corrente menos 100) |
| F5 | o atlas só tem um conjunto anterior a 1994 (1889) | faltam fontes |

## O que não entra

| Item | Decisão |
|---|---|
| "Deus as pessoa ama" | continua a perda aceita na v0.23, salvo se a forma aparecer nos textos já lidos |
| "(Coturnix coturnix)" no começo da frase | é só informação, sem correção automática: não estraga texto |
| placar, dimensão e "4x4" | sondados: trocas e inversões são apontadas, e "3x4" → "3 x 4" não é. Sem defeito |

## Critérios

**F1.** `a26ea4a` contra o código novo, em texto que a F1 nunca mediu (`news-twelfth`, `science-2025b`, `crase-science`): menos cortes silenciosos que antes, nenhuma linha de R9 perdida e nenhum alerta novo em texto idêntico ou em reescrita fiel da suíte.

**F2.** Troca, sumiço e acréscimo de hexadecimal são apontados. Nos textos de desenvolvimento, nenhum trecho protegido muda fora dos hexadecimais.

**F3.** Os segredos sintéticos da sonda deixam de vazar. Controle: nenhuma máscara em prosa publicada (corpora de desenvolvimento), e o portão de privacidade continua passando na árvore do repositório sem exceção nova.

**F4.** A classificação dá o mesmo resultado com o relógio em 2026, 2030 e 2100. Um pedido sem período, "atual" ou "2014" responde o mesmo que antes. Um pedido só lê registro histórico se o período pedido se sobrepõe a ele ou também é antigo.

**F5.** Só entra fonte em domínio público no Brasil, com a data de morte do autor conferida. Onde há duas digitalizações, o verbete precisa concordar nas duas; onde há uma, o limite é declarado no conjunto. O sentido é escrito pelo projeto. Ficam de fora plantas, animais, povos e termos que nomeiam pessoas por raça. Registro de dicionário nunca vira opção de troca.

Máximo de duas tentativas por hipótese. O que falhar sai da candidata e fica registrado.

> **Nota de 24/12/2026.** O controle da F3 dizia que o portão "continua passando na árvore". Com `--tree` ele nunca passou: acusa as credenciais, os caminhos e os e-mails fictícios dos testes. O controle válido é outro: o que os formatos novos acusam a mais na árvore. Resultado: um item, a chave fictícia de um teste antigo.

## Tarefas ao vivo (F7), congeladas antes da primeira sessão

Seis pedidos sintéticos em [`evals/v024/live_tasks.json`](../../../evals/v024/live_tasks.json), uma sessão cada, com a Skill de `f72bfa6` e sem Skill, no modelo `haiku`, por `scripts/v014_live_campaign.py` (12 sessões). Sessão que falhar fica `NOT_RUN` com o motivo; nenhuma é refeita para escolher resultado.

Leitura, só descritiva (`MEASURED_SMALL`):
- a Skill é acionada nos quatro pedidos de texto e **não** é acionada nos dois que não são ("some os valores", "corrija a função");
- `L24-good`, `L24-no-evidence` e `L24-period` terminam com o texto igual ao original;
- `L24-crase` corrige "à partir" e "Houveram" e mantém "à titular".

Média com "2500" escrito "2.500" conta como acerto na leitura, porque a checagem automática é literal.

## B4, condensação

Não há terceira campanha. O bloco que dá ao redator licença para generalizar foi rejeitado na v0.11 (A-33: 5,5 erros críticos em 10 contra 1 em 10 no engine), e o que manda não mudar o que fica deu `INCONCLUSIVE` na v0.13, com braços de 13 e 12 críticos em 24 e mais fatos necessários omitidos (8 contra 0). São as duas tentativas que o mandato permite. O bloco fica `NOT_ADOPTED`; o contrato de condensação do gate e do juiz continua como está. Só um conjunto novo com juízes humanos reabre a questão.

### Leitura da primeira série e segunda série

As 12 sessões terminaram com a entrega certa nos dois braços. A Skill não foi acionada nos dois pedidos que não são dela, mas só em 2 dos 4 pedidos de texto: faltou em "confira se há palavra que não combina com a época e o lugar" e, pela ferramenta própria, em "troque pelas palavras do Distrito Federal". **O critério de acionamento falhou.** A descrição da Skill não falava de época nem de região; passa a falar.

Segunda e última tentativa, com quatro pedidos novos em [`evals/v024/live_tasks_2.json`](../../../evals/v024/live_tasks_2.json), só com a candidata: acionar em `L25-period` e `L25-region`, não acionar em `L25-history` e `L25-table`. Se falhar, a limitação fica registrada e a descrição nova só permanece se não acionar onde não deve.

**F9, achado na sessão `L24-crase`.** Ao corrigir "começa à partir de" para "começa a partir de", o `compare` apontou duas mudanças graves que não existem. "Começa a partir de" era lido como "começar a partir", o que também escondia o limite inferior; e "começou à falar" não era lido como "começou a falar". Critério: a correção da crase não gera alerta; a perda do limite continua apontada; erros injetados e R9 não perdem linha nos textos de desenvolvimento nem em `news-twelfth`.

**Resultado da segunda série.** `L25-period` e `L25-region` acionaram a Skill, e `L25-table` não. `L25-history`, uma pergunta de história, também acionou, sem dano na entrega. Pela regra acima, **a descrição volta ao que era**. O pedido que o script acrescenta a toda sessão ("grave a versão final em final.txt") pode ter pesado, mas isso não foi medido e não muda a decisão. Limitação registrada: em pedido só de época ou de região, a Skill pode não ser acionada; citá-la pelo nome resolve.
