# Auditoria da v0.70

Escrevi 127 frases com descuidos que professores corrigem todo dia. O programa da v0.69 não dizia nada em 105 delas. Esta versão cuida das que têm resposta certa na própria frase.

## O que muda para quem usa

O `diagnose` passa a sugerir:

| no texto | sugestão |
|---|---|
| A feira abre na **segunda feira**. | segunda-feira |
| O **recém nascido** dormiu cedo. | recém-nascido |
| Esquentei a sopa no **micro ondas**. | micro-ondas |
| A **auto-estima** dele melhorou. | autoestima |
| Falta **infra-estrutura** na vila. | infraestrutura |
| Não **encontrei-o** na padaria. | o encontrei |
| A rua que **tornou-se** praça ficou linda. | se tornou |
| O dono **tornará-se** sócio da padaria. | se tornará |
| **Me parece** que vai chover. | Parece-me |
| Os vizinhos **proporam** outra data. | propuseram |
| Se eu **tive-se** tempo, iria. | tivesse |
| Eles **quer** sair cedo. | querem |
| Ela **mesmo** fez o bolo. | mesma |

Ele aponta também a vírgula entre o sujeito e o verbo ("O dono da padaria, chegou cedo.") e a repetição de "subiu para cima e dormiu".

Nada muda sozinho: são sugestões, e quem escreve decide. O lugar do pronome segue a escrita formal. Em registro informal, "me parece", "eles quer" e "ela mesmo" não entram no plano de revisão como erro: são variantes comuns da fala. Perto de grafia antiga as regras se calam.

O `compare` tomava algumas dessas trocas por mudança de sentido:

- "pode-se ver" e "se pode ver" dizem o mesmo; "pode-se" trocado por "deve-se" continua a reprovar;
- "o atraso se deve à geada" é causa, e não dever;
- "meia noite" e "meia-noite" são a mesma hora, e "sexta feira" e "sexta-feira", o mesmo dia;
- "Semi-final" e "Semifinal" são o mesmo nome;
- "multi-milhões" e "multimilhões" são a mesma quantia.

## Resultado

Em páginas que ninguém tinha lido para estas regras:

| | Errados | |
|---|---|---|
| lugar do pronome | 0 de 80 | 0% |
| vírgula entre sujeito e verbo | 0 de 46 | 0% |
| hífen de antes de 2009 | 1 de 80 | 1% |
| palavra composta escrita separada | 2 de 80 | 2,5% |
| "eles quer", "ele podem" | 1 de 11 | 9% |
| "proporam", "ela mesmo", "subiu para cima" | 0 de 13 | medida pequena |

A regra da vírgula tinha errado 11% na v0.68 e ficado de fora. Voltou com outra ideia: calar quando as palavras antes da vírgula não podem ser um sujeito.

**Três regras saíram** depois de duas tentativas: "a turma saíram" errou 4 de 10, "mais melhor" errou 1 de 2, e "vende-se ovos" não apareceu nos textos novos.

**Antes de oferecer uma forma desses tipos, o programa confere se ela muda o sentido.** Cinco medidas seguidas acharam formas raras que o `compare` reprovava, de 1 em 450 a 1 em 7.400. Consertar caso por caso não acabava com elas. Agora o `diagnose` passa a frase pelo `compare` com a forma no lugar, e, se ele reprovar, o aviso sai sem forma. Em 29.191 formas de textos novos, nenhuma foi reprovada fora de citação, e a trava segurou cinco.

## Limites

- Numa amostra anterior, uma forma em 61 mil ainda escapa da trava, numa página de fórmulas.
- O primeiro aviso desses tipos num comando demora cerca de 80 milésimos de segundo a mais, uma vez.
- "Proporam", "ela mesmo" e "subiu para cima" têm poucos casos lidos: três, cinco e cinco.
- A regra da vírgula viu 94 de 150 vírgulas postas de propósito, e a do pronome, 115 de 150 trocas.
- Das 127 frases inventadas, 63 ainda passavam no começo da conferência, antes de três regras saírem.
- Quem leu os achados foi quem escreveu as regras.
- Os textos são da Wikipédia, artigos e páginas de conversa. Redação de escola e e-mail não foram medidos.

## Decisão que cabe ao mantenedor

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.
