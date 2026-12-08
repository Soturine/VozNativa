# Exposição de privacidade: sanitização e exposição histórica residual (v0.11.0)

Registro separado, pedido pelo mantenedor. Este documento não repete o nome nem o caminho expostos.

## O que estava publicado

| Origem | Arquivos | O que expunha | Causa |
|---|---|---|---|
| Relatórios de integração com modelo (`evals/integration/2026101*`, `2026102*`) | 5 | caminho absoluto do executável do cliente do modelo, com a pasta de perfil do usuário da máquina que rodou | `scripts/llm_integration.py` só tirava caminhos com `--redact`; as execuções de 19–20/10 foram feitas sem a opção |
| Fixture de privacidade (`evals/test_v08_doc_validator.py`, `test_personal_paths`) | 1 | o primeiro nome do mantenedor como pasta de usuário de um caminho "pessoal" de exemplo | escolha do nome de exemplo |
| Relatórios do Assertiva gravados como evidência (`evals/assurance/runs/2026-11-07-v08-cp14`, `2026-11-08-v08-cp16`) | 6 | o mesmo nome, dentro dos ids dos testes da fixture acima | o relatório grava o id parametrizado do teste |
| Lista de bloqueio versionada (`scripts/v0105_observatory_qa.py`) | 1 | o mesmo nome como padrão proibido | lista de termos sensíveis dentro do repositório |

Varredura feita nesta rodada, sem achado: nome de usuário local e e-mail pessoal em **nenhum** commit de nenhum ramo remoto (busca `-S` em todo o histórico); corpos e títulos dos 6 PRs do VozNativa; issues abertas pelo mantenedor no Assertiva, no Derivanta e no Derivanta Engine. O primeiro nome também aparece como personagem fictício em frases construídas de dois holdouts congelados (`holdout-v030`, `holdout-v040`) e no experimento derivado deles (`syntax_roles.json`): não é dado de pessoa real e alterar os holdouts quebraria o hash de congelamento, então ficam. O nome completo do mantenedor como autor (LICENSE, política de licença, planos) é a identidade pública legítima do projeto.

## O que foi feito (commit novo, sem reescrever histórico)

* **Causa:** o comando gravado tem os caminhos tirados com ou sem `--redact` (teste vermelho antes: `evals/test_privacy.py`, `test_command_paths_are_stripped_even_without_redact`).
* **5 relatórios de integração:** `command[0]` passou por `voznativa.redact.strip_paths` (vira `<path>/<executável>`); nenhum outro campo mudou. Cada arquivo ganhou o bloco `sanitization` com data, campo alterado, método, motivo e o `sha256` do arquivo como estava commitado antes (conferível com `git show <commit anterior>:<arquivo>`).
* **Fixture:** as pastas de usuário de exemplo viraram `fulano` e `alice`, marcadores genéricos que o gate reconhece como não pessoais.
* **6 relatórios do Assertiva:** as 11 ocorrências nos ids dos testes da fixture foram trocadas pelo novo nome; cada entrada do `MANIFEST.json` ganhou `resanitized` com o `published_sha256` anterior, o que foi trocado e quantas ocorrências, e o `published_sha256` foi atualizado. O `raw_sha256` (saída bruta original, nunca publicada) não mudou.
* **Lista de bloqueio:** o nome saiu; nomes e identificadores passam a vir de `--terms-file`, arquivo fora do repositório, como em `privacy_gate.py`.
* **Testes de integridade** (`evals/test_v011_privacy_records.py`): todo `published_sha256` de todo manifesto confere com o arquivo; toda ressanitização guarda o hash anterior e o motivo; nenhum relatório de integração tem caminho absoluto no comando.
* **Gate:** a partir desta rodada o `privacy_gate.py` roda também com `--terms-file` (lista fora do repositório com nome de usuário local, e-mail e formas do caminho de perfil). Até aqui ele rodou só com as classes genéricas, porque o corpus privado e a lista de termos ficaram na outra máquina; isso fica registrado como limite das execuções anteriores desta rodada.

## Exposição residual

Os 12 arquivos continuam com o conteúdo original em:

* **8 commits** de 19/10 a 08/11 e em todo commit posterior até esta correção;
* **todos os ramos remotos** que contêm esses commits (16, incluindo `main`; os ramos antigos `v0.4.0-dev` a `v0.7.0-hardening` só têm os 5 relatórios de integração);
* **4 tags e releases publicados** (`v0.8.0.dev0`, `v0.8.1`, `v0.9.0`, `v0.10.0`) e os arquivos de código-fonte que o GitHub gera para eles. Os pacotes Python não incluem `evals/` (`pyproject.toml`, `MANIFEST.in`).

Sensibilidade: baixa a média. O nome já é público como autor; o caminho revela o nome da pasta de perfil e a ferramenta usada, não credencial nem documento.

## Opções de remediação (decisão do mantenedor; nenhuma executada)

1. **Manter o histórico** e corrigir só as pontas: `dev/v0.11.0` já corrigido; `main` recebe a correção no merge da v0.11.0. Custo zero, exposição histórica permanece.
2. **Commit de correção nos outros ramos remotos ativos.** Remove dos arquivos atuais desses ramos, não do histórico; exige push em ramos fora desta rodada (e, se algum workflow disparar em push, custo de CI).
3. **Reescrever o histórico** (`git filter-repo` trocando as ocorrências), **force push** de todos os ramos, recriar as 4 tags e releases, e pedir ao suporte do GitHub a limpeza de caches e de referências de PRs. Remove do repositório, não de clones e forks existentes; quebra SHAs citados na documentação e nas evidências (`MANIFEST`, relatórios de CI). Exige autorização específica: proibido nesta rodada.
4. **Combinação 1 + mover tags futuras para pontos limpos**, aceitando a exposição das releases antigas.

Recomendação técnica: opção 1 (já feita na ponta) e, se o mantenedor quiser remover do repositório, a opção 3 planejada como operação própria, fora de uma release, porque invalida as referências por SHA das evidências.
