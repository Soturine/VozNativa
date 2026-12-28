# Auditoria da v0.71

Cada regra do `diagnose` tinha sido medida sozinha. Faltava a conta de quem usa: num texto que alguém já revisou e publicou, quantos avisos aparecem, e quantos estão errados?

## O que muda para quem usa

O programa se cala em frases certas que antes acusava:

| No texto | O que ele dizia |
|---|---|
| A Liga Moçambicana dos Direitos Humanos (LDH) reclamou. Depois, a Liga dos Direitos Humanos (LDH) voltou ao caso. | sigla com dois significados, como aviso grave |
| O velho repetia bunga bunga na porta da padaria. | palavra repetida |
| A formiga Atta sexdens sexdens come folhas no sítio. | palavra repetida |
| A paz do cosmos parecia longe da vila. | singular e plural misturados |
| As micro e pequenas empresas pediram prazo. | plural com palavra no singular |
| A ponte as distancia das outras vilas. | falta o acento de "distância" |

**Três regras viram nota:** o plural sem concordância ("os livro"), o singular com plural ("pelo atrasos") e a frase repetida. Elas ainda apontam o lugar, mas não oferecem forma, não corrigem sozinhas e não pedem edição.

## Resultado

Sorteei textos inteiros que nenhuma rodada tinha lido, sem olhar o que havia neles: reportagens, artigos científicos, notícias e discursos. Li todos os avisos. Caso duvidoso contou como falso.

| | Textos | Palavras | Avisos | Falsos |
|---|---|---|---|---|
| primeira conferência | 1.104 | 1,06 milhão | 398 | 68, ou 17% |
| segunda, depois de corrigir as causas | 1.298 | 1,17 milhão | 418 | 35, ou **8,4%** |

**O limite era 8%, e a segunda conferência reprovou.** Por isso o projeto não promete uma taxa. No total são 0,30 avisos falsos por 10 mil palavras, dentro do limite de 0,4. Nenhuma correção automática errada apareceu.

Depois da segunda leitura corrigi mais causas, e 20 dos 35 falsos sumiram. Isso não é medida: os textos já eram conhecidos.

## Limites

- Em texto publicado, cerca de um aviso em cada doze foi falso.
- As três regras que viraram nota erraram muito nesses textos: 10 de 24, 2 de 14 e 6 de 8.
- Texto publicado tem poucos descuidos. A conta não vale para rascunho de estudante, e não diz quantos descuidos passam calados.
- Quem leu os avisos foi quem escreveu as regras.

## Decisão que cabe ao mantenedor

A regra do plural entrou na [v0.40](../v0.40/AUDIT.md) por decisão do mantenedor. Agora ela é nota, porque errou 10 de 24 avisos em textos inteiros. Se a preferência for por ver o aviso como antes, basta tirar `plural_agreement` de `_NOTES`, em `voznativa/diagnose.py`.

A D2 ([v0.40](../v0.40/AUDIT.md#decisão-que-cabe-ao-mantenedor)) continua não adotada.
