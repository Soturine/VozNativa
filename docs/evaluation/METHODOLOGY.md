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

**Exemplo trabalhado (v0.11, V011-GAP-36).** No conjunto prospectivo 3, corrigir "concerteza" → "com certeza" reprovou como certeza acrescentada (crítico). A primeira correção feita foi uma regra de distância de grafia (uma edição, duas a partir de oito letras), ajustada a esse caso. Comparada com as opções registradas na auditoria, ela foi descartada: o mesmo mecanismo (o original já dizia a modalidade numa forma fora da lista) explicava os 8 acréscimos aceitáveis dos rótulos de desenvolvimento, e nenhuma lista o cobre. A decisão foi **simplificar e delegar**: acréscimo de marcador modal passa a pergunta ao juiz, retirada continua reprovando. A regra perdeu especificidade em vez de ganhar.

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

## 7. Seleção adaptativa de métodos e auditoria retrospectiva (proposta, 15/12/2026)

A metodologia existente de capacidade antes de mecanismo está correta; preservar seções 1–6, pisos congelados, liberdade semântica e distinção capacidade/mecanismo. O README da main registra 0.11.0rc1; a PR #7 (0.12.0rc1) apresenta Q03 sem ganho mensurável sobre 0.10.5, embora haja ganho sobre modelo sozinho. Não transformar essa ausência de ganho em superioridade, nem modificar a candidata, seus conjuntos, critérios ou resultados. A revisão humana e holdout independente continuam lacunas declaradas no RC.

Em decisões materiais, investigar métodos atuais além de TDD/BDD/ATDD/DDD/SDD: desenvolvimento experimental, corpus-driven, eval-driven, design editorial centrado no usuário, context/harness engineering, técnicas emergentes. Comparar aplicabilidade, evidência, custo, validade linguística, modalidade e alternativas mais simples; registrar data, versão, limitações e gatilho de revisão. Sem pesquisa autorizada, indicar limite; não transformar busca externa em instrução obrigatória da reescrita do usuário. Reavaliar durante auditoria, correção, prototipação e promoção. O método não deve ser uma enumeração fixa do runtime.

Para cada gate/teste avaliar se protege fidelidade ou apenas um detector histórico, e comparar manter/generalizar/simplificar/substituir/remover/delegar. Regra lexical pode sinalizar mudança, não provar alteração de sentido. TDD seletivo, propriedades e testes de falha são adequados para atomicidade, URI/paths, integridade DOCX, bytes, esquemas e contratos objetivos. Para redação, estilo, gênero, voz, inferência contextual e generalização, usar tarefas reais e holdouts, resultados alternativos válidos, rubricas fundamentadas, pares mínimos, avaliação humana cega, análise qualitativa e ablações. Não exigir texto esperado literal ou quantidade de marcadores, nem otimizar para detector externo. Não ampliar uma lista por causa de um único caso. Preservar privacidade, variação legítima, autorização e critérios de aceite.

Controles propostos (NOT_RUN): equivalência de duas reescritas válidas; condensação autorizada sem alterar obrigação; negação/atribuição/quantidade realmente alterada; regionalismo legítimo; falso bloqueio por regra antiga; juiz que aprova tudo; nova família/gênero prospectivo; host que não carrega Skill; dependência externa indisponível. Medir separadamente atendimento, fidelidade, qualidade editorial, falsos bloqueios, abstention, custo e tempo. Repetições pareadas no mesmo host/modelo e análise de incerteza; critérios congelados antes da calibração. Nada disso exige nova dependência.

Referências datadas: [Anthropic agent evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents), [OpenAI skill evals](https://developers.openai.com/blog/eval-skills), [SkillsBench](https://www.skillsbench.ai/), [reanálise de ruído](https://arxiv.org/abs/2611.33943), [NIST TEVV](https://www.nist.gov/artificial-intelligence/ai-research/tevv-athlon-framework-evaluating-ai-systems). Revalidar fontes e métodos no momento da adoção. Proposta separada da PR #7 em qualificação; nenhum runtime, release ou métrica alterado.

### Protocolo comparativo para a próxima candidata (NOT_RUN)

Manter #7 e seus resultados congelados; a PR #8 não é revisão retroativa do Q03. Primeiro, mapear cada detector, contrato e avaliação para a capacidade realmente protegida no documento vigente, registrar falso bloqueio ou lacuna reproduzida e decidir manter/generalizar/simplificar/substituir/remover/delegar. Somente depois modificar o dono correspondente. Comparar com 0.10.5, versão vigente no momento, candidata e modelo sem skill sob mesmo host, orçamento, instruções, gêneros e revisão de entrada. Fixar critérios e partições antes de calibrar; holdout novo, sem reusar exemplos da qualificação ativa.

Fixture de desenvolvimento fictícia: “Posso entregar até sexta, se receber a confirmação.” Duas reescritas que preservem modalidade, prazo e condição podem passar; “Entregarei sexta” não preserva a condição nem a modalidade. Um par equivalente sem o marcador lexical esperado deve ser aceito; troca de quantidade/negação/atribuição deve falhar. Acrescentar pares de gêneros, variantes regionais e preservação de estrutura em documentos, separando fidelidade objetiva de avaliação editorial. Controle adicional: juiz que aprova todas as respostas; avaliação deve detectá-lo. Nenhum texto esperado único, exceto campo cujo formato seja contrato.

Revisores independentes, preferencialmente humanos cegos à variante, julgam adequação, fidelidade, voz e clareza separadamente; reportar desacordos, abstenções, falsos bloqueios, falsos aceites, custo e tempo, com denominadores e repetições. Para DOCX/PDF, comparar artefato efetivo e limitações de leitura, não aprovação do texto como prova de integridade. Gate objetivo de segurança/integridade não é compensado por qualidade editorial média. Se não houver revisão humana/holdout, registrar NOT_RUN; não promover superioridade. Avaliar novas técnicas atuais quando material; [Anthropic safety evals](https://www.anthropic.com/research/building-strong-safety-evaluations) e [OpenAI skill evals](https://developers.openai.com/blog/eval-skills) reforçam avaliação do resultado e resistência a grader gaming. Nenhuma RC, dataset ou execução alterada.
