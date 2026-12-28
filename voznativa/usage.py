"""v0.72: the small word that does not fit the verb or the noun beside it: "em casos onde", "foi eu que fiz", "o filme que eu gosto", "a sala ficou meia
escura". Every one is a suggestion.
"""
from __future__ import annotations

import re

from . import oldspelling
from .slips import _cased, _flat, _word_set

# "Onde" is for places. A moment or a case is not one, whatever the sentence says of it
_NOT_A_PLACE = (r"casos?|situaç(?:ão|ões)|momentos?|épocas?|períodos?|anos?|séculos?|décadas?|fases?|tempos?|dias?|semanas?|m(?:ês|eses)|instantes?|ocasi(?:ão|ões)|vez(?:es)?|temporadas?|noites?|manhãs?|tardes?")
_TIME_WHERE = re.compile(rf"(?<![\w-])(?:{_NOT_A_PLACE})\s+(?P<at>onde)\b(?!\s+(?:quer|for|estiver)\b)", re.I)
_A_PLACE_TOO = re.compile(r"(?<![\w-])(?:lugar(?:es)?|loca(?:l|is)|países|país|cidades?|mundos?|terras?|regi(?:ão|ões)|espaços?|casas?|sítios?)\s+(?:e|ou)\s+(?:(?:[oa]s?|em|n[oa]s?|d[oa]s?|uma?)\s+)?$", re.I)     # "o lugar ou situação onde"
_STAYED = re.compile(r"(?<![\w-])(?:n[oa]s?|em|à|às|aos?|para(?:\s+[oa]s?)?|d[oa]s?)\s+(?:[A-ZÀ-Ú][\w-]+\s+)+(?:(?:n?[ea]st[ea]s?|ness[ea]s?|n[oa]s?|por|durante|mais\s+de|cerca\s+de|quase)\s+)(?:[a-zà-ú]+\s+){0,2}$")
_FILLED = re.compile(r",\s+[a-zà-ú]+[aei]?d[oa]s\s+(?:n[oa]s|aos|durante\s+[oa]s)\s+(?:fins\s+de\s+)?$")     # "chácaras, ocupadas nos fins de semana, onde"

# "Foi eu que fiz": the verb "ser" goes with "eu" and "nós"
_IT_WAS_ME = re.compile(r"(?<![\w-])(?P<at>foi|é|seria)\s+(?P<who>eu|nós)\s+(?:mesm[oa]s?\s+)?(?:que|quem)\b", re.I)
_AM = {("foi", "eu"): "fui", ("foi", "nós"): "fomos", ("é", "eu"): "sou", ("é", "nós"): "somos", ("seria", "nós"): "seríamos"}

# "O filme que eu gosto": one likes "de" something. Only after a noun, and only when nothing after the verb is what is liked
_LIKED = re.compile(r"(?<![\w-])(?P<open>(?:[oa]s?|uma?s?|uns|d[oa]s?|n[oa]s?|ao|aos|às|pel[oa]s?|outr[oa]s?|qualquer|alguma?s?|alguns|muit[oa]s|vári[oa]s|seus?|suas?|meus?|minhas?|de|com|sobre|coisa|em)\s+)?(?P<noun>[a-zà-ú]{4,})\s+(?P<at>que)\s+"
                    r"(?:(?P<who>eu|você|ele|ela|nós|eles|elas|vocês|a\s+gente)\s+)?(?:(?:não|mais|menos|tanto|muito|nunca|sempre|já)\s+){0,2}gost(?:o|a|amos|am|ava|avam|ei|ou|aram|e|em|ávamos|asse|assem)\b"
                    r"(?=\s*(?:[.,;:!?)”\"]|$)|\s+(?:e|mas|ou|tanto|muito|em|n[oa]s?|para|quando|desde|é|são|foi|era|está|estão)\b)(?!\s+(?:tanto|muito|mais)?\s*(?:d[aeo]s?|d(?:el|est|ess|aquel)[aei]s?|disso|disto|daquilo)\b)", re.I)
_BARE = frozenset("algo alguém coisa coisas ninguém nada".split())
_NOT_LIKED = frozenset("mesmo tal para acho acha dizia disse isso assim desde ainda embora maneira forma jeito modo mais menos sempre claro óbvio verdade provável capaz ponto fato certeza medida vezes agora logo além depois antes hora toda todo cada tanto quem parece vejo achei "
                       "sabe sabia saber dizer digo noto impressão ideia prova sinal vantagem problema motivo razão causa caso diferença sorte pena".split())

