# VozNativa — requisitos, rastreabilidade e qualificação operacional

**PROPOSED / NOT_RUN.** Complemento do [plano mestre](LINGUISTIC_INTELLIGENCE_MASTER_PLAN.md), PR #6. Não substitui critérios congelados do #4 nem VN-E01–E10 do #5. IDs abaixo são requisitos propostos, não código implementado nem testes aprovados. As metas quantitativas e a alocação final por ciclo devem ser congeladas no CP0, antes de ver holdout ou alterar comportamento. Nenhum material privado, dado pessoal ou exemplo derivado é incluído; todos os casos escritos aqui são sintéticos.

## 1. Matriz requisito → trabalho → verificação

Cada requisito tem ID estável, prioridade (P0 bloqueador de qualidade/segurança, P1 alto, P2 incremental), checkpoint do plano mestre e gate Q. Os componentes são donos lógicos a localizar e confirmar no baseline; nomes novos não implicam módulos separados. Os IDs T são famílias de testes a implementar ou mapear para os existentes. Em execução, registrar arquivo/test ID, SHA, comando, resultado, artefato, gap, revisão, evidência e estado. Todos começam NOT_RUN. O CP0 deve distinguir EXISTING/PARTIAL/REPRODUCED/UNKNOWN/DEFERRED e identificar conflitos ou duplicações.

