"""v0.94: the article of the other gender: "um requisição", "essa problema", "no tabela", "uma cadastro". Every one is a suggestion.

Only for a noun whose ending shows the gender, and whose plural today's prose writes in one gender alone.
"""
from __future__ import annotations

import re
from functools import lru_cache

from . import oldspelling
from .slips import _cased, _word_set

_HERS = {"um": "uma", "esse": "essa", "este": "esta", "aquele": "aquela", "meu": "minha", "seu": "sua", "teu": "tua", "nosso": "nossa", "nenhum": "nenhuma", "algum": "alguma", "outro": "outra", "próprio": "própria",
         "do": "da", "no": "na", "pelo": "pela", "ao": "à", "desse": "dessa", "deste": "desta", "nesse": "nessa", "neste": "nesta", "num": "numa", "dum": "duma", "o": "a"}
_HIS = {hers: his for his, hers in _HERS.items() if his != "o"}
_FOUND = re.compile(r"(?<![\w./@#$-])(?P<at>" + "|".join(sorted({*_HERS, *_HIS}, key=len, reverse=True)) + r")\s+(?P<noun>[a-zà-ú]{4,})(?![\w/(_\[@=-]|\.\w|\]\w)", re.I)
_SHE = re.compile(r"(?:[a-zà-ú]{2,}a|ção|são|dade|gem|[a-zà-ú]{2,}ncia|eza)$")
_HE = re.compile(r"(?:mento|[a-zà-ú]{3,}o|[a-zà-ú]{2,}(?:ema|oma|rama)|tor|dor)$")
_SURELY_SHE = re.compile(r"(?:ção|[ns]são|dade|agem|ência|ância)$")
# Of two genders, colours, brands, the noun that lost its other half ("o tira-dúvidas", "o guarda"), and words that are more than a noun
_EITHER = frozenset("""data meta macro mente câmera caixa guarda cabeça mala bolsa mídia media média costa gama prata serra concha boca porta folha grama capa rádio cinza rosa laranja violeta creme areia vinho
    terapeuta fisioterapeuta colega atleta poeta pirata camarada jornalista artista personagem componente logo contra micro macro extra ultra mega mini roda ajuda lava toca tira para foto moto tribo libido vídeo áudio
    auto cara direita esquerda centro meio dentro acaso mesmo próprio próprio outro muito pouco todo tanto quanto primeiro segundo terceiro quarto quinto último único nono décimo primeira segunda terceira quarta quinta última única própria
    soprano modelo piloto membro sujeito crânio cobaia testemunha vítima criança pessoa ídolo gênio algo nada coisa fora agora embora cerca maneira hora favor nova grande maior menor capo fino grosso
    dessa desta essa esta nessa nesta aquela sobretudo entretanto contudo portanto porquanto bola palavra cada qualquer toda demo gráfico público pública texto teste combo wikipedia zero seria quebra chapa deixa toque troca sexta segunda turno seno corpo projeto""".split())
_HIS_IN_A = frozenset("""problema sistema programa tema esquema poema sintoma diploma dilema teorema idioma aroma trauma panorama diagrama cronograma telegrama drama clima emblema lema cinema planeta mapa
    estratagema fonema axioma cromossoma ecossistema subsistema subprograma algoritmo""".split())
_ALONE = re.compile(r"(?<![\w-])(?:cada|qualquer|nenhum|algum|mais|só|apenas|que|quando|se|quem|nem|de|e|ou)\s+$", re.I)
_OBJECT = re.compile(r"\s+(?:o|a|os|as|um|uma|seu|sua|seus|suas|que\s+[oa]s?|se|isso|esse|essa|este|esta|não|para|como|muito|bem|mal|mais|melhor|pior)(?![\w-])", re.I)
_PRONOUNS = frozenset("esse este aquele essa esta aquela outro outra um uma nenhum nenhuma algum alguma".split())
_SPANISH = re.compile(r"(?<![\w-])(?:el|los|las|una|del|y|con|en|su)(?![\w-])", re.I)


@lru_cache(maxsize=65536)
def _gender(noun: str) -> bool | None:
    """True for a feminine noun, False for a masculine one, None when nothing settles it."""
    from .agreement import _of_the_other_gender
    if noun in _HIS_IN_A:
        return False
    if noun in _EITHER or not oldspelling.is_current(noun) or re.search(r"(?:[ai]d[oa]|ista|[^s]ic[oa]|iv[oa]|ári[oa]|os[oa]|und[oa]|eir[oa]|an[oa]|in[oa]|nt[oa]|ert[oa]|rt[oa]|ul[oa]|ur[oa]|ndo|et[oa])$", noun) and not re.search(r"(?:mento|tura|leitura|cadastro|planilha|informativo|consulta|resposta|pergunta|conta)$", noun):
        return None
    if _SHE.search(noun) and not re.search(r"(?:ema|oma|rama)$", noun) and _of_the_other_gender(noun, False):
        return True
    if _HE.search(noun) and _of_the_other_gender(noun, True):
        return False
    return None


def _verb_too(noun: str) -> bool:
    return noun.endswith(("a", "o")) and any(oldspelling.is_current(noun[:-1] + end) for end in ("ar", "am", "ou"))


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out = []
    if _word_set(text).isdisjoint(_HERS) and _word_set(text).isdisjoint(_HIS) or len(_SPANISH.findall(text)) > 1:
        return out
    for m in _FOUND.finditer(text):
        word, noun = m["at"].lower(), m["noun"].lower()
        if not m["noun"].islower():
            continue
        if re.match(r"(?:d|n)?(?:aquel|ess|est)[ea]s?$", noun) or word == "um" and re.search(r"\be\s+(?:o\s+)?(?:outro|segundo)\b", text[m.end():]) and _verb_too(noun):
            continue                                            # "o seu daquela página"; "um lança o erro, e o outro devolve um número"
        hers = _gender(noun)
        if hers is None or hers == (word in _HIS) or word == "à":
            continue                                            # "à respeito" is of another rule
        if word in ("próprio", "própria") and re.search(r"[a-zà-ú]{3,}[oae]\s+$", text[:m.start()]) or word == "seu" and _verb_too(noun):
            continue                                            # "o nome próprio cria uma estrutura"
        if word == "o" and not _SURELY_SHE.search(noun) or word in ("da", "esta") and not hers and not noun.endswith("mento"):
            continue                                            # "o que a tela", "da acesso" (dá), "esta aberto" (está)
        if _verb_too(noun) and (word in _PRONOUNS and (_ALONE.search(text[:m.start()]) or _OBJECT.match(text, m.end())) or word in _PRONOUNS - {"um", "uma"}):
            continue                                            # "cada um consulta o banco", "este muda de cor"
        after = re.match(r"\s+([^\W\d_]+)", text[m.end():])
        if after and not oldspelling._is_known(after[1]) and after[1].islower():
            continue                                            # "no classe loader", a name of another language
        fix = _cased(_HERS[word] if hers else _HIS[word], m["at"])
        out.append(("article_gender", *m.span("at"), f"'{m['at']} {m['noun']}': the noun is {'feminine' if hers else 'masculine'}", fix))
    return out
