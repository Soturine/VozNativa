"""v0.70: the pronoun on the wrong side of the verb ("não encontrei-o", "que tornou-se", "tornará-se"), verbs conjugated as if they were regular
("deteu", "proporam", "freiou", "fize-mos", "se eu tive-se"), a verb that does not go with "ele" or "eles", and "ela mesmo".
Every one is a suggestion. "A turma saíram", "vende-se ovos" and "mais melhor" were wrong too often in new text and are not here.
"""
from __future__ import annotations

import re

from . import oldspelling
from .slips import _cased, _finder, _flat, _word_set

_PRO = r"(?:me|te|se|lhes?|nos|os?|as?)"
_PULLS = r"(?:não|nunca|jamais|ninguém|que|quem|quando|embora|enquanto|porque|onde|cujos?|cujas?|conforme|caso)"
_AFTER_PULL = re.compile(rf"(?<![\w-])(?P<pull>{_PULLS})\s+(?P<at>(?P<verb>[a-zà-úA-Z]+)-(?P<pro>{_PRO}))\b(?!-)", re.I)
# "Peço que utiliza-se": it may be "utilizasse" cut in two
_CLITIC = re.compile(r"-(?:me|te|se|lhes?|nos|os?|as?)\b")
_ASKED = re.compile(r"(?:pe[dç]\w+|solicit\w+|agrade[cç]\w+|gostaria|queria|quis|espero|esperava)(?:-lhes?)?\s+$", re.I)
_NOT_FINITE = re.compile(r"(?:[aeio]r|ndo|[áêéíô])$", re.I)
_FUTURE = re.compile(rf"(?<![\w-])(?P<at>(?P<stem>[a-zà-ú]+[aeio]r|p[oô]r|dir|far|trar)(?P<end>ei|ás|á|emos|ão|ia|iam|íamos)-(?P<pro>{_PRO}))\b(?!-)", re.I)
# "Queria", "requeria" and "variam" are past or present, though they look like "quer" + "ia"
_NOT_FUTURE = frozenset("quer requer var mar par mor der vier fizer disser tiver quiser puser houver souber trouxer puder estiver".split())

_WRONG = {"freiou": "freou", "freiaram": "frearam", "deteu": "deteve", "deteram": "detiveram", "manteu": "manteve", "manteram": "mantiveram", "conteu": "conteve", "conteram": "contiveram", "obteu": "obteve", "obteram": "obtiveram",
          "proporam": "propuseram", "comporam": "compuseram", "disporam": "dispuseram", "exporam": "expuseram", "imporam": "impuseram", "oporam": "opuseram", "suporam": "supuseram", "reporam": "repuseram", "deporam": "depuseram", "poram": "puseram",
          "interviram": "intervieram", "entreteu": "entreteve", "reteu": "reteve", "reteram": "retiveram", "reavi": "reouve", "reaveu": "reouve", "reaveram": "reouveram", "ponhei": "pus", "ponhou": "pôs", "ponharam": "puseram",
          "cabeu": "coube", "fazeram": "fizeram", "dizeram": "disseram", "trazeram": "trouxeram", "vinheram": "vieram", "vinhemos": None, "requiseram": "requereram",
          "ansio": "anseio", "ansiam": "anseiam", "fizemo": "fizemos"}
# "Fize-mos", "podia-mos"; "se eu tive-se": an ending cut off as if it were a pronoun
_CUT_MOS = re.compile(r"(?<![\w-])(?P<at>(?P<stem>[a-zà-ú]{2,}[aeio])-mos)(?![\w-])", re.I)
_CUT_SSE = re.compile(r"(?<![\w-])(?P<at>(?P<stem>tive|pude|fize|quise|estive|puse|fô)-se)(?![\w-])", re.I)
_ACCENT = {"a": "á", "e": "ê", "i": "í"}
_BAD_VERB = re.compile(rf"(?<![\w-])(?P<at>{'|'.join(_WRONG)})(?![\w-])", re.I)