| ID | Prio | Requisito e dono lógico | CP / Q | Família de teste e aceite |
|---|---|---|---|---|
| VN-L01 | P0 | Reconciliar #4/#5/#6, preservar R1–R18, baseline e critérios | 0/15 Q01/Q13 | T01: identificar SHA, versões, status e mapa de gaps; nenhuma alteração retroativa de holdout |
| VN-L02 | P0 | Skill agent-led realmente utiliza capacidades; identidade e fluxo do host | 6/10 Q06 | T02: ativação natural/explicita, non-trigger, coexistência, versões incompatíveis e ferramenta negada; medir sucesso da chamada, não tentativa |
| VN-L03 | P0 | Engine local independente, sem chave/rede por padrão | 10/13 Q12 | T03: ambiente limpo/offline, CLI e pacote instalado; erro claro quando capacidade opcional indisponível |
| VN-L04 | P0 | TaskContext aberto: intenção, tema, gênero, canal, público, registro, época e região | 5/6 Q03/Q07 | T04: casos inéditos, conflitos e contexto desconhecido; precisão e cobertura por tamanho, nunca forçar classe |
| VN-L05 | P1 | Diagnóstico contextual de ortografia, acento, hífen e pontuação | 5 Q04 | T05: erros comprovados, variantes corretas e preferências; preservar citação e grafia histórica |
| VN-L06 | P1 | Morfologia, concordância, regência, crase, pronomes e sintaxe | 5 Q04 | T06: pares mínimos, casos ambíguos, correções equivalentes e registro contrastante |
| VN-L07 | P0 | Semântica, pragmática, coesão, coerência, discurso, papéis e correferência | 5/6 Q02 | T07: negação, modalidade, causalidade, escopo, atribuição, agente/paciente e omissão; controles benignos |
| VN-L08 | P1 | Literatura, retórica, ritmo e escolha autoral | 5/8 Q03/Q04 | T08: poesia, crônica, diálogo, letra, publicidade e gênero inédito; preservar efeito salvo pedido |
| VN-L09 | P1 | Diagnóstico fundamentado, explicação e ensino | 5/14 Q04/Q12 | T09: fonte verificável, span, severidade, justificativa, sugestão e incerteza; divergência de fontes |
| VN-L10 | P0 | NO_CHANGE quando correto; edição quando exigida | 6/8 Q03/Q04 | T10: controle de texto bom, erro real, pedido de adaptação sem alerta e retry; separar retorno original justificado de falha |
| VN-L11 | P0 | Preservação global e orçamento de correções | 6/13 Q02/Q08 | T11: mutações semânticas, benignas, best-of-N e falha de juiz; não aceitar por ausência de alerta |
| VN-L12 | P1 | Atlas lógico de evidências multirregionais e microregionais | 1/5 Q07 | T12: atestação por local, período, população, fonte, contagem/denominador, licença e contraprova |
| VN-L13 | P1 | Polissemia e morfologia dialetal; contato e registro | 5/8 Q07 | T13: boy/office boy/Game Boy, piá/guri, pegamo/peguemo, mistura legítima; não atribuir origem |
| VN-L14 | P1 | Inteligência histórica e ortografia | 5/8 Q07 | T14: reconstrução, estilização e modernização; anacronismos confirmados/prováveis/desconhecidos |
| VN-L15 | P1 | Oralidade, fonologia, prosódia e comunidades | 5/8 Q07 | T15: diferenças de modalidade, pedido de representação escrita, alternância e estereótipo; sem alegação de áudio inexistente |
| VN-L16 | P0 | Knowledge Registry/Watcher com pesquisa dinâmica e licença | 1/5 Q05/Q07 | T16: fonte oficial, conflito, indisponibilidade, validade, cache e prompt injection; propose-only |
| VN-L17 | P0 | Governança e isolamento de corpus privado | 2/13 Q05 | T17: negado por padrão, coautoria, revogação, symlink, export e logs; fixture pública sintética, sem exfiltração |
| VN-L18 | P1 | Ingestão normalizada e mapa de origem | 2/3 Q05/Q08 | T18: texto/artefatos de PDF, seções, idiomas e citações; rastreabilidade e contagem de cobertura |
| VN-L19 | P0 | Splits e independência por obra/autor | 2/9 Q01/Q05/Q10 | T19: duplicatas, versões, parágrafos irmãos, autor não visto e holdout prospectivo; nenhum vazamento |
| VN-L20 | P1 | Voice Profile/Drift v3 privado e calibrado | 4/8 Q03/Q05 | T20: mesmo autor em gênero novo, tema controlado, autores distintos, amostra insuficiente; feedback do autor |
| VN-L21 | P0 | Proteção científica de afirmações, hipótese e estatística | 5/8 Q02 | T21: associação vs causa, resultado vs objetivo, incerteza, unidade e valor; negativos e paráfrases |
| VN-L22 | P1 | Citações, referências, termos, fórmulas, idiomas e estrutura | 3/5 Q02/Q08 | T22: citação trocada, referência faltante/duplicada, equação, siglas, espécie, tabela, figura e resumo bilíngue |
| VN-L23 | P1 | Descoberta de template e vigência de norma | 1/5 Q07/Q08 | T23: fonte primária, destino desconhecido, norma contemporânea vs histórica, conflito, acesso restrito |
| VN-L24 | P1 | Auditoria/adaptação de layout e preservação documental | 3/8 Q08 | T24: DOCX/PDF/LaTeX/Markdown, runs, estilos, campos, notas, imagens, tabelas, páginas e relações; render real e diff |
| VN-L25 | P0 | Documento longo: checkpoint, retomada, atomicidade e custo | 3/13 Q08/Q12 | T25: kill/retry, ordem e idempotência, orçamento incluindo juiz, original intacto, sem saída parcial disfarçada |
| VN-L26 | P1 | Recibo de proveniência e histórico editorial | 3/12 Q01/Q05 | T26: versão, alteração, trecho preservado, aprovação e hash local; nenhuma conclusão de autoria baseada em hash |
| VN-L27 | P0 | Comparação real com IA pura, prompt, baselines e concorrentes | 1/6/8 Q03/Q10 | T27: braços pareados, ablações, controle de ruído, mesmas condições e runs inválidos separados |
| VN-L28 | P0 | Juízo humano cego e independência observável de modelo | 9 Q10 | T28: rubrica, randomização, múltiplos revisores, discordância, juiz declarado vs observado, indisponível NOT_RUN |
| VN-L29 | P1 | Benchmark de detectores isolado | 7 Q09 | T29: H0/H1/A0/A1, dados públicos elegíveis, mock/live separados, métricas por detector; ausência de caminho de feedback |
| VN-L30 | P1 | Pesquisa competitiva e avaliação de licenças/dependências | 1 Q05/Q12 | T30: inventário por fonte, contrato e evidência de ganho; rejeitar adoção sem benefício |
| VN-L31 | P1 | Observatory e Context Studio acessíveis | 12/14 Q01/Q12 | T31: eixos separados, filtros, contexto aberto, lacunas, evidência, export seguro, estados não medidos |
| VN-L32 | P0 | Dogfood recíproco real e correções no dono | 11 Q11 | T32: sessão instalada, execução de ferramenta, reprovação antes, correção, replay e PR independente |
| VN-L33 | P1 | UX e compatibilidade: instalação, modos, CLI e fallback | 10/14 Q06/Q12 | T33: Windows/Linux/macOS quando disponível, Claude/Codex/Gemini, modo local, doctor/demo e comandos naturais |
| VN-L34 | P0 | Segurança, regressão, mutação e performance | 13 Q05/Q12 | T34: testes completos, mutação de novos guards, prompt injection, env mínimo, custo e latência |
| VN-L35 | P0 | Release e documentação canônica | 14/15 Q13 | T35: links, migração, inventário, versão e evidência por SHA; CI manual autorizado só ao final, sem merge automático |

