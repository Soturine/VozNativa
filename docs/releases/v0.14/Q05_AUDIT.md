# Q05 — exposição histórica: auditoria redigida e risco aceito (v0.14, A8)

Continuação de [v0.11/PRIVACY_EXPOSURE.md](../v0.11/PRIVACY_EXPOSURE.md). Este documento, como aquele, não repete o nome nem o caminho expostos, e não publica hash de material privado.

## Conferido em 21/12/2026

| Onde | Resultado | Como |
|---|---|---|
| Árvore atual (`HEAD` da rodada) | nenhum termo da lista de termos sensíveis; os achados do gate estrito são fixtures inventadas (tokens `FAKE`, nomes genéricos de exemplo, e-mails `example`) | `privacy_gate.py --tree --terms-file <fora do repositório>` |
| Tags `v0.11.0rc1` e `v0.13.0rc1` | só os 3 arquivos já registrados em que o primeiro nome é personagem fictício de frases construídas (dois holdouts congelados e o experimento derivado); nenhum dos 12 arquivos expostos | `git grep -l` na árvore de cada tag, contando arquivos, sem imprimir conteúdo |
| Tags `v0.8.0.dev0`, `v0.8.1`, `v0.9.0`, `v0.10.0` | os 12 arquivos expostos (5 relatórios de integração, 6 relatórios da Assertiva, 1 fixture), como em 0.11 | idem |
| Ramos remotos | só `main` existe; os outros ramos que carregavam os arquivos foram apagados em 20/12/2026 depois de conferidos como ancestrais da `main` | `git ls-remote --heads` |
| Histórico | os 8 commits de 19/10 a 08/11 continuam alcançáveis a partir da `main` | não muda sem reescrita |

Limite da verificação: a lista de termos desta máquina não contém o primeiro nome, que é a identidade pública de autor do projeto; a conferência do nome foi feita à parte, por arquivo, e só a contagem e os caminhos dos arquivos (já públicos no registro da 0.11) foram anotados.

## O que mudou desde a 0.11

- A opção 2 de lá (corrigir os outros ramos remotos) deixou de existir: não há outros ramos.
- A release marcada como **Latest** no GitHub ainda é a `v0.10.0`, uma das quatro cujo arquivo-fonte gerado contém os 12 arquivos. Enquanto nenhuma release mais nova for estável, quem baixa "a última versão" recebe esse arquivo.

## Decisão (21/12/2026)

O mantenedor escolheu a **opção 1**: aceitar o histórico como está. Q05 = `ACCEPTED_RISK`. Nada foi reescrito, nenhum force push, nenhuma tag ou release antiga alterada ou apagada. Compromisso que fica: a primeira release estável limpa passa a ser a Latest no lugar da `v0.10.0`. A reescrita (opção 2) só volta como operação planejada à parte, com autorização específica.

## Opções consideradas

1. **Aceitar o histórico como está** (risco aceito, registrado): sensibilidade baixa a média, o nome já é público como autor; o caminho revela a pasta de perfil e a ferramenta, não credencial nem documento. O Q05 passa a `ACCEPTED_RISK` por decisão do mantenedor. A primeira release estável limpa tira a `v0.10.0` de Latest.
2. **Reescrever o histórico** (`git filter-repo` só nas ocorrências), force push da `main`, recriar as 6 tags e releases e pedir ao suporte do GitHub a limpeza de caches e referências de PR. Remove do repositório, não de clones e forks. Quebra todo SHA citado em documentos, manifestos e relatórios de CI. Operação própria, fora de uma release, e exige autorização específica: proibida nesta ordem.
3. **Apagar as 4 releases antigas e suas tags** sem reescrever. Some o arquivo-fonte gerado e a marcação de Latest, mas os commits continuam alcançáveis pela `main`: reduz a vitrine, não a exposição.

Recomendação técnica: opção 1 agora, com a próxima release estável limpa como Latest. A opção 2 só faz sentido se a exposição for considerada inaceitável, e nesse caso como operação planejada à parte.

## Efeito sobre a release

O Q05 deixa de bloquear a 1.0 estável. A 1.0 continua dependendo da revisão humana cega e do holdout independente.
