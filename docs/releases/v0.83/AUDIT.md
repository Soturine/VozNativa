# Auditoria da v0.83

## O problema

O `compare` reprovava **38% dos resumos certos** (298 de 779). Uma reprovação injusta custa caro: o agente conserta o que estava certo, e a pessoa deixa de ler o aviso.

## O que muda

**O programa entende melhor o que lê:**

- a data da notícia: em "SALVADOR, 12 de maio. A prefeitura abriu na terça-feira…", a data completa no resumo está certa; "ontem (18)" numa notícia do dia 19 também;
- "hoje" no lugar de "atualmente"; "uma centena", "uma década";
- o mesmo nome em outra forma ("LDO" e "LDOs", grafia com uma letra de diferença), que passa a ser pergunta;
- rótulo em negrito no começo do item ("**Prazo:**"), que não é nome;
- "o caso" não é condição, e "a prova" não é certeza.

**E passa a decisão a quem lê quando a conta de palavras não basta:** se a frase foi reescrita e nela muda um "não", um "talvez" ou um "por isso", a página mostra as duas frases lado a lado, em "Decida primeiro". Continua reprovando a frase igual que só perdeu ou ganhou o "não", a causa que virou "apesar de" e o número, a data ou o nome que o original não tem.

## Resultado

| Em textos novos, contra a v0.80 | Antes | Depois |
|---|---|---|
| resumos certos reprovados, em 773 | 273 | 133 |
| erros que o agente (Sonnet) deixou passar, em 153 resumos com um erro | 3 | 1 |
| frases que ele mudou nesses 153 | 999 | 577 |
| frases que ele mudou em 60 resumos que já estavam certos | 418 | 178 |

Nenhum dos 7.828 erros plantados que a v0.80 aponta ficou sem aviso.

## Limites

- **17% dos resumos certos ainda reprovam.** Em 115 desses 133, a causa é só número, nome ou citação que falta ou que vem escrito de outro jeito.
- **Quem usa só o código de saída vê mais "revisar" (2) e menos "reprovado" (1).** Se o seu fluxo só barra no 1, passe a barrar também no 2, ou leia a página: nestes casos o programa não sabe responder sozinho.
- Os resumos e os erros foram escritos por um modelo, a partir de imprensa e ciência. Não mede resumo escrito por gente nem outro agente.
- As respostas foram lidas às cegas por quem escreveu a regra, e não por avaliadores independentes.