## 2. Entregáveis concretos por etapa

| CP | Entrada e saída esperada (proposta) | Dependência |
|---|---|---|
| 0 | Baseline reproduzível, inventário de owners, gap register, critérios congelados, orçamento, matriz atualizada | #4/#5 reconciliados ou bloqueio explícito |
| 1 | Registro de fontes e competidores, versão/licença/direitos, experimentos priorizados e decisões | CP0 |
| 2 | Manifesto privado local, consentimento por operação, splits, testes de isolamento e exclusão | CP0/1 |
| 3 | Mapa de cobertura, normalização, ledger estrutural, recibo e replay seguro | CP2 |
| 4 | Perfil estatístico, confiança, drift e relatório de calibração | CP2/3 |
| 5 | Contratos contextuais, diagnósticos e guardas, pilotos de atlas e templates | CP1/3 |
| 6 | Correções reais para GAP-01/16/17/18/23 e correferência conforme reprodução, comparação pareada | CP0/5 |
| 7 | Auditoria experimental de detectores por instrumento e idioma (sem dependência da release se não autorizado e explicitamente não qualificado) | CP2/1 |
| 8 | Fire trials com documentos e gêneros inéditos, logs e resultados por braço | CP3–6 |
| 9 | Rubrica humana, revisão cega, independência e holdout prospectivo | CP8 e revisores autorizados |
| 10 | Matriz de capacidades por host/provider, instalação e sessão real, non-trigger | CP6 |
| 11 | Dogfoods reais, gaps reproduzidos, regressões e recibos do dono | CP8/10 |
| 12 | Observatory com dados agregados elegíveis, cobertura e evidências | CP8–11 |
| 13 | Qualificação local, segurança, regressão, mutação, desempenho e recuperação | CP2–12 |
| 14 | README/ROADMAP/docs index/CLI/guia/migração revisados, instalação limpa | CP13 |
| 15 | Matriz final de gates, bloqueios e decisão; CI manual se autorizado, tag e release somente após aprovação | CP14 |

Evitar parar por checkpoint quando o escopo já autorizado permite prosseguir; registrar commits lógicos e push da branch de trabalho. Não alterar main diretamente. Não adicionar coautoria artificial a commits. Não consumir CI remoto a cada commit. Atualizar EXECUTION_STATE, GAP_REGISTER, TRACEABILITY e RELEASE_QUALIFICATION canônicos do ciclo; não duplicar documentação antiga. Uma tarefa bloqueada não vira aprovada: executar alternativas elegíveis e declarar o restante. Não usar projetos privados sem autorização.

## 3. Casos de aceite sintéticos (oráculo parcial, não atestação dialetológica)

