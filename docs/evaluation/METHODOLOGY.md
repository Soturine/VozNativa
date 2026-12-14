# Metodologia: capacidade antes de mecanismo

Princípios permanentes de avaliação e de evolução do VozNativa, adotados na v0.11.0 (adendo do mantenedor de 08/12/2026). Valem para esta versão e para as próximas. Complementam a [política de generalização e anti-overfitting](../engineering/ENGINEERING_PROFILE.md#política-de-generalização-e-anti-overfitting-v070), que continua em vigor.

O objetivo é melhorar o que o VozNativa realmente faz por quem escreve: fidelidade, atendimento ao pedido, qualidade da língua, respeito à voz e à variedade, generalização, autonomia do agente, custo e desempenho. Quantidade de testes, de regras, de funcionalidades ou um benchmark isolado aprovado não são objetivo e não contam como evidência de melhoria.

## 1. Auditar a capacidade, não só a implementação

Para cada teste, eval, regra, heurística, contrato e componente, perguntar separadamente:

1. O teste comprova o que afirma? (oráculo, controle negativo, mutante que ele deveria matar)
2. O comportamento exigido continua desejável?
3. A implementação testada é necessária?
4. Existe abordagem mais simples, mais geral ou nativa do agente que entregue o mesmo?
5. O teste impede alternativas igualmente válidas (outra resposta certa, outra trajetória, outra ferramenta)?
6. O teste protege uma capacidade real ou congela uma decisão arquitetural histórica?

Um teste forte sobre uma implementação inadequada não justifica manter a implementação.

## 2. Contratos que ficam e decisões que podem mudar

Ficam: contratos públicos (CLI, formatos, códigos de saída documentados), invariantes objetivos (valor protegido trocado não passa em silêncio; sem juiz, suspeita vira revisão, nunca aceitação), segurança, privacidade e as capacidades que o produto promete.

Não é regressão, por si só: trocar uma heurística por julgamento contextual do agente; mudar a trajetória de execução; usar outras ferramentas; remover etapas; produzir resposta diferente e igualmente válida; simplificar ou substituir componentes internos.

Quando um teste antigo está preso a uma implementação inadequada, ele é substituído por uma avaliação da capacidade, preservando o histórico e os critérios legítimos e sem afrouxar a qualificação para aprovar a candidata. A substituição fica registrada com o motivo.

Testes novos dizem, no docstring, se protegem **capacidade** (qualquer mecanismo que a entregue passa) ou **mecanismo** (justificativa de por que o mecanismo em si é contrato).

## 3. Antes de corrigir um falso positivo

Não se corrige automaticamente cada falso positivo com uma heurística nova. Antes, comparar e registrar:

| Opção | Pergunta |
|---|---|
| manter | o alerta está certo na maioria dos casos medidos e o custo do erro é baixo? |
| generalizar | o defeito é um caso de uma regra que já existe (mesma ideia, outro tipo ou forma)? |
| simplificar | a regra pode perder especificidade em vez de ganhar? |
| substituir | outro sinal, mais geral, responde a mesma pergunta? |
| remover | o componente entrega algo que o agente não entregaria sem ele? |
| delegar | o caso pede leitura de contexto? Então o alerta vira pergunta para o juiz ou o revisor |

Sinais de alerta numa correção: lista fechada nova ou ampliada a partir da amostra, exceção específica, limiar escolhido sem medição, taxonomia mais estreita que o fenômeno, dependência de trajetória, duplicação de algo que o agente já faz, mais chamadas, tokens ou latência.

**Exemplo trabalhado (v0.11, V011-GAP-36).** No conjunto prospectivo 3, corrigir "concerteza" → "com certeza" reprovou como certeza acrescentada (crítico). A primeira correção feita foi uma regra de distância de grafia (uma edição, duas a partir de oito letras), ajustada a esse caso. Comparada com as opções registradas na auditoria, ela foi descartada: o mesmo mecanismo (o original já dizia a modalidade numa forma fora da lista) explicava os 8 acréscimos aceitáveis dos rótulos de desenvolvimento, e nenhuma lista o cobre. A decisão da auditoria foi **simplificar e delegar**: acréscimo de marcador modal passaria a pergunta ao juiz, retirada continuaria reprovando; a regra perdia especificidade em vez de ganhar. **Essa simplificação não está ativa:** fazia falhar o caso congelado `mod-006` ("suporta" → "provavelmente suporta", que precisa reprovar) e foi revertida no fechamento da v0.11 (`c9b729c`), porque um critério congelado não perde piso. O exemplo vale pelas duas lições: comparar as opções antes de acrescentar regra, e conferir a mudança contra os pisos congelados antes de dá-la como feita. Estado atual em [`docs/releases/v0.12/`](../releases/v0.12/PLAN.md).

## 4. Qualificar a flexibilidade

Além de proteções, a qualificação mede, separadamente:

- respostas e estratégias diferentes igualmente válidas (o oráculo aceita mais de uma);
- situações e fenômenos fora das regras e dos dados (tarefas prospectivas congeladas antes, de outro gênero, época, região, tema e estilo);
- variantes linguísticas legítimas preservadas (regionalismo, oralidade pedida, grafia de época quando pedida);
- escolha de método e ferramenta conforme o contexto, e investigação de conhecimento desconhecido;
- não editar quando o texto já está adequado, e editar a fundo quando autorizado e necessário.

Métricas separadas, nunca somadas: falso bloqueio (pedido legítimo recusado ou original devolvido), alteração indevida, qualidade da língua, atendimento ao pedido, fidelidade, generalização, autonomia, custo e desempenho. Cada número traz amostra, origem (interna ou independente) e se o conjunto ajudou a desenhar a regra medida.

## 5. Comparar arquiteturas

Ablações entre agente puro, agente com Skill, engine determinístico, engine com juiz, arquitetura híbrida e versões simplificadas, no mesmo conjunto, com custo e latência. Não se presume que um componente a mais aumenta a inteligência: procura-se o menor conjunto de mecanismos que entrega a qualidade necessária sem perder proteções legítimas. Resultado desfavorável fica registrado como desfavorável.

As ferramentas de garantia (Assertiva, Derivanta Framework e Engine) são usadas também para auditar a rigidez dos próprios testes, evals, decisões arquiteturais e mecanismos de avaliação, não só o código do produto.

## 6. Integridade experimental

- Conjunto prospectivo congelado antes de qualquer execução; o autor das tarefas e do código sendo o mesmo, ele é **interno**, nunca holdout independente.
- Um caso que originou uma regra não conta como evidência fora da amostra para essa regra.
- Juiz de modelo é modelo; revisão humana fica `NOT_RUN` até acontecer.
- Nenhum resultado é fabricado; nenhuma superioridade é declarada sem evidência que a sustente.
