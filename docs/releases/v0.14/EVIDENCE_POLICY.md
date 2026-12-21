# Política de evidência durável (v0.14, A3)

**Por quê.** Na rodada integral, duas pastas de evidência bruta fora do checkout foram apagadas numa limpeza de disco (registro em [v0.13/EXECUTION_STATE](../v0.13/EXECUTION_STATE.md)). Agregados, manifestos e scripts ficaram no Git; os julgamentos individuais, não. Nada registrava quais arquivos existiam, então a perda só podia ser descrita de memória.

**Onde fica cada coisa**

| O quê | Onde | No Git? |
|---|---|---|
| Código, testes, planos congelados, agregados sem texto privado, manifestos públicos de corpus | checkout | sim |
| Evidência bruta (julgamentos, logs de host, relatórios com caminhos locais) | uma pasta por rodada ao lado do checkout (hoje `../v012-integral-evidence/`), nunca em pasta temporária do sistema nem no scratchpad da sessão | não |
| Texto de corpus | `~/.voznativa/<corpus>/` | não; só o manifesto público (id, licença, sha256), quando a licença permite |
| Material privado do mantenedor | só com autorização, fora do checkout e da pasta de evidência compartilhável | nunca |

**Regras**

1. Cada execução que produz evidência bruta escreve numa subpasta própria e é selada ao terminar: `python scripts/evidence_seal.py seal <pasta> --note "<o que é>"`. O manifesto (`EVIDENCE_MANIFEST.json`) guarda nome, tamanho e sha256, nunca conteúdo.
2. Antes de citar uma evidência bruta num relatório, conferir: `python scripts/evidence_seal.py check <pasta>`. `LOSS` (arquivo ou pasta sumiu) e `CHANGED` são registrados como tais; o número publicado continua sendo o que foi registrado na época, marcado como não verificável de novo.
3. Uma perda nunca é "reconstruída": reexecutar é **medição nova**, com data, SHA e instrumento novos, apresentada ao lado da antiga e nunca no lugar dela.
4. O harness do juiz grava instrumento e hash por registro (A1), então um arquivo de julgamentos se verifica sozinho, além do selo da pasta.
5. Cota: a evidência bruta de uma rodada não passa de 1 GB sem motivo registrado. Corpora grandes ficam como metadados, a menos que uma medição precise do texto. No início da v0.14 a pasta da rodada anterior tinha cerca de 258 MB.
6. Retenção: a evidência bruta de uma rodada fica até a release estável seguinte. Depois disso, quem decide apagar é o mantenedor; antes de apagar, rodar `check` e registrar o resultado na fila.
7. Backup: cópia da pasta de evidência para outro disco só com autorização do mantenedor, e nunca de material privado.
8. Nada de material privado, PII ou hash que permita adivinhar texto privado entra no Git, em logs públicos, em issues ou no CI. O gate de privacidade (`scripts/privacy_gate.py`) roda antes de cada push.

**Estado no início da v0.14.** A pasta da rodada anterior tem as subpastas que restaram (dogfood da Assertiva, i06, i17, i18 e as campanhas R9). Elas foram seladas neste ponto (ver o log da fila). O que se perdeu antes (os julgamentos da I-03/I-15) fica como `LOSS / NOT_REPRODUCIBLE`, separado de qualquer medição nova.