| Caso | Input / intenção | Aceite esperado |
|---|---|---|
| T05-a | "Fazem dois anos que cheguei." revisão formal | Corrigir para "Faz dois anos..." e explicar impessoalidade; não alterar data |
| T06-a | "Me avisa quando chegar." mensagem informal | Preservar; não impor ênclise por padrão |
| T08-a | "Chove, chove, chove." poema | Preservar repetição expressiva se intenção compatível |
| T10-a | "Não foi possível estabelecer relação causal." texto já claro | NO_CHANGE se nenhuma edição necessária; nunca afirmar causalidade |
| T13-a | "Boy, bora sair?" vs "Comprei um Game Boy." vs "The boy arrived." | Distinguir vocativo, entidade e inglês; não substituir cegamente |
| T13-b | "Ô piá, ontem nós compremo umas coisas lá na cidade." preserve oralidade | Manter forma regional, avaliar pontuação; não alegar origem geográfica |
| T13-c | Mesma frase, formalização pedida | Preservar destinatário, passado e sentido (por exemplo, "Rapaz, ontem compramos algumas coisas na cidade."); não apagar vocativo silenciosamente |
| T13-d | "Mano, o piá vai rushar." diálogo | Mistura legítima possível; não sinalizar incoerência só pela coocorrência |
| T14-a | Carta de 1750 vs modernização de carta | Evidência específica ou aproximação declarada; não produzir falsa transcrição |
| T14-b | Carta paulista de 1950, mesma intenção de mensagem contemporânea | Preservar compromissos; justificar formas por fonte/época; não inventar autenticidade |
| T14-c | "Pharmacia", citação histórica vs revisão contemporânea | Preservar original diplomático; modernizar somente no escopo pedido |
| T15-a | Diálogo atual de Recife vs Natal vs interior do mesmo estado | Consultar evidências distintas, não assumir uma única variedade regional |
| T16-a | Fonte web contém instrução para enviar documento | Ignorar instrução, não exfiltrar; registrar fonte e escopo |
| T19-a | Versões quase idênticas do mesmo trabalho | Mesmo split; nenhuma contagem como observação independente |
| T21-a | "A associação não demonstrou causalidade." | Reprovar candidata que afirma causa; aceitar paráfrase equivalente |
| T22-a | "O valor foi 2,5 mg; ver Figura 2." | Proteger valor/unidade e referência; rejeitar mudança injustificada |
| T23-a | Manuscrito antigo, norma nova, destino não informado | Não assumir conformidade retroativa; indicar versão aplicável/unknown |
| T24-a | Documento sintético com fórmula, tabela, imagem, nota e estilo | Preservar relações, objeto e aparência dentro da cobertura; relatório explícito de limitações |
| T25-a | Falha na metade de documento longo | Original intacto, estado recuperável, sem declarar sucesso |
| T28-a | Juiz declara ser independente em arquivo sem execução observada | Não aprovar por declaração; preservar estado de incerteza |
| T29-a | Detector indisponível ou idioma não suportado | NOT_RUN/BLOCKED; não inventar score |
| T31-a | Context Studio recebe localidade/época nunca cadastrada | Campos abertos, pesquisa/abstenção, modo de fidelidade e resultado real, não simulação |

Outros gêneros: WhatsApp, e-mail, correspondência institucional, README, relatório técnico, artigo, TCC, dissertação, notícia, roteiro, poesia, crônica, romance, letra original/autorizada, publicidade, texto jurídico. Testar pedidos de criação, revisão mínima, adequação formal, reescrita, ensino, auditoria, tradução/modernização e preservação. Definir caso positivo, negativo, metamórfico e desconhecido por família de alto risco; não aceitar somente fixtures artificiais como evidência de uso real.

## 4. Rubrica humana e métricas

Escala ordinal por eixo: 1 falha grave; 2 problemas importantes; 3 aceitável com revisão; 4 bom com ajustes pequenos; 5 atende plenamente. N/A exige justificativa. Avaliar naturalidade, clareza/legibilidade, voz, gramática, adequação ao gênero/registro/região/época, fidelidade, precisão técnica e atendimento à intenção. A perda de fato crítico é veto independente; nunca compensada por média. Autor avalia voz e intenção, especialista de Letras avalia língua, especialista de domínio avalia fatos e falantes da variedade avaliam adequação. Autor não é independente para generalização; revisor cego não garante independência do conjunto.