_MANY_VERB = r"(?:[a-zà-ú]{2,}(?:aram|eram|iram|íram)|são|foram|estão|têm|vão|estavam|tinham|fazem|querem|podem|devem|disseram|fizeram|tiveram|gostam|precisam)"
_MANY_OF = {"vai": "vão", "foi": "foram", "é": "são", "está": "estão", "era": "eram", "estava": "estavam", "tinha": "tinham", "quer": "querem", "pode": "podem", "deve": "devem", "fez": "fizeram", "teve": "tiveram", "saiu": "saíram", "chegou": "chegaram",
            "ficou": "ficaram", "vive": "vivem", "mora": "moram", "trabalha": "trabalham", "gosta": "gostam", "começou": "começaram", "decidiu": "decidiram", "passou": "passaram", "voltou": "voltaram", "veio": "vieram", "disse": "disseram", "fala": "falam", "sabe": "sabem", "faz": "fazem", "precisa": "precisam", "acha": "acham"}
_SELF = re.compile(r"(?<![\w-])(?P<who>ela|elas|eles|você\s+mesm[oa]s?\s+e\s+ela)\s+(?P<at>mesmo)(?=\s*(?:[.;!?)]|$)|\s+(?:[a-zà-ú]+(?:ou|eu|iu|aram|eram|iram)|fez|disse|é|foi|era|fazia|faz|tinha|tem|vai|criou|quis|pôs|que\s+(?:fez|criou|disse|escreveu|pediu))\b)", re.I)
# "Me dá um copo", "lhe enviei a carta": a sentence that opens with the pronoun
_OPENS = re.compile(r"^(?P<at>(?P<pro>Me|Te|Lhes?)\s+(?!(?:então|não|já|também|ainda|mais|el[ea]s?|mesm[oa]|ou|os?|as?|que|para)\b)(?P<verb>[a-zà-ú]{2,}))\b(?!-)")
# "Eles quer", "ele trouxeram", "fui eu que fez"
_CLAUSE = r"(?:^|[.;:!?]\s*|\b(?:que|quando|mas|porque|pois|onde|então|se|enquanto|embora)\s+)"
# "Usuários como você podem", "clubes mais bem colocados que ele garantiram": the subject is the other word
_COMPARED = re.compile(r"\b(?:mais|menos|melhor|pior|maior|menor|melhores|piores|maiores|menores|mesm[oa]s?|tão|tanto|do)\b[^.,;]*\bque\s+\w+\s+(?:\w+\s+)?$", re.I)
_ONE_THING = re.compile(r"\s+(?:[oa]|uma?|(?:sendo\s+)?[a-zà-ú]+(?:ad|id|os|et|iv|er)[oa])\b", re.I)
_SOME = r"(?:(?:não|já|também|ainda|só|nunca|sempre)\s+)?"
_THEY_ONE = re.compile(rf"{_CLAUSE}(?P<who>eles|elas)\s+{_SOME}(?P<at>{'|'.join(_MANY_OF)})\b(?!-|\s+que\b|\s+quem\b)", re.I)
_HE_MANY = re.compile(rf"{_CLAUSE}(?P<who>ele|ela|você|alguém|ninguém)\s+{_SOME}(?P<at>{_MANY_VERB})\b(?!-)", re.I)
_I_WHO = re.compile(r"\bfui\s+eu\s+que\s+(?P<at>fez|disse|foi|pôs|quis|teve|veio|criou|escreveu|começou|pediu|mandou|deu|falou|colocou|fiz(?=eram))\b", re.I)
_I_DID = {"fez": "fiz", "disse": "disse", "foi": "fui", "pôs": "pus", "quis": "quis", "teve": "tive", "veio": "vim", "criou": "criei", "escreveu": "escrevi", "começou": "comecei", "pediu": "pedi", "mandou": "mandei", "deu": "dei", "falou": "falei", "colocou": "coloquei"}
_TWICE = re.compile(r"(?<![\w-])(?P<at>(?:sub(?:ir|iu|iram|i|indo|a|am)|sob(?:e|em))\s+(?:l[áa]\s+)?p(?:a)?ra\s+cima(?!\s+(?:d[aeo]s?|d?(?:el|est|ess|aquel)[ea]s?)\b)|(?:desc(?:er|eu|eram|i|endo|e|em))\s+(?:l[áa]\s+)?p(?:a)?ra\s+baixo(?!\s+(?:d[aeo]s?|d?(?:el|est|ess|aquel)[ea]s?)\b)|entr(?:ar|ou|aram|ei|ando|a|am|em)\s+(?:l[áa]\s+)?p(?:a)?ra\s+dentro|sa(?:ir|iu|íram|í|indo|i|em)\s+(?:l[áa]\s+)?p(?:a)?ra\s+fora|surpresas?\s+inesperadas?|hemorragias?\s+de\s+sangue|monopólios?\s+exclusivos?|encar(?:ar|ou|aram|ando)\s+de\s+frente|conviver\s+junt[oa]s?|panaceia\s+universal)\b(?!\s+de\s+(?:\d|cem|mil|um\s+milhão))", re.I)


