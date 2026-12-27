# Plano da v0.57: "devido as chuvas", "a dois anos atrás", "os mesmo artigos"

Aberta em 27/12/2026, durante as conferências da v0.55 e da v0.56, por ordem permanente do mantenedor. Este plano foi gravado antes do sorteio.

## O defeito

O item N23 da fila: erros comuns em trabalho de estudante que o `diagnose` não apontava. Testei vinte frases inventadas, e ele só via duas.

## A mudança

| Regra | Exemplo | Ação |
|---|---|---|
| `devido_a` | "devido as chuvas" → "às"; "devido o mau tempo" → "ao" | corrige sozinha fora do registro informal |
| `ha_time` | "a dois anos atrás" → "há" | sugere |
| `plural_agreement`, com a forma certa | "os mesmo artigos" → "mesmos" | sugere |
| `participle_agreement` | "uma vez definida as rotas" → "definidas" | sugere |
| `verb_agreement` | "existe muitos motivos" → "existem" | sugere |

Ficam de fora: "é devido o pagamento", "em relação a duas semanas atrás", "remonta a", "de 25 a 30 mil anos atrás", "daqui a muito tempo", "as primeira e segunda leis" e "existe muitas vezes". Em citação nada é corrigido, e perto de grafia antiga só há sugestão.

## Desenvolvimento

1.423 parágrafos com algum dos padrões, de quatro wikis pequenas (Wikilivros, Wikiversidade, Wikinotícias, Wikivoyage). Li 248 achados: um errado e um duvidoso. Os dois ficaram de fora depois da leitura. "Devido o", "devido os" e "devido as" acertaram em todos, e por isso corrigem sozinhos.

Duas regras parecidas foram recusadas antes do código, pela mesma leitura. "Foi entregue as chaves" se confunde com "foi adiada várias vezes". "Ocorreu duas reuniões" se confunde com "ocorreu dois dias depois".

## Conferência

Depois deste commit, `v057_slips.py` procura os padrões em partes da Wikipédia de 01/12/2026 que nenhuma rodada leu para estas regras: artigos e páginas de conversa. `sample` sorteia, uma por página, até 60 achados de cada tipo e fonte. Leio todos.

### Critérios

1. `devido_a`: no máximo **2%** de correções erradas.
2. Cada tipo de sugestão: no máximo **10%** de erradas. O tipo que passar disso sai.
3. Parágrafo corrigido que o `compare` reprova: **zero**.
4. Nos 5.952 textos publicados que o projeto já leu, no máximo **3** achados errados.
5. Achado da versão anterior que some sem outro no lugar: **zero**.
6. Tempo do `diagnose`: no máximo **5%** a mais.

Se um critério falhar, a regra sai ou tem uma segunda tentativa, com textos novos (`--split second`).

## O que isso não prova

- Quem lê os achados é quem escreveu a regra.
- Os textos vêm de wikis. Nada disso mede quantos desses erros a ferramenta deixa passar.
