# Plano congelado da v0.38 (T2)

Fixado em 25/12/2026, antes do commit da regra e antes de abrir as fontes da conferência. O código congelado é o da `0.37.0rc1` (`main` `832bc1a`).

## Como o alvo foi escolhido

A varredura da v0.37 guardou todos os avisos do diagnóstico em 27.346 parágrafos da Wikipédia. Sem o de tempo verbal, já tratado, o que mais erra é o de **concordância de plural**: dos 99 lidos, cerca de 45 eram falsos. O de palavra repetida aparece mais, mas acerta.

## O problema

O aviso diz "determinante no plural com palavra no singular" ("de um de **seus livro**"). Ele erra quando a palavra não é um substantivo que perdeu o plural:

- **pronome antes de verbo:** "o rei **os flagra**", "para **os visitarem**";
- **determinante sozinho:** "**outros exigem** prazo", "**aos poucos** destruído", "por **muitos considerada**";
- **palavra sem plural em -s:** "os sámi", "os castrati", "os bahá'ís", "os séc.";
- **frase que já concorda:** "as **primeira e segunda** curvas", "os limpa vidros".

## Mudança (T3)

O motor não tem dicionário. A regra nova decide pela forma da palavra, pela vizinhança e por listas escritas para o projeto: verbos que pedem objeto, conectivos, numerais ordinais e as poucas palavras portuguesas com final raro ("táxi", "urubu"). **Só tira avisos; nunca cria.**

**Custo previsto:** alguns deslizes com cara de palavra estrangeira ("vários laptop") ou com troca de gênero ("as eterato") deixam de ser apontados. Quando a palavra também é um substantivo comum ("as ajuda"), o aviso falso continua, quase sempre.

No desenvolvimento, dos 1.714 avisos distintos saem 618. Todos os 603 que saíam na primeira versão da regra foram lidos, e cerca de 13 eram deslizes de verdade; a regra foi ajustada por causa deles. Isso não prova nada.

## O que conta como certo

O aviso está certo quando **o trecho apontado tem mesmo um erro de concordância**, de número ou de gênero, ou um erro de digitação que quebra a concordância ("os últimos ano", "as terceiro colocadas", "todos sua"). Está errado quando o trecho está correto, quando a palavra é de outra língua ou não faz plural em -s, quando foi cortada, e quando o erro é outro ("os enveneneva"). **Na dúvida, conta como certo.**

## Conferência

Instrumento: `scripts/experiments/v038_plural.py`, no mesmo commit. Fontes da Wikipédia de 01/12/2026 que ninguém abriu para este aviso, sem página em comum com o desenvolvimento:

- **artigos:** 25.000 páginas de cada uma de duas partes do dump;
- **conversa:** 50.000 páginas de discussão. É texto público de pessoas: fica fora do repositório e não é citado com autoria.

A lista junta até 420 avisos sorteados do código congelado e até 140 dos que o novo mantém. **Só depois de juntar é que ela é embaralhada:** na v0.37 a ordem entregava o grupo. Leio tudo e registro os rótulos antes de contar.

## Critérios

Uma vez, código congelado contra o novo:

1. artigos: 75% ou mais dos falsos sorteados somem;
2. conversa: 60% ou mais dos falsos sorteados somem. Com menos de 10 falsos lidos, conta como reprovado;
3. 97% ou mais dos certos sorteados continuam, somando as fontes;
4. 85% ou mais dos mantidos que foram lidos estão certos, somando as fontes;
5. nenhum aviso novo, e nada mais muda no diagnóstico, com registro sem declarar e com registro formal;
6. conjuntos já lidos: nenhum tipo de erro injetado deixa de ser apontado; R9 sem linha perdida.

O critério 3 é o mais alto de propósito: aqui a maioria dos avisos está certa, e calar um deslize de verdade custa mais do que manter um aviso falso.

Falhou um, a mudança sai. Uma segunda e última tentativa só com fonte que ninguém abriu, com plano próprio. Nenhum ajuste depois da conferência.

## Parada

Se passar: qualificação local com o pacote, CI manual, merge, tag e pre-release; a página se publica sozinha. Se não passar: merge só do registro.