# "Ficou meia escura": before a quality "meio" does not change
_HALF = re.compile(r"(?<![\w-])(?:está|estava|estou|estar|esteja|fica|ficou|ficava|ficar|fiquei|é|era|sou|ser|seja|parece|parecia|pareceu|anda|andava|ando|achei|acho|sou|saiu|continua|muito|uma\s+\w+)\s+(?P<at>meia)\s+(?P<adj>[a-zà-ú]{3,}a)\b", re.I)
_HALVES = frozenset("derrota entrada volta hora milha página boca banda lua libra tonelada dose xícara parada ponta esquadra arroba légua colher temporada década jornada porta pista garrafa pizza maratona noite calça sola esfera pataca água cura encosta altura largura "
                    "vida verdade dúzia lata manga cúpula folha cana pata tigela taça barra coroa tela cancha direita esquerda estrela laranja maçã idade irmã luz soquete fina grossa curta longa branca preta azul rosa vermelha elástica arrastão atacante armadora".split())


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, low, have = [], _flat(text), _word_set(text)
    if "onde" in have:
        for m in _TIME_WHERE.finditer(text):
            before = text[max(0, m.start() - 24):m.start()]
            if re.search(r"(?:\d|\b(?:um|dois|três|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|quinze|vinte|trinta|quarenta|cinquenta|cem|mil))\s+$", before, re.I) and m[0].lower().startswith("anos") \
                    or re.search(r"\b[dn]?es[ts]e\s+$", before, re.I) and re.match(r"momento\b", m[0], re.I) or "?" in text[m.end():] and re.search(r"\b(?:nesse|neste|em\s+que|no|em\s+todo)\s+$", before, re.I) \
                    or re.search(r"\b(?:documento|livro|artigo|mapa|foto|registro|texto)s?\s+d[aeo]\s+$", before, re.I):
                continue                                        # "aos cinco anos, onde foi criado", "neste momento, onde eu moro"; "nesse caso, onde fica?"; the document of the time
            if _A_PLACE_TOO.search(text[max(0, m.start() - 40):m.start()]) or _STAYED.search(re.split(r"[,.;:()]", text[:m.start()])[-1]) or _FILLED.search(text[max(0, m.start() - 60):m.start()]):
                continue                                        # the place comes before the time, and a comma is what is missing: "voltou à Espanha neste ano onde trabalhou"
            out.append(("time_where", *m.span("at"), f"'{' '.join(m[0].split())}': 'onde' is for places; here it is 'em que'", _cased("em que", m["at"])))
    if " eu " in low or " nós " in low:
        for m in _IT_WAS_ME.finditer(text):
            right = _AM.get((m["at"].lower(), m["who"].lower()))
            if right:
                out.append(("it_was_me", *m.span("at"), f"'{m['at']} {m['who']}': the verb goes with '{m['who'].lower()}' ('{right}')", _cased(right, m["at"])))
    if " que " in low and " gost" in low:
        for m in _LIKED.finditer(text):
            noun = m["noun"].lower()
            if not m["who"] and not re.search(r"\bgost(?:o|ei|amos|ávamos)\b", m[0], re.I):
                continue                                        # "as pessoas que gostam compram": they are who likes
            whole = text[max(0, m.start() - 1):m.start()], text[m.end():m.end() + 1]
            if whole[0] in tuple("\"“«'") and whole[1] in tuple("\"”»'") or not m["open"] and re.search(r"[aei]mos$", noun):
                continue                                        # the name of a record; "esperamos que você goste"
            if re.match(r"\s+(?:muito\s+)?(?:é|foi|era|seria)\s+(?:de|d[aeo]s?|disso|disto)\b", text[m.end():], re.I):
                continue                                        # "uma coisa que eu gosto é de usar botas": the "de" is there
            if noun in _BARE or (m["open"] or m["who"] and noun[-1] == "s") and noun not in _NOT_LIKED and oldspelling.is_current(noun):
                shared = re.match(r"\s+(?:(?:tanto|muito)\s+)?(?:e|mas|ou)\s+(?!(?:de\s+)?que\b)", text[m.end():], re.I)     # "que eu gostei e respeitei": only one of the verbs takes "de"
                out.append(("missing_de", *m.span("at"), f"'{' '.join(m[0].split())}': one likes 'de' something, so it is 'de que' (or 'de quem', for a person)" + ("; the verb after it keeps its own 'que'" if shared else ""), None if shared else "de que"))
    if "meia" in have:
        for m in _HALF.finditer(text):
            adj = m["adj"].lower()
            if adj not in _HALVES and oldspelling.is_current(adj[:-1] + "o") and oldspelling.is_current(adj):
                out.append(("half_adverb", *m.span("at"), f"'{m['at']} {m['adj']}': before a quality it is 'meio', which does not change", _cased("meio", m["at"])))
    return out
