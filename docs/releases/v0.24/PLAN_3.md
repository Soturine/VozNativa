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
