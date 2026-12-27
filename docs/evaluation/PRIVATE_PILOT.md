# Piloto com documentos privados

Como medir o VozNativa em textos que um autor autorizou a usar, sem que os textos saiam do computador de quem mede. O programa é [`scripts/private_pilot.py`](../../scripts/private_pilot.py). Ele não chama modelo, não usa rede e não segue link nem executa nada que esteja nos documentos.

## Antes

1. **Autorização.** O autor precisa ter concordado com este uso. Texto com coautor, ou de terceiros, precisa da concordância deles também.
2. **Pasta.** Baixe os documentos para uma pasta fora de qualquer repositório Git e fora de pasta sincronizada com a nuvem. O programa recusa a primeira situação; a segunda depende de você.
3. **O que fica fora.** Se um documento não pode ser usado, tire-o da pasta. O programa lê tudo o que está nela.

## Rodar

```bash
python -X utf8 scripts/private_pilot.py --dir <pasta dos documentos> --dry-run                       # só conta os arquivos, por tipo
python -X utf8 scripts/private_pilot.py --dir <pasta dos documentos> --work <pasta nova> --consent
```

A pasta também pode vir da variável `VOZNATIVA_PRIVATE_DIR`. Lê PDF com camada de texto, Word, `.txt` e `.md`. PDF exige `pip install ".[pdf]"`. Cada documento é lido num processo separado, com limite de tempo, e um arquivo com defeito não para os outros.

## O que é medido

- **Extração:** páginas, páginas sem texto, parágrafos, e se a cópia de um Word sem edição volta igual.
- **Não mexer no que está certo:** trechos em que não há nada a fazer, correções automáticas, e se alguma delas estraga o sentido.
- **Conferência:** erros plantados em cada trecho ("não", "pode", "deve", nome, número) e quantos o `compare` aponta.
- **Voz:** a distância entre cada texto e um perfil feito só com os outros. Versões do mesmo trabalho contam como uma família e não servem de comparação entre si.

## O que sai

| Onde | O que tem |
|---|---|
| tela | totais; nenhum nome, trecho, caminho ou hash; de um erro, só o tipo |
| `report.json`, na pasta de `--work` | as contas por documento, com um código sorteado. **Privado** |
| `ids.json`, na mesma pasta | qual arquivo é cada código. **Privado**; apague quando não precisar mais |
| `--export <arquivo>` | só somas de todos os documentos; recusado com menos de cinco |

Mesmo os totais só são publicados se o autor concordar. Um caso que vire teste no repositório precisa ser inventado de novo, com outro assunto, outros nomes e outros números.

## O que um piloto não prova

Poucos documentos de um autor só não dizem nada sobre outros autores, gêneros ou regiões. Ninguém corrigiu os textos: um achado do diagnóstico não é um erro confirmado. E foi o projeto que escolheu e rodou, então não conta como holdout independente (H2) nem fecha a promessa de voz (G2).

## Ler com um modelo

O programa não faz isso. Entregar um trecho a um agente ou a um provedor é enviar o texto para fora, e precisa de autorização própria para isso.