_PULLING = frozenset("não nunca jamais ninguém que quem quando embora enquanto porque onde cujo cujos cuja cujas conforme caso".split())
_FUTURE_END = re.compile(r"r(?:ei|ás|á|emos|ão|iam?|íamos)-")
_CUT_STEMS = frozenset("tive pude fize quise estive puse fô".split())
_THEY, _HE, _WHO = frozenset(("eles", "elas")), frozenset(("ele", "ela", "você", "alguém", "ninguém")), frozenset(("ela", "elas", "eles"))
_THEIRS = frozenset("são foram estão têm vão estavam tinham fazem querem podem devem disseram fizeram tiveram gostam precisam".split())


def _known(verb: str) -> bool:
    """The word list has "encontrou" and not "encontrei": the first person is known by its infinitive."""
    if verb.endswith(("ça", "çam")) and oldspelling.is_current(verb.split("ç")[0] + "cer") or verb.endswith(("aram", "eram", "iram", "asse", "esse", "isse")) and oldspelling.is_current(re.sub(r"(?:ram|sse)$", "r", verb)):
        return True                                             # v0.87: "não esqueça-se", "não intimidaram-se"
    ends = next((e for e in (("ei", "ar"), ("i", "er"), ("i", "ir"), ("ávamos", "ar"), ("íamos", "er"), ("íamos", "ir")) if verb.endswith(e[0]) and oldspelling.is_current(verb[:-len(e[0])] + e[1])), None)
    return ends is not None or oldspelling.is_current(verb)


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, low, have = [], _flat(text), _word_set(text)

    seen = _finder(text, low)

    def add(kind: str, m: re.Match, message: str, fix: str | None, group: str = "at") -> None:
        out.append((kind, *m.span(group), message, fix and _cased(fix, m[group])))

    if "-" in low and _CLITIC.search(low):
        for m in () if _PULLING.isdisjoint(have) else _AFTER_PULL.finditer(text):
            verb, pro = m["verb"], m["pro"].lower()
            if m["pull"].lower() == "caso" and re.search(r"\w\s+$", text[:m.start()]):
                continue                                        # "nesse caso criam-se dois problemas"
            if pro == "te" and verb.lower().endswith("s"):
                continue                                        # "tocas-te" is "tocaste" cut in two
            if verb.lower() == "não" or m["pro"][0].isupper() and not verb.isupper():
                continue                                        # "se não-A é falso", in logic
            if _NOT_FINITE.search(verb) or verb[0].isupper() or not _known(verb.lower()):
                continue
            if pro == "se" and verb.lower() in ("tem", "têm", "tinha", "teve", "tenha", "tivesse", "terá", "teria") and re.match(r"\s+(?:de|que)\b", text[m.end("at"):], re.I):
                continue                                        # "onde tem-se que o valor cai": "se tem que" would be a duty
            unsure = pro == "nos" and verb.lower().endswith(("m", "ão")) or pro == "se" and bool(_ASKED.search(text[:m.start()]))
            add("pronoun_place", m, f"after '{m['pull']}' the pronoun comes before the verb", None if unsure else f"{pro} {verb.lower()}")
        for m in _FUTURE.finditer(text) if _FUTURE_END.search(low) else ():
            stem, pro = m["stem"].lower(), m["pro"].lower()
            if stem in _NOT_FUTURE or stem not in ("far", "dir", "trar") and not oldspelling.is_current(stem):
                continue
            begins = not re.search(r"[\w)]\s+$", text[:m.start()])
            if begins and stem[0] != m["stem"][0] and text[:m.start()].strip(" \t\n\"'“”‘’«»—–-•*…"):
                continue                                        # "mediação., Poderia-se": what is before it is not the end of a sentence
            add("pronoun_place", m, "a verb in the future takes the pronoun before it or in its middle, never after", f"{stem}-{pro}-{m['end'].lower()}" if begins and pro not in ("o", "a", "os", "as") else f"{pro} {stem}{m['end'].lower()}" if not begins else None)
            if re.search(r"[A-ZÀ-Ý]{2}\w*[a-zà-ú]", m["stem"]):
                out[-1] = (*out[-1][:4], None)                  # "POderia-me": the capitals are a slip too, and the form would hide it
    for m in () if _WRONG.keys().isdisjoint(have) else _BAD_VERB.finditer(text):
        if m["at"][0].isupper() and re.search(r"[\w,;)]\s+$", text[:m.start()]):
            continue                                            # a name
        fix = _WRONG[m["at"].lower()]
        add("verb_form", m, f"'{m['at']}' is not a form of this verb" + (f": '{fix}'" if fix else ""), fix)
    if "-mos" in low:
        for m in _CUT_MOS.finditer(text):
            stem = m["stem"].lower()
            fix = next((w for w in (stem + "mos", stem[:-1] + _ACCENT.get(stem[-1], stem[-1]) + "mos", stem[:-2] + _ACCENT.get(stem[-2], stem[-2]) + stem[-1] + "mos") if oldspelling.is_current(w) or w.endswith("íamos") and _known(w)), None)
            if fix:
                add("verb_form", m, f"'-mos' is the end of the verb, not a pronoun: '{fix}'", fix)
    for m in () if "-se" not in low or _CUT_STEMS.isdisjoint(have) else _CUT_SSE.finditer(text):
        add("verb_form", m, "'-sse' is the end of the verb, not the pronoun 'se'", {"fô": "fosse"}.get(m["stem"].lower()) or m["stem"].lower() + "sse")
    for m in () if _THEY.isdisjoint(have) or _MANY_OF.keys().isdisjoint(have) else _THEY_ONE.finditer(text):
        if not _COMPARED.search(text[:m.start("at")]):         # "eles está localizado": which of the two is wrong, the text does not say
            add("subject_verb", m, f"'{m['who']} {m['at']}': one is plural and the other singular", None if _ONE_THING.match(text, m.end()) else _MANY_OF[m["at"].lower()])
    for m in () if _HE.isdisjoint(have) or not any(w in _THEIRS or w.endswith(("aram", "eram", "iram", "íram")) for w in have) else _HE_MANY.finditer(text):
        if m["at"].lower() != "têm" and not _COMPARED.search(text[:m.start("at")]):
            add("subject_verb", m, f"'{m['who']} {m['at']}': one is singular and the other plural", None)
    for m in seen(_I_WHO, "fui eu que"):
        if " Eu " not in m[0] and m["at"].lower() != _I_DID.get(m["at"].lower()):
            add("subject_verb", m, "after 'fui eu que' the verb goes with 'eu'", _I_DID.get(m["at"].lower()))
    for m in seen(_TWICE, "ra cima", "ra baixo", "ra dentro", "ra fora", "inesperada", "de sangue", "exclusivo", "de frente", "conviver", "panaceia"):
        add("pleonasm", m, f"'{m['at']}' says the same thing twice", None)
    m = _OPENS.match(text)
    if m and _known(m["verb"].lower()) and not _NOT_FINITE.search(m["verb"]) and not oldspelling.in_another_language(re.findall(r"[^\W\d_]+", text[m.end():])[:16]):          # v0.79: 16; "Me di cuenta de que a muchas personas les pasa"
        verb, pro = m["verb"], m["pro"].lower()
        add("pronoun_place", m, "in formal writing a sentence does not open with the pronoun", None if re.search(r"(?:rei|rá|rão|remos|ria|riam)$", verb.lower()) else f"{verb.lower()}-{pro}")
    for m in () if "mesmo" not in have or _WHO.isdisjoint(have) else _SELF.finditer(text):
        who = m["who"].lower()
        add("self_agreement", m, f"'{m[0].strip()}': 'mesmo' agrees with the person", {"ela": "mesma", "elas": "mesmas", "eles": "mesmos"}.get(who))
    return out
