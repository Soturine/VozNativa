# Plano da v0.81: a regra certa para cada prova

Aberta em 28/12/2026, por ordem permanente do mantenedor, sobre a branch da [v0.80](../v0.80/PLAN.md).

## O problema

O registro de normas tinha duas edições da cartilha do Enem, uma delas sem critério nenhum, e as instruções de uma revista. Quem pedisse ajuda com uma redação de 2019 recebia "nenhuma edição valia nessa data". Nenhuma universidade estava registrada, e quem tinha o manual do próprio curso não tinha onde pôr.

## O que muda

| Antes | Agora |
|---|---|
| Enem 2025 (só o nome) e 2026 (parte da página) | Enem 2013, 2016 a 2020 e 2022 a 2026, lidas no arquivo oficial |
| — | Encceja 2026 (médio e fundamental), Fuvest 2027, diretrizes da Unicamp |
| — | manuais da UFMG, UFPR, UFRJ e UFV |
| era preciso dar a data da prova | basta o ano: `--event-year 2019` |
| — | `standards changes`: o que entrou, saiu ou mudou entre duas edições |
| — | `--own <pasta>`: o manual do curso, lido junto com os registrados |
| tabelas lidas pelo leitor lento de YAML em dez módulos | o leitor rápido em todos |

Guia: [Regras de provas e manuais](../../guide/STANDARDS.md).

## Critérios

1. Toda edição registrada tem o endereço oficial, o dia da leitura e o `sha256` do arquivo lido.
2. Regra de um ano não aparece em outro. O teste de referência é a dos direitos humanos: zerava em 2013 e em 2016, foi suspensa pela Justiça em 2017 e saiu da lista em 2018.
3. Ano sem documento oficial encontrado fica sem regra, e o programa diz isso.
4. Nenhuma nota é produzida.
5. Duas regras válidas para o mesmo trabalho dão conflito, a não ser que a pessoa diga qual fica no lugar da outra.
6. Nenhum trecho dos documentos oficiais nem de redação é copiado para o repositório.
7. A suíte inteira passa.

## O que isso não prova

- Os critérios foram lidos e resumidos por mim, em cada arquivo. Ninguém de fora conferiu.
- As cartilhas de 2023 a 2025 têm a camada de texto danificada e foram lidas como imagem.
- As datas de 2013 a 2022 são as do fechamento do arquivo, porque não achei a página que o anunciou.
- Saber a regra não melhora a redação. Falta medir se o agente a aplica bem.