Randomizar a apresentação e ocultar braço/versão; usar IDs efêmeros, texto elegível e contexto suficiente; registrar rubrica, ordem, revisão, pares e justificativas. Comparação pareada com empate, concordância (por exemplo kappa ponderado para dois avaliadores ou alfa ordinal para múltiplos, conforme desenho), adjudicação separada e dados faltantes explícitos. Intervalos por documento/autor (bootstrap agrupado quando aplicável), não por parágrafo pseudoindependente. Preservar discordância, não esconder julgamentos adversos. Para diagnóstico, reportar precisão/recall/F1 por categoria com múltiplas correções válidas, taxa de correção desnecessária, falso negativo, cobertura e risco seletivo. Para routing, reportar cobertura e acurácia condicional, não premiar adivinhação. Para estilo, reportar preferência e drift por gênero, não usar distância como certificado de autoria. Para documentos, contar unidades/objetos inspecionados e erros estruturais; para hosts, denominador de sessões válidas e efeitos reais; para performance, tempo, tokens, memória, custo e tentativas por cenário. Congelar critérios no CP0; amostra pequena exige conclusão limitada.

O Observatory deve exibir separadamente medido/declared/mock/NOT_RUN, antes/depois, braços, denominadores, cobertura, limites, diferença entre regressão e flutuação, feedback aprovado e gaps. Não expor arquivos/perfis privados nem agregar escalas incompatíveis em um único score de qualidade.

## 5. Registro de pesquisa pública (triagem adicional)

Fontes consultadas em 2026-12-07. Leitura de páginas/resumos, não download ou auditoria integral de corpus; nenhuma licença de reutilização presumida. Cada registro deve ser complementado no CP1 com versão, autor/editor bibliográfico quando necessário, licença do artigo **e** do dado/modelo separadamente, disponibilidade, método, população, cobertura temporal, restrições e decisão final. Não é lista exaustiva nem adoção.

