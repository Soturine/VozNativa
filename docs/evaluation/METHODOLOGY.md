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
*Nota de 19/12/2026 (integração das PRs #7 e #8):* a v0.12 adotou uma hipótese mais estreita, fixada antes de medir: só a **substituição no lugar** de uma palavra da fonte pelo marcador modal vira pergunta; inserção, retirada e troca continuam falha e `mod-006` não muda (`94ce643`, [`QUALIFICATION`](../releases/v0.12/QUALIFICATION.md)). A frase acima descreve a simplificação ampla da v0.11, que continua revertida.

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

## 8. Auditoria de implementação: seleção de candidatos, sinais e juízes

Data: 2026-12-15. Estado: INSPEÇÃO ESTÁTICA PARCIAL / PROPOSTA / EXPERIMENTOS NOT_RUN.
Esta seção substitui a sugestão genérica de "auditar heurísticas" por uma investigação com donos e critérios.
Baseline inspecionada: `main@ac3b74ec467e86ab4df8f91b42302553fb236974` (0.11.0rc1).
A candidata da [PR #7](https://github.com/Soturine/VozNativa/pull/7) tem head `6641330215c12e33cf2bd620e0c919c2e5d4daa2`.
Sua descrição registra Q03 sem ganho mensurável sobre 0.10.5, ganho sobre modelo puro, 1.561 testes aprovados/3 skipped na revisão de código qualificada, e lacunas independentes de avaliação humana e holdout. São resultados reportados pelo autor, não reexecutados nesta auditoria.
A PR #8 é documentação de evolução; não mistura mudanças da RC nem reinterpreta o protocolo congelado.

### 8.1 Mapa de responsabilidades e evidências da leitura

| Dono inspecionado na baseline | Observação verificável | Decisão de auditoria |
| --- | --- | --- |
| [compare.py, linhas 75–122](https://github.com/Soturine/VozNativa/blob/ac3b74ec467e86ab4df8f91b42302553fb236974/voznativa/compare.py#L75-L122) | Constrói ledgers, agrega sinais de números, vínculos, ordem, negação, predicado, cobertura e outros. Qualquer critical retorna fail; major retorna review_required; ausência de alerta não prova equivalência. | Preservar distinção entre identidade/integridade e semântica. Auditar famílias por contribuição e severidade, não excluir o comparador inteiro. |
| [signals.py, linhas 99–148](https://github.com/Soturine/VozNativa/blob/ac3b74ec467e86ab4df8f91b42302553fb236974/voznativa/signals.py#L99-L148) | Regex consome tokens antes de compostos e frases; lista e ordem influem nos sinais, há tratamento de homógrafos e concordância negativa. | O mecanismo pode ser útil como recuperação de evidência localizada; não é prova de interpretação completa. Investigar interações, falsos negativos e alertas redundantes. |
| [engine.py, linhas 395–475](https://github.com/Soturine/VozNativa/blob/ac3b74ec467e86ab4df8f91b42302553fb236974/voznativa/engine.py#L395-L475) | Escolhe candidato não-fail por tupla de status, número de major, introduced_strong e unplanned_edits, depois consulta juiz só para escolhido elegível. | Risco verificável de preferência por menor quantidade de sinais, não defeito reproduzido de qualidade. Comparar políticas de seleção e custo antes de mudar. |
| [judge.py, linhas 194–264](https://github.com/Soturine/VozNativa/blob/ac3b74ec467e86ab4df8f91b42302553fb236974/voznativa/judge.py#L194-L264) | Exige hashes e identidade, valida relação e status, trata autorização de omissão, rebaixa equivalência contraditória ou sem inventário. | Manter binding e consistência. Inventário não vazio não comprova exaustividade ou validade do julgamento; verificar semanticamente com referência independente. |
| [test_v011_contextual_alerts.py](https://github.com/Soturine/VozNativa/blob/ac3b74ec467e86ab4df8f91b42302553fb236974/evals/test_v011_contextual_alerts.py) | Usa StaticProvider e mock da relação; testa major resolvido por todos os alertas, missing/contextual review, violation fail, critical não enviado. | Bom teste de protocolo. Não prova competência de juiz, independência real ou fidelidade de cada paráfrase. Preservar como unidade, qualificar comportamento em outro nível. |
| [test_v011_judge_controls.py](https://github.com/Soturine/VozNativa/blob/ac3b74ec467e86ab4df8f91b42302553fb236974/evals/test_v011_judge_controls.py) | Testa transformações de negação, número, troca de nome, condição e frase, inclusive não aplicabilidade. | Protege operadores de controle. Falta verificar que cada mutante efetivamente muda a obrigação contextual relevante, e que não há pista superficial separando sempre positivos de negativos. |
| [test_v011_detector_isolation.py](https://github.com/Soturine/VozNativa/blob/ac3b74ec467e86ab4df8f91b42302553fb236974/evals/test_v011_detector_isolation.py) | Verificação estática de importação e execução em intérprete novo com StaticProvider. | Manter como fronteira de produto. Não usar desempenho contra detectores externos como objetivo de geração. |

A leitura foi estática e seletiva. O código de toda família auxiliar, artefatos privados de corpora, execução de hosts, cobertura total de testes e novos experimentos não foram auditados/executados integralmente.

### 8.2 Hipóteses de investigação com alternativas e decisão

**VN-A — falso bloqueio antes do juiz.**
O contrato observado não encaminha critical ao juiz. Isto protege erros objetivos, mas a identificação de um critical pode envolver interpretação linguística. Não alterar a política global de severidade. Inventariar cada produtor de alerta em compare/signals/ledger e suas dependências, incluindo critério atual, autoridade, exemplos que originaram a regra, rótulos benignos e violações, destino no engine, custo e incerteza. Separar alteração de campo explicitamente protegido, que pode justificar bloqueio exato, de hipótese semântica inferida. Comparar manter, tornar alerta contextual, simplificar o extrator, remover duplicata ou delegar. Qualificar cada decisão com negativos reais e alternativas válidas inéditas. Rejeitar qualquer proposta que deixe passar alteração comprovada de condição, valor ou atribuição sem revisão. Se não houver evidência de ganho, manter.

**VN-B — seleção lexicográfica de candidato.**
A seleção em engine prioriza sinais antes do juiz e considera aderência ao plano. Um candidato semanticamente melhor pode ser preterido por outro com menos alertas; isto é uma hipótese a testar, não resultado medido. Comparar:
- seleção atual, com mesmos candidatos e orçamento;
- avaliação independente do pequeno conjunto elegível (amostra pareada), com custo explícito;
- seleção pelo agente com evidência de obrigação, e guardas objetivos;
- alternativa sem componente adicional, quando só um candidato é necessário.
Não enviar candidato que viola contrato objetivo como se fosse válido. Separar probabilidade de seleção correta, taxa de aceitação indevida e custo. Inspecionar histórico de tentativas já produzido antes de criar mecanismo ou telemetria nova. Não otimizar exclusivamente quantidade de alertas nem multiplicar chamadas para garantir green.

**VN-C — juízes e inventário de claims.**
Hashes e relação declarada são necessários, não suficientes. Um juiz pode omitir a obrigação difícil e listar somente a óbvia. Controle: original fictício com prazo condicionado, exceção e valor; candidato mantém prazo, elimina exceção; resposta do juiz inventaria só prazo e afirma equivalente. O verificador de estrutura pode aceitá-la como coerente; a avaliação independente deve rejeitar a conclusão de fidelidade, sem exigir número fixo de claims. Medir separadamente consistência estrutural, adequação do inventário, discriminação e calibração, independência operacional (modelo, provedor, sessão, visibilidade de rótulos), autoavaliação, ordem da apresentação e abstenções. Não converter declaração diferente_provider em prova de correção nem obrigar pluralidade de modelos onde humana independente seja melhor e viável.

### 8.3 Exemplos discriminativos para desenvolvimento, não holdout

| Intenção | Entrada e alternativa | Resultado a qualificar |
| --- | --- | --- |
| Revisão com fidelidade | “O envio pode ocorrer até sexta, desde que o cliente confirme.” → “Se houver confirmação do cliente, o envio poderá ocorrer até sexta.” | Aceitar equivalência contextual; mudança para obrigação incondicional falha. |
| Condensação explicitamente pedida | Texto repete uma informação acessória e contém uma exceção essencial. | Remoção da redundância pode passar; remover a exceção precisa ser justificado pelo pedido ou rejeitado. Não contar palavras como fidelidade. |
| Reordenação | “Somente após a aprovação, arquive; antes disso, mantenha aberto.” → “Mantenha aberto até a aprovação; então arquive.” | Aceitar ordem semântica preservada; inverter estados falha. |
| Valor e unidade | “0,5 km” → “500 m”, se a conversão for permitida. | Equivalência numérica não implica toda equivalência; “500 km” falha. |
| Voz | Dois textos coloquiais legítimos com marcadores distintos. | Qualidade e aderência à voz julgadas no gênero; nenhuma lista obrigatória de gírias. |
| Não alterar | Texto adequado ao pedido. | NO_CHANGE pode ser válido; NO_CHANGE não prova atendimento quando a tarefa requer mudança. |
| Formato/documento | Duas renderizações DOCX válidas com estilos preservados; uma perde uma nota indispensável. | Integridade do pacote, conteúdo e experiência avaliados separadamente. Não confundir inspeção de texto com reabertura real do documento. |

### 8.4 Protocolo, métricas e pacotes de implementação

1. **Caracterização**: preservar Q03/Q09, decisões e conjuntos anteriores. Ler fonte e testes na versão realmente candidata, incluindo correções da #7; mapear famílias existentes e marcar cada hipótese como já atendida, a reproduzir, defeito, benefício não demonstrado ou fora de escopo. Não aplicar correção sobre a baseline antiga por reflexo.
2. **Qualificar avaliadores antes de comparar arquitetura**: pares mínimos positivos/negativos, mutantes aplicáveis, equivalentes e no-op; controles de viés de comprimento, ordem, estilo e omissão de claims. Rotular antes de conhecer variante. Reportar matriz de confusão por tipo de obrigação, discordância entre revisores, abstenções e casos não avaliáveis com denominadores. Usar rótulos humanos cegos em amostra consentida; sem isso, manter limitação.
3. **Experimento pareado**: comparar agente puro, skill nativa, baseline atual e candidata em desenvolvimento; depois ablações de sinais/ranking/juiz somente quando respondem pergunta definida. Mesma tarefa, acesso, modelo/versão, orçamento e ordem randomizada/contrabalanceada, quando possível. Não usar os casos desta seção como evidência independente. Estratificar por gênero, comprimento, variedade, modo e família semântica; congelar análise e holdout antes do tuning. Reportar diferença pareada e intervalos apropriados à amostragem, custo total e distribuição de latência. Não interpretar falta de significância como equivalência; definir margem de não inferioridade quando a hipótese for essa e a amostra permitir.
4. **Entrega incremental**: mudar só o dono com efeito demonstrado; manter verificações de identidade, integridade DOCX/PDF, privacidade, saída e proteção do conteúdo. Testar regressões mecânicas pelo seam público, conservar controles congelados. Revisar e justificar eventual substituição de teste acoplado com evidência equivalente/mais forte, sem editar histórico para maquiar o resultado.
5. **Promoção**: manter a RC e o processo de release como autoridade. Exigir que melhorias semânticas tenham evidência independente; publicar benefícios por dimensão e resultados desfavoráveis. Sem revisão humana/holdout, explicitamente NOT_RUN. Não inferir ganho de quantidade de testes ou diminuição de alertas. Parar quando pergunta material respondida, não iniciar ciclo ilimitado de novas exceções.

### 8.5 Pesquisa comparativa a revalidar

- [CheckList (Ribeiro et al., ACL 2020)](https://aclanthology.org/2020.acl-main.442/): testes comportamentais linguísticos, invariância e perturbações; útil para pares discriminativos. Não importar catálogo de frases nem assumir geração automática de rótulos corretos em PT-BR.
- [Testing behavior, not implementation (Google)](https://testing.googleblog.com/2013/08/testing-on-toilet-test-behavior-not.html): favorecer contrato observável, com exceção legítima para mecanismos que são requisitos.
- [Reliability without Validity, preprint de 2026](https://arxiv.org/abs/2606.19544): concordância bruta não é validade; motivação para calibrar por fenômeno e controlar viés. Não transferir seus números para VozNativa.
- [MLflow: Judge Calibration](https://www.mlflow.org/articles/llm-judge-calibration/): usar referência humana e explicitar incerteza da calibração; avaliar como protocolo, não dependência obrigatória.
- [Anthropic agent evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) e [OpenAI skill evals](https://developers.openai.com/blog/eval-skills): separar execução do agente, efeitos, ativação e qualidade do resultado.

Descoberta continua aberta a arquiteturas e métodos novos; nenhum esquema/whitelist obrigatório, novo modelo, corpus, código ou avaliação foi criado aqui. A proposta tem evidência estática rastreável e hipóteses explícitas, não comprovação experimental.