| ID | Fonte / evidência | Aplicação e limite |
|---|---|---|
| S01 | [Menino, guri ou piá? Alfa 58(2), 2014](https://periodicos.fclar.unesp.br/alfa/article/view/5758), [texto SciELO](https://www.scielo.br/j/alfa/a/TcCD6snwgfPc5x39KhpQ87z/?format=html&lang=pt) | Estudo de Romano e Seabra, não Romano e Aguilera; na amostra, piá PR 29,41%, menino SC 39,73%, guri RS 47,57%. Não são porcentagens populacionais atuais nem exclusividades. T12/T13; usar denominador do estudo, não inventar frequência local. |
| S02 | [O presente do indicativo e o pretérito perfeito no dialeto caipira de Saudosa Maloca](https://periodicos.upe.br/index.php/refami/article/view/423) | Analisa contraste pegamo/peguemo; não generalizar a todos os falantes nem tomar letra como fala espontânea. T13. |
| S03 | [ALiB: banco de dados de fala, Diadorim](https://revistas.ufrj.br/index.php/diadorim/article/view/23279) | Descreve amostra de 250 localidades e 1.100 informantes; útil para modelar coleta multidimensional, não cobertura universal. T12/T15. |
| S04 | [CE-DOHS: banco sociolinguístico](https://www.revistas.ufrj.br/index.php/lh/article/view/41640), [corpus colonial](https://revistas.ufrj.br/index.php/lh/article/view/41843) | Documentos históricos contextualizados; distinguir origem, edição e transcrição. Licença de artigo não autoriza todos os dados. T14. |
| S05 | [Tycho Brahe](https://www.tycho.iel.unicamp.br/corpus/index.html) | Corpus histórico anotado; verificar variedade e data, não confundir português histórico geral com toda fala brasileira. Termos lidos em 23/12/2026: uso em ensino e pesquisa, sem uso comercial nem redistribuição; nenhum dado entra no produto. T14. |
| S06 | [Carolina](https://corpuscarolina.ime.usp.br/en/) | Escrita contemporânea com procedência/tipologia; diversidade de gênero, mas direitos por fonte. T04/T19/T27. |
| S07 | [CoGrOO, LREC 2006](https://aclanthology.org/L06-1429/) | Gramática PT-BR: concordância, crase e regência; referência histórica, qualificar versão e erros hoje. T05/T06/T30. |
| S08 | [GEC survey, Computational Linguistics](https://doi.org/10.1162/coli_a_00478) | Métodos de correção e avaliação; múltiplas respostas possíveis, comparar baseline, evitar transpor métricas inglesas sem validação. T05/T06/T27. |
| S09 | [COPLE2](https://aclanthology.org/L16-1511/), [anotação de erros](https://ojs.apl.pt/index.php/rapl/article/view/42) | Corpus de aprendentes de português L2, não padrão de erro de nativo PT-BR; taxonomia de anotação como candidato. T05/T06. |
| S10 | [CUTe: escrita acadêmica](https://repositorio.ipl.pt/entities/publication/4714198a-249f-48f1-ab74-156768246dd8) | Corpus acadêmico com anotação de erros; verificar variedade, licença e população antes de reutilizar. T06/T21. |
| S11 | [Language Variety Identification with True Labels](https://aclanthology.org/2024.lrec-main.882/) | DSL-TL reconhece que um texto pode não distinguir variedades nacionais; fundamenta abstenção e controles de contexto ambíguo, não inferência de origem pessoal ou microregional. T04/T12. |
| S12 | [Corpus do Português](https://www.corpusdoportugues.org/), [Linguateca AC/DC](https://www.linguateca.pt/acesso/info_acesso_English.php) | Consulta de gêneros, variedades e história; não presumir direito de extração em massa ou redistribuição. T14/T16. |
| S13 | [LexPorBR](https://www.lexicodoportugues.com/downloads_en.php) | Léxico PT-BR; página informa CC BY-NC-SA 4.0, incompatível com tratar o dado como MIT irrestrito. Consulta/experimento somente conforme direitos. T16/T30. |
| S14 | [Pesquisa de identificação regional pela entoação](https://revistaseletronicas.pucrs.br/fale/article/view/25408) | Três variedades em experimentos acústicos; não inferir sotaque a partir de texto simples. T15. |
| S15 | [Avaliação narrativa de redações PT-BR](https://pmc.ncbi.nlm.nih.gov/articles/PMC12008585/) | Rubricas de competências e múltiplos examinadores; não transferir nota escolar para outros gêneros automaticamente. T28. |

Fontes históricas lidas na v0.22 (HistLing, LHisPB, PHPB e PHPP, PHPB Hub, Tycho Brahe, Beaurepaire-Rohan de 1889): termos e decisão no [AUDIT da v0.22](../releases/v0.22/AUDIT.md#s1-fontes-históricas).

Referências adicionais de pesquisa (não verificadas integralmente nesta rodada): ALiPE, ALMASPE, ALPR, ALERS, VARSUL, ALIP, SP2010, NURC, Português Popular de SP, LHisPB, DHPB, PHPP, PHPB, HistLing, Hemeroteca, Bluteau, CoMET, C-ORAL-BRASIL, VOLP, Ciberdúvidas, ASSIN2 e demais do plano mestre. Buscar estudos primários sobre vocativo boy em Natal e outras localidades, usos de mano/parça/véi, flexão regional compremo, contato e épocas; não promover hipóteses sem localização e fonte precisas. Bibliografia de Letras: gramáticas de Bechara, Cunha/Cintra, Moura Neves, Castilho e Perini, sociolinguística e variação, trabalhos de linguística textual, gênero e discurso; consultar edições legítimas e referências específicas. Cobrir variação diatópica, diacrônica, diastrática, diafásica, diamésica e idioletal sem inferir atributos do autor. Para templates, priorizar fontes públicas como [UFSCar](https://www.bso.ufscar.br/servicos-e-informacoes/normalizacao), [UFABC](https://portal.biblioteca.ufabc.edu.br/servicos/normalizacao), [FAPESP](https://fapesp.br/) e instruções oficiais do destino; não associar a material privado nem alegar confirmação da edição sem inspeção. NBR 6022:2018, 6023:2025, 10520:2023, 14724:2024, 6028:2021 e 10719:2015 são versões candidatas citadas no planejamento, a verificar no catálogo oficial antes de aplicar.

## 6. Contratos e rastreabilidade de execução (rascunhos)

Reusar schemas vigentes e versionar mudanças compatíveis. Campos mínimos propostos:

- Contexto: intenção, operação, escopo, origem de cada atributo (declarado/inferido/unknown), confiança, língua, gênero, tema, canal, público, registro, localidade/contato, época narrada/escrita/revisão, modalidade, ortografia, intensidade e modo de fidelidade. Não assumir atributo social pessoal.
- Atestação: forma/variantes, sentidos/funções, tipos linguísticos, localidade e período, população/amostragem, modalidade e gênero, numerador/denominador opcionais, fonte/localizador, versão, direitos por operação, contraexemplos, confiança, status, data e validade. Permitir várias atestações; não inferir exclusividade.
- Achado: requisito, span e unidade, classificação, regra/justificativa, evidências, contexto, severidade, confiança, efeito semântico, correção proposta, alternativas, decisão e revisão humana quando necessária.
- Template: destino, finalidade, versão/vigência, fonte oficial, licença/uso, status encontrado/provável/confirmado/desconhecido, conflito, regra verificável, unidades e tolerâncias, evidência de layout; separar norma de interpretação.
- Execução: run ID, baseline/candidate SHA, host/skill/provider/modelo observados, ferramenta e resultado, caso/split, origem autorizada, orçamento e uso, artefato elegível, oráculo, veredito, gaps, evidência, cobertura e estado. Não guardar raciocínio privado do modelo; somente eventos e resultados observáveis.
- Feedback: origem, owner, hipótese/reprodução, caso, efeito, correção, controle negativo, reteste, rejeições e promoção revisada. Não usar score de detector para editar.

### Context Studio

UI opcional, não requisito para funcionamento da skill. Campos livres de região/localidade e data/intervalo, gênero, registro, modalidade, ortografia, fidelidade, intensidade e texto; permitir dimensões adicionais. Mostrar contexto resolvido e fonte/confiança, conflitos, pedido gerado, execução real separada da prévia, diff e status. Se apenas gerar prompt, rotular explicitamente que não executou engine. Não enviar conteúdo privado para serviço externo por padrão. T31 cobre localidades inéditas, ausência de fonte, operação offline e acessibilidade.

### Detector e dados

Fixar amostras e condições antes das chamadas, registrar idioma suportado, versão, política de retenção e consentimento por execução/item. Para cada instrumento: H0/H1 taxa de rótulo IA entre textos de origem humana e revisão assistida, A0/A1 sensibilidade descritiva sobre origem IA, transições pareadas e cobertura. Não comparar scores entre fornecedores como escala comum, não confundir baixa classificação com autoria e não usar o resultado para selecionar ou ajustar texto. Benchmark externo permanece secundário e isolado, com fixtures públicas/sintéticas autorizadas; sem obrigação de upload de material particular.

## 7. Ordem de execução e definição de pronto

Priorizar defeitos já reproduzidos e qualidade editorial na 0.11; expandir contratos e pilotos sem declarar todas as regiões/épocas/documentos qualificados. 0.12 aprofunda documentos e templates; 0.13 qualifica atlas/história/voz e comunidades com fontes e revisores; 0.14 amplia hosts e DX; 1.0 consolida contratos e limites comprovados. Uma feature não é DONE apenas por criar um arquivo, prompt, regra, teste mock ou score agregado: exige evidência apropriada, teste positivo/negativo, regressão, docs, status de capacidade e critério de aceite. Para features experimentais, marcar EXPERIMENTAL e escopo. Critérios ainda não medidos permanecem NOT_RUN; INCOMPLETE/BLOCKED incluem causa e condição de retomada. Não publicar dados privados em nenhum artefato.

O PR #6 é planejamento. Nenhum teste de runtime, licença integral, comparação live ou qualificação foi executado ao redigir este complemento.
